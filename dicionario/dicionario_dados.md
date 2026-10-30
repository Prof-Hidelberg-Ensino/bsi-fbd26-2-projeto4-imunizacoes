# Dicionario de Dados - SI-PNI

## Paciente
 
| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| `id_paciente` | Identificador único do paciente no banco de dados. | str | NOT NULL | Valor hashcode gerado pelo Ministério da Saúde |
| `sexo_paciente` | Sexo do paciente. | str | NOT NULL | - |
| `idade_paciente` | Idade do paciente, expressa em anos. | int64 | NOT NULL | - |
| `raca_cor` | Classificação de raça/cor autodeclarada pelo paciente. | str | NOT NULL | - |
| `nacionalidade_paciente` | Nacionalidade do paciente. | str | NOT NULL | - |
| `codigo_municipio_paciente` | Código de identificação do município de residência do paciente. | float64 | NOT NULL | - |
| `municipio_paciente` | Nome do município de residência do paciente. | str | NOT NULL | - |
| `codigo_pais_paciente` | Código de identificação do país de residência ou origem do paciente. | float64 | NOT NULL | - |
| `pais_paciente` | Nome do país relacionado ao paciente. | str | NOT NULL | - |
| `uf_paciente` | Sigla da Unidade Federativa de residência do paciente. | str | NOT NULL | - |
| `estado_paciente` | Nome do estado de residência do paciente. | str | NOT NULL | - |
| `cep_paciente` | Código de Endereçamento Postal (CEP) do endereço do paciente. | float64 | NOT NULL | - |

## Vacina

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| `lote_vacina` | Número de identificação do lote da vacina utilizado na aplicação. | str | NOT NULL | - |
| `codigo_vacina` | Código de identificação da vacina no sistema. | int_64 | NOT NULL | - |
| `sigla_imunobiologico` | Sigla utilizada para identificar o imunobiológico correspondente à vacina. | str | NOT NULL | - |
| `nome_vacina` | Nome da vacina ou do imunobiológico administrado. | str | NOT NULL | - |
| `codigo_fabricante` | Código de identificação do fabricante da vacina. | str | NOT NULL | - |
| `fabricante_vacina` | Nome da empresa ou instituição responsável pela fabricação da vacina. | str | NOT NULL | - |
