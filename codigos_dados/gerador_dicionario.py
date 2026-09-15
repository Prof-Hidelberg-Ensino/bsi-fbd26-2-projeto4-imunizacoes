"""
Projeto 04 - Observatorio de Vacinacoes e Imunizacoes no Pais
Script de organizacao e geracao do dicionario de dados do SI-PNI

O script:
1. Cria uma copia organizada dos arquivos CSV, padronizando as colunas.
2. Analisa os arquivos e gera o dicionario de dados.

Os arquivos sao processados em partes para reduzir o uso de memoria.
Os arquivos originais nao sao alterados.

Requisitos:
    pip install pandas
    pip install pandas tabulate
"""

import os
import glob
import pandas as pd


# ---------------------------------------------------------------------------
# Caminhos do projeto
# ---------------------------------------------------------------------------

# Usa a pasta do proprio script como base, tornando o projeto portatil.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Diretorios de entrada e saida do projeto.
ORIGINAIS_DIR = os.path.join(BASE_DIR, "dados", "originais")
ORGANIZADOS_DIR = os.path.join(BASE_DIR, "dados", "organizados")

# Arquivo final do dicionario de dados.
DICIONARIO_SAIDA = os.path.join(BASE_DIR, "dicionario_dados.md")

# Quantidade de linhas processadas por vez.
TAMANHO_CHUNK = 100_000


# ---------------------------------------------------------------------------
# Mapeamento dos nomes das colunas
# ---------------------------------------------------------------------------

# Relaciona os nomes originais do SI-PNI aos nomes padronizados pelo projeto.
MAPA_COLUNAS = {

    "co_documento": "id_documento",
    "co_paciente": "id_paciente",
    "tp_sexo_paciente": "sexo_paciente",
    "co_raca_cor_paciente": "codigo_raca_cor",
    "no_raca_cor_paciente": "raca_cor",
    "co_municipio_paciente": "codigo_municipio_paciente",
    "co_pais_paciente": "codigo_pais_paciente",
    "no_municipio_paciente": "municipio_paciente",
    "no_pais_paciente": "pais_paciente",
    "sg_uf_paciente": "uf_paciente",
    "nu_cep_paciente": "cep_paciente",
    "ds_nacionalidade_paciente": "nacionalidade_paciente",
    "no_etnia_indigena_paciente": "etnia_indigena_paciente",
    "co_etnia_indigena_paciente": "codigo_etnia_indigena",

    "co_cnes_estabelecimento": "codigo_cnes_estabelecimento",
    "no_razao_social_estabelecimento": "razao_social_estabelecimento",
    "no_fantasia_estalecimento": "nome_fantasia_estabelecimento",
    "co_municipio_estabelecimento": "codigo_municipio_estabelecimento",
    "no_municipio_estabelecimento": "municipio_estabelecimento",
    "sg_uf_estabelecimento": "uf_estabelecimento",

    "co_troca_documento": "id_documento_substituido",

    "co_vacina": "codigo_vacina",
    "sg_imunobiologico": "sigla_imunobiologico",
    "dt_vacina": "data_vacinacao",
    "co_dose_vacina": "codigo_dose",
    "ds_tipo_dose": "tipo_dose",

    "co_local_aplicacao": "codigo_local_aplicacao",
    "ds_local_aplicacao": "local_aplicacao",

    "co_via_administracao": "codigo_via_administracao",
    "ds_via_administracao": "via_administracao",

    "co_lote_vacina": "lote_vacina",
    "ds_vacina_fabricante": "fabricante_vacina",

    "dt_entrada_rnds": "data_entrada_rnds",

    "co_sistema_origem": "codigo_sistema_origem",
    "ds_sistema_origem": "sistema_origem",

    "st_documento": "status_documento",

    "co_estrategia_vacinacao": "codigo_estrategia_vacinacao",
    "no_estrategia": "estrategia_vacinacao",

    "co_origem_registro": "codigo_origem_registro",
    "ds_origem_registro": "origem_registro",

    "co_vacina_grupo_atendimento": "codigo_grupo_atendimento",
    "no_grupo_atendimento": "grupo_atendimento",

    "co_categoria": "codigo_categoria_atendimento",
    "ds_categoria": "categoria_atendimento",

    "co_vacina_fabricante": "codigo_fabricante_vacina",
    "ds_nome": "nome_vacina",

    "ds_condicao_maternal": "condicao_maternal",

    "co_tipo_estabelecimento": "codigo_tipo_estabelecimento",
    "ds_tipo_estabelecimento": "tipo_estabelecimento",

    "co_natureza_estabelecimento": "codigo_natureza_estabelecimento",
    "ds_natureza_estabelecimento": "natureza_estabelecimento",

    "nu_idade_paciente": "idade_paciente",

    "co_condicao_maternal": "codigo_condicao_maternal",

    "no_uf_paciente": "estado_paciente",
    "no_uf_estabelecimento": "estado_estabelecimento",

    "dt_deletado_rnds": "data_deletado_rnds",
}


def obter_nomes_organizados(colunas_originais):
    """Retorna os nomes padronizados das colunas."""

    # Mantem o nome original em minusculas quando nao houver mapeamento.
    return [
        MAPA_COLUNAS.get(
            coluna.strip().lower(),
            coluna.strip().lower()
        )
        for coluna in colunas_originais
    ]


# ---------------------------------------------------------------------------
# Organizacao do CSV
# ---------------------------------------------------------------------------

def organizar_dataset(
    caminho_original: str,
    caminho_organizado: str
):
    """Cria uma copia organizada do CSV original."""

    print(f"\nOrganizando: {os.path.basename(caminho_original)}")

    # Le apenas o cabecalho para identificar as colunas.
    cabecalho = pd.read_csv(
        caminho_original,
        sep=";",
        encoding="latin1",
        nrows=0
    )

    colunas_originais = list(cabecalho.columns)
    colunas = obter_nomes_organizados(colunas_originais)

    primeiro_chunk = True
    total_linhas = 0
    numero_chunk = 0

    # Processa o arquivo em partes para evitar alto consumo de memoria.
    leitor = pd.read_csv(
        caminho_original,
        sep=";",
        encoding="latin1",
        chunksize=TAMANHO_CHUNK,
        low_memory=False
    )

    for df in leitor:

        numero_chunk += 1

        # Substitui os nomes originais pelos nomes padronizados.
        df.columns = colunas

        if primeiro_chunk:

            # Cria o arquivo e grava o cabecalho.
            df.to_csv(
                caminho_organizado,
                sep=";",
                index=False,
                encoding="utf-8"
            )

            primeiro_chunk = False

        else:

            # Adiciona os demais blocos sem repetir o cabecalho.
            df.to_csv(
                caminho_organizado,
                sep=";",
                index=False,
                encoding="utf-8",
                mode="a",
                header=False
            )

        total_linhas += len(df)

        print(
            f"  Parte {numero_chunk} processada "
            f"({total_linhas:,} linhas)"
        )

    print("\nArquivo organizado salvo em:")
    print(caminho_organizado)

    return colunas


# ---------------------------------------------------------------------------
# Analise do CSV
# ---------------------------------------------------------------------------

def analisar_dataset(caminho_organizado: str):
    """
    Analisa o arquivo organizado e coleta informacoes
    sobre cada coluna.
    """

    print(f"\nAnalisando: {os.path.basename(caminho_organizado)}")

    # Le o cabecalho para obter os nomes das colunas.
    cabecalho = pd.read_csv(
        caminho_organizado,
        sep=";",
        encoding="utf-8",
        nrows=0
    )

    colunas = list(cabecalho.columns)

    # Permite recuperar o nome original de cada coluna.
    nomes_originais = {
        organizado: original
        for original, organizado in MAPA_COLUNAS.items()
    }

    quantidade_linhas = 0

    # Contadores utilizados durante a analise.
    quantidade_nulos = {
        coluna: 0
        for coluna in colunas
    }

    valores_unicos = {
        coluna: set()
        for coluna in colunas
    }

    exemplos = {
        coluna: []
        for coluna in colunas
    }

    tipos = {}
    numero_chunk = 0

    # Analisa o arquivo em partes.
    for df in pd.read_csv(
        caminho_organizado,
        sep=";",
        encoding="utf-8",
        chunksize=TAMANHO_CHUNK,
        low_memory=False
    ):

        numero_chunk += 1
        print(f"  Analisando parte {numero_chunk}...")

        quantidade_linhas += len(df)

        for coluna in colunas:

            serie = df[coluna]

            # Registra o tipo de dado identificado pelo pandas.
            if coluna not in tipos:
                tipos[coluna] = str(serie.dtype)

            # Conta os valores nulos.
            quantidade_nulos[coluna] += int(
                serie.isna().sum()
            )

            valores_validos = serie.dropna()

            # Armazena os valores diferentes encontrados.
            valores_unicos[coluna].update(
                valores_validos.astype(str).unique()
            )

            # Guarda no maximo tres exemplos por coluna.
            if len(exemplos[coluna]) < 3:

                for valor in valores_validos:

                    valor = str(valor)

                    if valor not in exemplos[coluna]:
                        exemplos[coluna].append(valor)

                    if len(exemplos[coluna]) >= 3:
                        break

    linhas = []

    # Monta uma linha do dicionario para cada coluna.
    for coluna in colunas:

        pct_nulos = 0

        if quantidade_linhas > 0:
            pct_nulos = (
                quantidade_nulos[coluna]
                / quantidade_linhas
                * 100
            )

        linhas.append({

            "arquivo": os.path.basename(caminho_organizado),

            "nome_original": nomes_originais.get(
                coluna,
                coluna
            ),

            "nome_organizado": coluna,

            "tipo_dado": tipos.get(
                coluna,
                "desconhecido"
            ),

            "pct_nulos": round(
                pct_nulos,
                1
            ),

            "valores_unicos": len(
                valores_unicos[coluna]
            ),

            "exemplos": ", ".join(
                exemplos[coluna]
            ),

            # A descricao sera preenchida posteriormente.
            "descricao": ""
        })

    return pd.DataFrame(linhas)


# ---------------------------------------------------------------------------
# Criacao do dicionario de dados
# ---------------------------------------------------------------------------

def gerar_dicionario():
    """Executa a organizacao, analise e geracao do dicionario."""

    print("=" * 60)
    print("ORGANIZACAO E DICIONARIO DE DADOS - SI-PNI")
    print("=" * 60)

    print("\nPasta do projeto:")
    print(BASE_DIR)

    print("\nPasta dos arquivos originais:")
    print(ORIGINAIS_DIR)

    print("\nPasta dos arquivos organizados:")
    print(ORGANIZADOS_DIR)

    # Cria o diretorio de saida, caso ele ainda nao exista.
    os.makedirs(
        ORGANIZADOS_DIR,
        exist_ok=True
    )

    # Localiza os arquivos CSV da pasta de origem.
    arquivos = glob.glob(
        os.path.join(
            ORIGINAIS_DIR,
            "*.csv"
        )
    )

    if not arquivos:

        print("\nNenhum CSV encontrado em:")
        print(ORIGINAIS_DIR)
        print("\nExecute primeiro o script de coleta.")

        return

    print(f"\n{len(arquivos)} arquivo(s) encontrado(s).\n")

    todos_dicionarios = []

    # Processa cada arquivo encontrado.
    for caminho_original in arquivos:

        try:

            nome_arquivo = os.path.basename(
                caminho_original
            )

            caminho_organizado = os.path.join(
                ORGANIZADOS_DIR,
                nome_arquivo
            )

            # Cria a copia com as colunas padronizadas.
            organizar_dataset(
                caminho_original,
                caminho_organizado
            )

            # Analisa a copia organizada.
            resultado = analisar_dataset(
                caminho_organizado
            )

            todos_dicionarios.append(
                resultado
            )

        except Exception as erro:

            print(
                f"\nERRO ao processar "
                f"{os.path.basename(caminho_original)}:"
            )
            print(erro)

    if not todos_dicionarios:

        print("\nNenhum arquivo foi processado.")
        return

    # Junta os resultados em um unico DataFrame.
    dicionario_df = pd.concat(
        todos_dicionarios,
        ignore_index=True
    )


    # -----------------------------------------------------------------------
    # Salva o dicionario
    # -----------------------------------------------------------------------

    # Gera o arquivo Markdown com os resultados da analise.
    with open(
        DICIONARIO_SAIDA,
        "w",
        encoding="utf-8"
    ) as f:

        f.write(
            "# Dicionario de Dados - SI-PNI\n\n"
        )

        f.write(
            "> `nome_original` corresponde ao nome "
            "do arquivo oficial e `nome_organizado` "
            "ao nome usado no CSV organizado. "
            "A coluna `descricao` deve ser "
            "preenchida manualmente com base "
            "no dicionario oficial do SI-PNI "
            "(OpenDataSUS).\n\n"
        )

        # to_markdown utiliza a biblioteca tabulate.
        try:

            f.write(
                dicionario_df.to_markdown(
                    index=False
                )
            )

        except ImportError:

            # Usa uma tabela textual caso tabulate nao esteja instalada.
            f.write(
                dicionario_df.to_string(
                    index=False
                )
            )

    print("\nDicionario de dados gerado em:")
    print(DICIONARIO_SAIDA)

    print("\n" + "=" * 60)
    print("PROCESSAMENTO FINALIZADO")
    print("=" * 60)


# Executa o processo somente quando este arquivo for executado diretamente.
if __name__ == "__main__":
    gerar_dicionario()