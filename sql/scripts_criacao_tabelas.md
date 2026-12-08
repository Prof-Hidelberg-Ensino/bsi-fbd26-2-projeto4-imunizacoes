# Scripts de criação das tabelas (PostgreSQL)

Modelo físico do banco do Observatório de Vacinações, construído a partir do
[dicionário de dados do SI-PNI](../dicionario/dicionario_dados.md). São 7
tabelas, criadas na ordem abaixo para que cada chave estrangeira aponte para
uma tabela que já existe.

| Ordem | Tabela | Chave primária | Referencia |
|---|---|---|---|
| 1 | `municipio` | `codigo_municipio` | — |
| 2 | `fabricante` | `codigo_fabricante` | — |
| 3 | `imunobiologico` | `codigo_vacina` | — |
| 4 | `lote` | `lote_vacina`, `codigo_vacina` | `imunobiologico`, `fabricante` |
| 5 | `estabelecimento` | `codigo_cnes_estabelecimento` | `municipio` |
| 6 | `paciente` | `id_paciente` | `municipio` |
| 7 | `registro_vacinacao` | `id_documento` | `paciente`, `lote`, `estabelecimento` |

## Ajustes ao modelo feitos na carga dos dados reais

A carga do recorte de Pernambuco (1 a 15 de janeiro de 2025) mostrou três
pontos em que o dicionário não se sustentava com os dados do SI-PNI:

| Ponto | O que os dados mostraram | Decisão |
|---|---|---|
| Chave de `lote` | O mesmo número de lote aparece em vacinas diferentes (431 dos 5.032 lotes do recorte) | Chave composta `(lote_vacina, codigo_vacina)`; `registro_vacinacao` passa a guardar `codigo_vacina` para a FK composta |
| Fabricante | `codigo_fabricante` vem vazio em 67% dos registros | O código é recuperado pelo nome do fabricante ou por outro registro do mesmo lote; o restante (8,7% dos registros) aponta para o fabricante `'0'` (`NÃO INFORMADO`) |
| Endereço do paciente | CEP vazio em 15% dos registros e município em 2,7% | `cep_paciente` e `codigo_municipio` aceitam nulo; o país continua obrigatório |

O detalhamento (linhas descartadas, valores recuperados e conflitos) está no
[relatório do ETL](../etl/saida/relatorio_etl.md).

## Ajustes de tipo em relação ao dicionário

O dicionário registra os tipos inferidos pelo pandas na leitura do CSV. No
banco, alguns deles foram trocados por tipos que preservam o valor original:

| Atributo | Dicionário | Banco | Motivo |
|---|---|---|---|
| `cep_paciente` | float64 | `VARCHAR(8)` | CEP é um código: como número, perde os zeros à esquerda. Nos dados abertos vem, em geral, só o prefixo de 5 dígitos |
| `codigo_municipio` | float64 | `INTEGER` | Código IBGE sem casas decimais (padronizado com 6 dígitos) |
| `codigo_pais_paciente` | float64 | `INTEGER` | Código sem casas decimais |
| `data_vacinacao` | str | `DATE` | Permite filtrar e calcular intervalos entre doses |
| `idade_paciente` | int64 | `SMALLINT` | Faixa de 0 a 130 |
| `codigo_dose` | int64 | `SMALLINT` | Poucos valores distintos |

## Remoção das tabelas (opcional)

Use apenas para recriar o banco do zero. A ordem é a inversa da criação, e a view vem primeiro porque depende das tabelas.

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

## 1. Municipio

```sql
CREATE TABLE municipio (
    codigo_municipio  INTEGER       NOT NULL,
    municipio         VARCHAR(100)  NOT NULL,
    uf                CHAR(2)       NOT NULL,
    estado            VARCHAR(50)   NOT NULL,
    CONSTRAINT pk_municipio PRIMARY KEY (codigo_municipio)
);
```

## 2. Fabricante

A linha `codigo_fabricante = '0'` (`NÃO INFORMADO`) recebe os lotes cujo
fabricante não foi registrado no SI-PNI.

```sql
CREATE TABLE fabricante (
    codigo_fabricante  VARCHAR(50)   NOT NULL,
    fabricante_vacina  VARCHAR(200)  NOT NULL,
    CONSTRAINT pk_fabricante PRIMARY KEY (codigo_fabricante)
);
```

## 3. Imunobiologico

```sql
CREATE TABLE imunobiologico (
    codigo_vacina         INTEGER       NOT NULL,
    sigla_imunobiologico  VARCHAR(50)   NOT NULL,
    nome_vacina           VARCHAR(200)  NOT NULL,
    CONSTRAINT pk_imunobiologico PRIMARY KEY (codigo_vacina)
);
```

## 4. Lote

```sql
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
```

## 5. Estabelecimento

```sql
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
```

## 6. Paciente

```sql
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
```

## 7. Registro_Vacinacao

```sql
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

## Índices

O PostgreSQL não cria índices em chaves estrangeiras automaticamente. Estes
aceleram as junções usadas nas análises de abandono vacinal (doses de um mesmo
paciente, por período e por local).

```sql
CREATE INDEX idx_registro_paciente        ON registro_vacinacao (id_paciente);
CREATE INDEX idx_registro_lote            ON registro_vacinacao (lote_vacina, codigo_vacina);
CREATE INDEX idx_registro_estabelecimento ON registro_vacinacao (codigo_cnes_estabelecimento);
CREATE INDEX idx_registro_data            ON registro_vacinacao (data_vacinacao);
CREATE INDEX idx_paciente_municipio       ON paciente (codigo_municipio);
CREATE INDEX idx_estabelecimento_municipio ON estabelecimento (codigo_municipio);
```

## View

A view `vw_doses_por_vacina` responde à pergunta do pitch: quantas doses cada imunobiológico recebeu no recorte e qual a sua participação no total. É uma view comum: guarda só a consulta, e o JOIN e a contagem são refeitos a cada uso, sempre sobre os dados atuais. A consulta-chave e o resultado estão em [`consultas.md`](consultas.md).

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
