# Projeto Lógico — Observatório de Vacinações

Este documento reúne o projeto lógico do banco de dados do projeto 4 (Imunizações): as alterações feitas no DER, o modelo relacional, o dicionário de dados, o grau de normalização, os scripts de criação das tabelas e a localização do dump populado.

Tudo aqui descreve o banco **como está implementado** em `sql/scripts_criacao_tabelas.md` e no dump `sql/dump_vacinacao_pe.sql`.

---

## 1. Alterações feitas no DER

O DER foi atualizado em 16/11/2026. O arquivo `DER - Vacinação.png` (versão de 30/10) foi substituído por [`DER_VACINACAO.pdf`](DER_VACINACAO.pdf), feito no brModelo.

| Elemento | DER anterior (30/10) | DER atual (16/11) |
|---|---|---|
| Entidades | 4: PACIENTE, REGISTRO_VACINACAO, ESTABELECIMENTO e VACINA | 6: PACIENTE, REGISTRO VACINAÇÃO, ESTABELECIMENTO, IMUNOBIOLOGICO, LOTE e FABRICANTE |
| Vacina | Entidade única VACINA, identificada por `lote_vacina`, com os dados do imunobiológico e do fabricante juntos | Dividida em IMUNOBIOLOGICO (`codigo_vacina`, `sigla_imunobiologico`, `nome_vacina`), LOTE (`lote_vacina`) e FABRICANTE (`codigo_fabricante`, `fabricante_vacina`) |
| Relacionamento POSSUI | Binário: REGISTRO_VACINACAO (1,1) — VACINA (1,N) | Liga REGISTRO VACINAÇÃO (1,1) a IMUNOBIOLOGICO, LOTE e FABRICANTE (1,N cada) |
| Código do fabricante | `codigo_fabricante_vacina` | `codigo_fabricante` |

Ficaram iguais:
- os relacionamentos RECEBE (PACIENTE 1,N — REGISTRO 1,1) e REALIZA (ESTABELECIMENTO 1,N — REGISTRO 1,1);
- os atributos compostos ENDERECO (Paciente) e LOCALIZACAO (Estabelecimento);
- os atributos de REGISTRO_VACINACAO, de PACIENTE e de ESTABELECIMENTO.

A divisão de VACINA separa o que muda por lote (o número do lote) do que é fixo por vacina (sigla e nome) e por fabricante (nome). Antes, a sigla, o nome da vacina e o nome do fabricante se repetiam em cada lote.

---

## 2. Projeto lógico dos dados

### 2.1. Modelo relacional

O DER foi mapeado em 7 relações. Os atributos compostos ENDERECO e LOCALIZACAO viraram colunas, e a parte de município, UF e estado, comum aos dois, foi extraída para a relação MUNICIPIO, compartilhada por Paciente e Estabelecimento.

Notação: chave primária em **negrito**, chave estrangeira em *itálico*.

- **MUNICIPIO**(**codigo_municipio**, municipio, uf, estado)
- **FABRICANTE**(**codigo_fabricante**, fabricante_vacina)
- **IMUNOBIOLOGICO**(**codigo_vacina**, sigla_imunobiologico, nome_vacina)
- **LOTE**(**lote_vacina**, ***codigo_vacina***, *codigo_fabricante*)
- **ESTABELECIMENTO**(**codigo_cnes_estabelecimento**, razao_social_estabelecimento, nome_fantasia_estabelecimento, tipo_estabelecimento, *codigo_municipio*)
- **PACIENTE**(**id_paciente**, sexo_paciente, idade_paciente, raca_cor, nacionalidade_paciente, *codigo_municipio*, codigo_pais_paciente, pais_paciente, cep_paciente)
- **REGISTRO_VACINACAO**(**id_documento**, data_vacinacao, codigo_dose, tipo_dose, local_aplicacao, via_administracao, estrategia_vacinacao, grupo_atendimento, categoria_atendimento, origem_registro, sistema_origem, status_documento, *id_paciente*, *lote_vacina*, *codigo_vacina*, *codigo_cnes_estabelecimento*)

| Chave estrangeira | Referencia | Cardinalidade |
|---|---|---|
| `ESTABELECIMENTO.codigo_municipio` | `MUNICIPIO.codigo_municipio` | 1 município : N estabelecimentos |
| `PACIENTE.codigo_municipio` | `MUNICIPIO.codigo_municipio` | 1 município : N pacientes (aceita nulo) |
| `LOTE.codigo_vacina` | `IMUNOBIOLOGICO.codigo_vacina` | 1 imunobiológico : N lotes |
| `LOTE.codigo_fabricante` | `FABRICANTE.codigo_fabricante` | 1 fabricante : N lotes |
| `REGISTRO_VACINACAO.id_paciente` | `PACIENTE.id_paciente` | 1 paciente : N registros (RECEBE) |
| `REGISTRO_VACINACAO.(lote_vacina, codigo_vacina)` | `LOTE.(lote_vacina, codigo_vacina)` | 1 lote : N registros (POSSUI) |
| `REGISTRO_VACINACAO.codigo_cnes_estabelecimento` | `ESTABELECIMENTO.codigo_cnes_estabelecimento` | 1 estabelecimento : N registros (REALIZA) |

O relacionamento POSSUI do DER chega ao imunobiológico e ao fabricante através do lote: o registro aponta para o lote, e o lote aponta para o imunobiológico e o fabricante.

### 2.2. Dicionário de dados

Tipos de dado do PostgreSQL. Os percentuais de nulos são da base nacional de janeiro de 2025, salvo indicação.

#### MUNICIPIO

| Atributo | Descrição | Tipo | Restrições | Observações |
|---|---|---|---|---|
| `codigo_municipio` | Código IBGE do município | INTEGER | PK | Padronizado com 6 dígitos |
| `municipio` | Nome do município | VARCHAR(100) | NOT NULL | — |
| `uf` | Sigla da Unidade Federativa | CHAR(2) | NOT NULL | Derivada dos 2 primeiros dígitos do código IBGE |
| `estado` | Nome do estado | VARCHAR(50) | NOT NULL | Derivado do código IBGE, para evitar grafias diferentes |

#### FABRICANTE

| Atributo | Descrição | Tipo | Restrições | Observações |
|---|---|---|---|---|
| `codigo_fabricante` | Código do fabricante da vacina | VARCHAR(50) | PK | O código `'0'` (`NÃO INFORMADO`) recebe os lotes sem fabricante registrado |
| `fabricante_vacina` | Nome da empresa ou instituição fabricante | VARCHAR(200) | NOT NULL | Códigos que nunca aparecem com nome recebem `SEM NOME NO SI-PNI` |

#### IMUNOBIOLOGICO

| Atributo | Descrição | Tipo | Restrições | Observações |
|---|---|---|---|---|
| `codigo_vacina` | Código do imunobiológico no SI-PNI | INTEGER | PK | — |
| `sigla_imunobiologico` | Sigla do imunobiológico | VARCHAR(50) | NOT NULL | Ex.: VIP, HB, dT |
| `nome_vacina` | Nome da vacina | VARCHAR(200) | NOT NULL | — |

#### LOTE

| Atributo | Descrição | Tipo | Restrições | Observações |
|---|---|---|---|---|
| `lote_vacina` | Número do lote | VARCHAR(100) | PK (composta) | Há lotes com até 57 caracteres |
| `codigo_vacina` | Imunobiológico do lote | INTEGER | PK (composta), FK → IMUNOBIOLOGICO | — |
| `codigo_fabricante` | Fabricante do lote | VARCHAR(50) | NOT NULL, FK → FABRICANTE | — |

#### ESTABELECIMENTO

| Atributo | Descrição | Tipo | Restrições | Observações |
|---|---|---|---|---|
| `codigo_cnes_estabelecimento` | Código CNES do estabelecimento | INTEGER | PK | — |
| `razao_social_estabelecimento` | Razão social | VARCHAR(200) | NOT NULL | — |
| `nome_fantasia_estabelecimento` | Nome fantasia | VARCHAR(200) | NOT NULL | — |
| `tipo_estabelecimento` | Tipo do estabelecimento | VARCHAR(100) | NULL | 10,8% de nulos. Ex.: Centro de Saúde/Unidade Básica |
| `codigo_municipio` | Município onde fica o estabelecimento | INTEGER | NOT NULL, FK → MUNICIPIO | — |

#### PACIENTE

| Atributo | Descrição | Tipo | Restrições | Observações |
|---|---|---|---|---|
| `id_paciente` | Identificador do paciente | VARCHAR(100) | PK | Hash gerado pelo Ministério da Saúde |
| `sexo_paciente` | Sexo do paciente | VARCHAR(20) | NOT NULL | M, F ou I |
| `idade_paciente` | Idade em anos | SMALLINT | NOT NULL, entre 0 e 130 | Idade na data do registro mais recente |
| `raca_cor` | Raça/cor autodeclarada | VARCHAR(50) | NOT NULL | — |
| `nacionalidade_paciente` | Nacionalidade | VARCHAR(50) | NOT NULL | B (brasileiro) ou E (estrangeiro) |
| `codigo_municipio` | Município de residência | INTEGER | NULL, FK → MUNICIPIO | — |
| `codigo_pais_paciente` | Código do país de residência | INTEGER | NOT NULL | — |
| `pais_paciente` | Nome do país de residência | VARCHAR(100) | NOT NULL | — |
| `cep_paciente` | CEP de residência | VARCHAR(8) | NULL | Texto, para não perder o zero à esquerda. Os dados abertos trazem, em geral, só o prefixo de 5 dígitos |

#### REGISTRO_VACINACAO

| Atributo | Descrição | Tipo | Restrições | Observações |
|---|---|---|---|---|
| `id_documento` | Identificador do registro (uma dose aplicada) | VARCHAR(100) | PK | — |
| `data_vacinacao` | Data de aplicação | DATE | NOT NULL | — |
| `codigo_dose` | Código da dose | SMALLINT | NOT NULL | — |
| `tipo_dose` | Descrição da dose | VARCHAR(100) | NOT NULL | Ex.: 1ª Dose, 3ª Dose, 1º Reforço |
| `local_aplicacao` | Local do corpo da aplicação | VARCHAR(100) | NULL | 10,8% de nulos |
| `via_administracao` | Via de administração | VARCHAR(100) | NULL | 10,9% de nulos. Ex.: Intramuscular |
| `estrategia_vacinacao` | Estratégia de vacinação | VARCHAR(150) | NULL | 1,2% de nulos. Ex.: Rotina |
| `grupo_atendimento` | Grupo de atendimento | VARCHAR(150) | NULL | 72% de nulos |
| `categoria_atendimento` | Categoria de atendimento | VARCHAR(150) | NULL | 72% de nulos |
| `origem_registro` | Transcrição de caderneta ou vacina no exterior | VARCHAR(100) | NULL | 96,2% de nulos |
| `sistema_origem` | Sistema que enviou o registro | VARCHAR(100) | NOT NULL | Ex.: Novo PNI, ESUS APS |
| `status_documento` | Situação do registro | VARCHAR(20) | NOT NULL | Valor único: final |
| `id_paciente` | Paciente vacinado | VARCHAR(100) | NOT NULL, FK → PACIENTE | — |
| `lote_vacina` | Lote aplicado | VARCHAR(100) | NOT NULL, FK → LOTE | Parte 1 da FK composta |
| `codigo_vacina` | Vacina aplicada | INTEGER | NOT NULL, FK → LOTE | Parte 2 da FK composta |
| `codigo_cnes_estabelecimento` | Estabelecimento da aplicação | INTEGER | NOT NULL, FK → ESTABELECIMENTO | — |

### 2.3. Grau de normalização

O esquema implementado está na **Segunda Forma Normal (2FN)**.

**1FN.** Todos os atributos são atômicos. Os atributos compostos ENDERECO e LOCALIZACAO do DER foram decompostos em colunas, e os códigos lidos como número decimal viraram INTEGER ou texto.

**2FN.** A única chave primária composta é a de LOTE, `(lote_vacina, codigo_vacina)`. O único atributo não chave, `codigo_fabricante`, depende da chave inteira: o mesmo número de lote pode estar em vacinas diferentes, então o fabricante não é determinado só por `lote_vacina` nem só por `codigo_vacina`. As demais relações têm chave simples.

**3FN.** O esquema mantém três dependências transitivas:

| Relação | Dependência transitiva |
|---|---|
| MUNICIPIO | `codigo_municipio` → `uf` → `estado` |
| PACIENTE | `id_paciente` → `codigo_pais_paciente` → `pais_paciente` |
| REGISTRO_VACINACAO | `id_documento` → `codigo_dose` → `tipo_dose` |

---

## 3. Scripts de criação das tabelas

Os scripts abaixo são os mesmos de [`sql/scripts_criacao_tabelas.md`](sql/scripts_criacao_tabelas.md). As tabelas são criadas na ordem das dependências: primeiro as que não referenciam ninguém, por último REGISTRO_VACINACAO.

### 3.1. Remoção (opcional, para recriar do zero)

```sql
DROP VIEW IF EXISTS vw_doses_por_vacina;
DROP TABLE IF EXISTS registro_vacinacao;
DROP TABLE IF EXISTS paciente;
DROP TABLE IF EXISTS estabelecimento;
DROP TABLE IF EXISTS lote;
DROP TABLE IF EXISTS imunobiologico;
DROP TABLE IF EXISTS fabricante;
DROP TABLE IF EXISTS municipio;
```

### 3.2. Criação

```sql
CREATE TABLE municipio (
    codigo_municipio  INTEGER       NOT NULL,
    municipio         VARCHAR(100)  NOT NULL,
    uf                CHAR(2)       NOT NULL,
    estado            VARCHAR(50)   NOT NULL,
    CONSTRAINT pk_municipio PRIMARY KEY (codigo_municipio)
);

CREATE TABLE fabricante (
    codigo_fabricante  VARCHAR(50)   NOT NULL,
    fabricante_vacina  VARCHAR(200)  NOT NULL,
    CONSTRAINT pk_fabricante PRIMARY KEY (codigo_fabricante)
);

CREATE TABLE imunobiologico (
    codigo_vacina         INTEGER       NOT NULL,
    sigla_imunobiologico  VARCHAR(50)   NOT NULL,
    nome_vacina           VARCHAR(200)  NOT NULL,
    CONSTRAINT pk_imunobiologico PRIMARY KEY (codigo_vacina)
);

CREATE TABLE lote (
    lote_vacina        VARCHAR(100) NOT NULL,
    codigo_vacina      INTEGER      NOT NULL,
    codigo_fabricante  VARCHAR(50)  NOT NULL,
    CONSTRAINT pk_lote PRIMARY KEY (lote_vacina, codigo_vacina),
    CONSTRAINT fk_lote_imunobiologico FOREIGN KEY (codigo_vacina)
        REFERENCES imunobiologico (codigo_vacina),
    CONSTRAINT fk_lote_fabricante FOREIGN KEY (codigo_fabricante)
        REFERENCES fabricante (codigo_fabricante)
);

CREATE TABLE estabelecimento (
    codigo_cnes_estabelecimento    INTEGER       NOT NULL,
    razao_social_estabelecimento   VARCHAR(200)  NOT NULL,
    nome_fantasia_estabelecimento  VARCHAR(200)  NOT NULL,
    tipo_estabelecimento           VARCHAR(100),
    codigo_municipio               INTEGER       NOT NULL,
    CONSTRAINT pk_estabelecimento PRIMARY KEY (codigo_cnes_estabelecimento),
    CONSTRAINT fk_estabelecimento_municipio FOREIGN KEY (codigo_municipio)
        REFERENCES municipio (codigo_municipio)
);

CREATE TABLE paciente (
    id_paciente             VARCHAR(100)  NOT NULL,
    sexo_paciente           VARCHAR(20)   NOT NULL,
    idade_paciente          SMALLINT      NOT NULL,
    raca_cor                VARCHAR(50)   NOT NULL,
    nacionalidade_paciente  VARCHAR(50)   NOT NULL,
    codigo_municipio        INTEGER,
    codigo_pais_paciente    INTEGER       NOT NULL,
    pais_paciente           VARCHAR(100)  NOT NULL,
    cep_paciente            VARCHAR(8),
    CONSTRAINT pk_paciente PRIMARY KEY (id_paciente),
    CONSTRAINT fk_paciente_municipio FOREIGN KEY (codigo_municipio)
        REFERENCES municipio (codigo_municipio),
    CONSTRAINT ck_paciente_idade CHECK (idade_paciente BETWEEN 0 AND 130)
);

CREATE TABLE registro_vacinacao (
    id_documento                 VARCHAR(100)  NOT NULL,
    data_vacinacao               DATE          NOT NULL,
    codigo_dose                  SMALLINT      NOT NULL,
    tipo_dose                    VARCHAR(100)  NOT NULL,
    local_aplicacao              VARCHAR(100),
    via_administracao            VARCHAR(100),
    estrategia_vacinacao         VARCHAR(150),
    grupo_atendimento            VARCHAR(150),
    categoria_atendimento        VARCHAR(150),
    origem_registro              VARCHAR(100),
    sistema_origem               VARCHAR(100)  NOT NULL,
    status_documento             VARCHAR(20)   NOT NULL,
    id_paciente                  VARCHAR(100)  NOT NULL,
    lote_vacina                  VARCHAR(100)  NOT NULL,
    codigo_vacina                INTEGER       NOT NULL,
    codigo_cnes_estabelecimento  INTEGER       NOT NULL,
    CONSTRAINT pk_registro_vacinacao PRIMARY KEY (id_documento),
    CONSTRAINT fk_registro_paciente FOREIGN KEY (id_paciente)
        REFERENCES paciente (id_paciente),
    CONSTRAINT fk_registro_lote FOREIGN KEY (lote_vacina, codigo_vacina)
        REFERENCES lote (lote_vacina, codigo_vacina),
    CONSTRAINT fk_registro_estabelecimento FOREIGN KEY (codigo_cnes_estabelecimento)
        REFERENCES estabelecimento (codigo_cnes_estabelecimento)
);
```

### 3.3. Índices

O PostgreSQL não cria índices em chaves estrangeiras automaticamente. Estes aceleram as junções usadas nas análises de abandono vacinal.

```sql
CREATE INDEX idx_registro_paciente         ON registro_vacinacao (id_paciente);
CREATE INDEX idx_registro_lote             ON registro_vacinacao (lote_vacina, codigo_vacina);
CREATE INDEX idx_registro_estabelecimento  ON registro_vacinacao (codigo_cnes_estabelecimento);
CREATE INDEX idx_registro_data             ON registro_vacinacao (data_vacinacao);
CREATE INDEX idx_paciente_municipio        ON paciente (codigo_municipio);
CREATE INDEX idx_estabelecimento_municipio ON estabelecimento (codigo_municipio);
```

### 3.4. View

A view `vw_doses_por_vacina` soma as doses de cada imunobiológico e calcula a participação de cada um no total. É uma view comum: guarda só a consulta, que é refeita a cada uso sobre os dados atuais. A consulta-chave e o resultado estão em [`sql/consultas.md`](sql/consultas.md).

```sql
CREATE VIEW vw_doses_por_vacina AS
SELECT i.codigo_vacina,
       i.nome_vacina,
       COUNT(r.id_documento) AS total_doses,
       ROUND(100.0 * COUNT(r.id_documento) / SUM(COUNT(r.id_documento)) OVER (), 1) AS pct_doses
FROM registro_vacinacao r
JOIN imunobiologico i ON i.codigo_vacina = r.codigo_vacina
GROUP BY i.codigo_vacina, i.nome_vacina;
```

---

## 4. Dump do banco populado

| | |
|---|---|
| Nome | `dump_vacinacao_pe.sql` |
| Local | [`sql/dump_vacinacao_pe.sql`](sql/dump_vacinacao_pe.sql) |
| Tamanho | 77,2 MB |
| Formato | SQL texto com `INSERT` (gerado com `pg_dump --rows-per-insert`, PostgreSQL 16); roda no `psql`, pgAdmin ou DBeaver |
| Conteúdo | Estrutura das 7 tabelas, chaves, índices, a view `vw_doses_por_vacina` e os dados |
| Recorte | Doses aplicadas em estabelecimentos de Pernambuco, de 1 a 15 de janeiro de 2025 |
| Origem | `vacinacao_jan_2025.csv` (SI-PNI / OpenDataSUS, 7,35 GB) |

| Tabela | Linhas |
|---|---|
| municipio | 1.156 |
| fabricante | 45 |
| imunobiologico | 71 |
| lote | 5.577 |
| estabelecimento | 2.638 |
| paciente | 99.720 |
| registro_vacinacao | 186.569 |

Para restaurar:

```
createdb -U postgres observatorio_vacinacao
psql -U postgres -d observatorio_vacinacao -f sql/dump_vacinacao_pe.sql
```

Também dá para abrir o arquivo no Query Tool do pgAdmin (ou no DBeaver) e executá-lo inteiro. O script apaga as 7 tabelas (e a view) antes de recriá-las, então pode ser rodado de novo sobre uma carga anterior.

O dump foi gerado pelo script [`etl/etl_vacinacao.py`](etl/etl_vacinacao.py); o passo a passo está em [`etl/README.md`](etl/README.md). O que foi descartado, recuperado e resolvido na carga está em [`etl/saida/relatorio_etl.md`](etl/saida/relatorio_etl.md).
