from io import BytesIO

import numpy as np
from PIL import Image

from app.query.citation_cropper import crop_citation


def white_webp() -> bytes:
    output = BytesIO()
    Image.new("RGB", (1000, 1000), color="white").save(output, format="WEBP")
    return output.getvalue()


def contains_red(image: Image.Image) -> bool:
    pixels = np.asarray(image.convert("RGB"))
    return bool(np.any((pixels[:, :, 0] > 180) & (pixels[:, :, 1] < 80) & (pixels[:, :, 2] < 80)))


def test_crop_citation_draws_red_box_on_centered_region() -> None:
    cropped_bytes = crop_citation(white_webp(), [400, 400, 600, 600])
    cropped = Image.open(BytesIO(cropped_bytes))

    assert cropped.format == "WEBP"
    assert cropped.size == (500, 500)
    assert contains_red(cropped)


def test_crop_citation_can_omit_red_box() -> None:
    cropped_bytes = crop_citation(white_webp(), [400, 400, 600, 600], draw_box=False)
    cropped = Image.open(BytesIO(cropped_bytes))

    assert not contains_red(cropped)


def test_crop_citation_clips_at_page_edges() -> None:
    cropped = Image.open(BytesIO(crop_citation(white_webp(), [0, 0, 100, 100])))

    assert cropped.size == (250, 250)
