import io
from PIL import Image, UnidentifiedImageError


def validate_image(content: bytes) -> bool:
    try:
        img = Image.open(io.BytesIO(content))
        img.verify()
        return True
    except Exception:
        return False


def preprocess_to_rgb(content: bytes) -> bytes:
    """
    Convert any image format (RGBA, P, LA, CMYK, etc.) to RGB JPEG.
    Composites alpha channels onto white background.
    """
    try:
        img = Image.open(io.BytesIO(content))
    except (UnidentifiedImageError, Exception) as e:
        raise ValueError(f"Cannot parse image: {e}")

    if img.mode in ("RGBA", "LA", "PA"):
        background = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "RGBA":
            background.paste(img, mask=img.split()[3])
        else:
            rgba = img.convert("RGBA")
            background.paste(rgba, mask=rgba.split()[3])
        img = background
    elif img.mode == "P":
        img = img.convert("RGBA")
        background = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "RGBA":
            background.paste(img, mask=img.split()[3])
        else:
            background.paste(img)
        img = background
    elif img.mode != "RGB":
        img = img.convert("RGB")

    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=92)
    return buffer.getvalue()


def resize_image(content: bytes, max_size: tuple[int, int] = (224, 224)) -> bytes:
    img = Image.open(io.BytesIO(content))
    if img.mode != "RGB":
        img = img.convert("RGB")
    img = img.resize(max_size, Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=90)
    return buffer.getvalue()


def get_image_dimensions(content: bytes) -> tuple[int, int]:
    img = Image.open(io.BytesIO(content))
    return img.size
