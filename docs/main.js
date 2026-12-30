const API = "https://ratio-udyi.onrender.com";
const KEY = "ratio-history";
const $ = id => document.getElementById(id);
let topic = "";

function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function list(title, items) {
  const box = el("div");
  const ul = el("ul");
  [].concat(items || []).forEach(i => ul.append(el("li", i)));
  box.append(el("h4", title), ul);
  return box;
}

function loadHistory() {
  try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; }
}
function saveHistory(items) {
  try { localStorage.setItem(KEY, JSON.stringify(items)); } catch {}
  renderHistory(items);
}
function renderHistory(items = loadHistory()) {
  $("history").hidden = !items.length;
  $("historyList").replaceChildren(...items.map(t => {
    const b = el("button", t, "chip");
    b.type = "button";
    b.onclick = () => { $("textInput").value = t; $("refresh").checked = false; analyze(t); };
    return b;
  }));
}

function setStatus(message, isError = false) {
  $("status").textContent = message;
  $("status").className = isError ? "error" : "";
}
function setBusy(busy) {
  document.querySelectorAll("button").forEach(b => b.disabled = busy);
}
async function post(path, body) {
  const res = await fetch(API + path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body)
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : `Request failed (${res.status})`);
  return data;
}

async function analyze(text) {
  if (!text) return;
  setBusy(true);
  $("articles").hidden = $("debate").hidden = true;
  setStatus("Reading coverage. A new topic can take a minute.");
  try {
    const data = await post("/process", { text, refresh: $("refresh").checked });
    topic = text;
    renderArticles(data.analyses);
    saveHistory([text, ...loadHistory().filter(t => t.toLowerCase() !== text.toLowerCase())].slice(0, 8));
    setStatus(data.cached ? "Loaded saved results. No credits used." : "Fresh analysis ready.");
    $("refresh").checked = false;
  } catch (err) {
    setStatus(`${err.message}. Try again.`, true);
  } finally { setBusy(false); }
}

function renderArticles(articles) {
  $("articleList").replaceChildren(...articles.map(a => {
    const d = el("details");
    d.append(el("summary", a.title || "Untitled article"), el("p", a.tldr),
      list("Key points", a.key_points), list("Facts", a.facts), el("h4", "Bias check"), el("p", a.bias));
    if (/^https?:\/\//i.test(a.url)) {
      const link = el("a", "Read the source");
      link.href = a.url; link.target = "_blank"; link.rel = "noopener noreferrer";
      d.append(link);
    }
    return d;
  }));
  $("articles").hidden = false;
}

async function breakdown() {
  setBusy(true);
  setStatus("Breaking down the debate.");
  try {
    const data = await post("/breakdown", { text: topic });
    const grid = el("div", "", "sides");
    data.sides.forEach(s => {
      const card = el("article", "", "side");
      card.append(el("h3", s.side), list("Arguments", s.arguments), list("Evidence", s.evidence), list("Weak spots", s.flaws));
      grid.append(card);
    });
    $("debate").replaceChildren(el("h2", data.topic), grid);
    $("debate").hidden = false;
    setStatus("Breakdown ready.");
  } catch (err) {
    setStatus(`${err.message}. Try again.`, true);
  } finally { setBusy(false); }
}

$("searchForm").onsubmit = e => { e.preventDefault(); analyze($("textInput").value.trim()); };
$("dbButton").onclick = breakdown;
$("clearHistory").onclick = () => saveHistory([]);
renderHistory();

fetch(`${API}/safety`)
  .then(r => $("server").textContent = r.ok ? "Server ready." : "Server error.")
  .catch(() => $("server").textContent = "Server unreachable.");