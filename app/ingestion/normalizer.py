"""Universal File Normalizer + pre-flight legibility gate. Spec §5.2.

Weekend scope (VLT-9, VLT-10): .xlsx unmerge -> Markdown, photo orientation
fix + Laplacian blur gate.
V2 scope (VLT-35, VLT-36): .zip/.eml/.msg recursive unpack, .dxf/.dwg CAD render.
"""

import cv2
import numpy as np

BLUR_VARIANCE_THRESHOLD = 45.0
MIN_LONGEST_EDGE_PX = 600
MAX_UNPACK_DEPTH = 2


def check_legibility(image_bytes: bytes) -> tuple[bool, str | None]:
    """Laplacian blur + resolution gate. False -> send WhatsApp resend request."""
    arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
    if img is None:
        return False, "unreadable image"
    if max(img.shape[:2]) < MIN_LONGEST_EDGE_PX:
        return False, "low_resolution"
    if cv2.Laplacian(img, cv2.CV_64F).var() < BLUR_VARIANCE_THRESHOLD:
        return False, "too_blurry"
    return True, None


def fix_orientation(image_bytes: bytes) -> bytes:
    """EXIF transpose + auto-rotate. TODO(VLT-10): OpenCV OSD / aspect-ratio detection."""
    raise NotImplementedError


def xlsx_to_markdown_tables(file_bytes: bytes) -> str:
    """Unmerge cells, propagate top-left value, emit Markdown in 50-row windows
    repeating headers. TODO(VLT-9): openpyxl implementation."""
    raise NotImplementedError
