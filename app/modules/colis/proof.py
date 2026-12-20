import logging
from io import BytesIO
from pathlib import Path

from PIL import Image
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from app.core import config
from app.modules.colis.exceptions import (
    InvalidProofFormatException,
    ProofSizeExceededException
)


FORMATS = {
    ".jpg": ("image/jpeg", "JPEG"),
    ".jpeg": ("image/jpeg", "JPEG"),
    ".png": ("image/png", "PNG"),
    ".pdf": ("application/pdf", "PDF")
}


def validate_proof(filename: str, content_type: str | None, content: bytes):
    """Vérifie la taille, le type annoncé et le contenu réel du fichier."""
    if len(content) > config.MAX_PROOF_SIZE:
        raise ProofSizeExceededException()

    extension = Path(filename).suffix.lower()
    if not content or extension not in FORMATS:
        raise InvalidProofFormatException()

    mime, file_format = FORMATS[extension]
    if content_type != mime:
        raise InvalidProofFormatException()

    try:
        if file_format == "PDF":
            PdfReader(BytesIO(content), strict=True)
        else:
            with Image.open(BytesIO(content), formats=[file_format]) as image:
                image.verify()
    except (OSError, ValueError, SyntaxError, PyPdfError, Image.DecompressionBombError) as exc:
        raise InvalidProofFormatException() from exc

    return extension


def remove_proof(path: Path):
    """Nettoie uniquement les preuves du dossier configuré."""
    if path.parent.resolve() != config.UPLOAD_DIR.resolve():
        return
    try:
        path.unlink(missing_ok=True)
    except OSError:
        logging.exception("Impossible de supprimer la preuve %s", path)
