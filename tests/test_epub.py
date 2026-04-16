from __future__ import annotations

import io
import unittest
import zipfile

from epub_creator.epub import build_epub
from epub_creator.models import StudyBlock, StudyBook, StudyChapter


class EpubBuilderTests(unittest.TestCase):
    def test_build_epub_contains_required_files(self) -> None:
        book = StudyBook(
            id="mandarin-principal",
            title="Mandarin principal",
            language="mandarin",
            chapters=[
                StudyChapter(
                    id="texto-1",
                    title="Texto 1",
                    source_text="你好",
                    blocks=[StudyBlock(source="你好", romanization="ni3 hao3", meaning="hola")],
                )
            ],
        )

        epub_bytes = build_epub(book)

        with zipfile.ZipFile(io.BytesIO(epub_bytes), "r") as archive:
            names = set(archive.namelist())
            self.assertIn("mimetype", names)
            self.assertIn("META-INF/container.xml", names)
            self.assertIn("OEBPS/content.opf", names)
            self.assertIn("OEBPS/nav.xhtml", names)
            self.assertIn("OEBPS/text/cover.xhtml", names)
            self.assertIn("OEBPS/text/chapter-01.xhtml", names)

            chapter = archive.read("OEBPS/text/chapter-01.xhtml").decode("utf-8")
            self.assertIn("ni3 hao3", chapter)
            self.assertIn("hola", chapter)
            self.assertNotIn("Lectura alineada", chapter)
            self.assertNotIn("Original", chapter)

            opf = archive.read("OEBPS/content.opf").decode("utf-8")
            self.assertIn("Xical", opf)


if __name__ == "__main__":
    unittest.main()
