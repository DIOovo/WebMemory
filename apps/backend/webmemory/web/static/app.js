const listEl = document.getElementById("memoryList");
const viewerEl = document.getElementById("markdownViewer");
const metaEl = document.getElementById("detailMeta");
const openSourceEl = document.getElementById("openSource");
const learningNotesEl = document.getElementById("learningNotes");
const versionListEl = document.getElementById("versionList");
const diffViewEl = document.getElementById("diffView");
const refreshEl = document.getElementById("refresh");
const searchFormEl = document.getElementById("searchForm");
const searchInputEl = document.getElementById("searchInput");
const clearSearchEl = document.getElementById("clearSearch");
const listStatusEl = document.getElementById("listStatus");

let activeId = null;

async function fetchJson(url) {
  const response = await fetch(url, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }
  return response.json();
}

function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString();
}

function setListStatus(message) {
  listStatusEl.textContent = message;
}

function setEmpty(message) {
  listEl.innerHTML = "";
  const empty = document.createElement("div");
  empty.className = "empty";
  empty.textContent = message;
  listEl.append(empty);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderSnippet(value) {
  return escapeHtml(value || "No snippet.")
    .replaceAll("[", "<mark>")
    .replaceAll("]", "</mark>");
}

function renderMemories(memories, { mode = "list", query = "" } = {}) {
  listEl.innerHTML = "";
  if (!memories.length) {
    setEmpty(mode === "search" ? `No results for "${query}".` : "No page memories yet. Use the Chrome extension to save a page.");
    return;
  }

  for (const memory of memories) {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "memory-card";
    card.dataset.id = String(memory.id);
    if (memory.id === activeId) {
      card.classList.add("active");
    }

    const title = document.createElement("div");
    title.className = "memory-card-title";
    title.textContent = memory.title;

    const url = document.createElement("div");
    url.className = "memory-card-url";
    url.textContent = `${memory.domain} · ${memory.url}`;

    const time = document.createElement("div");
    time.className = "memory-card-time";
    time.textContent = formatDate(memory.created_at);

    const tags = document.createElement("div");
    tags.className = "memory-card-tags";
    for (const tagText of memory.tags || []) {
      const tag = document.createElement("span");
      tag.textContent = tagText;
      tags.append(tag);
    }

    const summary = document.createElement("div");
    summary.className = `memory-card-summary${mode === "search" ? " memory-card-snippet" : ""}`;
    if (mode === "search") {
      summary.innerHTML = renderSnippet(memory.snippet);
    } else {
      summary.textContent = memory.summary || "No summary.";
    }

    card.append(title, url, time);
    if ((memory.tags || []).length) {
      card.append(tags);
    }
    card.append(summary);
    card.addEventListener("click", () => {
      activeId = memory.id;
      selectCard(memory.id);
      void loadDetail(memory.id);
    });

    listEl.append(card);
  }
}

function selectCard(id) {
  for (const card of listEl.querySelectorAll(".memory-card")) {
    card.classList.toggle("active", Number(card.dataset.id) === id);
  }
}

async function loadMemories() {
  try {
    setListStatus("Showing recent saved page memories.");
    const memories = await fetchJson("/api/memories");
    renderMemories(memories);
    const params = new URLSearchParams(window.location.search);
    const requested = Number(params.get("id"));
    const first = memories.find((item) => item.id === requested) || memories[0];
    if (first && activeId === null) {
      activeId = first.id;
      selectCard(first.id);
      await loadDetail(first.id);
    }
  } catch (error) {
    listEl.innerHTML = "";
    const node = document.createElement("div");
    node.className = "error";
    node.textContent = error instanceof Error ? error.message : "Failed to load memories.";
    listEl.append(node);
  }
}

async function searchMemories(query) {
  const clean = query.trim();
  if (!clean) {
    activeId = null;
    await loadMemories();
    return;
  }

  try {
    setListStatus(`Searching for "${clean}"...`);
    const results = await fetchJson(`/api/search?q=${encodeURIComponent(clean)}`);
    renderMemories(results, { mode: "search", query: clean });
    setListStatus(results.length ? `${results.length} result${results.length === 1 ? "" : "s"} for "${clean}".` : `No results for "${clean}".`);
    if (results.length) {
      activeId = results[0].id;
      selectCard(activeId);
      await loadDetail(activeId);
    }
  } catch (error) {
    listEl.innerHTML = "";
    const node = document.createElement("div");
    node.className = "error";
    node.textContent = error instanceof Error ? error.message : "Search failed.";
    listEl.append(node);
  }
}

async function loadDetail(id) {
  viewerEl.textContent = "Loading...";
  metaEl.textContent = "";
  learningNotesEl.textContent = "";
  versionListEl.textContent = "";
  diffViewEl.textContent = "";
  openSourceEl.style.visibility = "hidden";

  try {
    const memory = await fetchJson(`/api/memories/${id}`);
    viewerEl.textContent = memory.markdown || "";
    const tags = (memory.tags || []).join(", ");
    metaEl.textContent = `${memory.title} · ${memory.domain} · ${formatDate(memory.created_at)}${tags ? ` · ${tags}` : ""}\n${memory.summary || ""}`;
    renderLearningNotes(memory);
    openSourceEl.href = memory.url;
    openSourceEl.style.visibility = "visible";
    await Promise.all([loadVersions(id), loadLatestDiff(id)]);
    const url = new URL(window.location.href);
    url.searchParams.set("id", String(id));
    window.history.replaceState({}, "", url);
  } catch (error) {
    viewerEl.textContent = "";
    metaEl.textContent = error instanceof Error ? error.message : "Failed to load memory.";
  }
}

function renderLearningNotes(memory) {
  learningNotesEl.innerHTML = "";
  learningNotesEl.append(
    learningCard("Summary", memory.summary || "No summary."),
    learningCard("Concepts", memory.concepts || []),
    learningCard("Learning Points", memory.learning_points || []),
    learningCard("Questions", memory.questions || [])
  );
}

function learningCard(title, value) {
  const card = document.createElement("section");
  card.className = "learning-card";
  const label = document.createElement("strong");
  label.textContent = title;
  card.append(label);

  if (Array.isArray(value)) {
    if (!value.length) {
      const empty = document.createElement("p");
      empty.textContent = "None.";
      card.append(empty);
      return card;
    }
    const list = document.createElement("ul");
    for (const item of value) {
      const li = document.createElement("li");
      li.textContent = item;
      list.append(li);
    }
    card.append(list);
    return card;
  }

  const text = document.createElement("p");
  text.textContent = value;
  card.append(text);
  return card;
}

async function loadVersions(id) {
  try {
    const versions = await fetchJson(`/api/memories/${id}/versions`);
    versionListEl.innerHTML = "";
    if (!versions.length) {
      versionListEl.textContent = "No versions.";
      return;
    }
    for (const version of versions) {
      const pill = document.createElement("span");
      pill.className = "version-pill";
      pill.textContent = `Version ${version.version} · ${formatDate(version.created_at)}`;
      versionListEl.append(pill);
    }
  } catch {
    versionListEl.textContent = "Failed to load versions.";
  }
}

async function loadLatestDiff(id) {
  try {
    const diff = await fetchJson(`/api/memories/${id}/diff/latest`);
    diffViewEl.innerHTML = "";
    if (!diff) {
      diffViewEl.textContent = "No changes yet.";
      return;
    }
    const summary = document.createElement("div");
    summary.textContent = diff.changed_summary || "Latest change";
    diffViewEl.append(summary);
    if (diff.added_text) {
      diffViewEl.append(diffBlock("Added", diff.added_text));
    }
    if (diff.removed_text) {
      diffViewEl.append(diffBlock("Removed", diff.removed_text));
    }
  } catch {
    diffViewEl.textContent = "Failed to load changes.";
  }
}

function diffBlock(title, text) {
  const block = document.createElement("div");
  block.className = "diff-block";
  const label = document.createElement("strong");
  const body = document.createElement("pre");
  label.textContent = title;
  body.textContent = text;
  block.append(label, body);
  return block;
}

refreshEl.addEventListener("click", () => {
  activeId = null;
  searchInputEl.value = "";
  void loadMemories();
});

searchFormEl.addEventListener("submit", (event) => {
  event.preventDefault();
  void searchMemories(searchInputEl.value);
});

clearSearchEl.addEventListener("click", () => {
  activeId = null;
  searchInputEl.value = "";
  void loadMemories();
});

void loadMemories();
