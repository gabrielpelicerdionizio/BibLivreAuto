import asyncio
import base64
import json
import mimetypes
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

from . import configuration
from fletutility.language import translate

MODEL_NAME = "gemini-3.5-flash-lite"
API_URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{quote(MODEL_NAME, safe='')}:generateContent"
)
BOOK_FIELDS = (
    "Título",
    "Subtítulo",
    "Autor",
    "Código do autor",
    "Responsabilidade",
    "CDD",
    "Edição",
    "Local de publicação",
    "Editora",
    "Ano",
    "Descrição física",
    "Idioma",
    "Resumo",
    "Assuntos",
    "ISBN",
)
IMAGE_MIME_TYPES = {
    ".heic": "image/heic",
    ".heif": "image/heif",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


def _image_mime_type(image_path: Path) -> str | None:
    mime_type = IMAGE_MIME_TYPES.get(image_path.suffix.lower())
    if mime_type is None:
        mime_type, _ = mimetypes.guess_type(image_path.name)
    if mime_type not in IMAGE_MIME_TYPES.values():
        raise TypeError(
            translate(
                "Unsupported image format: {format}",
                format=image_path.suffix or image_path.name,
            )
        )
    return mime_type


def _extract_book_fields(image_path: str) -> dict[str, str]:
    api_key = configuration.read_configuration()["gemini_api"].strip()
    if not api_key:
        raise TypeError(
            translate(
                "A Gemini API key is a credential that lets this app use Gemini AI "
                "to read bibliographic details from catalog-card photos. It is needed "
                "to add photos. Get a key at "
                "Google AI Studio: https://aistudio.google.com/app/apikey, then enter it "
                "in Settings under Gemini API key."
            )
        )

    path = Path(image_path)
    mime_type = _image_mime_type(path)
    image_data = base64.b64encode(path.read_bytes()).decode("ascii")
    schema = {
        "type": "OBJECT",
        "properties": {
            field: {
                "type": "STRING",
                "description": f"Extracted {field} or empty string.",
            }
            for field in BOOK_FIELDS
        },
        "required": list(BOOK_FIELDS),
    }
    request_body = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            "Read this Portuguese library cataloging sheet and "
                            "extract every requested bibliographic detail that is "
                            "legible, including author identifiers/codes, subtitle, "
                            "statement of responsibility, edition, publication "
                            "place, physical description, language, summary, and "
                            "subjects. Use only information visible in the image; "
                            "do not infer or fill gaps from outside knowledge. Return "
                            "an empty string for missing or unreadable values. "
                            "Preserve printed wording, identifiers, and "
                            "classification numbers."
                        )
                    },
                    {
                        "inlineData": {
                            "mimeType": mime_type,
                            "data": image_data,
                        }
                    },
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": schema,
            "maxOutputTokens": 768,
        },
    }
    request = Request(
        API_URL,
        data=json.dumps(request_body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            translate(
                "Gemini API request failed with HTTP {code}: {details}",
                code=error.code,
                details=details,
            )
        ) from error

    if not isinstance(payload, dict):
        raise TypeError(translate("Gemini returned an invalid response."))
    candidates = payload.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise RuntimeError(translate("Gemini returned no image extraction result."))
    if not isinstance(candidates[0], dict):
        raise TypeError(
            translate("Gemini returned an invalid image extraction candidate.")
        )
    content = candidates[0].get("content")
    parts = content.get("parts") if isinstance(content, dict) else None
    response_text = "".join(
        part["text"]
        for part in parts or []
        if isinstance(part, dict) and isinstance(part.get("text"), str)
    )
    if not response_text:
        raise RuntimeError(translate("Gemini returned an empty image extraction result."))

    extracted = json.loads(response_text)
    if not isinstance(extracted, dict):
        raise TypeError(translate("Gemini returned invalid book information."))

    fields: dict[str, str] = {}
    for field in BOOK_FIELDS:
        value = extracted.get(field, "")
        if not isinstance(value, str):
            raise TypeError(
                translate("Gemini returned an invalid value for {field}.", field=field)
            )
        if value.strip():
            fields[field] = value.strip()
    return fields


async def extract_book_fields(image_path: str) -> dict[str, str]:
    return await asyncio.to_thread(_extract_book_fields, image_path)
