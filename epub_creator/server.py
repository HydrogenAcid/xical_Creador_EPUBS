from __future__ import annotations

import json
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .annotators import AnnotatorOptions, ManualAnnotator
from .epub import build_epub
from .models import LANGUAGE_CONFIG, StudyBook, StudyChapter
from .storage import BookStore
from .utils import slugify, utc_now_iso


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR.parent / "data" / "books"


@dataclass(slots=True)
class Application:
    store: BookStore

    def list_books_payload(self) -> list[dict[str, object]]:
        return [
            {
                "id": book.id,
                "title": book.title,
                "language": book.language,
                "language_label": book.language_label,
                "chapters": len(book.chapters),
                "updated_at": book.updated_at,
            }
            for book in self.store.list_books()
        ]

    def export_book(self, payload: dict[str, object]) -> tuple[str, bytes]:
        language = str(payload.get("language", "mandarin")).strip().lower()
        if language not in LANGUAGE_CONFIG:
            raise ValueError("El idioma debe ser mandarin, french o german.")

        source_text = str(payload.get("source_text", "")).strip()
        if not source_text:
            raise ValueError("Necesito un texto para generar el EPUB.")

        chapter_title = str(payload.get("chapter_title", "")).strip() or "Nuevo texto"
        book_title = str(payload.get("book_title", "")).strip() or f"Libro de {LANGUAGE_CONFIG[language]['label']}"
        requested_id = str(payload.get("book_id", "")).strip()
        book_id = slugify(requested_id or book_title, fallback=f"{language}-estudio")
        persist = bool(payload.get("persist", True))

        options = AnnotatorOptions(
            language=language,
            mode="manual",
            manual_support=str(payload.get("manual_support", "")),
        )

        annotator = ManualAnnotator()
        blocks = annotator.annotate(source_text, options)

        existing = self.store.load(book_id) if persist else None
        if existing and existing.language != language:
            raise ValueError("Ese libro ya existe con otro idioma. Usa otro identificador.")

        chapter = StudyChapter(
            id=f"{slugify(chapter_title, fallback='capitulo')}-{utc_now_iso().replace(':', '-')}",
            title=chapter_title,
            source_text=source_text,
            blocks=blocks,
        )

        if existing:
            book = existing
            if book_title:
                book.title = book_title
            book.chapters.append(chapter)
        else:
            book = StudyBook(
                id=book_id,
                title=book_title,
                language=language,
                chapters=[chapter],
            )

        if persist:
            self.store.save(book)

        filename = f"{slugify(book.title, fallback=book.id)}.epub"
        return filename, build_epub(book)


def make_handler(app: Application):
    class RequestHandler(BaseHTTPRequestHandler):
        server_version = "Xical/0.1"

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/":
                self._serve_static("index.html", "text/html; charset=utf-8")
                return
            if parsed.path == "/static/app.css":
                self._serve_static("app.css", "text/css; charset=utf-8")
                return
            if parsed.path == "/static/app.js":
                self._serve_static("app.js", "application/javascript; charset=utf-8")
                return
            if parsed.path == "/api/health":
                self._send_json({"status": "ok"})
                return
            if parsed.path == "/api/books":
                self._send_json(app.list_books_payload())
                return
            if parsed.path == "/favicon.ico":
                self.send_response(HTTPStatus.NO_CONTENT)
                self.end_headers()
                return
            self._send_json({"error": "Ruta no encontrada."}, status=HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path != "/api/books/export":
                self._send_json({"error": "Ruta no encontrada."}, status=HTTPStatus.NOT_FOUND)
                return

            try:
                payload = self._read_json()
                filename, epub_bytes = app.export_book(payload)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=HTTPStatus.BAD_REQUEST)
                return
            except json.JSONDecodeError:
                self._send_json({"error": "El cuerpo debe ser JSON valido."}, status=HTTPStatus.BAD_REQUEST)
                return
            except Exception as exc:  # pragma: no cover - safety net for the local server
                self._send_json({"error": f"Fallo inesperado: {exc}"}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
                return

            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/epub+zip")
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.send_header("Content-Length", str(len(epub_bytes)))
            self.end_headers()
            self.wfile.write(epub_bytes)

        def _read_json(self) -> dict[str, object]:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length).decode("utf-8")
            return json.loads(raw_body)

        def _serve_static(self, filename: str, content_type: str) -> None:
            path = STATIC_DIR / filename
            if not path.exists():
                self._send_json({"error": "Recurso estatico no encontrado."}, status=HTTPStatus.NOT_FOUND)
                return
            payload = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def _send_json(self, payload: object, status: HTTPStatus = HTTPStatus.OK) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args) -> None:  # noqa: A003
            return

    return RequestHandler


def run_server(host: str = "127.0.0.1", port: int = 8000) -> None:
    app = Application(store=BookStore(DATA_DIR))
    server = ThreadingHTTPServer((host, port), make_handler(app))
    print(f"Xical escuchando en http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
