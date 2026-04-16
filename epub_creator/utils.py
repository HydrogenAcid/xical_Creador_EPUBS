from __future__ import annotations

import re
import unicodedata
from datetime import datetime, timezone


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_now_iso() -> str:
    return utc_now().replace(microsecond=0).isoformat()


def epub_timestamp(value: datetime | None = None) -> str:
    current = value or utc_now()
    return current.replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def slugify(value: str, fallback: str = "libro") -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_text.lower()).strip("-")
    return cleaned or fallback


def chunk_paragraphs(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"\n\s*\n", text.strip()) if part.strip()]
