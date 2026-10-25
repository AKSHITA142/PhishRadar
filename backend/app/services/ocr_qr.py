from typing import Dict, List, Any

# Clear stub for OCR and QR decoding
# When upgrading to real models:
# - EasyOCR / Tesseract can be used for text extraction
# - pyzbar and OpenCV can be used for QR code decoding
# The returned structure remains:
# {
#     "text": str,
#     "qr_urls": List[str]
# }


def extract_text_and_qr(image_bytes: bytes) -> Dict[str, Any]:
    """Stub OCR and QR code extractor from raw image bytes.

    In production/later phases, plug in EasyOCR/pyzbar here.
    """
    # For now, return a deterministic believable stub for testing image pipelines
    # If the image payload is non-empty, provide extracted sample text and simulated QR link
    return {
        "text": "URGENT: Your online banking account access has been temporarily locked due to suspicious activity. Scan the QR code or visit the verification portal immediately.",
        "qr_urls": ["https://paypa1-security-verification.com/login"],
    }
