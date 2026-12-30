"""Turns whatever a phone or a laptop sends into a small square JPEG."""

from io import BytesIO

from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

from app.errors import UserError

SIDE = 240  # pixels
MAX_BYTES = 50 * 1024 * 1024

register_heif_opener()


def shrink(data: bytes) -> bytes:
    """The middle of a photo, without the place and time it was taken."""
    try:
        with Image.open(BytesIO(data)) as photo:
            photo.draft("RGB", (SIDE * 2, SIDE * 2))  # big JPEGs open small, to save memory
            small = upright(ImageOps.fit(photo, (SIDE, SIDE))).convert("RGBA")
    except Exception:  # a damaged file can raise nearly anything
        raise UserError("That file didn't open as a photo. Try another one.") from None
    square = Image.new("RGB", small.size, "white")
    square.paste(small, mask=small)
    out = BytesIO()
    square.save(out, "JPEG", quality=85)
    return out.getvalue()


def upright(photo: Image.Image) -> Image.Image:
    try:
        return ImageOps.exif_transpose(photo)
    except Exception:  # the details about it are damaged, but the picture is fine
        return photo
