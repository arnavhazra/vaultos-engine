# app/ingestion/pdf_processor.py
import fitz  # PyMuPDF
from docling.backend.pypdfium2_backend import PyPdfiumDocumentBackend
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption


def create_memory_safe_docling_converter() -> DocumentConverter:
    """
    Hardened Docling configuration (Nov 2026) that prevents the v2.60+ 3x RAM spike.
    """
    pipeline_opts = PdfPipelineOptions(
        generate_parsed_pages=False,
        do_formula_enrichment=False,
        do_code_enrichment=False,
        do_picture_classification=False,
        ocr_batch_size=2,
        layout_batch_size=2,
        table_batch_size=2,
        queue_max_size=10
    )
    return DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                backend=PyPdfiumDocumentBackend,
                pipeline_options=pipeline_opts
            )
        }
    )

def classify_pdf_page(page: fitz.Page) -> str:
    """
    Determines whether a page can be parsed deterministically on CPU or requires Vision-LLM.
    Returns 'DIGITAL_TEXT' or 'VISUAL_VLM'.
    """
    text = page.get_text("text").strip()
    drawings_count = len(page.get_drawings())
    images_count = len(page.get_images())
    
    # Scanned page, CAD blueprint (high vector path count), or handwritten form
    if len(text) < 80 or drawings_count > 250 or (images_count > 0 and len(text) < 250):
        return "VISUAL_VLM"
    return "DIGITAL_TEXT"
