from pathlib import Path
import re

SQL = (Path(__file__).parents[1] / "migrations" / "001_init_schema.sql").read_text()


def test_row_level_security_is_enabled_on_tenant_tables():
    for table in ["documents", "extracted_line_items", "document_chunks"]:
        assert f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY" in SQL


def test_every_policy_uses_current_org_context():
    policies = re.findall(r"CREATE POLICY\s+\w+\s+ON\s+\w+\s+USING\s*\((.*?)\);", SQL, re.IGNORECASE | re.DOTALL)
    assert len(policies) == 3
    for policy in policies:
        assert "app.current_org_id" in policy
        assert "organization_id" in policy


def test_no_tenant_policy_is_unrestricted():
    policies = re.findall(r"CREATE POLICY.*?;", SQL, re.IGNORECASE | re.DOTALL)
    assert policies
    assert all(not re.search(r"USING\s*\(\s*true\s*\)", policy, re.IGNORECASE) for policy in policies)
