from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .utils import utc_now_iso

LANGUAGE_CONFIG: dict[str, dict[str, str]] = {
    "mandarin": {
        "label": "Mandarin",
        "opf_code": "zh-Hans",
        "column_label": "Pinyin + espanol",
        "tagline": "Caracteres, pronunciacion y significado para lectura intensiva.",
    },
    "french": {
        "label": "Frances",
        "opf_code": "fr",
        "column_label": "Espanol + notas",
        "tagline": "Lectura bilingue con apoyo breve en espanol.",
    },
    "german": {
        "label": "Aleman",
        "opf_code": "de",
        "column_label": "Espanol + notas",
        "tagline": "Texto original con significado y apoyo de vocabulario.",
    },
}


@dataclass(slots=True)
class StudyBlock:
    source: str
    meaning: str
    romanization: str = ""
    notes: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "source": self.source,
            "meaning": self.meaning,
            "romanization": self.romanization,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "StudyBlock":
        return cls(
            source=str(data.get("source", "")),
            meaning=str(data.get("meaning", "")),
            romanization=str(data.get("romanization", "")),
            notes=str(data.get("notes", "")),
        )


@dataclass(slots=True)
class StudyChapter:
    id: str
    title: str
    source_text: str
    blocks: list[StudyBlock]
    created_at: str = field(default_factory=utc_now_iso)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "source_text": self.source_text,
            "created_at": self.created_at,
            "blocks": [block.to_dict() for block in self.blocks],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "StudyChapter":
        return cls(
            id=str(data["id"]),
            title=str(data["title"]),
            source_text=str(data.get("source_text", "")),
            created_at=str(data.get("created_at", utc_now_iso())),
            blocks=[StudyBlock.from_dict(item) for item in data.get("blocks", [])],
        )


@dataclass(slots=True)
class StudyBook:
    id: str
    title: str
    language: str
    chapters: list[StudyChapter]
    created_at: str = field(default_factory=utc_now_iso)
    updated_at: str = field(default_factory=utc_now_iso)

    @property
    def language_label(self) -> str:
        return LANGUAGE_CONFIG[self.language]["label"]

    @property
    def opf_language(self) -> str:
        return LANGUAGE_CONFIG[self.language]["opf_code"]

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "language": self.language,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "chapters": [chapter.to_dict() for chapter in self.chapters],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "StudyBook":
        return cls(
            id=str(data["id"]),
            title=str(data["title"]),
            language=str(data["language"]),
            created_at=str(data.get("created_at", utc_now_iso())),
            updated_at=str(data.get("updated_at", utc_now_iso())),
            chapters=[StudyChapter.from_dict(item) for item in data.get("chapters", [])],
        )
