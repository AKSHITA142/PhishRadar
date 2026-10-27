import base64
from urllib.parse import urlparse
from fastapi import HTTPException, status
from ..schemas import AnalyzeRequest

MAX_URL_LENGTH = 2048
MAX_TEXT_LENGTH = 10000
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB


def validate_url(url: str) -> None:
    if not url or not url.strip():
        raise HTTPException(
            status_code=422,
            detail="URL content cannot be empty.",
        )
    if len(url) > MAX_URL_LENGTH:
        raise HTTPException(
            status_code=422,
            detail=f"URL exceeds maximum allowed length of {MAX_URL_LENGTH} characters.",
        )

    parsed = urlparse(url)
    if not parsed.scheme or parsed.scheme.lower() not in ("http", "https"):
        raise HTTPException(
            status_code=422,
            detail="Invalid URL scheme. Must start with http:// or https://.",
        )
    if not parsed.netloc:
        raise HTTPException(
            status_code=422,
            detail="Invalid URL format. Domain or hostname is missing.",
        )


def validate_text(text: str) -> None:
    if not text or not text.strip():
        raise HTTPException(
            status_code=422,
            detail="Text content cannot be empty.",
        )
    if len(text.strip()) < 5:
        raise HTTPException(
            status_code=422,
            detail="Text content is too short (minimum 5 characters required).",
        )
    if len(text) > MAX_TEXT_LENGTH:
        raise HTTPException(
            status_code=422,
            detail=f"Text exceeds maximum allowed length of {MAX_TEXT_LENGTH} characters.",
        )


def validate_image_payload(content: str) -> bytes:
    if not content or not content.strip():
        raise HTTPException(
            status_code=422,
            detail="Image content cannot be empty.",
        )

    # Handle data URL prefix if present: e.g. data:image/png;base64,...
    raw_b64 = content.strip()
    if "," in raw_b64 and raw_b64.startswith("data:"):
        header, raw_b64 = raw_b64.split(",", 1)
        if not ("image/png" in header or "image/jpeg" in header or "image/jpg" in header):
            raise HTTPException(
                status_code=422,
                detail="Image must be a PNG or JPEG format.",
            )

    try:
        decoded = base64.b64decode(raw_b64, validate=True)
    except Exception:
        raise HTTPException(
            status_code=422,
            detail="Invalid base64 encoding for image data.",
        )

    if len(decoded) > MAX_IMAGE_BYTES:
        raise HTTPException(
            status_code=422,
            detail="Image size exceeds the maximum limit of 5 MB.",
        )

    # Magic byte verification for PNG and JPEG
    is_png = decoded.startswith(b"\x89PNG\r\n\x1a\n")
    is_jpeg = decoded.startswith(b"\xff\xd8\xff")

    if not (is_png or is_jpeg):
        raise HTTPException(
            status_code=422,
            detail="Image content does not match valid PNG or JPEG file signatures.",
        )

    return decoded


def validate_analyze_request(request: AnalyzeRequest) -> None:
    if request.type == "url":
        validate_url(request.content)
    elif request.type == "text":
        validate_text(request.content)
    elif request.type == "image":
        validate_image_payload(request.content)
    else:
        raise HTTPException(
            status_code=422,
            detail=f"Unsupported analysis type: '{request.type}'.",
        )
