const $ = (id) => document.getElementById(id);

function setStatus(id, message, kind = "") {
  const el = $(id);
  el.textContent = message;
  el.className = `status ${kind}`;
}

async function api(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
}

async function loadDocuments() {
  try {
    const data = await api("/documents");
    const docs = data.documents;
    $("stats").textContent = `${docs.length} document(s) in your library`;
    const container = $("documents");
    container.replaceChildren();
    if (!docs.length) {
      container.innerHTML = '<p class="empty">No documents yet. Upload your first research PDF above.</p>';
      return;
    }
    docs.forEach((doc) => {
      const item = document.createElement("div");
      item.className = "document-item";
      const info = document.createElement("div");
      const name = document.createElement("div");
      name.className = "doc-name";
      name.textContent = doc.filename;
      const meta = document.createElement("div");
      meta.className = "doc-meta";
      meta.textContent = `${doc.page_count} pages · ${doc.chunk_count} passages · ${doc.extracted_characters.toLocaleString()} characters`;
      info.append(name, meta);
      const remove = document.createElement("button");
      remove.className = "delete-button";
      remove.textContent = "Remove";
      remove.type = "button";
      remove.addEventListener("click", async () => {
        if (!confirm(`Remove "${doc.filename}" from your library?`)) return;
        try {
          await api(`/documents/${doc.id}`, {method: "DELETE"});
          await loadDocuments();
        } catch (error) {
          alert(error.message);
        }
      });
      item.append(info, remove);
      container.append(item);
    });
  } catch (error) {
    $("stats").textContent = `Could not load library: ${error.message}`;
  }
}

$("pdf-file").addEventListener("change", (event) => {
  $("file-name").textContent = event.target.files[0]?.name || "or drag and drop it here";
});

$("upload-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const file = $("pdf-file").files[0];
  if (!file) return setStatus("upload-status", "Choose a PDF first.", "error");
  const button = $("upload-button");
  button.disabled = true;
  button.textContent = "Uploading and indexing…";
  setStatus("upload-status", "Uploading PDF and extracting text…");
  try {
    const form = new FormData();
    form.append("file", file);
    const result = await api("/documents", {method: "POST", body: form});
    setStatus("upload-status",
      result.duplicate ? "This exact PDF is already in your library." :
      `Indexed ${result.filename}: ${result.page_count} page(s), ${result.chunks_added} passages.`,
      "success");
    $("upload-form").reset();
    $("file-name").textContent = "or drag and drop it here";
    await loadDocuments();
  } catch (error) {
    setStatus("upload-status", error.message, "error");
  } finally {
    button.disabled = false;
    button.textContent = "Upload and index PDF";
  }
});

$("question-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = $("question").value.trim();
  if (question.length < 3) return;
  const button = $("ask-button");
  button.disabled = true;
  button.textContent = "Searching…";
  $("answer").replaceChildren();
  setStatus("question-status", "Searching indexed passages…");
  try {
    const result = await api("/ask", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({question, top_k: Number($("top-k").value)})
    });
    const notice = document.createElement("div");
    notice.className = "notice";
    notice.textContent = result.note || result.method;
    $("answer").append(notice);
    const answer = document.createElement("article");
    answer.className = "answer-card";
    const heading = document.createElement("h3");
    heading.textContent = "Best matching passage";
    const body = document.createElement("p");
    body.textContent = result.answer;
    answer.append(heading, body);
    $("answer").append(answer);
    if (result.sources.length) {
      const sourceHeading = document.createElement("h3");
      sourceHeading.textContent = "Sources";
      sourceHeading.style.margin = "18px 0 8px";
      $("answer").append(sourceHeading);
      result.sources.forEach((source) => {
        const card = document.createElement("div");
        card.className = "answer-card";
        const label = document.createElement("div");
        label.className = "source";
        label.textContent = `${source.filename} · page ${source.page} · relevance ${source.score}`;
        card.append(label);
        $("answer").append(card);
      });
    }
    setStatus("question-status", "Search complete.", "success");
  } catch (error) {
    setStatus("question-status", error.message, "error");
  } finally {
    button.disabled = false;
    button.textContent = "Find answers";
  }
});

$("refresh-button").addEventListener("click", loadDocuments);
loadDocuments();
