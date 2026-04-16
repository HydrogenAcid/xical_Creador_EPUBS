from __future__ import annotations

from dataclasses import dataclass

from .models import StudyBlock
from .utils import chunk_paragraphs

try:
    from pypinyin import Style, lazy_pinyin  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    Style = None
    lazy_pinyin = None


@dataclass(slots=True)
class AnnotatorOptions:
    language: str
    mode: str = "manual"
    manual_support: str = ""


class ManualAnnotator:
    def annotate(self, text: str, options: AnnotatorOptions) -> list[StudyBlock]:
        source_blocks = chunk_paragraphs(text)
        manual_blocks = self._parse_manual_blocks(options.manual_support)
        results: list[StudyBlock] = []

        for index, source in enumerate(source_blocks):
            parsed = manual_blocks[index] if index < len(manual_blocks) else None
            romanization = parsed["romanization"] if parsed else ""
            meaning = parsed["meaning"] if parsed else self._fallback_meaning(options.language)
            notes = parsed["notes"] if parsed else ""

            if not romanization and options.language == "mandarin":
                romanization = self._guess_pinyin(source)

            results.append(
                StudyBlock(
                    source=source,
                    romanization=romanization,
                    meaning=meaning,
                    notes=notes,
                )
            )

        return results

    def _parse_manual_blocks(self, manual_support: str) -> list[dict[str, str]]:
        if not manual_support.strip():
            return []

        blocks: list[dict[str, str]] = []
        for raw_block in chunk_paragraphs(manual_support):
            lines = [line.strip() for line in raw_block.splitlines() if line.strip()]
            if not lines:
                continue
            if len(lines) == 1:
                blocks.append({"romanization": "", "meaning": lines[0], "notes": ""})
                continue

            blocks.append(
                {
                    "romanization": lines[0],
                    "meaning": lines[1],
                    "notes": "\n".join(lines[2:]),
                }
            )
        return blocks

    def _guess_pinyin(self, source: str) -> str:
        if lazy_pinyin is None or Style is None:
            return ""
        pieces = lazy_pinyin(source, style=Style.TONE3, neutral_tone_with_five=True)
        return " ".join(piece for piece in pieces if piece.strip())

    def _fallback_meaning(self, language: str) -> str:
        if language == "mandarin":
            return "Escribe aqui primero el pinyin y despues el significado en espanol."
        return "Escribe aqui el significado en espanol para este bloque."
