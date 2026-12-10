import io

import pytest
from PIL import Image

from app.services import avatar


@pytest.fixture()
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(avatar, "AVATAR_DIR", tmp_path / "avatars")
    return tmp_path


def picture(width=600, height=300):
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), (200, 80, 40)).save(buffer, "PNG")
    return buffer.getvalue()


def test_picture_is_cropped_square_and_saved(folder):
    assert avatar.version(5) is None
    avatar.save(5, picture())
    assert avatar.version(5) is not None
    saved = Image.open(avatar.path_for(5))
    assert saved.size == (avatar.SIZE, avatar.SIZE)


def test_remove_deletes_the_file(folder):
    avatar.save(5, picture())
    avatar.remove(5)
    assert avatar.version(5) is None
    avatar.remove(5)


def test_non_picture_and_big_files_are_refused(folder):
    with pytest.raises(ValueError):
        avatar.save(5, b"not a picture")
    with pytest.raises(ValueError):
        avatar.save(5, b"0" * (avatar.MAX_UPLOAD + 1))
