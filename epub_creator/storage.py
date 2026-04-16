from __future__ import annotations

import json
from pathlib import Path

from .models import StudyBook
from .utils import utc_now_iso


class BookStore:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def _path_for(self, book_id: str) -> Path:
        return self.root / f"{book_id}.json"

    def load(self, book_id: str) -> StudyBook | None:
        path = self._path_for(book_id)
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return StudyBook.from_dict(data)

    def save(self, book: StudyBook) -> None:
        book.updated_at = utc_now_iso()
        path = self._path_for(book.id)
        path.write_text(
            json.dumps(book.to_dict(), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def list_books(self) -> list[StudyBook]:
        books: list[StudyBook] = []
        for file_path in sorted(self.root.glob("*.json")):
            data = json.loads(file_path.read_text(encoding="utf-8"))
            books.append(StudyBook.from_dict(data))
        books.sort(key=lambda item: item.updated_at, reverse=True)
        return books
