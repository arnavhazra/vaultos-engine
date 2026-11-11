-- Development password only; set the production password out of band.
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'vaultos_app') THEN
        CREATE ROLE vaultos_app LOGIN NOSUPERUSER NOBYPASSRLS PASSWORD 'vaultos_app';
    END IF;
END
$$;

GRANT CONNECT ON DATABASE vaultos_prod TO vaultos_app;
GRANT USAGE ON SCHEMA public TO vaultos_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO vaultos_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO vaultos_app;
GRANT EXECUTE ON FUNCTION search_hybrid_chunks(
    UUID, halfvec, TEXT, TEXT, TEXT[], BOOLEAN, INT
) TO vaultos_app;

ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO vaultos_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO vaultos_app;
