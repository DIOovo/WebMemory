const siteListEl = document.getElementById("siteList");
const siteStatusEl = document.getElementById("siteStatus");
const siteMapEl = document.getElementById("siteMap");
const mapMetaEl = document.getElementById("mapMeta");
const openRootEl = document.getElementById("openRoot");
const crawlFormEl = document.getElementById("crawlForm");
const crawlUrlEl = document.getElementById("crawlUrl");
const maxDepthEl = document.getElementById("maxDepth");
const maxPagesEl = document.getElementById("maxPages");
const refreshSitesEl = document.getElementById("refreshSites");

let activeTaskId = null;
let pollingTimer = null;

async function fetchJson(url, options) {
  const response = await fetch(url, { cache: "no-store", ...options });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }
  return response.json();
}

function formatDate(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString();
}

function setStatus(message) {
  siteStatusEl.textContent = message;
}

function renderEmpty(message) {
  siteListEl.innerHTML = "";
  const empty = document.createElement("div");
  empty.className = "empty";
  empty.textContent = message;
  siteListEl.append(empty);
}

function renderSites(sites) {
  siteListEl.innerHTML = "";
  if (!sites.length) {
    renderEmpty("No website crawls yet.");
    return;
  }

  for (const site of sites) {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "memory-card";
    card.dataset.id = String(site.id);
    card.classList.toggle("active", site.id === activeTaskId);

    const title = document.createElement("div");
    title.className = "memory-card-title";
    title.textContent = site.root_url;

    const status = document.createElement("div");
    status.className = "memory-card-url";
    status.textContent = `${site.status} · ${site.pages || 0} pages`;

    const time = document.createElement("div");
    time.className = "memory-card-time";
    time.textContent = formatDate(site.created_at);

    card.append(title, status, time);
    card.addEventListener("click", () => {
      activeTaskId = site.id;
      selectSite(site.id);
      void loadMap(site.id);
    });
    siteListEl.append(card);
  }
}

function selectSite(id) {
  for (const card of siteListEl.querySelectorAll(".memory-card")) {
    card.classList.toggle("active", Number(card.dataset.id) === id);
  }
}

async function loadSites() {
  const sites = await fetchJson("/api/sites");
  renderSites(sites);
  setStatus(sites.length ? `${sites.length} website crawl${sites.length === 1 ? "" : "s"}.` : "No website crawls yet.");
  if (activeTaskId === null && sites[0]) {
    activeTaskId = sites[0].id;
    selectSite(activeTaskId);
    await loadMap(activeTaskId);
  }
}

async function loadMap(taskId) {
  const [task, map] = await Promise.all([
    fetchJson(`/api/crawl/${taskId}`),
    fetchJson(`/api/crawl/${taskId}/map`),
  ]);

  openRootEl.href = map.root;
  openRootEl.style.visibility = "visible";
  mapMetaEl.textContent = `${map.root}\n${task.status} · ${task.pages || 0} saved pages · ${formatDate(task.updated_at)}`;
  renderMap(map.pages || []);

  if (task.status === "running") {
    schedulePoll(taskId);
  }
}

function renderMap(pages) {
  siteMapEl.innerHTML = "";
  if (!pages.length) {
    const empty = document.createElement("div");
    empty.className = "empty";
    empty.textContent = "No pages discovered yet.";
    siteMapEl.append(empty);
    return;
  }

  for (const page of pages) {
    const row = document.createElement("a");
    row.className = `site-map-row site-map-${page.status}`;
    row.href = page.page_id ? `/memory?id=${page.page_id}` : page.url;
    row.target = page.page_id ? "_self" : "_blank";
    row.rel = "noreferrer";
    row.style.setProperty("--depth", String(page.depth || 0));

    const title = document.createElement("span");
    title.className = "site-map-title";
    title.textContent = page.title || page.url;

    const meta = document.createElement("span");
    meta.className = "site-map-meta";
    meta.textContent = `depth ${page.depth} · ${page.status}`;

    row.append(title, meta);
    siteMapEl.append(row);
  }
}

function schedulePoll(taskId) {
  if (pollingTimer) {
    window.clearTimeout(pollingTimer);
  }
  pollingTimer = window.setTimeout(async () => {
    await loadSites();
    if (activeTaskId === taskId) {
      await loadMap(taskId);
    }
  }, 2500);
}

crawlFormEl.addEventListener("submit", async (event) => {
  event.preventDefault();
  setStatus("Starting crawl...");
  const payload = {
    url: crawlUrlEl.value.trim(),
    max_depth: Number(maxDepthEl.value || 2),
    max_pages: Number(maxPagesEl.value || 25),
  };

  try {
    const result = await fetchJson("/api/crawl", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    activeTaskId = result.task_id;
    setStatus(`Crawl ${result.task_id} started.`);
    await loadSites();
    await loadMap(result.task_id);
  } catch (error) {
    setStatus(error instanceof Error ? error.message : "Failed to start crawl.");
  }
});

refreshSitesEl.addEventListener("click", () => {
  void loadSites();
});

void loadSites().catch((error) => {
  setStatus(error instanceof Error ? error.message : "Failed to load sites.");
});
