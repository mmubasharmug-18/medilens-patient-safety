import io

from PIL import Image, ImageOps, UnidentifiedImageError

from app.config import STORAGE_DIR

AVATAR_DIR = STORAGE_DIR / "avatars"
MAX_UPLOAD = 6 * 1024 * 1024
SIZE = 256


def path_for(user_id):
    return AVATAR_DIR / f"{int(user_id)}.jpg"


def version(user_id):
    path = path_for(user_id)
    if not path.exists():
        return None
    return int(path.stat().st_mtime)


def save(user_id, data):
    if len(data) > MAX_UPLOAD:
        raise ValueError("The picture is too big. Choose one under 6 MB.")
    try:
        image = Image.open(io.BytesIO(data))
        image = ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError, ValueError):
        raise ValueError("This file is not a picture. Choose a JPG or PNG photo.")
    image = ImageOps.fit(image, (SIZE, SIZE), Image.LANCZOS)
    AVATAR_DIR.mkdir(parents=True, exist_ok=True)
    image.save(path_for(user_id), "JPEG", quality=88)


def remove(user_id):
    path = path_for(user_id)
    if path.exists():
        path.unlink()
