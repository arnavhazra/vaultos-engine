from io import BytesIO

import numpy as np
from PIL import Image

from app.ingestion.normalizer import check_legibility


def encode_png(image: Image.Image) -> bytes:
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def test_unreadable_image_is_rejected() -> None:
    assert check_legibility(b"garbage") == (False, "unreadable image")


def test_low_resolution_image_is_rejected() -> None:
    image = Image.new("RGB", (300, 300), color="white")

    assert check_legibility(encode_png(image)) == (False, "low_resolution")


def test_flat_gray_image_is_rejected_as_too_blurry() -> None:
    image = Image.new("RGB", (1000, 1000), color=(127, 127, 127))

    assert check_legibility(encode_png(image)) == (False, "too_blurry")


def test_high_contrast_checkerboard_is_legible() -> None:
    y, x = np.indices((1000, 1000))
    checkerboard = ((x // 10 + y // 10) % 2 * 255).astype(np.uint8)

    assert check_legibility(encode_png(Image.fromarray(checkerboard))) == (True, None)
