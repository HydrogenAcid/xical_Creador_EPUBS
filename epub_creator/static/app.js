const form = document.getElementById("generator-form");
const statusNode = document.getElementById("status");
const booksNode = document.getElementById("books");

function setStatus(message, isError = false) {
  statusNode.textContent = message;
  statusNode.style.color = isError ? "#8a2f22" : "";
}

async function refreshBooks() {
  const response = await fetch("/api/books");
  const books = await response.json();

  if (!Array.isArray(books) || books.length === 0) {
    booksNode.innerHTML = '<p class="empty">Aun no hay libros guardados.</p>';
    return;
  }

  booksNode.innerHTML = books
    .map(
      (book) => `
        <article class="library-card">
          <h3>${book.title}</h3>
          <p>${book.language_label} - ${book.chapters} capitulo(s)</p>
          <div class="library-meta">
            <span class="pill">${book.id}</span>
            <span class="pill">Actualizado ${new Date(book.updated_at).toLocaleString()}</span>
          </div>
        </article>
      `
    )
    .join("");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = form.querySelector("button[type='submit']");
  button.disabled = true;
  setStatus("Generando tu EPUB...");

  const data = new FormData(form);
  const payload = {
    language: data.get("language"),
    book_title: data.get("book_title"),
    book_id: data.get("book_id"),
    chapter_title: data.get("chapter_title"),
    source_text: data.get("source_text"),
    manual_support: data.get("manual_support"),
    persist: data.get("persist") === "on",
  };

  try {
    const response = await fetch("/api/books/export", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.error || "No se pudo generar el EPUB.");
    }

    const blob = await response.blob();
    const disposition = response.headers.get("Content-Disposition") || "";
    const filenameMatch = disposition.match(/filename="([^"]+)"/);
    const filename = filenameMatch ? filenameMatch[1] : "libro.epub";
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(url);

    setStatus("EPUB generado. Si activaste guardar, tambien ya se anadio a tu biblioteca.");
    await refreshBooks();
  } catch (error) {
    setStatus(error.message, true);
  } finally {
    button.disabled = false;
  }
});

document.querySelectorAll("[data-open-dialog]").forEach((button) => {
  button.addEventListener("click", () => {
    const dialog = document.getElementById(button.dataset.openDialog);
    if (dialog) {
      dialog.showModal();
    }
  });
});

document.querySelectorAll("[data-close-dialog]").forEach((button) => {
  button.addEventListener("click", () => {
    const dialog = document.getElementById(button.dataset.closeDialog);
    if (dialog) {
      dialog.close();
    }
  });
});

document.querySelectorAll("dialog").forEach((dialog) => {
  dialog.addEventListener("click", (event) => {
    const rect = dialog.getBoundingClientRect();
    const isInside =
      rect.top <= event.clientY &&
      event.clientY <= rect.top + rect.height &&
      rect.left <= event.clientX &&
      event.clientX <= rect.left + rect.width;
    if (!isInside) {
      dialog.close();
    }
  });
});

refreshBooks().catch(() => {
  setStatus("La interfaz cargo, pero no pude leer la biblioteca todavia.", true);
});
