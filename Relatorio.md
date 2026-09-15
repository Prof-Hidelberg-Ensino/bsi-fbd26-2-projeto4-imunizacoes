# Projeto 04 — Observatório de Vacinações e Imunizações no País

**Equipe:** _Arthur de Sousa Oliveira_, _Erick Rafael Cavalcanti de Lima_, _João Vitor dos Santos Pereira_, _Letícia Tainá Aleixo da Silva_ e _Tarcisio Félix Costa Queiroz_

---

## 1. Fonte de dados

- **Fonte:** OpenDataSUS / Portal de Dados Abertos do SUS — Sistema de Informação do Programa Nacional de Imunizações (SI-PNI)
- **Portal:** https://dadosabertos.saude.gov.br
- **Conteúdo disponível:** registros de doses aplicadas, tipos de vacina, dose (1ª, 2ª, reforço etc.), faixa etária, sexo, município/UF de aplicação, período, além de boletins de cobertura vacinal e (em datasets específicos) notificações de eventos adversos pós-vacinação (EAPV).
- **Observação técnica:** o SI-PNI é publicado via portal CKAN, organizado em datasets mensais/anuais (ex.: "Doses aplicadas pelo Programa Nacional de Imunizações (PNI)"), com arquivos em CSV/XML por competência. O acesso pode ser feito manualmente (download pela interface) ou via API REST do CKAN (`/api/3/action/package_search`, `/api/3/action/package_show`).

## 2. Subtemas propostos

### Subtema 1. Abandono do esquema vacinal.
### Subtema 2 — Analisar o deslocamento que as pessoas fazem para poderem ser vacinadas.
### Subtema 3 — Como o discurso político afeta a vacinação da população.

## 2.1 Subtema Escolhido

Após a avaliação das três propostas, a equipe definiu “Abandono do esquema vacinal” como o subtema principal do projeto. A partir dessa definição, as etapas seguintes de organização, tratamento e análise dos dados serão direcionadas para responder às questões relacionadas ao abandono do esquema vacinal.

## 3. Fluxo de trabalho executado

1. Leitura do enunciado do projeto e do portal OpenDataSUS/SI-PNI.
2. Exploração inicial do catálogo de datasets via API CKAN (script anexo).
3. Levantamento dos três subtemas possíveis (seção 2).
4. Definição da divisão de responsabilidades (seção 4).
5. Reunião de alinhamento da equipe (seção 5).
6. Elaboração deste relatório e do slide de apresentação.

## 4. Divisão de responsabilidades

| Integrante | Responsabilidade nesta fase |
|---|---|
| **João Vitor dos Santos Pereira** | Pesquisa e extração da fonte de dados e levantamento de requisitos |
| **Letícia Tainá Aleixo da Silva** | Desenvolvimento do script de coleta e exploração dos dados |
| **Tarcisio Félix Costa Queiroz** | Elaboração dos slides |

## 5. Relatório resumido das reuniões

| Data | Participantes | Pauta | Decisões |
|---|---|---|---|
| **02/09** | Arthur de Sousa Oliveira; Erick Rafael Cavalcanti de Lima; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Escolha da fonte de dados | Optou-se por utilizar o OpenDataSUS como fonte para a coleta dos dados. |
| **02/09** | Arthur de Sousa Oliveira; Erick Rafael Cavalcanti de Lima; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Separação de ideias de subtema | Foram levantadas 10 possibilidades de subtemas dentro das áreas de desigualdade social, economia e políticas sociais, para posterior análise e escolha do tema oficial. |
| **05/09** | Arthur de Sousa Oliveira; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Divisão de responsabilidades | Foram distribuídas as etapas de coleta, tratamento, análise e documentação entre os integrantes. |
| **05/09** | João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva | Como extrair os dados? | Foi definida a necessidade de pesquisar ferramentas e possibilidades de utilização de uma API para a extração dos dados. |
| **08/09** | Arthur de Sousa Oliveira; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Como extrair os dados? 2.0 | Optou-se pela utilização da biblioteca **Pandas** para extrair e organizar os dados de forma automatizada, além da criação do script de coleta. |
| **08/09** | Arthur de Sousa Oliveira; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Escolha do subtema final | Foi eleito **“Abandono do Esquema Vacinal”** como subtema principal do projeto. |
| **08/09** | João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva | Organização dos dados | Foram definidas as etapas de limpeza, padronização e organização dos dados de acordo com o subtema escolhido. |
| **12/09** | Arthur de Sousa Oliveira; João Vitor dos Santos Pereira; Letícia Tainá Aleixo da Silva; Tarcisio Félix Costa Queiroz | Perguntas da análise | Foram estabelecidas as perguntas que a análise dos dados deverá responder. |

## 6. Uso de IA

Ferramenta: Claude (Anthropic).

Uso: apoio na estruturação deste relatório e do script inicial de exploração dos dados do SI-PNI.

**Link público da conversa:** https://claude.ai/share/0d633c48-ab6b-437f-981d-15dc70cf4355

## 7. Anexos

- Código de coleta/análise: `coleta_dados.py`
- Cópia dos dados baixados: pasta `dados/` (originais em `dados/originais/`, organizados em `dados/organizados/`)

## 8. Dados utilizados

Os dados utilizados para a análise foram obtidos a partir do SI-PNI e estão disponíveis no Google Drive:

📂 https://drive.google.com/drive/folders/1kjVK6z5SFmDXlkcVZur3WYrE8w9h8l_h