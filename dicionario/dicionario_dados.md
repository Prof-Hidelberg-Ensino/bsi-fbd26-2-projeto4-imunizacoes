# Dicionario de Dados - SI-PNI

## Paciente
 
| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| `id_paciente` | Identificador único do paciente no banco de dados. | str | NOT NULL | Valor hashcode gerado pelo Ministério da Saúde |
| `sexo_paciente` | Sexo do paciente. | str | NOT NULL | - |
| `idade_paciente` | Idade do paciente, expressa em anos. | int64 | NOT NULL | - |
| `raca_cor` | Classificação de raça/cor autodeclarada pelo paciente. | str | NOT NULL | - |
| `nacionalidade_paciente` | Nacionalidade do paciente. | str | NOT NULL | - |
| `codigo_municipio` | Código de identificação do município de residência do paciente. | float64 | NOT NULL | FK para `Municipio` |
| `codigo_pais_paciente` | Código de identificação do país de residência ou origem do paciente. | int64 | NOT NULL | - |
| `pais_paciente` | Nome do país relacionado ao paciente. | str | NOT NULL | - |
| `cep_paciente` | Código de Endereçamento Postal (CEP) do endereço do paciente. | str | NOT NULL | - |

## Municipio

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| `codigo_municipio` | Código de identificação do município. | int64 | NOT NULL | Identificador da entidade |
| `municipio` | Nome do município. | str | NOT NULL | - |
| `uf` | Sigla da Unidade Federativa à qual o município pertence. | str | NOT NULL | - |
| `estado` | Nome do estado ao qual o município pertence. | str | NOT NULL | - |

## Imunobiologico

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| `codigo_vacina` | Código de identificação do imunobiológico no sistema. | int64 | NOT NULL | Identificador da entidade |
| `sigla_imunobiologico` | Sigla utilizada para identificar o imunobiológico correspondente à vacina. | str | NOT NULL | - |
| `nome_vacina` | Nome da vacina ou do imunobiológico administrado. | str | NOT NULL | - |

## Fabricante

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| `codigo_fabricante` | Código de identificação do fabricante da vacina. | str | NOT NULL | Identificador da entidade |
| `fabricante_vacina` | Nome da empresa ou instituição responsável pela fabricação da vacina. | str | NOT NULL | - |

## Lote

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| `lote_vacina` | Número de identificação do lote da vacina utilizado na aplicação. | str | NOT NULL | Identificador da entidade |
| `codigo_vacina` | Código de identificação do imunobiológico ao qual o lote pertence. | int64 | NOT NULL | FK para `Imunobiologico` |
| `codigo_fabricante` | Código de identificação do fabricante responsável pelo lote. | str | NOT NULL | FK para `Fabricante` |

## Registro_Vacinacao

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| `id_documento` | Identificador único do registro de vacinação (uma dose aplicada). | str | NOT NULL | Identificador da entidade |
| `data_vacinacao` | Data em que a vacina foi aplicada. | DATE | NOT NULL | Formato AAAA-MM-DD |
| `codigo_dose` | Código correspondente ao tipo ou à sequência da dose aplicada. | int64 | NOT NULL | - |
| `tipo_dose` | Descrição da dose aplicada, como 1ª dose, 2ª dose, 3ª dose ou reforço. | str | NOT NULL | Ex.: 1º Reforço, 3ª Dose, 1ª Dose |
| `local_aplicacao` | Local do corpo onde a vacina foi aplicada. | str | NULL | 10,8% de nulos. Ex.: Deltóide Esquerdo, Vasto Lateral da Coxa Direita |
| `via_administracao` | Via pela qual a vacina foi administrada. | str | NULL | 10,9% de nulos. Ex.: Intramuscular, Subcutânea |
| `estrategia_vacinacao` | Estratégia de vacinação utilizada, como rotina ou campanha. | str | NULL | 1,2% de nulos. Ex.: Rotina, Campanha Indiscriminada |
| `grupo_atendimento` | Grupo de atendimento ao qual o paciente pertence. | str | NULL | 72% de nulos. Ex.: Faixa Etária, Ensino Superior, Gestante |
| `categoria_atendimento` | Categoria de atendimento ou público-alvo relacionado à vacinação. | str | NULL | 72% de nulos. Ex.: Faixa Etária, Trabalhadores da Educação, Gestantes |
| `origem_registro` | Origem do registro, indicando se foi transcrito da caderneta ou registrado como vacinação no exterior. | str | NULL | 96,2% de nulos |
| `sistema_origem` | Sistema de informação utilizado para registrar ou enviar os dados da vacinação. | str | NOT NULL | Ex.: SIGSS MV, Novo PNI, ESUS APS |
| `status_documento` | Status do registro no sistema. | str | NOT NULL | Valor único no arquivo: final |
| `id_paciente` | Identificador do paciente associado ao registro de vacinação. | str | NOT NULL | FK para `Paciente` |
| `lote_vacina` | Número do lote da vacina utilizado na aplicação. | str | NOT NULL | FK para `Lote` |
| `codigo_cnes_estabelecimento` | Código CNES do estabelecimento onde ocorreu a vacinação. | int64 | NOT NULL | FK para `Estabelecimento` |

## Estabelecimento

| Atributo | Descrição | Tipo de Dado | Restrições | Observações |
|---|---|---|---|---|
| `codigo_cnes_estabelecimento` | Código CNES do estabelecimento onde ocorreu a vacinação. | int64 | NOT NULL | Identificador da entidade |
| `razao_social_estabelecimento` | Razão social do estabelecimento responsável pelo registro da vacinação. | str | NOT NULL | - |
| `nome_fantasia_estabelecimento` | Nome pelo qual o estabelecimento de vacinação é conhecido. | str | NOT NULL | - |
| `tipo_estabelecimento` | Tipo do estabelecimento onde a vacinação foi realizada. | str | NULL | 10,8% de nulos. Ex.: Centro de Saúde/Unidade Básica, Centro de Imunização |
| `codigo_municipio` | Código do município onde está localizado o estabelecimento. | float64 | NOT NULL | FK para `Municipio` |
