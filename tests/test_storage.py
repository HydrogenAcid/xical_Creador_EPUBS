from __future__ import annotations

import shutil
import unittest
from pathlib import Path

from epub_creator.models import StudyBlock, StudyBook, StudyChapter
from epub_creator.storage import BookStore


class BookStoreTests(unittest.TestCase):
    def test_save_and_load_book(self) -> None:
        temp_dir = Path("data") / "test-storage"
        shutil.rmtree(temp_dir, ignore_errors=True)
        temp_dir.mkdir(parents=True, exist_ok=True)
        self.addCleanup(lambda: shutil.rmtree(temp_dir, ignore_errors=True))

        store = BookStore(temp_dir)
        original = StudyBook(
            id="mandarin-principal",
            title="Mandarin principal",
            language="mandarin",
            chapters=[
                StudyChapter(
                    id="cap-1",
                    title="Capitulo 1",
                    source_text="你好",
                    blocks=[StudyBlock(source="你好", romanization="ni3 hao3", meaning="hola")],
                )
            ],
        )

        store.save(original)
        loaded = store.load("mandarin-principal")

        assert loaded is not None
        self.assertEqual(loaded.title, "Mandarin principal")
        self.assertEqual(len(loaded.chapters), 1)
        self.assertEqual(loaded.chapters[0].blocks[0].meaning, "hola")


if __name__ == "__main__":
    unittest.main()
