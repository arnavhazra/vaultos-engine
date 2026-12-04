# app/query/sql_analytics_tool.py
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


async def run_structured_ledger_query(
    session: AsyncSession,
    org_id: str,
    allowed_archetypes: list[str],
    filters: dict
) -> list[dict]:
    """
    Executes 100% deterministic math, rate comparisons, and historical ledger lookups.
    """
    sql = """
        SELECT 
            d.original_filename,
            li.doc_subtype,
            li.doc_date,
            li.counterparty_name,
            li.primary_reference_number,
            li.item_code,
            li.item_description,
            li.quantity,
            li.unit_of_measure,
            li.unit_rate,
            li.total_line_amount,
            li.technical_specs,
            li.source_page_number,
            d.is_latest_revision
        FROM extracted_line_items li
        JOIN documents d ON d.id = li.document_id
        WHERE li.organization_id = :org_id
          AND li.doc_archetype = ANY(:allowed_archetypes)
          AND (:counterparty IS NULL OR li.counterparty_name ILIKE :counterparty)
          AND (:item_code IS NULL OR li.item_code ILIKE :item_code)
          AND (:item_desc IS NULL OR li.item_description ILIKE :item_desc)
          AND (:date_from IS NULL OR li.doc_date >= :date_from)
          AND (:date_to IS NULL OR li.doc_date <= :date_to)
        ORDER BY 
            CASE WHEN :sort_by = 'unit_rate_asc' THEN li.unit_rate END ASC NULLS LAST,
            li.doc_date DESC NULLS LAST
        LIMIT 35;
    """
    result = await session.execute(
        text(sql),
        {
            "org_id": org_id,
            "allowed_archetypes": allowed_archetypes,
            "counterparty": f"%{filters.get('counterparty_like')}%" if filters.get("counterparty_like") else None,
            "item_code": f"%{filters.get('item_code_like')}%" if filters.get("item_code_like") else None,
            "item_desc": f"%{filters.get('item_desc_keywords')}%" if filters.get("item_desc_keywords") else None,
            "date_from": filters.get("date_from"),
            "date_to": filters.get("date_to"),
            "sort_by": filters.get("sort_by", "doc_date_desc")
        }
    )
    return [dict(row._mapping) for row in result]
