"""
ETL do Observatório de Vacinações: CSV do SI-PNI -> PostgreSQL (7 tabelas).

Etapas (rode na ordem; cada uma pode ser repetida sem refazer as anteriores):

  1. verificar    confere se o CSV tem as colunas que o ETL espera
  2. recortar     lê o CSV completo em blocos e guarda só as linhas do recorte
  3. transformar  limpa, separa as 7 tabelas e gera um relatório
  4. carregar     cria as tabelas e carrega os dados com psql (\\copy)
  5. exportar     gera o dump .sql com pg_dump

Exemplo (recorte de Pernambuco):

  python etl_vacinacao.py verificar   --csv vacinacao_jan_2025.csv
  python etl_vacinacao.py recortar    --csv vacinacao_jan_2025.csv --uf PE
  python etl_vacinacao.py transformar
  python etl_vacinacao.py carregar    --banco observatorio_vacinacao --usuario postgres
  python etl_vacinacao.py exportar    --banco observatorio_vacinacao --usuario postgres

Requisitos: Python 3.9+, pandas, e o PostgreSQL instalado (psql e pg_dump).
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd

AQUI = Path(__file__).resolve().parent
DDL_PADRAO = AQUI.parent / "sql" / "scripts_criacao_tabelas.md"
SAIDA_PADRAO = AQUI / "saida"

# ---------------------------------------------------------------------------
# Mapeamento: atributo do modelo -> nome(s) possível(is) da coluna no CSV.
# O primeiro nome encontrado no cabeçalho é usado. As colunas de Paciente e de
# Vacina/Lote ainda não foram conferidas no CSV: rode "verificar" e, se faltar
# alguma, acrescente o nome real na lista correspondente.
# ---------------------------------------------------------------------------
COLUNAS_CSV: dict[str, list[str]] = {
    # Registro_Vacinacao
    "id_documento": ["co_documento"],
    "data_vacinacao": ["dt_vacina"],
    "codigo_dose": ["co_dose_vacina"],
    "tipo_dose": ["ds_tipo_dose", "ds_dose_vacina"],
    "local_aplicacao": ["ds_local_aplicacao"],
    "via_administracao": ["ds_via_administracao"],
    "estrategia_vacinacao": ["no_estrategia", "ds_estrategia_vacinacao"],
    "grupo_atendimento": ["no_grupo_atendimento", "ds_vacina_grupo_atendimento"],
    "categoria_atendimento": ["ds_categoria", "ds_vacina_categoria_atendimento"],
    "origem_registro": ["ds_origem_registro"],
    "sistema_origem": ["ds_sistema_origem"],
    "status_documento": ["st_documento"],
    # Estabelecimento
    "codigo_cnes_estabelecimento": ["co_cnes_estabelecimento"],
    "razao_social_estabelecimento": ["no_razao_social_estabelecimento"],
    "nome_fantasia_estabelecimento": ["no_fantasia_estalecimento", "no_fantasia_estabelecimento"],
    "tipo_estabelecimento": ["ds_tipo_estabelecimento"],
    "codigo_municipio_estabelecimento": ["co_municipio_estabelecimento"],
    "municipio_estabelecimento": ["no_municipio_estabelecimento"],
    "uf_estabelecimento": ["sg_uf_estabelecimento"],
    # Paciente (CONFERIR no CSV)
    "id_paciente": ["co_paciente", "id_paciente"],
    "sexo_paciente": ["tp_sexo_paciente", "ds_sexo_paciente", "sg_sexo_paciente"],
    "idade_paciente": ["nu_idade_paciente"],
    "raca_cor": ["no_raca_cor_paciente", "ds_raca_cor_paciente"],
    "nacionalidade_paciente": ["ds_nacionalidade_paciente", "co_nacionalidade_paciente"],
    "codigo_municipio_paciente": ["co_municipio_paciente"],
    "municipio_paciente": ["no_municipio_paciente"],
    "codigo_pais_paciente": ["co_pais_paciente"],
    "pais_paciente": ["no_pais_paciente"],
    "cep_paciente": ["nu_cep_paciente"],
    # Imunobiologico, Fabricante e Lote (CONFERIR no CSV)
    "codigo_vacina": ["co_vacina"],
    "sigla_imunobiologico": ["sg_vacina"],
    "nome_vacina": ["ds_vacina"],
    "codigo_fabricante": ["codigo_fabricante_vacina", "co_vacina_fabricante"],
    "fabricante_vacina": ["ds_vacina_fabricante"],
    "lote_vacina": ["co_lote_vacina", "ds_lote_vacina"],
}

# Atributos que podem vir vazios (o resto é NOT NULL e a linha é descartada).
# O fabricante não é descartado: sem código, vai para FABRICANTE_NAO_INFORMADO.
OPCIONAIS = {
    "local_aplicacao", "via_administracao", "estrategia_vacinacao",
    "grupo_atendimento", "categoria_atendimento", "origem_registro",
    "tipo_estabelecimento", "uf_estabelecimento",
    "cep_paciente", "codigo_municipio_paciente", "municipio_paciente",
    "codigo_fabricante", "fabricante_vacina",
}

# Linha que recebe os lotes cujo fabricante não foi informado no SI-PNI.
FABRICANTE_NAO_INFORMADO = ("0", "NÃO INFORMADO")

# Código IBGE da UF (2 primeiros dígitos do código do município) -> sigla, nome.
UF_POR_CODIGO = {
    11: ("RO", "RONDONIA"), 12: ("AC", "ACRE"), 13: ("AM", "AMAZONAS"),
    14: ("RR", "RORAIMA"), 15: ("PA", "PARA"), 16: ("AP", "AMAPA"),
    17: ("TO", "TOCANTINS"), 21: ("MA", "MARANHAO"), 22: ("PI", "PIAUI"),
    23: ("CE", "CEARA"), 24: ("RN", "RIO GRANDE DO NORTE"), 25: ("PB", "PARAIBA"),
    26: ("PE", "PERNAMBUCO"), 27: ("AL", "ALAGOAS"), 28: ("SE", "SERGIPE"),
    29: ("BA", "BAHIA"), 31: ("MG", "MINAS GERAIS"), 32: ("ES", "ESPIRITO SANTO"),
    33: ("RJ", "RIO DE JANEIRO"), 35: ("SP", "SAO PAULO"), 41: ("PR", "PARANA"),
    42: ("SC", "SANTA CATARINA"), 43: ("RS", "RIO GRANDE DO SUL"),
    50: ("MS", "MATO GROSSO DO SUL"), 51: ("MT", "MATO GROSSO"),
    52: ("GO", "GOIAS"), 53: ("DF", "DISTRITO FEDERAL"),
}
CODIGO_POR_UF = {sigla: cod for cod, (sigla, _) in UF_POR_CODIGO.items()}

# Colunas de cada tabela, na ordem do script de criação.
TABELAS: dict[str, list[str]] = {
    "municipio": ["codigo_municipio", "municipio", "uf", "estado"],
    "fabricante": ["codigo_fabricante", "fabricante_vacina"],
    "imunobiologico": ["codigo_vacina", "sigla_imunobiologico", "nome_vacina"],
    "lote": ["lote_vacina", "codigo_vacina", "codigo_fabricante"],  # PK (lote_vacina, codigo_vacina)
    "estabelecimento": [
        "codigo_cnes_estabelecimento", "razao_social_estabelecimento",
        "nome_fantasia_estabelecimento", "tipo_estabelecimento", "codigo_municipio",
    ],
    "paciente": [
        "id_paciente", "sexo_paciente", "idade_paciente", "raca_cor",
        "nacionalidade_paciente", "codigo_municipio", "codigo_pais_paciente",
        "pais_paciente", "cep_paciente",
    ],
    "registro_vacinacao": [
        "id_documento", "data_vacinacao", "codigo_dose", "tipo_dose",
        "local_aplicacao", "via_administracao", "estrategia_vacinacao",
        "grupo_atendimento", "categoria_atendimento", "origem_registro",
        "sistema_origem", "status_documento", "id_paciente", "lote_vacina",
        "codigo_vacina", "codigo_cnes_estabelecimento",
    ],
}


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def log(msg: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def detectar_formato(csv: Path) -> tuple[str, str]:
    """Descobre separador e codificação lendo o início do arquivo."""
    with open(csv, "rb") as f:
        bruto = f.read(1_000_000)
    try:
        bruto.decode("utf-8")
        codificacao = "utf-8-sig" if bruto.startswith(b"\xef\xbb\xbf") else "utf-8"
    except UnicodeDecodeError:
        codificacao = "latin-1"
    primeira = bruto.split(b"\n", 1)[0].decode(codificacao, errors="replace")
    sep = max([";", ",", "\t", "|"], key=primeira.count)
    return sep, codificacao


def ler_cabecalho(csv: Path, sep: str, codificacao: str) -> list[str]:
    cab = pd.read_csv(csv, sep=sep, encoding=codificacao, nrows=0)
    return [c.strip() for c in cab.columns]


def resolver_colunas(cabecalho: list[str]) -> tuple[dict[str, str], list[str]]:
    """Retorna {coluna_no_csv: atributo} e a lista de atributos não encontrados."""
    minusculas = {c.lower(): c for c in cabecalho}
    mapa, faltando = {}, []
    for atributo, candidatos in COLUNAS_CSV.items():
        nomes = [atributo] + candidatos  # o CSV pode já vir com os nomes organizados
        achou = next((minusculas[c.lower()] for c in nomes if c.lower() in minusculas), None)
        if achou:
            mapa[achou] = atributo
        elif atributo not in OPCIONAIS:
            faltando.append(atributo)
    return mapa, faltando


def para_inteiro(s: pd.Series) -> pd.Series:
    """'412770', '412770.0' -> 412770; o que não for inteiro vira nulo."""
    num = pd.to_numeric(s.str.replace(",", ".", regex=False), errors="coerce")
    num = num.where(num.isna() | (num % 1 == 0))
    return num.astype("Int64")


def normalizar_municipio(s: pd.Series) -> pd.Series:
    """Código IBGE com 6 dígitos (o 7º é verificador). Inválido vira nulo."""
    cod = para_inteiro(s)
    cod = cod.where(~((cod >= 1_000_000) & (cod <= 9_999_999)), cod // 10)
    valido = (cod >= 110_000) & (cod <= 539_999) & (cod // 10_000).isin(UF_POR_CODIGO.keys())
    return cod.where(valido.fillna(False))


def normalizar_cep(s: pd.Series) -> pd.Series:
    """Só dígitos; repõe o zero à esquerda perdido quando o CEP virou número."""
    cep = s.str.replace(r"\.0+$", "", regex=True).str.replace(r"\D", "", regex=True)
    cep = cep.where(cep.str.len() != 7, cep.str.zfill(8))  # 8 dígitos sem o zero inicial
    cep = cep.where(cep.str.len() != 4, cep.str.zfill(5))  # prefixo de 5 dígitos sem o zero
    return cep.where(cep.str.len().between(5, 8)).astype("string")


def para_data(s: pd.Series) -> pd.Series:
    data = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    falhou = data.isna() & s.notna()
    if falhou.any():
        data[falhou] = pd.to_datetime(s[falhou].str[:10], format="%d/%m/%Y", errors="coerce")
    return data.dt.date


def mais_frequente(df: pd.DataFrame, chave: str, colunas: list[str],
                   vazios: dict[str, str] | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Uma linha por chave, com a combinação de valores mais frequente.

    Combinações com menos campos vazios têm preferência (um estabelecimento que
    aparece com e sem o tipo fica com o tipo). `vazios` indica valores que contam
    como vazio, como o fabricante "não informado".
    Também devolve as chaves com mais de uma combinação igualmente completa,
    que são as divergências de fato."""
    combos = (
        df.groupby([chave] + colunas, dropna=False, observed=True)
        .size().reset_index(name="ocorrencias")
    )
    faltando = combos[colunas].isna()
    for col, valor in (vazios or {}).items():
        faltando[col] |= combos[col] == valor
    combos["_vazios"] = faltando.sum(axis=1)
    combos = combos.sort_values([chave, "_vazios", "ocorrencias"], ascending=[True, True, False])
    mais_completos = combos[combos["_vazios"] == combos.groupby(chave)["_vazios"].transform("min")]
    n_combos = mais_completos.groupby(chave)[chave].transform("size")
    conflitos = mais_completos[n_combos > 1].drop(columns="_vazios")
    return combos.drop_duplicates(chave)[[chave] + colunas], conflitos


def corrigir_acentos(s: pd.Series) -> pd.Series:
    """Desfaz texto UTF-8 lido como Latin-1 na origem ('PEDIÃTRICA' -> 'PEDIÁTRICA')."""
    suspeito = s.str.contains("Ã|Â", na=False, regex=True)
    if not suspeito.any():
        return s

    def desfazer(t: str) -> str:
        try:
            return t.encode("latin-1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return t

    s = s.copy()
    s[suspeito] = s[suspeito].map(desfazer)
    return s


def limites_varchar(ddl: Path) -> dict[tuple[str, str], int]:
    """Lê os tamanhos de VARCHAR/CHAR do script de criação."""
    texto = ddl.read_text(encoding="utf-8")
    limites = {}
    for tabela, corpo in re.findall(r"CREATE TABLE (\w+) \((.*?)\n\);", texto, flags=re.S):
        for coluna, n in re.findall(r"^\s+(\w+)\s+(?:VARCHAR|CHAR)\((\d+)\)", corpo, flags=re.M):
            limites[(tabela, coluna)] = int(n)
    return limites


def blocos_sql(ddl: Path) -> tuple[list[str], list[str]]:
    """Separa os blocos ```sql do .md em (criação, índices)."""
    blocos = re.findall(r"```sql\s*\n(.*?)```", ddl.read_text(encoding="utf-8"), flags=re.S)
    indices = [b for b in blocos if "CREATE INDEX" in b]
    criacao = [b for b in blocos if b not in indices]
    return criacao, indices


def achar_programa(nome: str, informado: str | None) -> str:
    if informado:
        return informado
    caminho = shutil.which(nome)
    if caminho:
        return caminho
    # Instalação padrão no Windows
    for base in sorted(Path("C:/Program Files/PostgreSQL").glob("*/bin"), reverse=True):
        exe = base / f"{nome}.exe"
        if exe.exists():
            return str(exe)
    sys.exit(f"Não encontrei o {nome}. Informe o caminho com --{nome.replace('_', '-')}.")


def conexao(args) -> list[str]:
    return ["-h", args.host, "-p", str(args.porta), "-U", args.usuario, "-d", args.banco]


# ---------------------------------------------------------------------------
# Etapas
# ---------------------------------------------------------------------------
def etapa_verificar(args) -> None:
    csv = Path(args.csv)
    sep, cod = detectar_formato(csv)
    cab = ler_cabecalho(csv, sep, cod)
    mapa, faltando = resolver_colunas(cab)
    log(f"Arquivo: {csv.name} ({csv.stat().st_size / 1e9:.2f} GB) | separador '{sep}' | codificação {cod}")
    log(f"{len(cab)} colunas no CSV, {len(mapa)} mapeadas para o modelo")
    for col_csv, atributo in sorted(mapa.items(), key=lambda x: x[1]):
        print(f"   {atributo:<34} <- {col_csv}")
    nao_usadas = [c for c in cab if c not in mapa]
    if nao_usadas:
        print("\n   Colunas do CSV que o modelo não usa:")
        print("   " + ", ".join(nao_usadas))
    if faltando:
        print("\n   FALTANDO (obrigatórias): " + ", ".join(faltando))
        print("   Ache o nome real na lista acima e acrescente em COLUNAS_CSV no início do script.")
        sys.exit(1)
    print("\nTudo certo: pode rodar a etapa 'recortar'.")


def etapa_recortar(args) -> None:
    csv = Path(args.csv)
    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    destino = saida / "recorte.csv"

    sep, cod = detectar_formato(csv)
    mapa, faltando = resolver_colunas(ler_cabecalho(csv, sep, cod))
    if faltando:
        sys.exit("Colunas obrigatórias não encontradas: " + ", ".join(faltando) + ". Rode 'verificar'.")
    uf = args.uf.upper() if args.uf else None
    if uf and uf not in CODIGO_POR_UF:
        sys.exit(f"UF inválida: {args.uf}")

    log(f"Lendo {csv.name} em blocos de {args.bloco:,} linhas (recorte: UF={uf or 'todas'}, "
        f"datas={args.data_inicio or '...'} a {args.data_fim or '...'})")
    lidas = mantidas = 0
    inicio = time.time()
    leitor = pd.read_csv(
        csv, sep=sep, encoding=cod, dtype=str, chunksize=args.bloco,
        keep_default_na=False, on_bad_lines="warn", encoding_errors="replace",
    )
    for i, bloco in enumerate(leitor):
        bloco = bloco.rename(columns=mapa)
        lidas += len(bloco)
        filtro = pd.Series(True, index=bloco.index)
        if uf:
            if "uf_estabelecimento" in bloco:
                filtro &= bloco["uf_estabelecimento"].str.strip().str.upper() == uf
            else:  # sem a sigla, usa os 2 primeiros dígitos do código IBGE
                filtro &= bloco["codigo_municipio_estabelecimento"].str.strip().str[:2] == str(CODIGO_POR_UF[uf])
        if args.data_inicio:
            filtro &= bloco["data_vacinacao"].str[:10] >= args.data_inicio
        if args.data_fim:
            filtro &= bloco["data_vacinacao"].str[:10] <= args.data_fim
        bloco = bloco[filtro]
        mantidas += len(bloco)
        bloco.to_csv(destino, mode="w" if i == 0 else "a", header=(i == 0), index=False, encoding="utf-8")
        log(f"  {lidas:>12,} lidas | {mantidas:>10,} no recorte | {time.time() - inicio:,.0f}s")
    log(f"Recorte salvo em {destino} ({destino.stat().st_size / 1e6:,.1f} MB)")
    (saida / "recorte_info.md").write_text(
        f"- Arquivo de origem: `{csv.name}` ({csv.stat().st_size / 1e9:.2f} GB, {lidas:,} linhas)\n"
        f"- UF do estabelecimento: {uf or 'todas'}\n"
        f"- Período: {args.data_inicio or 'início do arquivo'} a {args.data_fim or 'fim do arquivo'}\n",
        encoding="utf-8")


def etapa_transformar(args) -> None:
    saida = Path(args.saida)
    origem = saida / "recorte.csv"
    pasta_tabelas = saida / "tabelas"
    pasta_tabelas.mkdir(parents=True, exist_ok=True)
    rel: list[str] = ["# Relatório do ETL", "", f"Gerado em {time.strftime('%Y-%m-%d %H:%M')}", ""]

    log(f"Lendo {origem}")
    sep, cod = detectar_formato(origem)
    mapa, faltando = resolver_colunas(ler_cabecalho(origem, sep, cod))
    if faltando:
        sys.exit("Colunas obrigatórias não encontradas no recorte: " + ", ".join(faltando))
    df = pd.read_csv(origem, sep=sep, encoding=cod, dtype="string", usecols=list(mapa),
                     keep_default_na=False).rename(columns=mapa)
    for c in COLUNAS_CSV:  # opcionais ausentes no CSV viram colunas vazias
        if c not in df:
            df[c] = pd.NA
    for c in df.columns:
        df[c] = corrigir_acentos(df[c].str.strip().replace("", pd.NA))
    total = len(df)
    rel += ["## Entrada", ""]
    if (saida / "recorte_info.md").exists():
        rel += (saida / "recorte_info.md").read_text(encoding="utf-8").splitlines()
    rel += [f"- Linhas no recorte: **{total:,}**", ""]

    # --- Conversões de tipo -------------------------------------------------
    log("Convertendo tipos")
    for c in ["codigo_dose", "codigo_cnes_estabelecimento", "codigo_vacina",
              "codigo_pais_paciente", "idade_paciente"]:
        df[c] = para_inteiro(df[c])
    df["codigo_municipio_estabelecimento"] = normalizar_municipio(df["codigo_municipio_estabelecimento"])
    df["codigo_municipio_paciente"] = normalizar_municipio(df["codigo_municipio_paciente"])
    df["cep_paciente"] = normalizar_cep(df["cep_paciente"])
    df["data_vacinacao"] = para_data(df["data_vacinacao"])
    df.loc[~df["idade_paciente"].between(0, 130).fillna(False), "idade_paciente"] = pd.NA
    for c in ["municipio_estabelecimento", "municipio_paciente"]:
        df[c] = df[c].str.upper()

    # --- Descarte de linhas que violam NOT NULL -----------------------------
    obrigatorias = [a for a in COLUNAS_CSV if a not in OPCIONAIS]
    nulos = df[obrigatorias].isna()
    descartar = nulos.any(axis=1)
    rel += ["## Linhas descartadas", "",
            "Linhas com valor ausente ou inválido em um atributo NOT NULL "
            "(uma linha pode ter mais de um motivo).", "",
            "| Atributo | Linhas |", "|---|---|"]
    for c, n in nulos.sum().sort_values(ascending=False).items():
        if n:
            rel.append(f"| `{c}` | {n:,} ({n / total:.2%}) |")
    rel += ["", f"- Total descartado: **{descartar.sum():,}** ({descartar.mean():.2%})", ""]
    df = df[~descartar].copy()

    dup = df.duplicated("id_documento")
    rel += [f"- `id_documento` repetido (mantida a 1ª ocorrência): **{dup.sum():,}**", ""]
    df = df[~dup]

    # --- Dimensões -------------------------------------------------------------
    log("Separando as tabelas")
    rel += ["## Conflitos nas chaves", "",
            "Mesma chave com valores diferentes nos outros atributos. O ETL mantém a "
            "combinação mais frequente (em Paciente, a do registro mais recente). "
            "Os casos ficam listados em `conflitos_<tabela>.csv`.", "",
            "| Tabela | Chaves com conflito | Registros afetados |", "|---|---|---|"]

    def registrar(nome: str, chave: str, conflitos: pd.DataFrame) -> None:
        chaves = conflitos[chave].nunique()
        afetados = int(df[chave].isin(conflitos[chave]).sum())
        rel.append(f"| {nome} | {chaves:,} | {afetados:,} |")
        if chaves:
            conflitos.to_csv(saida / f"conflitos_{nome}.csv", index=False)

    # Municipio: códigos vindos do estabelecimento e do paciente
    mun = pd.concat([
        df[["codigo_municipio_estabelecimento", "municipio_estabelecimento"]]
        .set_axis(["codigo_municipio", "municipio"], axis=1),
        df[["codigo_municipio_paciente", "municipio_paciente"]]
        .set_axis(["codigo_municipio", "municipio"], axis=1),
    ]).dropna()
    municipio, conf = mais_frequente(mun, "codigo_municipio", ["municipio"])
    sem_cadastro = df["codigo_municipio_paciente"].notna() & ~df["codigo_municipio_paciente"].isin(
        municipio["codigo_municipio"])
    df.loc[sem_cadastro, "codigo_municipio_paciente"] = pd.NA  # código sem nome em nenhuma linha
    rel.append(f"| municipio | {conf['codigo_municipio'].nunique():,} | — |")
    if len(conf):
        conf.to_csv(saida / "conflitos_municipio.csv", index=False)
    uf_cod = (municipio["codigo_municipio"] // 10_000).astype(int)
    municipio["uf"] = uf_cod.map(lambda c: UF_POR_CODIGO[c][0])
    municipio["estado"] = uf_cod.map(lambda c: UF_POR_CODIGO[c][1])

    # Fabricante: código ausente é recuperado pelo nome quando o nome aponta
    # para um único código; o que sobra vai para a linha "NÃO INFORMADO".
    cod_nao_inf, nome_nao_inf = FABRICANTE_NAO_INFORMADO
    sem_codigo = df["codigo_fabricante"].isna()
    pares = df[["codigo_fabricante", "fabricante_vacina"]].dropna().drop_duplicates()
    codigos_por_nome = pares.groupby("fabricante_vacina")["codigo_fabricante"].agg(["nunique", "first"])
    nome_unico = codigos_por_nome.loc[codigos_por_nome["nunique"] == 1, "first"]
    df.loc[sem_codigo, "codigo_fabricante"] = df.loc[sem_codigo, "fabricante_vacina"].map(nome_unico)
    recuperados = int((sem_codigo & df["codigo_fabricante"].notna()).sum())
    df["codigo_fabricante"] = df["codigo_fabricante"].fillna(cod_nao_inf)

    com_nome = df.dropna(subset=["fabricante_vacina"])
    fabricante, conf = mais_frequente(com_nome[com_nome["codigo_fabricante"] != cod_nao_inf],
                                      "codigo_fabricante", ["fabricante_vacina"])
    registrar("fabricante", "codigo_fabricante", conf)
    sem_nome = sorted(set(df["codigo_fabricante"]) - set(fabricante["codigo_fabricante"]) - {cod_nao_inf})
    fabricante = pd.concat([
        pd.DataFrame({"codigo_fabricante": [cod_nao_inf], "fabricante_vacina": [nome_nao_inf]}),
        fabricante,
        pd.DataFrame({"codigo_fabricante": sem_nome, "fabricante_vacina": "SEM NOME NO SI-PNI"}),
    ], ignore_index=True)

    imuno, conf = mais_frequente(df, "codigo_vacina", ["sigla_imunobiologico", "nome_vacina"])
    registrar("imunobiologico", "codigo_vacina", conf)

    # Lote: chave composta (lote_vacina, codigo_vacina)
    df["_chave_lote"] = df["lote_vacina"] + "|" + df["codigo_vacina"].astype("string")
    lote, conf = mais_frequente(df, "_chave_lote", ["lote_vacina", "codigo_vacina", "codigo_fabricante"],
                                vazios={"codigo_fabricante": cod_nao_inf})
    registrar("lote", "_chave_lote", conf)
    fab_do_lote = df["_chave_lote"].map(lote.set_index("_chave_lote")["codigo_fabricante"])
    pelo_lote = int(((df["codigo_fabricante"] == cod_nao_inf) & (fab_do_lote != cod_nao_inf)).sum())
    nao_informado = int((fab_do_lote == cod_nao_inf).sum())
    lote = lote.drop(columns="_chave_lote")
    if (saida / "conflitos_lote.csv").exists():
        pd.read_csv(saida / "conflitos_lote.csv").drop(columns="_chave_lote").to_csv(
            saida / "conflitos_lote.csv", index=False)

    est_cols = ["razao_social_estabelecimento", "nome_fantasia_estabelecimento",
                "tipo_estabelecimento", "codigo_municipio_estabelecimento"]
    estab, conf = mais_frequente(df, "codigo_cnes_estabelecimento", est_cols)
    registrar("estabelecimento", "codigo_cnes_estabelecimento", conf)
    estab = estab.rename(columns={"codigo_municipio_estabelecimento": "codigo_municipio"})

    pac_cols = ["sexo_paciente", "idade_paciente", "raca_cor", "nacionalidade_paciente",
                "codigo_municipio_paciente", "codigo_pais_paciente", "pais_paciente", "cep_paciente"]
    ordenado = df.sort_values("data_vacinacao")
    paciente = ordenado.drop_duplicates("id_paciente", keep="last")[["id_paciente"] + pac_cols]
    variam = ordenado.groupby("id_paciente")[pac_cols].nunique(dropna=False)
    pac_conf = variam[(variam > 1).any(axis=1)]
    rel.append(f"| paciente | {len(pac_conf):,} | {int(df['id_paciente'].isin(pac_conf.index).sum()):,} |")
    if len(pac_conf):
        (variam > 1).sum().rename("pacientes").to_frame().to_csv(saida / "conflitos_paciente_por_atributo.csv")
        rel += ["", "Paciente — atributos que mudam entre registros do mesmo paciente:", ""]
        for c, n in (variam > 1).sum().items():
            if n:
                rel.append(f"- `{c}`: {n:,} pacientes")
    paciente = paciente.rename(columns={"codigo_municipio_paciente": "codigo_municipio"})
    n = len(df)
    rel += ["", "## Valores completados ou deixados nulos", "",
            f"- Fabricante sem código no CSV: **{int(sem_codigo.sum()):,}** registros ({sem_codigo.mean():.1%})",
            f"  - código recuperado pelo nome do fabricante: {recuperados:,}",
            f"  - código recuperado por outro registro do mesmo lote: {pelo_lote:,}",
            f"  - lote ficou com o fabricante `{cod_nao_inf}` ({nome_nao_inf}): "
            f"{nao_informado:,} registros ({nao_informado / n:.1%})",
            f"- Paciente sem CEP: {int(paciente['cep_paciente'].isna().sum()):,} pacientes",
            f"- Paciente sem município de residência: {int(paciente['codigo_municipio'].isna().sum()):,} pacientes",
            ""]

    registro = df[TABELAS["registro_vacinacao"]]

    tabelas = {
        "municipio": municipio, "fabricante": fabricante, "imunobiologico": imuno,
        "lote": lote, "estabelecimento": estab, "paciente": paciente,
        "registro_vacinacao": registro,
    }

    # --- Tamanhos de texto x limites do script de criação ---------------------
    limites = limites_varchar(Path(args.ddl))
    estouros = []
    for nome, t in tabelas.items():
        for c in TABELAS[nome]:
            lim = limites.get((nome, c))
            if lim and t[c].notna().any():
                maior = int(t[c].astype("string").str.len().max())
                if maior > lim:
                    estouros.append(f"| `{nome}.{c}` | {lim} | {maior} |")
    if estouros:
        rel += ["## ATENÇÃO: textos maiores que o tamanho da coluna", "",
                "Aumente o VARCHAR no script de criação antes de carregar.", "",
                "| Coluna | Limite | Maior valor |", "|---|---|---|"] + estouros + [""]

    # --- Gravação --------------------------------------------------------------
    rel += ["## Saída", "", "| Tabela | Linhas |", "|---|---|"]
    for nome, t in tabelas.items():
        t[TABELAS[nome]].to_csv(pasta_tabelas / f"{nome}.csv", index=False, encoding="utf-8")
        rel.append(f"| {nome} | {len(t):,} |")
        log(f"  {nome:<20} {len(t):>10,} linhas")

    cep_tam = paciente["cep_paciente"].str.len().value_counts().sort_index()
    rel += ["", "Tamanho do CEP (dígitos → pacientes): "
            + ", ".join(f"{int(k)} → {v:,}" for k, v in cep_tam.items()), ""]

    (saida / "relatorio_etl.md").write_text("\n".join(rel), encoding="utf-8")
    log(f"Tabelas em {pasta_tabelas}")
    log(f"Relatório em {saida / 'relatorio_etl.md'}")
    if estouros:
        log("ATENÇÃO: há textos maiores que o VARCHAR. Veja o relatório antes de carregar.")


def etapa_carregar(args) -> None:
    saida = Path(args.saida).resolve()
    pasta = saida / "tabelas"
    criacao, indices = blocos_sql(Path(args.ddl))
    linhas = ["\\set ON_ERROR_STOP on", "BEGIN;", ""] + criacao
    for nome, colunas in TABELAS.items():
        arquivo = (pasta / f"{nome}.csv").as_posix().replace("'", "''")
        linhas.append(
            f"\\copy {nome} ({', '.join(colunas)}) FROM '{arquivo}' "
            f"WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')"
        )
    linhas += indices + ["COMMIT;", "ANALYZE;"]
    script = saida / "carga.sql"
    script.write_text("\n".join(linhas) + "\n", encoding="utf-8")

    psql = achar_programa("psql", args.psql)
    log(f"Criando tabelas e carregando em '{args.banco}' (script: {script})")
    r = subprocess.run([psql, *conexao(args), "-f", str(script)])
    if r.returncode != 0:
        sys.exit("A carga falhou e foi desfeita (nada ficou pela metade). Veja o erro acima.")
    consulta = " UNION ALL ".join(
        f"SELECT '{t}' AS tabela, COUNT(*) AS linhas FROM {t}" for t in TABELAS
    )
    subprocess.run([psql, *conexao(args), "-c", consulta])
    log("Carga concluída.")


def etapa_exportar(args) -> None:
    pg_dump = achar_programa("pg_dump", args.pg_dump)
    destino = Path(args.arquivo).resolve()
    log(f"Gerando dump de '{args.banco}' em {destino}")
    # Dados em INSERT (não COPY ... FROM stdin): o COPY só funciona no psql; em
    # pgAdmin/DBeaver as linhas de dados seriam lidas como comandos SQL.
    # --clean --if-exists permite reexecutar o script sobre uma carga anterior.
    r = subprocess.run([pg_dump, *conexao(args), "--no-owner", "--no-privileges",
                        "--encoding=UTF8", "--rows-per-insert=1000",
                        "--clean", "--if-exists", "-f", str(destino)])
    if r.returncode != 0:
        sys.exit("pg_dump falhou. Veja o erro acima.")
    # O pg_dump 16.10+/17.6+ escreve \restrict e \unrestrict, que versões mais
    # antigas do psql (e outros clientes) não reconhecem. O set_config zeraria o
    # search_path da sessão do cliente, e consultas sem "public." deixariam de funcionar.
    temporario = destino.with_suffix(".tmp")
    with open(destino, encoding="utf-8") as ent, open(temporario, "w", encoding="utf-8", newline="\n") as sai:
        for linha in ent:
            if not linha.startswith(("\\restrict ", "\\unrestrict ",
                                     "SELECT pg_catalog.set_config('search_path'")):
                sai.write(linha)
    temporario.replace(destino)
    mb = destino.stat().st_size / 1e6
    log(f"Dump gerado: {mb:,.1f} MB")
    if mb > 100:
        log("ATENÇÃO: o GitHub recusa arquivos acima de 100 MB. Reduza o recorte "
            "(--data-inicio/--data-fim) ou use Git LFS.")
    elif mb > 50:
        log("Aviso: acima de 50 MB o GitHub aceita, mas mostra um alerta no push.")


# ---------------------------------------------------------------------------
def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="etapa", required=True)

    def com_saida(sp):
        sp.add_argument("--saida", default=str(SAIDA_PADRAO), help="pasta de trabalho (padrão: etl/saida)")

    def com_banco(sp):
        sp.add_argument("--banco", default="observatorio_vacinacao")
        sp.add_argument("--usuario", default=os.environ.get("PGUSER", "postgres"))
        sp.add_argument("--host", default=os.environ.get("PGHOST", "localhost"))
        sp.add_argument("--porta", default=os.environ.get("PGPORT", "5432"))

    sp = sub.add_parser("verificar", help="confere as colunas do CSV")
    sp.add_argument("--csv", required=True)

    sp = sub.add_parser("recortar", help="filtra o CSV completo")
    sp.add_argument("--csv", required=True)
    sp.add_argument("--uf", help="sigla da UF do estabelecimento, ex.: PE")
    sp.add_argument("--data-inicio", help="AAAA-MM-DD (inclusive)")
    sp.add_argument("--data-fim", help="AAAA-MM-DD (inclusive)")
    sp.add_argument("--bloco", type=int, default=500_000, help="linhas por bloco de leitura")
    com_saida(sp)

    sp = sub.add_parser("transformar", help="limpa e separa as 7 tabelas")
    sp.add_argument("--ddl", default=str(DDL_PADRAO))
    com_saida(sp)

    sp = sub.add_parser("carregar", help="cria as tabelas e carrega no PostgreSQL")
    sp.add_argument("--ddl", default=str(DDL_PADRAO))
    sp.add_argument("--psql", help="caminho do psql, se não estiver no PATH")
    com_saida(sp)
    com_banco(sp)

    sp = sub.add_parser("exportar", help="gera o dump .sql")
    sp.add_argument("--arquivo", default=str(AQUI.parent / "sql" / "dump_vacinacao_pe.sql"))
    sp.add_argument("--pg-dump", dest="pg_dump", help="caminho do pg_dump, se não estiver no PATH")
    com_banco(sp)

    args = p.parse_args()
    {
        "verificar": etapa_verificar, "recortar": etapa_recortar,
        "transformar": etapa_transformar, "carregar": etapa_carregar,
        "exportar": etapa_exportar,
    }[args.etapa](args)


if __name__ == "__main__":
    main()
