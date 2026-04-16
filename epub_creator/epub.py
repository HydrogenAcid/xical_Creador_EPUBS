from __future__ import annotations

import html
import io
import zipfile
from uuid import uuid4

from .models import LANGUAGE_CONFIG, StudyBook, StudyChapter
from .utils import epub_timestamp


CSS = """
@page { margin: 26px 24px; }
body {
  font-family: "Palatino Linotype", Baskerville, Georgia, serif;
  color: #1e1a16;
  background: #f8f1e6;
  line-height: 1.45;
  margin: 0;
}
h1, h2, h3 {
  font-family: "Baskerville Old Face", "Palatino Linotype", Georgia, serif;
  font-weight: 700;
  letter-spacing: 0.02em;
}
.cover {
  min-height: 92vh;
  padding: 3.5rem 2rem;
  background:
    radial-gradient(circle at top, rgba(176, 53, 35, 0.22), transparent 38%),
    linear-gradient(180deg, #f5e6cf 0%, #ead3af 100%);
  border: 4px double #7d3f2f;
}
.cover-kicker {
  font-size: 0.9rem;
  text-transform: uppercase;
  letter-spacing: 0.3em;
  margin-bottom: 2rem;
  color: #7d3f2f;
}
.cover-title {
  font-size: 2.2rem;
  margin: 0 0 0.75rem;
}
.cover-subtitle {
  font-size: 1rem;
  max-width: 34rem;
  color: #40352d;
}
.cover-meta {
  margin-top: 2.5rem;
  padding-top: 1rem;
  border-top: 1px solid rgba(125, 63, 47, 0.35);
  font-size: 0.95rem;
}
.chapter-header {
  margin: 0 0 1.5rem;
  padding-bottom: 0.7rem;
  border-bottom: 2px solid #cdb79c;
}
.chapter-index {
  font-size: 0.82rem;
  text-transform: uppercase;
  letter-spacing: 0.2em;
  color: #7d3f2f;
}
.chapter-title {
  margin: 0.2rem 0 0;
  font-size: 1.8rem;
}
table.spread {
  width: 100%;
  border-collapse: collapse;
  table-layout: fixed;
}
table.spread td {
  vertical-align: top;
  padding: 0.9rem 0.85rem;
  border-bottom: 1px solid rgba(125, 63, 47, 0.2);
}
table.spread td.source {
  width: 52%;
  border-right: 1px solid rgba(125, 63, 47, 0.28);
}
table.spread td.support {
  width: 48%;
  background: rgba(255, 252, 247, 0.66);
}
.source-text p,
.support-text p {
  margin: 0 0 0.45rem;
}
.romanization {
  font-style: italic;
  color: #47372c;
}
.meaning {
  font-weight: 600;
}
.notes {
  color: #5f544a;
  font-size: 0.93rem;
}
nav ol {
  padding-left: 1.2rem;
}
nav li {
  margin: 0.45rem 0;
}
"""


CONTAINER_XML = """<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""


def build_epub(book: StudyBook) -> bytes:
    buffer = io.BytesIO()
    book_uuid = uuid4().hex
    modified = epub_timestamp()
    chapter_files = [f"text/chapter-{index:02d}.xhtml" for index, _ in enumerate(book.chapters, start=1)]

    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(
            zipfile.ZipInfo("mimetype"),
            data="application/epub+zip",
            compress_type=zipfile.ZIP_STORED,
        )
        archive.writestr("META-INF/container.xml", CONTAINER_XML)
        archive.writestr("OEBPS/styles/book.css", CSS)
        archive.writestr("OEBPS/nav.xhtml", render_nav(book))
        archive.writestr("OEBPS/text/cover.xhtml", render_cover(book))
        for index, chapter in enumerate(book.chapters, start=1):
            archive.writestr(f"OEBPS/{chapter_files[index - 1]}", render_chapter(book, chapter, index))
        archive.writestr("OEBPS/content.opf", render_content_opf(book, book_uuid, modified, chapter_files))

    return buffer.getvalue()


def render_content_opf(book: StudyBook, book_uuid: str, modified: str, chapter_files: list[str]) -> str:
    manifest_items = [
        '<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
        '<item id="css" href="styles/book.css" media-type="text/css"/>',
        '<item id="cover" href="text/cover.xhtml" media-type="application/xhtml+xml"/>',
    ]
    spine_items = ['<itemref idref="cover"/>']
    for index, chapter_file in enumerate(chapter_files, start=1):
        manifest_items.append(
            f'<item id="chapter{index}" href="{chapter_file}" media-type="application/xhtml+xml"/>'
        )
        spine_items.append(f'<itemref idref="chapter{index}"/>')

    return f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="book-id" xml:lang="{html.escape(book.opf_language)}">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="book-id">urn:uuid:{book_uuid}</dc:identifier>
    <dc:title>{html.escape(book.title)}</dc:title>
    <dc:language>{html.escape(book.opf_language)}</dc:language>
    <dc:creator>Xical</dc:creator>
    <dc:publisher>Xical</dc:publisher>
    <meta property="dcterms:modified">{modified}</meta>
  </metadata>
  <manifest>
    {"".join(manifest_items)}
  </manifest>
  <spine>
    {"".join(spine_items)}
  </spine>
</package>
"""


def render_nav(book: StudyBook) -> str:
    items = "".join(
        f'<li><a href="text/chapter-{index:02d}.xhtml">{html.escape(chapter.title)}</a></li>'
        for index, chapter in enumerate(book.chapters, start=1)
    )
    return f"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" lang="es">
  <head>
    <title>{html.escape(book.title)} - Indice</title>
    <link rel="stylesheet" type="text/css" href="styles/book.css"/>
  </head>
  <body>
    <nav epub:type="toc" xmlns:epub="http://www.idpf.org/2007/ops">
      <h1>Indice</h1>
      <ol>{items}</ol>
    </nav>
  </body>
</html>
"""


def render_cover(book: StudyBook) -> str:
    language_info = LANGUAGE_CONFIG[book.language]
    return f"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" lang="es">
  <head>
    <title>{html.escape(book.title)}</title>
    <link rel="stylesheet" type="text/css" href="../styles/book.css"/>
  </head>
  <body class="cover">
    <div class="cover-kicker">Xical</div>
    <h1 class="cover-title">{html.escape(book.title)}</h1>
    <p class="cover-subtitle">Conversor de estudio para {html.escape(language_info["label"])}</p>
    <div class="cover-meta">
      <p><strong>Idioma:</strong> {html.escape(language_info["label"])}</p>
      <p><strong>Capitulos:</strong> {len(book.chapters)}</p>
    </div>
  </body>
</html>
"""


def render_chapter(book: StudyBook, chapter: StudyChapter, index: int) -> str:
    rows = "".join(render_row(book, block) for block in chapter.blocks)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" lang="es">
  <head>
    <title>{html.escape(chapter.title)}</title>
    <link rel="stylesheet" type="text/css" href="../styles/book.css"/>
  </head>
  <body>
    <section class="chapter-header">
      <div class="chapter-index">Capitulo {index:02d}</div>
      <h1 class="chapter-title">{html.escape(chapter.title)}</h1>
    </section>
    <table class="spread">
      <tbody>
        {rows}
      </tbody>
    </table>
  </body>
</html>
"""


def render_row(book: StudyBook, block) -> str:
    source_html = wrap_paragraphs(block.source)
    support_parts = []
    if block.romanization:
        support_parts.append(f'<p class="romanization">{html.escape(block.romanization)}</p>')
    if block.meaning:
        support_parts.append(f'<p class="meaning">{html.escape(block.meaning)}</p>')
    if block.notes:
        support_parts.append(f'<p class="notes">{html.escape(block.notes)}</p>')
    support_html = "".join(support_parts) or "<p class=\"meaning\"></p>"
    return f"""
<tr>
  <td class="source">
    <div class="source-text">{source_html}</div>
  </td>
  <td class="support">
    <div class="support-text">{support_html}</div>
  </td>
</tr>
"""


def wrap_paragraphs(text: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return "<p></p>"
    return "".join(f"<p>{html.escape(line)}</p>" for line in lines)
