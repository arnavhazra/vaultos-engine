# app/schemas/extraction.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
from datetime import date

class ExtractedLineItem(BaseModel):
    item_code: Optional[str] = Field(None, description="Normalized part number, drawing number, SKU, or HSN code in UPPERCASE.")
    item_description: str = Field(..., description="Full description of the part, material, or service.")
    quantity: Optional[float] = Field(None, description="Numeric quantity.")
    unit_of_measure: Optional[str] = Field(None, description="Standardized unit: PCS, KG, MTR, NOS, MT, LTR, SET.")
    unit_rate: Optional[float] = Field(None, description="Unit price/rate before tax.")
    currency: str = Field("INR", description="ISO currency code.")
    tax_rate_percent: Optional[float] = Field(None, description="GST/Tax percentage (e.g., 18.0).")
    total_line_amount: Optional[float] = Field(None, description="Total amount for this line item.")
    technical_specs: Dict[str, Any] = Field(
        default_factory=dict,
        description="Key-value pairs of technical specs: e.g. {'material_grade': 'SS304', 'outer_diameter_mm': 42.5, 'tolerance_mm': '+-0.05', 'surface_finish': 'Ra 1.6'}"
    )
    source_page_number: int = Field(1, description="1-indexed page number where this item appears.")

class VisualChunkBlock(BaseModel):
    page_number: int
    chunk_modality: Literal["PROSE", "TABLE_MD", "VISUAL_PAGE_VLM"]
    content_markdown: str = Field(
        ...,
        description="Exhaustive, self-contained Markdown transcription. For drawings, transcribe the entire Title Block, BOM table, all GD&T callouts, dimensions, tolerances, notes, and stamps."
    )
    identifiers_list: List[str] = Field(
        default_factory=list,
        description="All part numbers, invoice numbers, PO numbers, standards (e.g. IS-2062, DIN-933), and serial codes on this section."
    )
    bbox_ymin_xmin_ymax_xmax: Optional[List[int]] = Field(
        None,
        description="Normalized [ymin, xmin, ymax, xmax] (0-1000 scale) bounding box of the primary table or drawing block on the page."
    )

class UniversalDocumentExtraction(BaseModel):
    doc_archetype: Literal["TRANSACTIONAL", "TECHNICAL_SPEC", "LEGAL_COMPLIANCE", "OPERATIONAL_LOG"]
    doc_subtype: Literal[
        "VENDOR_QUOTE", "PURCHASE_ORDER", "TAX_INVOICE", "DELIVERY_CHALLAN",
        "CAD_DRAWING", "SPEC_SHEET", "TEST_CERT", "TENDER_DOC", "SOP_MANUAL", "OTHER"
    ]
    canonical_doc_key: Optional[str] = Field(
        None,
        description="Stable lineage key to link revisions of the same document: e.g. 'DRAWING:PART-4402' or 'QUOTE:TATA-STEEL:EN8-BAR'. Null if one-off."
    )
    revision_label: Optional[str] = Field(None, description="Revision identifier if present, e.g., 'Rev B', 'v3', 'Amendment 1'.")
    doc_date: Optional[date] = Field(None, description="YYYY-MM-DD date printed on the document.")
    counterparty_name: Optional[str] = Field(None, description="Clean, canonical name of the vendor, customer, or issuing authority.")
    primary_reference_number: Optional[str] = Field(None, description="Primary Invoice #, PO #, Drawing #, or Certificate #.")
    summary_tldr: str = Field(..., description="2-sentence executive summary of the document.")
    is_illegible_or_corrupted: bool = Field(False, description="True ONLY if critical numbers/text are unreadable due to blur/cutoff.")
    illegible_reason: Optional[str] = None
    line_items: List[ExtractedLineItem] = Field(default_factory=list)
    chunks: List[VisualChunkBlock] = Field(default_factory=list)
