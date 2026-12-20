from io import BytesIO

import pytest
from PIL import Image

from app.modules.colis.exceptions import InvalidProofFormatException
from app.modules.colis.proof import validate_proof


def test_format_image():
    stream = BytesIO()
    Image.new("RGB", (5, 5)).save(stream, "JPEG")
    jpeg = stream.getvalue()

    assert validate_proof("preuve.JPG", "image/jpeg", jpeg) == ".jpg"
    assert validate_proof("preuve.jpeg", "image/jpeg", jpeg) == ".jpeg"
    with pytest.raises(InvalidProofFormatException):
        validate_proof("preuve.png", "image/png", jpeg)
    with pytest.raises(InvalidProofFormatException):
        validate_proof("preuve.jpg", "application/pdf", jpeg)
