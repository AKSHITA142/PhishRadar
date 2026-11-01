from typing import Dict, Any
from fastapi import HTTPException, status

def extract_text_and_qr(image_bytes: bytes) -> Dict[str, Any]:
    """Report that image analysis is unavailable until real OCR is configured."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Screenshot and QR analysis is not configured on this backend yet. Paste the extracted link or message instead.",
    )
