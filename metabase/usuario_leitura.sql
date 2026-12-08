-- Usuário só de leitura para o Metabase: consulta tabelas e views, não altera nada.
-- Senha de uso local (contêiner na própria máquina); troque se expor o banco na rede.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'metabase_leitura') THEN
        CREATE ROLE metabase_leitura LOGIN PASSWORD 'leitura_local';
    END IF;
END $$;

GRANT CONNECT ON DATABASE observatorio_vacinacao TO metabase_leitura;
GRANT USAGE ON SCHEMA public TO metabase_leitura;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO metabase_leitura;
