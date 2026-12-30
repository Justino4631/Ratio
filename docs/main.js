const API = "https://ratio-udyi.onrender.com";
const KEY = "ratio-history";
const $ = id => document.getElementById(id);
const STOP = new Set("that this with from have has had will would their they them than then were been being about which while into over after also said says more most some such only other could should there what when where who".split(" "));
let topic = "";
let articles = [];

// textContent only, so article text can never run as HTML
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

// The API does not say which article backs a claim, so match by shared words and numbers
const words = text => new Set((String(text).toLowerCase().match(/[a-z]{4,}|\d[\d,.]*\d|\d/g) || []).filter(w => !STOP.has(w)));
function findSources(claim) {
  const linked = articles.map((a, i) => a.url && claim.includes(a.url) ? i : -1).filter(i => i >= 0);
  if (linked.length) return linked;
  const wanted = [...words(claim)];
  const weight = w => /\d/.test(w) ? 3 : 1;
  const total = wanted.reduce((sum, w) => sum + weight(w), 0);
  return articles.map((a, i) => {
    const have = words([a.title, a.tldr, a.key_points, a.facts].flat().join(" "));
    const hit = wanted.reduce((sum, w) => sum + (have.has(w) ? weight(w) : 0), 0);
    return { i, score: total ? hit / total : 0 };
  }).filter(m => m.score >= 0.35).sort((a, b) => b.score - a.score).slice(0, 2).map(m => m.i);
}

function openArticle(i) {
  const card = $(`article-${i}`);
  card.querySelector("details").open = true;
  card.scrollIntoView({ block: "center" });
  card.focus({ preventScroll: true });
  card.classList.add("flash");
  setTimeout(() => card.classList.remove("flash"), 2000);
}

function evidence(li, claim) {
  li.append(claim.replace(/\(?\[?(source:\s*)?https?:\/\/[^\s)\]]+\]?\)?/gi, "").trim());
  const found = findSources(claim);
  if (!found.length) li.append(el("span", " (no clear source match)", "unmatched"));
  found.forEach(i => {
    const b = el("button", String(i + 1), "pointer");
    b.type = "button";
    b.setAttribute("aria-label", `Go to article ${i + 1}: ${articles[i].title || "Untitled"}`);
    b.title = articles[i].title || "";
    b.onclick = () => openArticle(i);
    li.append(b);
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
    card.append(meta, el("h3", a.title || "Untitled article"), el("p", a.tldr), more);
    if (safe) {
      const link = el("a", "Read the original");
      link.href = a.url; link.target = "_blank"; link.rel = "noopener noreferrer";
      card.append(link);
    }
    return card;
  }));
  $("articles").hidden = false;
}

function loadHistory() {
  try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; }
}
function renderHistory(items = loadHistory()) {
  $("history").hidden = !items.length;
  $("historyList").replaceChildren(...items.map(t => {
    const b = el("button", t);
    b.type = "button";
    b.onclick = () => { $("textInput").value = t; $("refresh").checked = false; analyze(t); };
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

async function breakdown() {
  $("retry").hidden = true;
  setStatus("Coverage is ready. Breaking down the debate…", "busy");
  try {
    const data = await post("/breakdown", { text: topic });
    $("debateTitle").textContent = data.topic;
    $("sides").replaceChildren(...data.sides.map(s => {
      const card = el("article", "", "card side");
      card.append(el("h3", s.side), list("Arguments", s.arguments), list("Evidence", s.evidence, evidence), list("Weak spots", s.flaws));
      return card;
    }));
    $("debate").hidden = false;
    setStatus("Analysis ready.");
  } catch (err) {
    $("retry").hidden = false;
    setStatus(`Debate breakdown failed: ${err.message}`, "error");
  }
}

async function analyze(text) {
  if (!text) return;
  setBusy(true);
  ["debate", "articles", "jump", "retry"].forEach(id => $(id).hidden = true);
  setStatus("Reading coverage. A new topic can take a minute…", "busy");
  try {
    const data = await post("/process", { text, refresh: $("refresh").checked });
    topic = text;
    articles = data.analyses;
    renderArticles();
    $("jump").hidden = false;
    $("refresh").checked = false;
    saveHistory([text, ...loadHistory().filter(t => t.toLowerCase() !== text.toLowerCase())].slice(0, 8));
    await breakdown();
  } catch (err) {
    setStatus(`${err.message}. Try again.`, "error");
  } finally { setBusy(false); }
}

$("searchForm").onsubmit = e => { e.preventDefault(); analyze($("textInput").value.trim()); };
$("retry").onclick = async () => { setBusy(true); await breakdown(); setBusy(false); };
$("clearHistory").onclick = () => saveHistory([]);
renderHistory();
fetch(`${API}/safety`)
  .then(r => $("server").textContent = r.ok ? "Server ready" : "Server error")
  .catch(() => $("server").textContent = "Server unreachable");