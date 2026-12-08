# ETL — aquisição e carga

Leva o CSV de vacinação do SI-PNI (OpenDataSUS) para o banco PostgreSQL do
projeto, nas 7 tabelas do [dicionário de dados](../dicionario/dicionario_dados.md),
e gera o dump populado.

## Recorte carregado

| | |
|---|---|
| Origem | `vacinacao_jan_2025.csv` (7,35 GB, ~12 milhões de registros) |
| Recorte | Doses aplicadas em estabelecimentos de **Pernambuco**, de **1 a 15 de janeiro de 2025** |
| Linhas no recorte | 199.223 |
| Registros carregados | 186.569 (6,4% descartados por violar NOT NULL) |
| Pacientes | 99.720 |
| Estabelecimentos | 2.638 |
| Dump | [`sql/dump_vacinacao_pe.sql`](../sql/dump_vacinacao_pe.sql), 77,2 MB |

O mês inteiro de Pernambuco gera um dump de 155 MB, acima do limite de 100 MB
por arquivo do GitHub; por isso o recorte ficou na primeira quinzena. O que foi
descartado, recuperado ou resolvido em cada tabela está no
[relatório do ETL](saida/relatorio_etl.md).

## Pré-requisitos

- Python 3.9 ou mais recente, com `pandas` (`pip install pandas`)
- PostgreSQL (testado na versão 16), com `psql` e `pg_dump`
  - No Windows eles ficam em `C:\Program Files\PostgreSQL\<versão>\bin`. O
    script procura lá automaticamente; se não achar, use `--psql` e `--pg-dump`.
- Um banco vazio criado:

  ```
  createdb -U postgres observatorio_vacinacao
  ```

  (ou pelo pgAdmin: *Databases › Create › Database*)

Para não digitar a senha a cada etapa, defina-a antes na mesma janela do
terminal: `$env:PGPASSWORD = "sua_senha"` (PowerShell) ou
`export PGPASSWORD=sua_senha` (Linux/macOS).

## Passo a passo

Rode de dentro da pasta `etl/`. Estes são os comandos que geraram o dump
entregue.

```
# 1. Confere se o CSV tem todas as colunas que o ETL espera
python etl_vacinacao.py verificar --csv caminho/vacinacao_jan_2025.csv

# 2. Lê o CSV em blocos e guarda só o recorte (a etapa mais demorada)
python etl_vacinacao.py recortar --csv caminho/vacinacao_jan_2025.csv --uf PE --data-fim 2025-01-15

# 3. Limpa os dados, separa as 7 tabelas e gera saida/relatorio_etl.md
python etl_vacinacao.py transformar

# 4. Cria as tabelas (a partir de ../sql/scripts_criacao_tabelas.md) e carrega
python etl_vacinacao.py carregar --banco observatorio_vacinacao --usuario postgres

# 5. Gera ../sql/dump_vacinacao_pe.sql
python etl_vacinacao.py exportar --banco observatorio_vacinacao --usuario postgres
```

Para outro recorte, mude `--uf`, `--data-inicio` e `--data-fim` no passo 2 e
repita os passos 3 a 5. O passo 5 avisa se o dump passar de 100 MB.

Se o passo 1 apontar colunas faltando, o nome no CSV é diferente do esperado:
ache o nome certo na lista que ele imprime e acrescente-o em `COLUNAS_CSV`, no
início do `etl_vacinacao.py`.

## O que a transformação faz

| Problema no CSV | Tratamento |
|---|---|
| Código de município com 6 ou 7 dígitos (o 7º é verificador) | Padroniza com 6 dígitos |
| Nome do estado com grafias diferentes | Deriva UF e estado do código IBGE do município |
| CEP lido como número (`85915.0`) | Volta a ser texto, com o zero à esquerda quando ele foi perdido |
| Acentos corrompidos na origem (`PEDIÃTRICA`) | Corrige para `PEDIÁTRICA` |
| Datas como texto | Converte para `DATE` |
| Valor ausente em atributo NOT NULL | Descarta a linha e conta o motivo no relatório |
| `id_documento` repetido | Mantém a 1ª ocorrência |
| Código do fabricante vazio (67% dos registros) | Recupera pelo nome do fabricante ou por outro registro do mesmo lote; sem como recuperar, usa o fabricante `0` (`NÃO INFORMADO`) |
| Mesma chave com e sem um valor (ex.: estabelecimento com e sem o tipo) | Fica com o valor preenchido |
| Mesma chave com valores diferentes (ex.: um lote com dois fabricantes) | Mantém a combinação mais frequente e lista os casos em `saida/conflitos_<tabela>.csv` |
| Paciente com dados diferentes em doses diferentes (idade, raça/cor, CEP) | Mantém os dados do registro mais recente |

A carga roda em uma única transação: se der erro, nada fica carregado pela
metade.

## O que vai para o GitHub

- `etl/etl_vacinacao.py` e este README
- `etl/saida/relatorio_etl.md`, que documenta o que foi descartado e os conflitos
- `sql/scripts_criacao_tabelas.md`
- `sql/dump_vacinacao_pe.sql`

O resto da pasta `etl/saida/` (recorte e CSVs intermediários) fica fora, pelo
`.gitignore`.

## Como restaurar o dump

```
createdb -U postgres observatorio_restaurado
psql -U postgres -d observatorio_restaurado -f sql/dump_vacinacao_pe.sql
```
