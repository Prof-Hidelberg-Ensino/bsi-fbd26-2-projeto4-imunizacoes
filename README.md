# Observatório de Vacinações

Banco de dados relacional com as doses de vacina aplicadas em Pernambuco, montado a partir dos
microdados do SI-PNI (OpenDataSUS), com consultas SQL, views e um painel no Metabase.

Projeto da disciplina **Fundamentos de Banco de Dados** — Bacharelado em Sistemas de Informação,
**UFRPE / UAST**, turma 2026.2. Professor: Hidelberg Albuquerque, D.Sc.

![Painel do Observatório de Vacinações no Metabase](metabase/capturas/painel_completo.png)

## Pergunta

> Quais vacinas concentraram mais doses em Pernambuco na 1ª quinzena de janeiro de 2025?

| Fonte | Recorte | Registros |
|---|---|---|
| SI-PNI / OpenDataSUS (Ministério da Saúde), arquivo de jan/2025 com 7,35 GB | Doses aplicadas em estabelecimentos de PE, de 1 a 15/01/2025 | 186.569 doses válidas, de 99.720 pacientes, em 2.638 estabelecimentos |

## Resultados

| Indicador | Valor |
|---|---|
| Vacina com mais doses | Poliomielite inativada: 22.839 doses (12,2%) |
| Segunda e terceira | Hepatite B: 16.126 (8,6%) · Difteria e tétano adulto: 15.665 (8,4%) |
| Doses aplicadas no município de residência do paciente | 157.061 (84,2%) |
| Doses em outro município de PE | 22.832 (12,2%) |
| Doses em residentes de outro estado | 6.674 (3,6%) |
| Município com mais doses | Recife: 44.252 |

**Limites da leitura.** Os números são de doses registradas, não de cobertura vacinal: o banco não
tem a população-alvo de cada vacina. O recorte cobre 15 dias, e 6,35% das 199.223 linhas do recorte
foram descartadas na limpeza (detalhes em [`etl/saida/relatorio_etl.md`](etl/saida/relatorio_etl.md)).
A idade e o município de residência são os do registro mais recente de cada paciente.

## Modelo de dados

Sete tabelas no PostgreSQL 16, com chaves primárias, chaves estrangeiras, `NOT NULL`, `CHECK` de
idade (0 a 130) e 6 índices:

```
municipio ──< estabelecimento ──< registro_vacinacao >── paciente >── municipio
                                         │
imunobiologico ──< lote >── fabricante ──┘ (FK composta: lote_vacina, codigo_vacina)
```

O mesmo número de lote aparece em vacinas diferentes (425 dos 4.934 números de lote do recorte), por
isso a chave de `lote` é composta: `(lote_vacina, codigo_vacina)`.

| Documento | Conteúdo |
|---|---|
| [`DER_VACINACAO.pdf`](DER_VACINACAO.pdf) | Diagrama entidade-relacionamento |
| [`projeto_logico.md`](projeto_logico.md) | Modelo relacional, dicionário de dados, normalização e scripts |
| [`sql/scripts_criacao_tabelas.md`](sql/scripts_criacao_tabelas.md) | `CREATE TABLE`, índices e a view, em blocos SQL |
| [`sql/consultas.md`](sql/consultas.md) | Consulta-chave, resultado e plano de execução da view |

## Consulta-chave

A view `vw_doses_por_vacina` junta cada registro ao imunobiológico, conta as doses e calcula o
percentual de cada vacina. É uma view comum: guarda só a consulta, que é refeita a cada uso.

```sql
SELECT nome_vacina, total_doses, pct_doses
FROM vw_doses_por_vacina
ORDER BY total_doses DESC
LIMIT 3;
```

![Consulta-chave rodando no editor SQL do Metabase](metabase/capturas/consulta_chave_metabase.png)

## Como reproduzir

### Banco e painel com Docker (recomendado)

Requisito: Docker Desktop.

```
cd metabase
docker compose up -d
```

O PostgreSQL carrega o dump na primeira subida (cerca de 1 minuto) e o Metabase fica em
<http://localhost:3000>. A conexão, os 11 cartões do painel e os valores esperados estão em
[`metabase/README.md`](metabase/README.md); a definição de cada cartão está em
[`metabase/painel.json`](metabase/painel.json).

### Só o banco, com um PostgreSQL já instalado

```
createdb -U postgres observatorio_vacinacao
psql -U postgres -d observatorio_vacinacao -f sql/dump_vacinacao_pe.sql
```

O dump ([`sql/dump_vacinacao_pe.sql`](sql/dump_vacinacao_pe.sql), 77 MB) usa `INSERT`, então também
roda no Query Tool do pgAdmin ou no DBeaver, e pode ser executado de novo sobre uma carga anterior.

### Do CSV original até o dump

O script [`etl/etl_vacinacao.py`](etl/etl_vacinacao.py) faz a carga em 5 etapas (`verificar`,
`recortar`, `transformar`, `carregar`, `exportar`). O passo a passo está em
[`etl/README.md`](etl/README.md).

## Estrutura do repositório

| Pasta / arquivo | Conteúdo |
|---|---|
| `etl/` | Script de aquisição e carga (ETL) e relatório do que foi descartado e tratado |
| `sql/` | Scripts de criação, consultas e o dump populado |
| `metabase/` | Docker Compose, views do painel, definição dos cartões e capturas |
| `dicionario/` | Dicionário de dados |
| `codigos_dados/` | Scripts de coleta e exploração da fase 1 |
| `Relatorio.md` | Relatório do projeto (fontes, perguntas, modelagem, reuniões) |
| `DER_VACINACAO.pdf`, `projeto_logico.md` | Modelagem conceitual e lógica |
| `Observatório de Vacinações - Fase 0*.pdf`, `link_apresentacao.md` | Apresentações e vídeos das fases |

## Equipe

| Integrante | GitHub |
|---|---|
| Arthur de Sousa Oliveira | [arthurDevJ](https://github.com/arthurDevJ) |
| Erick Rafael Cavalcanti de Lima | [erickclima-png](https://github.com/erickclima-png) |
| João Vitor dos Santos Pereira | [dev-jvsp](https://github.com/dev-jvsp) |
| Letícia Tainá Aleixo da Silva | [aleixoleticia](https://github.com/aleixoleticia) |
| Tarcísio Félix Costa Queiroz | [tarcisioqueiroz](https://github.com/tarcisioqueiroz) |

## Uso de IA

Usamos o Claude (Anthropic) como apoio na estruturação do relatório, no script de exploração, no ETL,
nas consultas e no painel. Todo o código e os números foram conferidos no banco carregado.

## Dados

Microdados públicos do SI-PNI, disponíveis no
[Portal de Dados Abertos do SUS](https://dadosabertos.saude.gov.br). O banco guarda o identificador
anonimizado do paciente publicado pelo Ministério da Saúde, sem nome nem documento.
