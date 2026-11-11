"""Pillow bounding-box highlighter — the visual proof hook. Spec §7.4.

Crops the page WebP around the cited bbox (15% padding) or draws a 4px red
rectangle around the cited region, then sends it as the WhatsApp header image.
Linear: VLT-20.
"""

from io import BytesIO

from PIL import Image, ImageDraw

PADDING_RATIO = 0.15
BOX_WIDTH_PX = 4
BOX_COLOR = (220, 38, 38)


def crop_citation(page_webp: bytes, bbox: list[int], draw_box: bool = True) -> bytes:
    """bbox is normalized [ymin, xmin, ymax, xmax] on a 0-1000 scale."""
    img = Image.open(BytesIO(page_webp))
    w, h = img.size
    ymin, xmin, ymax, xmax = [v / 1000.0 for v in bbox]
    px_box = (xmin * w, ymin * h, xmax * w, ymax * h)
    pad_x, pad_y = w * PADDING_RATIO, h * PADDING_RATIO
    crop = img.crop(
        (
            max(0, px_box[0] - pad_x),
            max(0, px_box[1] - pad_y),
            min(w, px_box[2] + pad_x),
            min(h, px_box[3] + pad_y),
        )
    )
    if draw_box:
        d = ImageDraw.Draw(crop)
        d.rectangle(
            (
                pad_x if px_box[0] - pad_x >= 0 else px_box[0],
                pad_y if px_box[1] - pad_y >= 0 else px_box[1],
                pad_x + (px_box[2] - px_box[0]),
                pad_y + (px_box[3] - px_box[1]),
            ),
            outline=BOX_COLOR,
            width=BOX_WIDTH_PX,
        )
    out = BytesIO()
    crop.save(out, format="WEBP", quality=85)
    return out.getvalue()
