# Painel Metabase — Observatório de Vacinações

Painel do recorte carregado no banco: doses aplicadas em estabelecimentos de
Pernambuco de 1 a 15 de janeiro de 2025 (SI-PNI). Os cartões leem as views de
[`views_dashboard.sql`](views_dashboard.sql) e a `vw_doses_por_vacina` do dump.

![Painel do Observatório de Vacinações no Metabase](capturas/painel_completo.png)


| Arquivo | Conteúdo |
|---|---|
| `docker-compose.yml` | Sobe o PostgreSQL 16 já carregado com o dump e as views, e o Metabase |
| `views_dashboard.sql` | 6 views usadas pelos cartões |
| `usuario_leitura.sql` | Usuário `metabase_leitura`, que só consegue ler |
| `painel.json` | SQL, gráfico e posição de cada cartão do painel |
| `capturas/` | Imagens do painel e da consulta-chave rodando no Metabase |

## 1. Subir o banco e o Metabase

Requisito: Docker Desktop. Na pasta `metabase/`:

```
docker compose up -d
```

Na primeira vez, o PostgreSQL carrega o dump (cerca de 1 minuto). O Metabase fica
em <http://localhost:3000>. Para desligar: `docker compose down`; os dados e o
painel ficam guardados nos volumes e voltam no próximo `up`.

**Sem Docker**, com um PostgreSQL já instalado: restaure o dump (`etl/README.md`),
rode `psql -U postgres -d observatorio_vacinacao -f views_dashboard.sql` e
`-f usuario_leitura.sql`, e execute o Metabase pelo JAR (`java -jar metabase.jar`,
Java 21). Na conexão, use `localhost` e a porta do seu PostgreSQL.

## 2. Conectar o Metabase ao banco

No primeiro acesso, crie o usuário administrador e adicione o banco:

| Campo | Valor (Docker) |
|---|---|
| Tipo | PostgreSQL |
| Host | `banco` |
| Porta | `5432` |
| Nome do banco | `observatorio_vacinacao` |
| Usuário | `metabase_leitura` |
| Senha | `leitura_local` |

## 3. Cartões do painel

O painel **"Observatório de Vacinações — PE, 1 a 15/jan/2025"** fica na coleção
"Observatório de Vacinações". Cada cartão é uma pergunta em SQL nativo que lê uma
view; o SQL, o tipo de gráfico, a formatação e a posição de cada cartão estão em
[`painel.json`](painel.json), para recriar o painel em outra instalação.

| # | Cartão | View | Gráfico |
|---|---|---|---|
| 1–4 | Doses aplicadas · Pacientes · Estabelecimentos · Vacinas diferentes | `vw_resumo` | Número |
| 5 | Vacinas com mais doses (top 10) | `vw_doses_por_vacina` | Barras horizontais |
| 6 | Onde o paciente se vacinou (% das doses) | `vw_deslocamento` | Barras horizontais, em % |
| 7 | Doses por dia | `vw_doses_por_dia` | Colunas |
| 8 | Doses por faixa etária e sexo | `vw_doses_por_faixa_etaria_sexo` | Colunas empilhadas |
| 9 | Doses por raça/cor | `vw_doses_por_raca_cor` | Barras horizontais |
| 10 | Municípios com mais doses (top 10) | `vw_doses_por_municipio` | Barras horizontais |
| 11 | Limite da leitura | — | Texto |

O Metabase guarda o painel no próprio volume (`dados_metabase`), que não vai para o
Git. As imagens do painel montado ficam em [`capturas/`](capturas/).

## 4. Valores esperados (para conferir o painel)

| Indicador | Valor |
|---|---|
| Doses / pacientes / estabelecimentos / vacinas | 186.569 / 99.720 / 2.638 / 71 |
| Vacina com mais doses | Poliomielite inativada: 22.839 (12,2%) |
| Doses no município de residência | 157.061 (84,2%) |
| Em outro município de PE | 22.832 (12,2%) |
| Residentes de outro estado | 6.674 (3,6%) |
| Município com mais doses | Recife: 44.252 |
| Faixa etária com mais doses | Menor de 1 ano: 70.488 |
| Raça/cor "SEM INFORMACAO" | 46.273 doses (24,8%) |

Nos fins de semana (4–5 e 11–12/jan) as doses caem para menos de 1.500 por dia,
contra 15 mil a 23 mil nos dias úteis.

## 5. Consulta-chave no editor SQL do Metabase

A consulta que responde à pergunta do projeto, rodando sobre a view `vw_doses_por_vacina`
(detalhes em [`../sql/consultas.md`](../sql/consultas.md)):

![Consulta-chave rodando no editor SQL do Metabase](capturas/consulta_chave_metabase.png)
