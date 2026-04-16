from __future__ import annotations

import shutil
import unittest
from pathlib import Path

from epub_creator.server import Application
from epub_creator.storage import BookStore


class ApplicationExportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = Path("data") / "test-server"
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.addCleanup(lambda: shutil.rmtree(self.temp_dir, ignore_errors=True))

    def test_export_book_uses_manual_blocks(self) -> None:
        app = Application(store=BookStore(self.temp_dir))
        filename, epub_bytes = app.export_book(
            {
                "language": "mandarin",
                "book_title": "Mandarinas",
                "book_id": "mandarinas",
                "chapter_title": "Texto 1",
                "source_text": "你好\n\n我很好",
                "manual_support": "ni3 hao3\nhola\n\nwo3 hen3 hao3\nestoy bien",
                "persist": False,
            }
        )

        self.assertEqual(filename, "mandarinas.epub")
        self.assertGreater(len(epub_bytes), 1000)


if __name__ == "__main__":
    unittest.main()
