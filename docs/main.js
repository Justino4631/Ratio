const API = "https://ratio-udyi.onrender.com";
const KEY = "ratio-history";
const $ = id => document.getElementById(id);
let current = {};
let articles = [];

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function list(title, items, decorate) {
  const box = el("div");
  const ul = el("ul");
  [].concat(items || []).forEach(item => {
    const li = el("li", decorate ? "" : item);
    if (decorate) decorate(li, item);
    ul.append(li);
  });
  box.append(el("h4", title), ul);
  return box;
}

function score(label, value, reason) {
  const box = el("div", "", "score");
  const meter = el("meter");
  meter.min = 0; meter.max = 10; meter.value = value;
  meter.setAttribute("aria-label", label);
  box.append(el("strong", `${label}: ${value}/10`), meter, el("div", reason));
  return box;
}

function openArticle(i) {
  showTab("coverage");
  $("find").value = "";
  applyView();
  const card = $(`article-${i}`);
  card.querySelector("details").open = true;
  card.scrollIntoView({ block: "center" });
  card.focus({ preventScroll: true });
  card.classList.add("flash");
  setTimeout(() => card.classList.remove("flash"), 2000);
}

function evidence(li, item) {
  li.append(item.claim);
  [...new Set(item.sources)].map(n => n - 1).filter(i => articles[i]).forEach(i => {
    const btn = el("button", String(i + 1), "pointer");
    btn.type = "button";
    btn.setAttribute("aria-label", `Go to article ${i + 1}: ${articles[i].title || "Untitled"}`);
    btn.onclick = () => openArticle(i);
    li.append(btn);
  });
}

function renderArticles() {
  $("articleList").replaceChildren(...articles.map((a, i) => {
    const card = el("article", "", "card");
    card.id = `article-${i}`;
    card.tabIndex = -1;
    const safe = /^https?:\/\//i.test(a.url);
    let host = "";
    try { host = new URL(a.url).hostname.replace(/^www\./, ""); } catch {}
    const date = new Date(a.published);
    const meta = el("div", "", "meta");
    meta.append(el("span", String(i + 1), "num"), el("span", host));
    if (a.published && !isNaN(date)) meta.append(el("span", date.toLocaleDateString(undefined, { dateStyle: "medium" })));
    const more = el("details");
    more.append(el("summary", "Key points, facts and bias check"), list("Key points", a.key_points),
      list("Facts", a.facts), el("h4", "Bias check"), el("p", a.bias));
    card.append(meta, el("h3", a.title || "Untitled article"), el("p", a.tldr), score("Bias", a.bias_score, a.bias_reason), more);
    if (safe) {
      const link = el("a", "Read the original");
      link.href = a.url; link.target = "_blank"; link.rel = "noopener noreferrer";
      card.append(link);
    }
    return card;
  }));
  $("articles").hidden = false;
  applyView();
  showTab("coverage");
}

function loadHistory() {
  try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; }
}
function renderHistory(items = loadHistory()) {
  $("history").hidden = !items.length;
  $("historyList").replaceChildren(...items.map(item => {
    // Older history entries are plain strings
    const q = typeof item === "string" ? { text: item, depth: 5, category: "all" } : item;
    const b = el("button", `${q.text} (${q.depth}${q.category === "all" ? "" : ", " + q.category})`);
    b.type = "button";
    b.onclick = () => {
      $("textInput").value = q.text; $("category").value = q.category; $("depth").value = q.depth;
      $("depth").oninput(); $("refresh").checked = false; analyze(q);
    };
    return b;
  }));
}
function saveHistory(items) {
  try { localStorage.setItem(KEY, JSON.stringify(items)); } catch {}
  renderHistory(items);
}

function setStatus(message, state = "") {
  $("status").textContent = message;
  $("status").className = state;
}
function setBusy(busy) {
  document.querySelectorAll("button").forEach(b => b.disabled = busy);
}
async function post(path, body) {
  const res = await fetch(API + path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Request failed (${res.status})`);
  return data;
}

function renderDebate(data) {
  $("debateTitle").textContent = data.topic;
  $("sides").replaceChildren(...data.sides.map(s => {
    const card = el("article", "", "card side");
    card.append(el("h3", s.side), score("Argument strength", s.strength_score, s.strength_reason),
      list("Arguments", s.arguments), list("Evidence", s.evidence, evidence), list("Weak spots", s.flaws));
    return card;
  }));
  $("debate").hidden = false;
  showTab("debate");
}

async function breakdown() {
  $("retry").hidden = true;
  setStatus("Coverage is ready. Breaking down the debate…", "busy");
  try {
    renderDebate(await post("/breakdown", current));
    setStatus(`Analysis ready. ${articles.length} of ${current.depth} requested articles analyzed.`);
  } catch (err) {
    $("retry").textContent = "Retry debate breakdown";
    $("retry").hidden = false;
    setStatus(`Debate breakdown failed: ${err.message}`, "error");
  }
}

async function analyze(query) {
  if (!query.text) return;
  setBusy(true);
  ["debate", "articles", "jump", "retry"].forEach(id => $(id).hidden = true);
  setStatus("Reading coverage. Deeper searches take longer…", "busy");
  try {
    const data = await post("/process", { ...query, refresh: $("refresh").checked });
    current = query;
    articles = data.analyses;
    renderArticles();
    $("jump").hidden = false;
    $("refresh").checked = false;
    const same = h => (h.text || h).toLowerCase() === query.text.toLowerCase();
    saveHistory([query, ...loadHistory().filter(h => !same(h))].slice(0, 8));
    if (settings.auto) await breakdown();
    else {
      $("retry").textContent = "Break down debate";
      $("retry").hidden = false;
      setStatus("Coverage is ready.");
    }
  } catch (err) {
    setStatus(`${err.message}. Try again.`, "error");
  } finally { setBusy(false); }
}

function showFeatured(item) {
  articles = item.analyses;
  renderArticles();
  renderDebate(item.breakdown);
  $("jump").hidden = false;
  $("retry").hidden = true;
  setStatus(`Showing a saved analysis: ${item.question}`);
  $("debate").scrollIntoView();
}

async function loadFeatured(tries = 0) {
  try {
    const res = await fetch(`${API}/featured`);
    if (!res.ok) throw new Error();
    const { items, pending } = await res.json();
    $("featuredList").replaceChildren(...items.map(item => {
      const b = el("button", item.question);
      b.type = "button";
      b.append(el("small", `${item.analyses.length} articles · ${new Date(item.updated * 1000).toLocaleDateString()}`));
      b.onclick = () => showFeatured(item);
      return b;
    }));
    $("featuredNote").textContent = items.length ? "Ready to read now." : "Analyses are being prepared…";
    if (pending && tries < 10) setTimeout(() => loadFeatured(tries + 1), 20000);
  } catch {
    $("featuredNote").textContent = "Couldn't load featured analyses. Refresh to try again.";
  }
}

$("searchForm").onsubmit = e => { e.preventDefault(); analyze({ text: $("textInput").value.trim(), depth: Number($("depth").value), category: $("category").value }); };
$("depth").oninput = () => $("depthValue").textContent = `${$("depth").value} articles`;
$("retry").onclick = async () => { setBusy(true); await breakdown(); setBusy(false); };
$("clearHistory").onclick = () => saveHistory([]);
renderHistory();
loadFeatured();
fetch(`${API}/safety`)
  .then(r => $("server").textContent = r.ok ? "Server ready" : "Server error")
  .catch(() => $("server").textContent = "Server unreachable");

function showTab(name) {
  document.querySelector("main").dataset.tab = name;
  document.querySelectorAll("[data-tab]").forEach(b => b.tagName === "BUTTON" && b.setAttribute("aria-pressed", b.dataset.tab === name));
}
document.querySelectorAll("#jump button").forEach(b => b.onclick = () => showTab(b.dataset.tab));

function applyView() {
  const term = $("find").value.trim().toLowerCase();
  const mode = $("sort").value;
  const cards = [...$("articleList").children];
  cards.sort((a, b) => a.id.localeCompare(b.id, undefined, { numeric: true }));
  const rank = i => mode === "low" ? articles[i].bias_score : mode === "high" ? -articles[i].bias_score : mode === "new" ? -(Date.parse(articles[i].published) || 0) : i;
  const order = cards.map((_, i) => i).sort((a, b) => rank(a) - rank(b));
  order.forEach(i => $("articleList").append($(`article-${i}`)));
  cards.forEach(c => c.hidden = !c.textContent.toLowerCase().includes(term));
  $("noMatch").hidden = cards.some(c => !c.hidden);
}
$("find").oninput = $("sort").onchange = applyView;
$("expand").onclick = () => {
  const all = [...$("articleList").querySelectorAll("details")];
  const open = all.some(d => !d.open);
  all.forEach(d => d.open = open);
  $("expand").textContent = open ? "Collapse all" : "Expand all";
};

const DEFAULTS = { theme: "system", accent: "violet", size: "16px", category: "all", depth: 5, compact: false, auto: true };
let settings = { ...DEFAULTS };
try { Object.assign(settings, JSON.parse(localStorage.getItem("ratio-settings"))); } catch {}

function applySettings(resetSearch) {
  const root = document.documentElement;
  if (settings.theme === "system") delete root.dataset.theme;
  else root.dataset.theme = settings.theme;
  root.dataset.accent = settings.accent;
  root.style.fontSize = settings.size;
  document.body.classList.toggle("compact", settings.compact);
  if (resetSearch) {
    $("category").value = settings.category;
    $("depth").value = settings.depth;
    $("depth").oninput();
  }
}
$("defaultCategory").append(...[...$("category").options].map(o => o.cloneNode(true)));
document.querySelectorAll("[data-setting]").forEach(input => {
  const key = input.dataset.setting;
  const prop = input.type === "checkbox" ? "checked" : "value";
  input[prop] = settings[key];
  input.onchange = () => {
    settings[key] = key === "depth" ? Math.min(20, Math.max(5, Number(input.value) || 5)) : input[prop];
    input[prop] = settings[key];
    try { localStorage.setItem("ratio-settings", JSON.stringify(settings)); } catch {}
    applySettings(key === "depth" || key === "category");
  };
});
$("openSettings").onclick = () => $("settings").showModal();
$("wipe").onclick = () => { saveHistory([]); $("wipe").textContent = "History cleared"; };
document.addEventListener("keydown", e => {
  if (e.key === "/" && !/INPUT|SELECT/.test(document.activeElement.tagName) && !$("settings").open) {
    e.preventDefault();
    $("textInput").focus();
  }
});
applySettings(true);