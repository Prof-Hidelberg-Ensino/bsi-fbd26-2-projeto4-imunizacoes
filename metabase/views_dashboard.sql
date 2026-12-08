-- Views do painel Metabase — Observatório de Vacinações
-- Rodar depois de restaurar sql/dump_vacinacao_pe.sql (que já cria vw_doses_por_vacina).
-- São views comuns: guardam só a consulta, refeita a cada atualização do painel.

DROP VIEW IF EXISTS vw_resumo, vw_doses_por_dia, vw_doses_por_municipio,
                    vw_doses_por_faixa_etaria_sexo, vw_doses_por_raca_cor,
                    vw_deslocamento;

-- Números gerais do recorte (cartões do topo do painel)
CREATE VIEW vw_resumo AS
SELECT (SELECT COUNT(*) FROM registro_vacinacao)                    AS total_doses,
       (SELECT COUNT(*) FROM paciente)                              AS total_pacientes,
       (SELECT COUNT(*) FROM estabelecimento)                       AS total_estabelecimentos,
       (SELECT COUNT(DISTINCT codigo_vacina) FROM registro_vacinacao) AS total_vacinas,
       (SELECT MIN(data_vacinacao) FROM registro_vacinacao)          AS data_inicio,
       (SELECT MAX(data_vacinacao) FROM registro_vacinacao)          AS data_fim;

-- Doses por dia de aplicação
CREATE VIEW vw_doses_por_dia AS
SELECT r.data_vacinacao,
       COUNT(*) AS total_doses
FROM registro_vacinacao r
GROUP BY r.data_vacinacao;

-- Doses por município do estabelecimento (onde a dose foi aplicada)
CREATE VIEW vw_doses_por_municipio AS
SELECT m.codigo_municipio,
       m.municipio,
       COUNT(*) AS total_doses
FROM registro_vacinacao r
JOIN estabelecimento e ON e.codigo_cnes_estabelecimento = r.codigo_cnes_estabelecimento
JOIN municipio m       ON m.codigo_municipio = e.codigo_municipio
GROUP BY m.codigo_municipio, m.municipio;

-- Doses por faixa etária e sexo (idade guardada em paciente: a do registro mais recente)
CREATE VIEW vw_doses_por_faixa_etaria_sexo AS
SELECT CASE
           WHEN p.idade_paciente < 1   THEN '01. Menor de 1 ano'
           WHEN p.idade_paciente <= 4  THEN '02. 1 a 4 anos'
           WHEN p.idade_paciente <= 9  THEN '03. 5 a 9 anos'
           WHEN p.idade_paciente <= 19 THEN '04. 10 a 19 anos'
           WHEN p.idade_paciente <= 59 THEN '05. 20 a 59 anos'
           ELSE '06. 60 anos ou mais'
       END AS faixa_etaria,
       p.sexo_paciente,
       COUNT(*) AS total_doses
FROM registro_vacinacao r
JOIN paciente p ON p.id_paciente = r.id_paciente
GROUP BY 1, 2;

-- Doses por raça/cor autodeclarada
CREATE VIEW vw_doses_por_raca_cor AS
SELECT p.raca_cor,
       COUNT(*) AS total_doses,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_doses
FROM registro_vacinacao r
JOIN paciente p ON p.id_paciente = r.id_paciente
GROUP BY p.raca_cor;

-- Deslocamento: a dose foi aplicada no município de residência do paciente?
CREATE VIEW vw_deslocamento AS
SELECT CASE
           WHEN p.codigo_municipio IS NULL                 THEN '4. Residência não informada'
           WHEN p.codigo_municipio = e.codigo_municipio    THEN '1. No município de residência'
           WHEN mr.uf = 'PE'                               THEN '2. Em outro município de PE'
           ELSE '3. Residente de outro estado'
       END AS situacao,
       COUNT(*) AS total_doses,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_doses
FROM registro_vacinacao r
JOIN paciente p         ON p.id_paciente = r.id_paciente
JOIN estabelecimento e  ON e.codigo_cnes_estabelecimento = r.codigo_cnes_estabelecimento
LEFT JOIN municipio mr  ON mr.codigo_municipio = p.codigo_municipio
GROUP BY 1;
