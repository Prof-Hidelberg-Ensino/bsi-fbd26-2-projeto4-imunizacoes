# Relatório do ETL

Gerado em 2026-11-16 14:04

## Entrada

- Arquivo de origem: `vacinacao_jan_2025.csv` (7.35 GB, SI-PNI / OpenDataSUS)
- UF do estabelecimento: PE
- Período: 2025-01-01 a 2025-01-15
- Linhas no recorte: **199,223**

## Linhas descartadas

Linhas com valor ausente ou inválido em um atributo NOT NULL (uma linha pode ter mais de um motivo).

| Atributo | Linhas |
|---|---|
| `lote_vacina` | 7,442 (3.74%) |
| `pais_paciente` | 5,441 (2.73%) |
| `codigo_pais_paciente` | 5,441 (2.73%) |
| `nacionalidade_paciente` | 36 (0.02%) |

- Total descartado: **12,654** (6.35%)

- `id_documento` repetido (mantida a 1ª ocorrência): **0**

## Conflitos nas chaves

Mesma chave com valores diferentes nos outros atributos. O ETL mantém a combinação mais frequente (em Paciente, a do registro mais recente). Os casos ficam listados em `conflitos_<tabela>.csv`.

| Tabela | Chaves com conflito | Registros afetados |
|---|---|---|
| municipio | 2 | — |
| fabricante | 3 | 25,416 |
| imunobiologico | 0 | 0 |
| lote | 279 | 90,845 |
| estabelecimento | 79 | 8,892 |
| paciente | 1,244 | 4,031 |

Paciente — atributos que mudam entre registros do mesmo paciente:

- `sexo_paciente`: 11 pacientes
- `idade_paciente`: 27 pacientes
- `raca_cor`: 703 pacientes
- `codigo_municipio_paciente`: 289 pacientes
- `cep_paciente`: 801 pacientes

## Valores completados ou deixados nulos

- Fabricante sem código no CSV: **121,971** registros (65.4%)
  - código recuperado pelo nome do fabricante: 20,816
  - código recuperado por outro registro do mesmo lote: 85,012
  - lote ficou com o fabricante `0` (NÃO INFORMADO): 16,143 registros (8.7%)
- Paciente sem CEP: 11,617 pacientes
- Paciente sem município de residência: 2 pacientes

## Saída

| Tabela | Linhas |
|---|---|
| municipio | 1,156 |
| fabricante | 45 |
| imunobiologico | 71 |
| lote | 5,577 |
| estabelecimento | 2,638 |
| paciente | 99,720 |
| registro_vacinacao | 186,569 |

Tamanho do CEP (dígitos → pacientes): 5 → 87,854, 8 → 249
