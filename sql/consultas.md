# Consultas — Observatório de Vacinações

Consultas usadas no pitch, rodadas sobre o banco restaurado de
[`dump_vacinacao_pe.sql`](dump_vacinacao_pe.sql) (PostgreSQL 16; doses aplicadas
em estabelecimentos de Pernambuco de 1 a 15 de janeiro de 2025).

## 1. Pergunta

> Quais vacinas concentraram mais doses em Pernambuco na 1ª quinzena de janeiro de 2025?

## 2. View `vw_doses_por_vacina`

Junta cada registro de vacinação ao seu imunobiológico, conta as doses por vacina
e calcula a participação de cada uma no total. A definição está em
[`scripts_criacao_tabelas.md`](scripts_criacao_tabelas.md) e também está no dump.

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

| Coluna | Conteúdo |
|---|---|
| `codigo_vacina` | Código do imunobiológico (PK de `imunobiologico`) |
| `nome_vacina` | Nome do imunobiológico como vem do SI-PNI |
| `total_doses` | Doses registradas no recorte |
| `pct_doses` | Percentual sobre o total de doses do recorte (`SUM(...) OVER ()`) |

## 3. Consulta-chave: as 3 vacinas com mais doses

```sql
SELECT nome_vacina, total_doses, pct_doses
FROM vw_doses_por_vacina
ORDER BY total_doses DESC
LIMIT 3;
```

| nome_vacina | total_doses | pct_doses |
|---|---:|---:|
| vacina poliomelite 1, 2 e 3 (inativada) | 22.839 | 12,2 |
| vacina hepatite B (recombinante) | 16.126 | 8,6 |
| vacina adsorvida difteria e tétano adulto | 15.665 | 8,4 |

O nome "poliomelite" está grafado assim na origem (SI-PNI).

Conferência: a view tem 71 linhas (uma por imunobiológico), e a soma de
`total_doses` é 186.569, igual ao número de linhas de `registro_vacinacao`.

## 4. A view não guarda resultados

Uma view comum guarda só a consulta. O plano de execução mostra que o JOIN e a
contagem são refeitos a cada uso:

```sql
EXPLAIN (COSTS OFF) SELECT * FROM vw_doses_por_vacina;
```

```
 WindowAgg
   ->  Finalize GroupAggregate
         Group Key: i.codigo_vacina
         ->  Gather Merge
               ->  Sort
                     ->  Partial HashAggregate
                           ->  Hash Join
                                 Hash Cond: (r.codigo_vacina = i.codigo_vacina)
                                 ->  Parallel Seq Scan on registro_vacinacao r
                                 ->  Hash
                                       ->  Seq Scan on imunobiologico i
```

O resultado sempre reflete os dados atuais, e a consulta não fica mais rápida
por estar numa view. Para guardar o resultado calculado seria preciso uma
`MATERIALIZED VIEW`, que não foi usada.

## 5. Limite da leitura

A consulta conta **doses registradas**, não cobertura vacinal: o banco não tem a
população-alvo de cada vacina. O recorte cobre 15 dias, e 6,35% das 199.223
linhas do recorte foram descartadas na limpeza (detalhes em
[`../etl/saida/relatorio_etl.md`](../etl/saida/relatorio_etl.md)).
