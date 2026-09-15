# Dicionario de Dados - SI-PNI

| arquivo | nome_original | nome_organizado | tipo_dado | pct_nulos | valores_unicos | exemplos | descricao |
|:---|:---|:---|:---|---:|---:|:---|:---|
| vacinacao_jan_2025.csv | co_documento | id_documento | str | 0 | 12062476 | fdd2a804-2100-4cdb-a658-2b5bed9f0438-i0b0, 43428cd2-7d55-4008-83cb-cfe7c97eabbf-i0b0, c5234147-7589-4c72-9f7b-ec6002c4f080-i0b0 | Identificador único do registro da vacinação. |
| vacinacao_jan_2025.csv | co_paciente | id_paciente | str | 0 | 6492473 | f5405c96db69dd7220baf4bf94946ef3ae2bd680ca6ecce42503161e968745e6, 844ef61249507c9f04a9d964c0871ee2975a79f8669697deade41c2509303a09, 5fa477d1968952bf71253ee28f8b6bce27da0d589b2b0db8cb378d1b97b4a833 | Identificador do paciente, utilizado para relacionar diferentes registros da mesma pessoa. |
| vacinacao_jan_2025.csv | tp_sexo_paciente | sexo_paciente | str | 0 | 3 | M, F, I | Sexo informado do paciente. |
| vacinacao_jan_2025.csv | co_raca_cor_paciente | codigo_raca_cor | int64 | 0 | 12 | 2, 99, 1 | Código correspondente à raça ou cor informada para o paciente. |
| vacinacao_jan_2025.csv | no_raca_cor_paciente | raca_cor | str | 0 | 6 | PRETA, SEM INFORMACAO, BRANCA | Raça ou cor informada para o paciente. |
| vacinacao_jan_2025.csv | co_municipio_paciente | codigo_municipio_paciente | float64 | 1.6 | 5580 | 412770.0, 355100.0, 240810.0 | Código do município de residência do paciente. |
| vacinacao_jan_2025.csv | co_pais_paciente | codigo_pais_paciente | float64 | 1.6 | 29 | 10.0, 88.0, 24.0 | Código do país de residência ou nacionalidade do paciente. |
| vacinacao_jan_2025.csv | no_municipio_paciente | municipio_paciente | str | 1.6 | 5390 | TOLEDO, SAO VICENTE, NATAL | Município de residência do paciente. |
| vacinacao_jan_2025.csv | no_pais_paciente | pais_paciente | str | 1.6 | 29 | BRASIL, GUIANA, PARAGUAI | País relacionado ao paciente. |
| vacinacao_jan_2025.csv | sg_uf_paciente | uf_paciente | str | 1.6 | 28 | PR, SP, RN | Sigla da unidade federativa relacionada ao paciente. |
| vacinacao_jan_2025.csv | nu_cep_paciente | cep_paciente | float64 | 7.5 | 50271 | 85915.0, 11335.0, 59110.0 | CEP informado para o endereço do paciente. |
| vacinacao_jan_2025.csv | ds_nacionalidade_paciente | nacionalidade_paciente | str | 0 | 3 | E, B, N | Código da nacionalidade do paciente. |
| vacinacao_jan_2025.csv | no_etnia_indigena_paciente | etnia_indigena_paciente | str | 99.6 | 317 | GUAJAJARA (TENETEHARA), ATIKUM (ATICUM), KOCAMA (COCAMA, KOKAMA) | Etnia indígena informada para o paciente, quando aplicável. |
| vacinacao_jan_2025.csv | co_etnia_indigena_paciente | codigo_etnia_indigena | str | 99.6 | 317 | 0057, 0027, 0121 | Código correspondente à etnia indígena do paciente. |
| vacinacao_jan_2025.csv | co_cnes_estabelecimento | codigo_cnes_estabelecimento | int64 | 0 | 43270 | 4056981, 4201876, 2409119 | Código CNES do estabelecimento onde ocorreu a vacinação. |
| vacinacao_jan_2025.csv | no_razao_social_estabelecimento | razao_social_estabelecimento | str | 0 | 12090 | PREFEITURA MUNICIPAL DE TOLEDO, MUNICIPIO DE SAO VICENTE, SECRETARIA MUNICIPAL DE SAUDE | Razão social do estabelecimento responsável pelo registro da vacinação. |
| vacinacao_jan_2025.csv | no_fantasia_estalecimento | nome_fantasia_estabelecimento | str | 0 | 41510 | ESFSB JARDIM PANORAMA, POSTO DE VACINACAO BRISAMAR SV, POLICLINICA OESTE | Nome pelo qual o estabelecimento de vacinação é conhecido. |
| vacinacao_jan_2025.csv | co_municipio_estabelecimento | codigo_municipio_estabelecimento | int64 | 0 | 11127 | 412770, 355100, 240810 | Código do município onde está localizado o estabelecimento de vacinação. |
| vacinacao_jan_2025.csv | no_municipio_estabelecimento | municipio_estabelecimento | str | 0 | 5292 | TOLEDO, SAO VICENTE, NATAL | Município onde está localizado o estabelecimento de vacinação. |
| vacinacao_jan_2025.csv | sg_uf_estabelecimento | uf_estabelecimento | str | 0 | 27 | PR, SP, RN | Sigla da unidade federativa onde está localizado o estabelecimento. |
| vacinacao_jan_2025.csv | co_troca_documento | id_documento_substituido | str | 98.9 | 127526 | adf3d2ab-1fc5-41ac-b1bb-0ceeb4ecfd04-i0b0, 3c64175d-f99b-4f94-b6bd-c6277a4273bd-i0b0, 78fc5368-4a65-4a1e-a400-b14bfcb1e2fb-i0b0 | Identificador do documento anterior que foi substituído ou corrigido. |
| vacinacao_jan_2025.csv | co_vacina | codigo_vacina | int64 | 0 | 103 | 46, 25, 102 | Código que identifica a vacina aplicada. |
| vacinacao_jan_2025.csv | sg_imunobiologico | sigla_imunobiologico | str | 0 | 103 | DTP, dT, COVID-19 PFIZER-<5a | Sigla ou identificação do imunobiológico utilizado na vacinação. |
| vacinacao_jan_2025.csv | dt_vacina | data_vacinacao | str | 0 | 31 | 2025-01-20, 2025-01-23, 2025-01-21 | Data em que a vacina foi aplicada. |
| vacinacao_jan_2025.csv | co_dose_vacina | codigo_dose | int64 | 0 | 67 | 6, 3, 1 | Código correspondente ao tipo ou sequência da dose aplicada. |
| vacinacao_jan_2025.csv | ds_tipo_dose | tipo_dose | str | 0 | 67 | 1º Reforço, 3ª Dose, 1ª Dose | Descrição da dose aplicada, como primeira dose, segunda dose, terceira dose ou reforço. |
| vacinacao_jan_2025.csv | co_local_aplicacao | codigo_local_aplicacao | float64 | 10.8 | 24 | 3.0, 2.0, 1.0 | Código que identifica o local do corpo onde a vacina foi aplicada. |
| vacinacao_jan_2025.csv | ds_local_aplicacao | local_aplicacao | str | 10.8 | 24 | Vasto Lateral da Coxa Direita, Deltóide Esquerdo, Deltóide Direito | Local do corpo onde a vacina foi aplicada. |
| vacinacao_jan_2025.csv | co_via_administracao | codigo_via_administracao | float64 | 10.8 | 46 | 10890.0, 0.0, 10916.0 | Código correspondente à via utilizada para administrar a vacina. |
| vacinacao_jan_2025.csv | ds_via_administracao | via_administracao | str | 10.9 | 40 | Intramuscular, Sem registro no sistema de informação de origem, Subcutânea | Via pela qual a vacina foi administrada. |
| vacinacao_jan_2025.csv | co_lote_vacina | lote_vacina | str | 1.2 | 91942 | 2823X016B, 0414222, LD8974 | Número do lote da vacina utilizada na aplicação. |
| vacinacao_jan_2025.csv | ds_vacina_fabricante | fabricante_vacina | str | 2.4 | 14586 | SERUM INSTITUTE OF INDIA LTD., BIOFARMA, PFIZER MANUFACTURING BELGIUM NV - BELGIVA | Fabricante responsável pela produção da vacina aplicada. |
| vacinacao_jan_2025.csv | dt_entrada_rnds | data_entrada_rnds | str | 0 | 589 | 2025-01-20, 2025-01-23, 2025-01-21 | Data em que o registro foi inserido na RNDS. |
| vacinacao_jan_2025.csv | co_sistema_origem | codigo_sistema_origem | int64 | 0 | 6557 | 18164, 16341, 18602 | Código do sistema de informação de origem do registro. |
| vacinacao_jan_2025.csv | ds_sistema_origem | sistema_origem | str | 0 | 328 | SIGSS MV, Novo PNI, ESUS APS - NACIONAL (OFFLINE) | Sistema de informação utilizado para registrar ou enviar os dados da vacinação. |
| vacinacao_jan_2025.csv | st_documento | status_documento | str | 0 | 1 | final | Status do registro no sistema. |
| vacinacao_jan_2025.csv | co_estrategia_vacinacao | codigo_estrategia_vacinacao | float64 | 1 | 16 | 1.0, 5.0, 9.0 | Código correspondente à estratégia utilizada para a vacinação. |
| vacinacao_jan_2025.csv | no_estrategia | estrategia_vacinacao | str | 1.2 | 15 | Rotina, Campanha Indiscriminada, Monitoramento das Estratégias de Vacinação | Estratégia de vacinação utilizada, como vacinação de rotina ou campanha. |
| vacinacao_jan_2025.csv | co_origem_registro | codigo_origem_registro | float64 | 93.9 | 3 | 99.0, 1.0, 2.0 | Código que identifica a origem do registro de vacinação. |
| vacinacao_jan_2025.csv | ds_origem_registro | origem_registro | str | 96.2 | 2 | Registro anterior/Transcrição de caderneta, Vacina no Exterior | Origem do registro, indicando se foi realizado originalmente no sistema, transcrito da caderneta ou registrado como vacinação no exterior. |
| vacinacao_jan_2025.csv | co_vacina_grupo_atendimento | codigo_grupo_atendimento | float64 | 70.6 | 95 | 210.0, 0.0, 802.0 | Código correspondente ao grupo de atendimento do paciente. |
| vacinacao_jan_2025.csv | no_grupo_atendimento | grupo_atendimento | str | 72 | 94 | Faixa Etária, Ensino Superior, Gestante | Grupo de atendimento ao qual o paciente pertence. |
| vacinacao_jan_2025.csv | co_categoria | codigo_categoria_atendimento | float64 | 72 | 22 | 2.0, 8.0, 21.0 | Código correspondente à categoria de atendimento ou público-alvo da vacinação. |
| vacinacao_jan_2025.csv | ds_categoria | categoria_atendimento | str | 72 | 22 | Faixa Etária, Trabalhadores da Educação, Gestantes | Categoria de atendimento ou público-alvo relacionado à vacinação. |
| vacinacao_jan_2025.csv | co_vacina_fabricante | codigo_fabricante_vacina | str | 53.7 | 119 | 163, 16763, 28290 | Código correspondente ao fabricante da vacina. |
| vacinacao_jan_2025.csv | ds_nome | nome_vacina | str | 0 | 84 | vacina adsorvida difteria, tétano e pertussis, vacina adsorvida difteria e tétano adulto, vacina covid-19 | Nome da vacina aplicada. |
| vacinacao_jan_2025.csv | ds_condicao_maternal | condicao_maternal | str | 88.2 | 3 | Nenhuma, Gestante, Puérpera | Condição materna informada para a paciente no momento do registro. |
| vacinacao_jan_2025.csv | co_tipo_estabelecimento | codigo_tipo_estabelecimento | float64 | 10.8 | 35 | 2.0, 85.0, 36.0 | Código correspondente ao tipo do estabelecimento de saúde. |
| vacinacao_jan_2025.csv | ds_tipo_estabelecimento | tipo_estabelecimento | str | 10.8 | 34 | CENTRO DE SAUDE/UNIDADE BASICA, CENTRO DE IMUNIZACAO, CLINICA/CENTRO DE ESPECIALIDADE | Tipo do estabelecimento onde a vacinação foi realizada. |
| vacinacao_jan_2025.csv | co_natureza_estabelecimento | codigo_natureza_estabelecimento | float64 | 10.8 | 4 | 1.0, 2.0, 3.0 | Código correspondente à natureza jurídica do estabelecimento. |
| vacinacao_jan_2025.csv | ds_natureza_estabelecimento | natureza_estabelecimento | str | 10.8 | 4 | ADMINISTRACAO PUBLICA, ENTIDADES EMPRESARIAIS, ENTIDADES SEM FINS LUCRATIVOS | Natureza jurídica do estabelecimento onde ocorreu a vacinação. |
| vacinacao_jan_2025.csv | nu_idade_paciente | idade_paciente | int64 | 0 | 124 | 2, 58, 4 | Idade do paciente no momento da vacinação. |
| vacinacao_jan_2025.csv | co_condicao_maternal | codigo_condicao_maternal | float64 | 88.2 | 3 | 1.0, 2.0, 3.0 | Código correspondente à condição materna da paciente. |
| vacinacao_jan_2025.csv | no_uf_paciente | estado_paciente | str | 1.6 | 56 | PARANA, SAO PAULO, RIO GRANDE DO NORTE | Nome do estado relacionado ao paciente. |
| vacinacao_jan_2025.csv | no_uf_estabelecimento | estado_estabelecimento | str | 0 | 54 | PARANA, SAO PAULO, RIO GRANDE DO NORTE | Nome do estado onde está localizado o estabelecimento de vacinação. |
| vacinacao_jan_2025.csv | dt_deletado_rnds | data_deletado_rnds | float64 | 100 | 0 | | Data em que o registro foi excluído da RNDS, quando aplicável. |