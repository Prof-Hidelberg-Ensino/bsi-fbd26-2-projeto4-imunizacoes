# Projeto 04 — Observatório de Vacinações e Imunizações no País

**Equipe:** Arthur de Sousa Oliveira, Erick Rafael Cavalcanti de Lima, João Vitor dos Santos Pereira, Letícia Tainá Aleixo da Silva e Tarcisio Félix Costa Queiroz.

---

## 1. Fonte de dados

- **Fonte:** OpenDataSUS / Portal de Dados Abertos do SUS — Sistema de Informação do Programa Nacional de Imunizações (SI-PNI).
- **Portal:** https://dadosabertos.saude.gov.br
- **Conteúdo disponível:** registros de doses aplicadas, tipos de vacina, dose (1ª, 2ª, reforço etc.), faixa etária, sexo, município/UF de aplicação, período, além de boletins de cobertura vacinal e, em datasets específicos, notificações de eventos adversos pós-vacinação (EAPV).
- **Observação técnica:** o SI-PNI é publicado por meio do portal CKAN, organizado em datasets mensais/anuais, como "Doses aplicadas pelo Programa Nacional de Imunizações (PNI)", com arquivos em CSV/XML por competência. O acesso pode ser realizado manualmente ou por meio da API REST do CKAN (`/api/3/action/package_search` e `/api/3/action/package_show`).

## 2. Subtemas propostos

- **Subtema 1:** Abandono do esquema vacinal.
- **Subtema 2:** Analisar o deslocamento que as pessoas fazem para poderem ser vacinadas.
- **Subtema 3:** Como o discurso político afeta a vacinação da população.

### 2.1. Subtema escolhido

Após a avaliação das três propostas, a equipe definiu **"Abandono do Esquema Vacinal"** como o subtema principal do projeto. A partir dessa definição, as etapas seguintes de organização, tratamento e análise dos dados foram direcionadas para responder às questões relacionadas ao abandono do esquema vacinal.

### 2.2. Perguntas que o banco de dados deverá responder

A estrutura do banco de dados deverá permitir investigar as seguintes questões relacionadas ao abandono do esquema vacinal:

1. Quais faixas etárias apresentam a maior taxa de abandono vacinal?
2. Qual é a taxa de abandono — calculada pela diferença percentual entre a primeira e a segunda dose — quando os dados são cruzados por autodeclaração de raça/cor (branca, preta, parda, indígena e amarela)?
3. Existe uma diferença estatisticamente relevante na evasão vacinal quando comparamos o sexo biológico dos pacientes dentro de uma mesma faixa etária?
4. Quais vacinas específicas, como HPV, Covid-19 e Tríplice Viral, apresentam maior ocorrência de esquemas incompletos?
5. Qual é a taxa de deslocamento da população para outros municípios com a finalidade de realizar a vacinação?

Essas perguntas orientam a organização dos dados e a modelagem do banco, indicando quais informações precisam estar disponíveis para permitir os cruzamentos e as análises propostas.

## 3. Mudanças na pesquisa entre fases

Na primeira fase do projeto, o desenvolvimento contemplou as etapas de **Descoberta** e **Requisitos**, envolvendo a identificação da fonte de dados, exploração inicial dos datasets, definição dos subtemas, escolha do tema principal, levantamento de requisitos e delimitação do escopo da pesquisa.

Na segunda fase, o projeto avançou para a etapa de **Projeto Conceitual**, ampliando o trabalho realizado anteriormente. Essa etapa envolveu a elaboração do Diagrama Entidade-Relacionamento (DER) e a construção do Dicionário de Dados, permitindo representar conceitualmente a estrutura do banco de dados e documentar suas entidades e atributos.

Dessa forma, a segunda fase deu continuidade ao trabalho desenvolvido anteriormente, acrescentando a modelagem conceitual dos dados como parte da estruturação do projeto.

## 4. Modelo Relacional

O modelo relacional foi elaborado a partir do Diagrama Entidade-Relacionamento (DER), transformando as entidades identificadas no modelo conceitual em relações (tabelas). Para representar os relacionamentos entre essas relações, foram definidas chaves primárias (PK) e chaves estrangeiras (FK).

A estrutura foi organizada de forma a separar informações que possuem características próprias, como município, imunobiológico, fabricante e lote, evitando a repetição desnecessária de dados e facilitando os cruzamentos necessários para responder às perguntas do projeto.

### 4.1. Relações

#### PACIENTE

**PACIENTE**(
`id_paciente` **PK**,
`sexo_paciente`,
`idade_paciente`,
`raca_cor`,
`nacionalidade_paciente`,
`codigo_municipio` **FK**,
`codigo_pais_paciente`,
`pais_paciente`,
`cep_paciente`
)

- **PK:** `id_paciente`
- **FK:** `codigo_municipio` → `MUNICIPIO(codigo_municipio)`

#### MUNICIPIO

**MUNICIPIO**(
`codigo_municipio` **PK**,
`municipio`,
`uf`,
`estado`
)

- **PK:** `codigo_municipio`

#### IMUNOBIOLOGICO

**IMUNOBIOLOGICO**(
`codigo_vacina` **PK**,
`sigla_imunobiologico`,
`nome_vacina`
)

- **PK:** `codigo_vacina`

#### FABRICANTE

**FABRICANTE**(
`codigo_fabricante` **PK**,
`fabricante_vacina`
)

- **PK:** `codigo_fabricante`

#### LOTE

**LOTE**(
`lote_vacina` **PK**,
`codigo_vacina` **FK**,
`codigo_fabricante` **FK**
)

- **PK:** `lote_vacina`
- **FK:** `codigo_vacina` → `IMUNOBIOLOGICO(codigo_vacina)`
- **FK:** `codigo_fabricante` → `FABRICANTE(codigo_fabricante)`

#### ESTABELECIMENTO

**ESTABELECIMENTO**(
`codigo_cnes_estabelecimento` **PK**,
`razao_social_estabelecimento`,
`nome_fantasia_estabelecimento`,
`tipo_estabelecimento`,
`codigo_municipio` **FK**
)

- **PK:** `codigo_cnes_estabelecimento`
- **FK:** `codigo_municipio` → `MUNICIPIO(codigo_municipio)`

#### REGISTRO_VACINACAO

**REGISTRO_VACINACAO**(
`id_documento` **PK**,
`data_vacinacao`,
`codigo_dose`,
`tipo_dose`,
`local_aplicacao`,
`via_administracao`,
`estrategia_vacinacao`,
`grupo_atendimento`,
`categoria_atendimento`,
`origem_registro`,
`sistema_origem`,
`status_documento`,
`id_paciente` **FK**,
`lote_vacina` **FK**,
`codigo_cnes_estabelecimento` **FK**
)

- **PK:** `id_documento`
- **FK:** `id_paciente` → `PACIENTE(id_paciente)`
- **FK:** `lote_vacina` → `LOTE(lote_vacina)`
- **FK:** `codigo_cnes_estabelecimento` → `ESTABELECIMENTO(codigo_cnes_estabelecimento)`

### 4.2. Relacionamentos

As relações entre as tabelas são representadas pelas chaves estrangeiras:

| Relação | Cardinalidade |
|---|---|
| `MUNICIPIO` — `PACIENTE` | 1:N |
| `MUNICIPIO` — `ESTABELECIMENTO` | 1:N |
| `PACIENTE` — `REGISTRO_VACINACAO` | 1:N |
| `IMUNOBIOLOGICO` — `LOTE` | 1:N |
| `FABRICANTE` — `LOTE` | 1:N |
| `LOTE` — `REGISTRO_VACINACAO` | 1:N |
| `ESTABELECIMENTO` — `REGISTRO_VACINACAO` | 1:N |

Cada registro de vacinação está associado a um paciente, a um lote de vacina e ao estabelecimento onde ocorreu a aplicação. O lote está associado a um imunobiológico e a um fabricante. Já pacientes e estabelecimentos possuem um município de referência por meio da relação com `MUNICIPIO`.

### 4.3. Justificativa da estrutura

A separação de `MUNICIPIO` permite utilizar a mesma entidade para representar tanto o município de residência do paciente quanto o município onde está localizado o estabelecimento de vacinação. Essa estrutura evita a duplicação das informações de município, UF e estado e permite comparar o local de residência com o local de vacinação, contribuindo para a análise da taxa de deslocamento da população para outros municípios.

As informações de `IMUNOBIOLOGICO`, `FABRICANTE` e `LOTE` também foram separadas. Dessa forma, um imunobiológico pode estar relacionado a diferentes lotes e um fabricante pode estar associado a diferentes lotes, enquanto cada lote identifica especificamente o imunobiológico e o fabricante correspondentes.

A `REGISTRO_VACINACAO` concentra as informações específicas de cada aplicação e utiliza chaves estrangeiras para relacioná-la ao paciente, ao lote utilizado e ao estabelecimento responsável pela aplicação.

## 5. Fluxo de trabalho executado

O desenvolvimento do projeto foi organizado em duas fases.

### 5.1. Primeira fase — Descoberta e Requisitos

1. Leitura do enunciado do projeto e exploração do portal OpenDataSUS/SI-PNI.
2. Exploração inicial do catálogo de datasets por meio da API CKAN.
3. Levantamento dos três subtemas possíveis.
4. Definição do subtema principal: Abandono do Esquema Vacinal.
5. Divisão inicial das responsabilidades.
6. Reuniões de alinhamento da equipe.
7. Levantamento das perguntas que orientariam a análise dos dados.
8. Elaboração do relatório e dos slides de apresentação.

### 5.2. Segunda fase — Projeto Conceitual

1. Reunião online para divisão das atividades da segunda fase.
2. Verificação e organização dos dados utilizados na modelagem.
3. Elaboração do Diagrama Entidade-Relacionamento (DER).
4. Construção do Dicionário de Dados das entidades Paciente, Vacina, Registro_Vacinacao e Estabelecimento.
5. Alinhamento e revisão da documentação das entidades e seus atributos.
6. Preparação dos slides para apresentação dos resultados da etapa.

## 6. Divisão de responsabilidades

### 6.1. Primeira fase — Descoberta e Requisitos

| Integrante | Responsabilidade nesta fase |
|---|---|
| **João Vitor dos Santos Pereira** | Pesquisa e extração da fonte de dados e levantamento de requisitos. |
| **Letícia Tainá Aleixo da Silva** | Desenvolvimento do script de coleta e exploração dos dados. |
| **Tarcisio Félix Costa Queiroz** | Elaboração dos slides. |

### 6.2. Segunda fase — Projeto Conceitual

| Integrante | Responsabilidade nesta fase |
|---|---|
| **Arthur de Sousa Oliveira** | Elaboração do Diagrama Entidade-Relacionamento (DER). |
| **João Vitor dos Santos Pereira** | Verificação do DER, principalmente quanto à limpeza e organização dos dados utilizados na modelagem. |
| **Letícia Tainá Aleixo da Silva** | Elaboração do Dicionário de Dados das entidades Paciente e Vacina. |
| **Erick Rafael Cavalcanti de Lima** | Elaboração do Dicionário de Dados das entidades Registro_Vacinacao e Estabelecimento. |
| **Tarcisio Félix Costa Queiroz** | Elaboração dos slides da apresentação. |

## 7. Relatório resumido das reuniões

### 7.1. Primeira fase

| Data | Participantes | Pauta | Decisões |
|---|---|---|---|
| **02/09** | Arthur de Sousa Oliveira; Erick Rafael Cavalcanti de Lima; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Escolha da fonte de dados. | Optou-se por utilizar o OpenDataSUS como fonte para a coleta dos dados. |
| **02/09** | Arthur de Sousa Oliveira; Erick Rafael Cavalcanti de Lima; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Separação de ideias de subtema. | Foram levantadas 10 possibilidades de subtemas dentro das áreas de desigualdade social, economia e políticas sociais, para posterior análise e escolha do tema oficial. |
| **05/09** | Arthur de Sousa Oliveira; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Divisão de responsabilidades. | Foram distribuídas as etapas de coleta, tratamento, análise e documentação entre os integrantes. |
| **05/09** | João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva | Como extrair os dados? | Foi definida a necessidade de pesquisar ferramentas e possibilidades de utilização de uma API para a extração dos dados. |
| **08/09** | Arthur de Sousa Oliveira; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Como extrair os dados? 2.0. | Optou-se pela utilização da biblioteca Pandas para extrair e organizar os dados de forma automatizada, além da criação do script de coleta. |
| **08/09** | Arthur de Sousa Oliveira; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Escolha do subtema final. | Foi eleito "Abandono do Esquema Vacinal" como subtema principal do projeto. |
| **08/09** | João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva | Organização dos dados. | Foram definidas as etapas de limpeza, padronização e organização dos dados de acordo com o subtema escolhido. |
| **12/09** | Arthur de Sousa Oliveira; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Perguntas da análise. | Foram estabelecidas as perguntas que a análise dos dados deverá responder. |

### 7.2. Segunda fase

| Data | Participantes | Pauta | Decisões |
|---|---|---|---|
| **27/10** | Arthur de Sousa Oliveira; Letícia Tainá Aleixo da Silva; João Vitor dos Santos Pereira | Reunião online para divisão das atividades da segunda fase do projeto. | Foram distribuídas as responsabilidades referentes à elaboração do DER, à construção do Dicionário de Dados e à preparação dos slides da apresentação. |
| **28/10** | João Vitor dos Santos Pereira; Arthur de Sousa Oliveira | Alinhamento sobre o Diagrama Entidade-Relacionamento (DER). | Foram discutidos aspectos da modelagem e a organização dos dados utilizados na elaboração do diagrama. |
| **29/10** | Erick Rafael Cavalcanti de Lima; Letícia Tainá Aleixo da Silva | Elaboração e alinhamento do Dicionário de Dados. | Foram alinhadas a divisão das entidades e a padronização das descrições, tipos de dados e restrições dos atributos. |
| **30/10** | Arthur de Sousa Oliveira; Erick Rafael Cavalcanti de Lima; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Preparação e apresentação dos slides. | A equipe se reuniu para alinhar a apresentação e organizar a exposição do projeto. |

## 8. Uso de IA

**Ferramenta:** Claude (Anthropic).

**Uso:** apoio na estruturação do relatório e do script inicial de exploração dos dados do SI-PNI.

**Link público da conversa:** https://claude.ai/share/0d633c48-ab6b-437f-981d-15dc70cf4355

*Outras ferramentas de inteligência artificial utilizadas durante o desenvolvimento deverão ser acrescentadas, caso aplicável.*

## 9. Anexos

- Código de coleta/análise: `coleta_dados.py`.
- Cópia dos dados baixados: pasta `dados/`, contendo os arquivos originais em `dados/originais/` e os organizados em `dados/organizados/`.
- Dicionário de Dados das entidades do projeto.
- Diagrama Entidade-Relacionamento (DER).
- Slides da apresentação.

## 10. Dados utilizados

Os dados utilizados para a análise foram obtidos a partir do SI-PNI e estão disponíveis no Google Drive:

📂 https://drive.google.com/drive/folders/1kjVK6z5SFmDXlkcVZur3WYrE8w9h8l_h
