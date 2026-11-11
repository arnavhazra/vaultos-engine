-- migrations/003_force_rls.sql
-- 001 enables RLS, but table owners bypass it unless FORCE is set (and superusers
-- always bypass it). The app must connect as a non-superuser role — see AGENTS.md.
ALTER TABLE documents FORCE ROW LEVEL SECURITY;
ALTER TABLE extracted_line_items FORCE ROW LEVEL SECURITY;
ALTER TABLE document_chunks FORCE ROW LEVEL SECURITY;
