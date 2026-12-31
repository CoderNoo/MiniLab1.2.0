"use strict";
const $ = id => document.getElementById(id);
const token = location.hash.slice(1) || sessionStorage.getItem("jeton") || "";
try { sessionStorage.setItem("jeton", token); } catch (e) {}

const windowId = Math.random().toString(36).slice(2) + Date.now().toString(36);
const windowErrors = [];
addEventListener("error", e => { windowErrors.push(`${e.message} (ligne ${e.lineno})`); surprise();
  if (e.filename) api("jserror", {genre: e.error && e.error.name || "Erreur", fichier: e.filename, ligne: e.lineno}).catch(() => {}); });
addEventListener("unhandledrejection", e => { windowErrors.push(String(e.reason && e.reason.message || e.reason)); surprise(); });
/* Filet de sécurité : un problème imprévu de l'interface ne passe jamais en silence, et le travail reste intact. */
let lastSurprise = 0;
function surprise() {
  if (Date.now() - lastSurprise < 15000 || typeof toast !== "function") return;
  lastSurprise = Date.now();
  try { toast("⚠", "Un élément de l'interface a rencontré un problème imprévu. Votre travail est conservé ; si cela se reproduit, rechargez la fenêtre."); } catch (e) {}
}
async function api(name, data = {}) {
  let r;
  try {
    r = await fetch("/api/" + name, {method: "POST", headers: {"X-Jeton": token, "X-Fenetre": windowId}, body: JSON.stringify(data)});
  } catch (e) {
    throw new Error("Le moteur de MiniLab ne répond pas. Fermez cette fenêtre puis relancez MiniLab avec son icône.");
  }
  if (!r.ok) throw new Error("Accès refusé : relancez MiniLab avec son icône.");
  const j = await r.json();
  if (j.stale) { superseded(); throw new Error("MiniLab est ouvert dans une autre fenêtre."); }
  if (j.error) throw new Error(j.error);
  return j;
}
const el = (tag, props = {}, ...kids) => {
  const e = Object.assign(document.createElement(tag), props); e.append(...kids);
  /* un élément cliquable qui n'est pas un bouton reste utilisable au clavier et lisible par un lecteur d'écran */
  if (props.onclick && !/^(button|a|input|select|textarea|summary)$/i.test(tag)) { e.setAttribute("role", "button"); e.tabIndex = 0; }
  return e;
};
document.addEventListener("keydown", ev => {
  if ((ev.key === "Enter" || ev.key === " ") && ev.target.getAttribute && ev.target.getAttribute("role") === "button" && !/^(BUTTON|A|INPUT|TEXTAREA|SELECT)$/.test(ev.target.tagName)) { ev.preventDefault(); ev.target.click(); }
});
const IND = () => " ".repeat([2, 3, 4, 8].includes(settings.tabulation) ? settings.tabulation : 4);
const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

let functions = {}, keywords = [], history = [], histPos = 0, variables = [], folder = "";
let busy = false, awaiting = false, since = 0;
let isWindows = false, changes = [];
let settings = {}, version = "", dataFolder = "", places = [], lineHeight = 20;

/* ---------------------------------------------------------------- coloration */
const TOKEN = /(%.*|#.*)|(\.\.\..*)|("(?:[^"\n]|"")*"?)|('(?:[^'\n]|'')*'?)|([A-Za-z_À-ÿ][\wÀ-ÿ]*)|((?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?[ij]?)/g;
const SECTION = /^\s*%%(\s|$)/;
let marks = new Map(), liveLines = new Set();
let lastKey = 0;      // dernière frappe : tant qu'on tape, les remarques de vérification restent discrètes
function highlight(code, withMarks = true) {
  if (!withMarks) marks = new Map();
  let block = false;
  const userVars = new Set(variables.map(v => v.name));
  for (const m of code.matchAll(/^\s*([A-Za-z_]\w*)\s*=(?!=)/gm)) userVars.add(m[1]);
  return code.split("\n").map((line, index) => {
    const mark = marks.get(index + 1);
    const wrap = html => mark ? `<span class="${mark === "error" ? "le" : "lw"}${liveLines.has(index + 1) ? " live" : ""}">${html || " "}</span>` : html;
    const t = line.trim();
    if (t === "%{") block = true;
    if (block) { if (t === "%}") block = false; return wrap(`<span class="c">${esc(line)}</span>`); }
    if (SECTION.test(line)) return wrap(`<span class="sec">${esc(line)}</span>`);
    let out = "", last = 0, m;
    TOKEN.lastIndex = 0;
    while ((m = TOKEN.exec(line))) {
      let cls = "", text = m[0];
      if (m[4] && m.index > 0 && /[\w\)\]\}\.']/.test(line[m.index - 1])) {   // apostrophe = transposée
        TOKEN.lastIndex = m.index + 1;
        continue;
      }
      if (m[1] || m[2]) cls = "c";
      else if (m[3] || m[4]) cls = "s";
      else if (m[6]) cls = "n";
      else if (keywords.includes(text)) cls = "k";
      else if (Object.hasOwn(functions, text) && !userVars.has(text)) cls = "f";
      out += esc(line.slice(last, m.index)) + (cls ? `<span class="${cls}">${esc(text)}</span>` : esc(text));
      last = m.index + text.length;
    }
    return wrap(out + esc(line.slice(last)));
  }).join("\n");
}

/* ---------------------------------------------------------------- éditeur et onglets */
const src = $("src");
let docs = [], cur = 0, untitled = 1, recent = [];
const doc = () => docs[cur];
const base = p => p.split(/[\\/]/).pop();
const join = (d, f) => d.replace(/[\\/]$/, "") + (d.includes("\\") ? "\\" : "/") + f;

function newDoc(path = null, content = "") {
  const name = path ? base(path) : `sans_titre${untitled++}.m`;
  docs.push({path, name, content, saved: content});
  show(docs.length - 1);
}
function show(i) {
  revealEditor();
  if (docs[cur] && cur !== i) Object.assign(docs[cur], {cursor: src.selectionStart, scroll: src.scrollTop});
  cur = i;
  src.value = doc().content;
  src.setSelectionRange(doc().cursor || 0, doc().cursor || 0);
  src.scrollTop = doc().scroll || 0; src.scrollLeft = 0;
  render(); tabs(); src.focus(); scheduleCheck(50); saveTabs();
}
function tabs() {
  $("tabs").replaceChildren(...docs.map((d, i) => {
    const x = el("span", {textContent: "✕", title: "Fermer l'onglet", onclick: e => { e.stopPropagation(); closeDoc(i); }});
    return el("div", {className: "tab" + (i === cur ? " on" : ""), onclick: () => show(i), title: d.path || ""},
      el("span", {className: "tab-name", textContent: d.name}), d.content !== d.saved ? " •" : "", x);
  }));
}
async function closeDoc(i) {
  if (docs[i].content !== docs[i].saved && !await confirmBox(`Fermer « ${docs[i].name} » sans enregistrer ?`, "Fermer sans enregistrer", true)) return;
  docs.splice(i, 1);
  saveDrafts(); saveTabs();
  if (!docs.length) return newDoc();
  show(Math.min(i < cur ? cur - 1 : cur, docs.length - 1));
}
let renderFrame = 0, lastGutter = "", debugLine = 0, debugDoc = null;
function renderSoon() { renderFrame = renderFrame || requestAnimationFrame(() => { renderFrame = 0; render(); }); }
function render() {
  const d = doc(), list = problemsOf(d);
  if ($("start")) $("start").hidden = src.value !== "";
  marks = new Map();
  for (const p of list) if (marks.get(p.line) !== "error") marks.set(p.line, p.severity);
  liveLines = new Set(list.filter(p => p.live).map(p => p.line));
  $("hl").innerHTML = mlHTML(highlight(src.value) + "\n\n");
  const n = src.value.split("\n").length;
  const breaks = (d && d.breaks) || new Set(), paused = d && debugDoc === d ? debugLine : 0;
  const gutter = Array.from({length: n}, (_, i) => {
    const m = marks.get(i + 1), cls = [m === "error" ? "bad" : m ? "warn" : "", breaks.has(i + 1) ? "bp" : "", paused === i + 1 ? "cur" : ""].filter(Boolean).join(" ");
    if (!cls) return i + 1;
    const tip = esc(list.filter(p => p.line === i + 1).map(p => p.message).join(" | ")).replace(/"/g, "&quot;");
    return `<span class="${cls}" title="${tip}">${i + 1}</span>`;
  }).join("\n");
  if (gutter !== lastGutter) $("gutter").innerHTML = mlHTML(lastGutter = gutter);
  drawProblems(list);
  drawStatusBar();
  sync();
}
// Les remarques de la vérification en direct n'apparaissent qu'une fois la frappe terminée ; celles de la ligne en cours
// d'écriture restent un simple soulignement (pas de bandeau rouge) : le code n'est pas fini, ce n'est pas encore une faute.
function caretLine() { return src.value.slice(0, src.selectionStart).split("\n").length; }
function problemsOf(d) {
  if (!d) return [];
  const typing = Date.now() - lastKey < 1200;
  const live = settings.verification && !typing ? (d.problems || []).map(p => ({...p, live: true, soft: document.activeElement === src && p.line === caretLine() && p.severity === "error"})) : [];
  const dup = q => d.runtime && q.line === d.runtime.line && q.severity === "error";   // même ligne déjà signalée à l'exécution : une seule entrée
  return [...(d.runtime ? [d.runtime] : []), ...live.filter(q => !dup(q))];
}
function drawProblems(list) {
  const panel = $("problems");
  list = list.filter(p => !p.soft);
  panel.hidden = !list.length;
  panel.replaceChildren(...list.map(p => {
    const row = el("div", {className: p.severity, onclick: () => goLine(p.line, p.col)},
      el("b", {textContent: (p.severity === "error" ? "✖ " : "⚠ ") + "Ligne " + p.line}),
      el("span", {title: p.message}, p.message + " ", el("small", {textContent: p.runtime ? "" : p.advice || ""})));
    if (p.fix) for (const word of p.fix[1].slice(0, 3))
      row.append(el("button", {textContent: `Remplacer par ${word}`, onclick: e => { e.stopPropagation(); applyFix(p.line, p.fix[0], word); }}));
    return row;
  }));
}
function lineRange(n) {
  const lines = src.value.split("\n");
  const start = lines.slice(0, n - 1).join("\n").length + (n > 1 ? 1 : 0);
  return [start, start + (lines[n - 1] || "").length];
}
function applyFix(line, word, replacement) {
  const [a, b] = lineRange(line);
  const m = new RegExp(`(?<![\\w.])${word}(?!\\w)`).exec(src.value.slice(a, b));
  if (!m) return;
  src.focus(); src.setSelectionRange(a + m.index, a + m.index + word.length); insert(replacement); hideComplete();
}
let checkTimer = 0;
function scheduleCheck(delay = 1300) {          // vérification pendant la frappe
  clearTimeout(checkTimer);
  checkTimer = setTimeout(async () => {
    const d = doc(), code = d.content;
    if (!settings.verification) return;
    try {
      const r = await api("check", {code, path: d.path, libs: otherTabs()});
      if (d.content === code) { d.problems = r.problems; lastKey = 0; if (d === doc()) render(); }
    } catch (e) {}
  }, delay);
}
// fonctions écrites dans les autres onglets : elles restent utilisables (et non « inconnues ») depuis l'onglet courant
const otherTabs = () => docs.filter(d => d !== doc() && /^\s*function\b/m.test(d.content)).slice(0, 30).map(d => ({name: d.name, content: d.content}));
function sync() { $("hl").scrollTop = src.scrollTop; $("hl").scrollLeft = src.scrollLeft; $("gutter").scrollTop = src.scrollTop; }
function insert(text) { if (!document.execCommand("insertText", false, text)) { src.setRangeText(text, src.selectionStart, src.selectionEnd, "end"); src.dispatchEvent(new Event("input")); } }
function goLine(n, col) {
  const [start, end] = lineRange(n);
  src.focus();
  if (col) src.setSelectionRange(Math.min(start + col - 1, end), end); else src.setSelectionRange(start, end);
  src.scrollTop = Math.max(0, (n - 5) * lineHeight); sync();
}
src.addEventListener("input", () => { lastKey = Date.now(); doc().content = src.value; doc().runtime = null; renderSoon(); tabs(); complete(src); saveDrafts(); scheduleCheck(); showSignature(src); });
src.addEventListener("scroll", () => { sync(); hideComplete(); });
src.addEventListener("click", hideComplete);
src.addEventListener("keydown", e => {
  if (completeKey(e, true)) return;
  const a = src.selectionStart, v = src.value;
  const lineStart = v.lastIndexOf("\n", a - 1) + 1;
  if (e.key === "Tab" && !e.shiftKey) { e.preventDefault(); insert(IND()); }
  else if (e.key === "Enter" && !e.ctrlKey) {                     // indentation automatique
    e.preventDefault();
    const line = v.slice(lineStart, a);
    let indent = line.match(/^\s*/)[0];
    if (/^\s*(if|for|while|switch|function|try|else|elseif|case|otherwise|catch)\b/.test(line) && !/\bend\s*[;,]?\s*(%.*)?$/.test(line)) indent += IND();
    insert("\n" + indent);
  } else if (e.ctrlKey && (e.key === "/" || e.key === ":")) {      // commenter / décommenter
    e.preventDefault();
    let end = v.indexOf("\n", Math.max(a, src.selectionEnd - 1)); if (end < 0) end = v.length;
    const lines = v.slice(lineStart, end).split("\n");
    const off = lines.every(l => /^\s*%/.test(l));
    comment(!off);
  }
});

/* ---------------------------------------------------------------- proposition de fonctions */
let box = {items: [], sel: 0, target: null, start: 0};
function distance(a, b) {                       // Damerau-Levenshtein (fautes et lettres inversées)
  const d = Array.from({length: a.length + 1}, (_, i) => [i, ...Array(b.length).fill(0)]);
  for (let j = 0; j <= b.length; j++) d[0][j] = j;
  for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++) {
    d[i][j] = Math.min(d[i-1][j] + 1, d[i][j-1] + 1, d[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1));
    if (i > 1 && j > 1 && a[i-1] === b[j-2] && a[i-2] === b[j-1]) d[i][j] = Math.min(d[i][j], d[i-2][j-2] + 1);
  }
  return d[a.length][b.length];
}
function candidates(word) {
  const names = new Map();
  for (const k of keywords) names.set(k, "mot-clé");
  for (const [k, f] of Object.entries(functions)) names.set(k, f.doc);
  for (const v of variables) names.set(v.name, "variable " + v.size + " " + v.class);
  const w = word.toLowerCase();
  const prefix = [...names.keys()].filter(n => n.toLowerCase().startsWith(w)).sort((a, b) => (b === word) - (a === word) || a.length - b.length || a.localeCompare(b));
  if (prefix.length === 1 && prefix[0] === word) return {list: [], fuzzy: false, exact: true};
  if (prefix.length || names.has(word)) return {list: prefix.slice(0, 8).map(n => [n, names.get(n)]), fuzzy: false};
  if (word.length < 3) return {list: [], fuzzy: false};
  const near = [...names.keys()].map(n => [n, distance(w, n.toLowerCase())])
    .filter(([n, d]) => n.length > 1 && d <= (w.length > 4 ? 2 : 1)).sort((a, b) => a[1] - b[1] || a[0].localeCompare(b[0]));
  return {list: near.slice(0, 5).map(([n]) => [n, names.get(n)]), fuzzy: true};
}
function caretXY(t) {
  const before = t.value.slice(0, t.selectionStart).split("\n");
  const ctx = document.createElement("canvas").getContext("2d");
  const cs = getComputedStyle(t);
  ctx.font = `${cs.fontSize} ${cs.fontFamily}`;
  const r = t.getBoundingClientRect();
  return [r.left + parseFloat(cs.paddingLeft) + ctx.measureText(before.at(-1)).width - t.scrollLeft,
          r.top + parseFloat(cs.paddingTop) + before.length * lineHeight - t.scrollTop];
}
function complete(t, force = false) {
  if (!settings.propositions && !force) return hideComplete();
  const before = t.value.slice(0, t.selectionStart);
  const line = before.slice(before.lastIndexOf("\n") + 1);
  const m = line.match(/[A-Za-z_]\w*$/);
  const quotes = (line.match(/(^|[=(\[{,;\s])'/g) || []).length;
  const inString = /%/.test(line) || (quotes && (line.split("'").length - 1) % 2 === 1);
  if (!m || inString || (m[0].length < 2 && !force) || /[\d.]$/.test(line.slice(0, m.index))) return hideComplete();
  const {list, fuzzy} = candidates(m[0]);
  if (!list.length) return hideComplete();
  box = {items: list, sel: 0, target: t, start: t.selectionStart - m[0].length, fuzzy, moved: false};
  drawComplete();
  const [x, y] = caretXY(t), c = $("complete");
  c.style.left = Math.max(0, Math.min(x, innerWidth - c.offsetWidth - 8)) + "px";
  c.style.top = (y + c.offsetHeight > innerHeight ? y - c.offsetHeight - 22 : y + 2) + "px";
}
function drawComplete() {
  const c = $("complete");
  c.replaceChildren(...(box.fuzzy ? [el("p", {textContent: "Vouliez-vous dire… ? (Tab pour corriger)"})] : []),
    ...box.items.map(([n, d], i) => el("div", {className: i === box.sel ? "on" : "", onmousedown: e => { e.preventDefault(); box.sel = i; accept(); }},
      el("b", {textContent: n}), el("small", {textContent: d}))));
  c.hidden = false;
}
function hideComplete() { $("complete").hidden = true; }
function accept() {
  const t = box.target, name = box.items[box.sel][0];
  t.focus(); t.setSelectionRange(box.start, t.selectionStart);
  if (!document.execCommand("insertText", false, name)) { t.setRangeText(name, t.selectionStart, t.selectionEnd, "end"); t.dispatchEvent(new Event("input")); }
  hideComplete();
}
function completeKey(e, inEditor) {
  if (e.key === " " && e.ctrlKey) { e.preventDefault(); complete(e.target, true); return true; }
  if ($("complete").hidden) return false;
  if (e.key === "ArrowDown" || e.key === "ArrowUp") {
    e.preventDefault();
    box.sel = (box.sel + (e.key === "ArrowDown" ? 1 : box.items.length - 1)) % box.items.length;
    box.moved = true; drawComplete(); return true;
  }
  // Entrée n'accepte que si l'utilisateur a choisi avec les flèches
  if (e.key === "Tab" || (e.key === "Enter" && box.moved)) { e.preventDefault(); accept(); return true; }
  if (e.key === "Escape") { e.preventDefault(); hideComplete(); return true; }
  if (["Enter", "ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) hideComplete();
  return false;
}

function showSignature(t) {
  const tip = $("signature"), before = t.value.slice(0, t.selectionStart);
  const line = before.slice(before.lastIndexOf("\n") + 1).replace(/'[^']*'|"[^"]*"/g, "''");
  let depth = 0, name = "";
  for (let i = line.length - 1; i >= 0; i--) {
    if (line[i] === ")") depth++;
    else if (line[i] === "(") {
      if (depth) { depth--; continue; }
      name = (line.slice(0, i).match(/[A-Za-z_]\w*$/) || [""])[0]; break;
    }
  }
  if (!settings.propositions || !Object.hasOwn(functions, name) || variables.some(v => v.name === name)) { tip.hidden = true; return; }
  tip.textContent = functions[name].usage + " — " + ((I18N.lang === "en" && functions[name].en) || functions[name].doc);
  tip.hidden = false;
  const [x, y] = caretXY(t);
  tip.style.left = Math.max(0, Math.min(x, innerWidth - tip.offsetWidth - 8)) + "px";
  tip.style.top = Math.max(0, y - lineHeight - tip.offsetHeight - 2) + "px";
}
for (const type of ["blur", "scroll"]) addEventListener(type, () => { $("signature").hidden = true; }, true);

/* ---------------------------------------------------------------- fenêtre de commande */
const cmd = $("cmd");
let consoleLog = [];
function logEntry(entry) {
  consoleLog.push(entry);
  while (consoleLog.length > 400 || (consoleLog.length > 1 && JSON.stringify(consoleLog).length > 200000)) consoleLog.shift();
  saveSession();
}
let lastChar = "\n";
function print(text, cls, keep = true) {
  const out = $("out");
  if (text) lastChar = String(text).slice(-1);
  const n = el("span", {textContent: text, className: (cls || "") + (cls === "err" || (cls !== "echo" && I18N.isSystem(String(text))) ? " sys" : "")});
  out.append(n);
  while (out.childNodes.length > 3000) out.firstChild.remove();
  $("scroll").scrollTop = $("scroll").scrollHeight;
  if (keep) logEntry({t: String(text).slice(-20000), c: cls || ""});
  return n;
}
function clearConsole() { $("out").replaceChildren(); consoleLog = []; saveSession(); }
function fit() { cmd.rows = cmd.value.split("\n").length; }
function setCmd(v) { cmd.value = v; fit(); cmd.focus(); cmd.setSelectionRange(v.length, v.length); }
function setBusy(b) {
  busy = b;
  document.body.classList.toggle("busy", b);
  for (const id of ["bRun", "bRun2", "bSel", "bRunSection", "bNextSection", "bClearVars"]) $(id).disabled = b;
  for (const x of document.querySelectorAll('.ribbon[data-panel="graphiques"] button:not(#gShow):not(#gCopy):not(#gPng):not(#gSvg):not(#gPdf)')) x.disabled = b;
  $("bStop").disabled = $("bStop2").disabled = !b;
  trackBusy(b);
  $("status").textContent = b ? "Exécution en cours…" : "Prêt";
  if (!b) { awaiting = false; $("prompt").textContent = ">>"; }
}
async function run(code, {file = null, record = false, echo = true} = {}) {
  if (busy) return;
  setBusy(true);
  if (echo) print(">> " + code.replace(/\n/g, "\n   ") + "\n", "echo");
  if (record) { history.push(code); drawHistory(); }
  histPos = history.length;
  try { if (!(await api("run", {code, file, record, libs: otherTabs()})).ok) print("Une exécution est déjà en cours.\n", "err"); }
  catch (e) { setBusy(false); print(e.message + "\n", "err"); }
}
function unfinished(code) {                       // bloc non fermé : on continue sur la ligne suivante
  const clean = code.split("\n").map(l => l.replace(/(^|[=(\[{,;\s])'[^'\n]*'|"[^"\n]*"/g, "$1").replace(/%.*/, "")).join("\n");
  let depth = 0, par = 0;
  for (const m of clean.matchAll(/[()\[\]{}]|\b(if|for|while|switch|try|function|end)\b/g)) {
    const t = m[0];
    if ("([{".includes(t)) par++; else if (")]}".includes(t)) par--;
    else if (!par) depth += t === "end" ? -1 : 1;
  }
  return depth > 0;
}
cmd.addEventListener("input", () => { fit(); complete(cmd); showSignature(cmd); });
cmd.addEventListener("keydown", e => {
  if (completeKey(e, false)) return;
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault(); $("signature").hidden = true;
    const code = cmd.value;
    if (awaiting) {
      print($("prompt").textContent + code + "\n"); awaiting = false;
      $("prompt").textContent = ">>"; setCmd(""); api("input", {text: code});
    } else if (unfinished(code)) { insertCmd("\n"); }
    else if (/^\s*(exit|quit)\s*;?\s*$/.test(code)) { setCmd(""); quit(); }
    else if (code.trim() && !busy) { setCmd(""); run(code, {record: true}); }
  } else if (e.key === "ArrowUp" && !cmd.value.slice(0, cmd.selectionStart).includes("\n")) {
    e.preventDefault(); if (histPos > 0) setCmd(history[--histPos]);
  } else if (e.key === "ArrowDown" && !cmd.value.slice(cmd.selectionEnd).includes("\n")) {
    e.preventDefault(); if (histPos < history.length) setCmd(history[++histPos] || "");
  } else if (e.key === "Tab") e.preventDefault();
  else if (e.key === "Escape") setCmd("");
});
function insertCmd(t) { cmd.setRangeText(t, cmd.selectionStart, cmd.selectionEnd, "end"); fit(); }
cmd.addEventListener("blur", hideComplete);
src.addEventListener("blur", hideComplete);
$("scroll").addEventListener("click", () => { if (!String(getSelection())) cmd.focus(); });

async function listen() {
  while (!quitting) {
    try {
      const r = await api("events", {since});
      since = r.next;
      for (const ev of r.events) handle(ev);
      for (const f of r.files || []) await openPath(f);
      if (lost) { lost = false; $("banner").hidden = true; setBusy(busy); }
    } catch (e) {
      if (quitting) break;
      lost = true;
      $("status").textContent = "Connexion perdue";
      $("banner").textContent = "⚠ " + e.message + " Votre séance a été enregistrée au fil du travail.";
      $("banner").hidden = false;
      await new Promise(ok => setTimeout(ok, 3000));
    }
  }
}
function showError(ev, restored = false) {
  if (!ev.message) return;
  if (!restored) logEntry({err: ev});
  const inFile = !!ev.file;
  const block = el("span", {className: "block"},
    el("b", {textContent: inFile ? `Erreur dans ${ev.file}${ev.line ? ", ligne " + ev.line : ""}` : "Erreur"}),
    el("div", {textContent: ev.message}));
  if (ev.source && (inFile || ev.source.includes("\n") || (ev.command || "").includes("\n") || ev.col)) {
    const label = ev.line ? ev.line + " | " : "";
    block.append(el("pre", {textContent: label + ev.source + (ev.col ? "\n" + " ".repeat(label.length + ev.col - 1) + "^" : "")}));
  }
  if (ev.advice) block.append(el("div", {className: "tip", textContent: "Conseil : " + ev.advice}));
  for (const [name, line] of ev.calls || []) block.append(el("div", {textContent: `  appelée depuis la ligne ${line} (fonction ${name})`}));
  const find = () => docs.findIndex(d => d.name === ev.file);
  const mine = {severity: "error", line: ev.line, col: ev.col, message: "À l'exécution : " + ev.message, advice: ev.advice, fix: ev.fix, runtime: true};
  const reveal = async () => {
    if (find() < 0) await openPath(join(folder, ev.file));
    const i = find();
    if (i >= 0) { docs[i].runtime = mine; show(i); goLine(ev.line, ev.col); }
  };
  if (inFile && ev.line) {
    block.append(el("button", {textContent: "Aller à la ligne", onclick: e => { e.stopPropagation(); reveal(); }}));
    const i = find();
    if (i >= 0 && !restored) { docs[i].runtime = mine; if (i === cur) render(); }
  }
  if (ev.fix) for (const word of ev.fix[1].slice(0, 3)) {
    const [bad] = ev.fix;
    block.append(el("button", {textContent: `Remplacer ${bad} par ${word}`, onclick: async e => {
      e.stopPropagation();
      if (inFile) { await reveal(); applyFix(ev.line, bad, word); }
      else setCmd(ev.command.replace(new RegExp(`(?<![\\w.])${bad}(?!\\w)`), word));
    }}));
  }
  if (ev.ext) block.append(el("button", {className: "primary",
    textContent: ev.ext.quarantaine ? `Voir « ${ev.ext.titre} » dans Paramètres`
      : `Installer l'extension « ${ev.ext.titre} » (≈ ${ev.ext.taille_mo} Mo)`,
    onclick: e => { e.stopPropagation(); offerExtension(ev.ext); }}));
  $("out").append(block);
  $("scroll").scrollTop = $("scroll").scrollHeight;
}
function handle(ev) {
  if (ev.type === "takeover") { if (ev.client !== windowId) superseded(); }
  else if (ev.type === "askopen") askOpen(ev.files);
  else if (ev.type === "out") print(ev.text);
  else if (ev.type === "clc") clearConsole();
  else if (ev.type === "doc") window.openDocs(ev.name);
  else if (ev.type === "debug" || ev.type === "debug_end") window.onDebugEvent && window.onDebugEvent(ev);
  else if (ev.type === "edit") ev.path ? editPath(ev.path) : newDoc();
  else if (ev.type === "input") { awaiting = true; $("prompt").textContent = ev.prompt || "? "; $("status").textContent = "En attente d'une saisie"; cmd.focus(); }
  else if (ev.type === "dialog") window.scriptDialog(ev);
  else if (ev.type === "notice") window.scriptNotice(ev);
  else if (ev.type === "report") setTimeout(offerReports, 1500);
  else if (ev.type === "error") {
    showError(ev);
  }
  else if (ev.type === "figure") { figures.set(ev.number, ev.png); showFigure(ev.number); }
  else if (ev.type === "figures") { for (const n of [...figures.keys()]) if (!ev.open.includes(n)) figures.delete(n); if (!figures.has(figCurrent)) figures.size ? showFigure([...figures.keys()][0]) : $("figures").hidden = true; }
  else if (ev.type === "done") {
    if (lastChar !== "\n" && !awaiting) print("\n");      // un fprintf sans \n ne doit pas coller l'invite à son texte
    setBusy(false); variables = ev.variables; drawVars(); render();
    folder = ev.folder; files();
  }
}

/* ---------------------------------------------------------------- panneaux */
let varMemory = new Map();
function drawVars() {
  const plottable = variables.filter(v => (v.class === "double" || v.class === "logical") && v.size !== "1x1" && v.size !== "0x0");
  const previous = $("gVar").value;
  $("gVar").replaceChildren(...(plottable.length ? plottable.map(v => el("option", {value: v.name, textContent: `${v.name} (${v.size})`})) : [el("option", {value: "", textContent: "aucun tableau"})]));
  if (plottable.some(v => v.name === previous)) $("gVar").value = previous;
  const seen = new Map(variables.map(v => [v.name, v.value + "|" + v.size]));
  const changed = v => varMemory.size > 0 && varMemory.get(v.name) !== v.value + "|" + v.size;
  setTimeout(() => { varMemory = seen; }, 0);
  if (!variables.length) { $("vars").querySelector("tbody").replaceChildren(el("tr", {className: "empty-row"}, el("td", {colSpan: 4, textContent: "Aucune variable pour l'instant. Tapez x = 3 dans la fenêtre de commande, puis Entrée."}))); return; }
  $("vars").querySelector("tbody").replaceChildren(...variables.map(v => el("tr", {className: changed(v) ? "flash" : "", onclick: async () => {
    const r = await api("variable", {name: v.name});
    modal(v.name, el("pre", {textContent: r.text}), [["Fermer", null]], "🔢", `${v.size} ${v.class}`);
  }}, ...[v.name, v.value, v.size, v.class].map(t => el("td", {textContent: t, title: t})))));
}
function drawHistory() {
  const h = $("history");
  h.replaceChildren(...history.slice(-200).map(c => el("li", {textContent: c, title: c, onclick: () => setCmd(c), ondblclick: () => { setCmd(""); run(c, {record: true}); }})));
  if (!history.length) h.replaceChildren(el("li", {className: "empty", textContent: "Les commandes que vous tapez apparaîtront ici. Un clic les recopie, un double-clic les relance."}));
  h.scrollTop = h.scrollHeight;
}
async function files() {
  drawStatusBar();
  try {
    const r = await api("list", {folder});
    if (document.activeElement !== $("folder")) $("folder").value = r.folder;
    $("files").replaceChildren(
      entryLi(true, "..", {onclick: () => chdir(r.parent)}),
      ...r.dirs.map(d => entryLi(true, d, {onclick: () => chdir(join(r.folder, d))})),
      ...r.files.map(f => entryLi(false, f, {onclick: () => openPath(join(r.folder, f))})));
  } catch (e) { $("files").replaceChildren(el("li", {textContent: e.message})); }
}
async function chdir(path) { if (busy) return; try { folder = (await api("chdir", {folder: path})).folder; files(); } catch (e) { print(e.message + "\n", "err"); } }

async function newProject() {
  const input = el("input", {placeholder: "mon_projet", spellcheck: false}), error = el("p", {className: "error"});
  const create = async () => {
    const name = input.value.trim();
    if (!/^[\w .-]+$/u.test(name)) { error.textContent = "Donnez un nom simple : lettres, chiffres, tirets et espaces."; return; }
    try { const r = await api("mkdir", {folder, name}); $("dlg").finish(r.path); }
    catch (e) { error.textContent = /exist/i.test(e.message) ? "Ce dossier existe déjà : choisissez un autre nom." : e.message; }
  };
  input.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); create(); } };
  const result = modal("Nouveau projet", el("div", {}, el("p", {textContent: "Un projet est un dossier de travail. MiniLab le crée dans le dossier courant, puis s'y place."}), input, error),
    [["Annuler", null]], "📁", "Dossier courant : " + folder);
  $("dlg").querySelector(".actions").append(el("button", {textContent: "Créer le projet", className: "primary", onclick: create}));
  input.focus();
  const path = await result;
  if (!path) return;
  await chdir(path); newDoc();
}
/* ---------------------------------------------------------------- fichiers */
function modal(title, body, buttons, icon = "❖", subtitle = "", variant = "") {
  const d = $("dlg");
  if (d.open) d.close();
  d.className = "sheet " + variant;
  return new Promise(done => {
    const finish = v => { d.close(); done(v); };
    const actions = el("div", {className: "actions"}, ...buttons.map(([label, value]) => el("button", {textContent: label,
      className: ["Annuler", "Fermer", "Plus tard", "Passer cette version", "Documentation", "Ne pas envoyer", "Modifier", "Copier"].includes(label) ? "" : "primary",
      onclick: () => finish(typeof value === "function" ? value() : value)})));
    const tile = el("span", {className: "sheet-icon"});
    tile.innerHTML = mlHTML(window.MiniIcons ? window.MiniIcons.byEmoji(icon, 22) : "");
    const [chip, tagline] = variant.includes("hero") ? subtitle.split("|") : ["", subtitle];
    const head = el("div", {className: "sheet-head"}, tile,
      el("div", {}, el("h3", {textContent: title}),
        ...(tagline ? [el("p", {textContent: tagline})] : []),
        ...(chip ? [el("span", {className: "ver", textContent: chip})] : [])));
    d.replaceChildren(head, el("div", {className: "sheet-body"}, body), actions);
    d.oncancel = () => done(null);
    d.showModal();
    d.finish = finish;
  });
}
// Le bouton de confirmation dit ce qu'il fait (« Supprimer », « Remplacer »…) ; en rouge quand l'action détruit quelque chose.
const confirmBox = (text, action = "Confirmer", danger = false) => {
  const p = modal("Confirmation", el("p", {textContent: text}), [["Annuler", false], [action, true]], danger ? "⚠" : "❓");
  if (danger) $("dlg").querySelector(".actions button:last-child").classList.add("danger");
  return p;
};

async function pick(title, saveName, ext = null) {
  let at = folder;
  const where = el("input", {spellcheck: false, placeholder: "Collez le chemin d'un dossier ou d'un fichier"});
  const list = el("ul"), error = el("p", {className: "error"});
  const input = el("input", {value: saveName || "", placeholder: "nom_du_fichier.m ou chemin complet", spellcheck: false});
  const fail = e => { error.textContent = e.message; };
  async function fill(path) {
    try {
      const r = await api("list", {folder: path, ext});
      at = where.value = r.folder; error.textContent = "";
      list.replaceChildren(entryLi(true, "..", {onclick: () => fill(r.parent)}),
        ...r.dirs.map(d => entryLi(true, d, {onclick: () => fill(join(at, d))})),
        ...r.files.map(f => entryLi(false, f, {onclick: () => { input.value = f; }, ondblclick: () => { input.value = f; submit(); }})),
        ...(r.dirs.length || r.files.length ? [] : [el("li", {className: "empty", textContent: "Aucun dossier ni fichier de ce type ici."})]));
    } catch (e) { fail(e); }
  }
  async function go() {                       // chemin saisi : dossier ou fichier
    try {
      const r = await api("resolve", {path: where.value, base: at});
      if (r.kind === "dir") await fill(r.path);
      else if (r.kind === "file") { await fill(r.parent); input.value = base(r.path); }
      else fail(new Error("Ce chemin n'existe pas : " + r.path));
    } catch (e) { fail(e); }
  }
  async function submit() {
    let name = input.value.trim().replace(/^"|"$/g, "");
    if (!name) return fail(new Error("Indiquez un nom de fichier."));
    try {
      const probe = await api("resolve", {path: name, base: at});
      if (probe.kind === "dir") { input.value = ""; return fill(probe.path); }
      const r = await api("resolve", {path: ext ? name : name.replace(/(\.m)?$/i, ".m"), base: at});
      if (!saveName && r.kind !== "file") return fail(new Error("Fichier introuvable : " + r.path));
      if (!r.parent_ok) return fail(new Error("Le dossier n'existe pas : " + r.parent));
      $("dlg").finish(r.path);
    } catch (e) { fail(e); }
  }
  async function newFolder() {
    const name = input.value.trim();
    if (!name || /\.m$/i.test(name)) return fail(new Error("Tapez le nom du nouveau dossier dans la case du bas, puis recliquez."));
    try { const r = await api("mkdir", {folder: at, name}); input.value = saveName || ""; fill(r.path); } catch (e) { fail(e); }
  }
  where.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); go(); } };
  input.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); submit(); } };
  const body = el("div", {},
    el("div", {className: "path"}, where, el("button", {textContent: "Aller", onclick: go})),
    el("div", {className: "places"}, ...places.map(([label, path]) => el("button", {textContent: label, title: path, onclick: () => fill(path)}))),
    list, input, error);
  const result = modal(title, body, [["Annuler", null]], saveName ? "💾" : "📂", "Collez un chemin ou parcourez les dossiers");
  const actions = $("dlg").querySelector(".actions");
  if (saveName) actions.prepend(el("button", {textContent: "Nouveau dossier", onclick: newFolder}));
  actions.append(el("button", {textContent: saveName ? "Enregistrer" : "Ouvrir", className: "primary", onclick: submit}));
  await fill(folder);
  input.focus();
  return result;
}
async function openPath(path) {
  const i = docs.findIndex(d => d.path === path);
  if (i >= 0) return show(i);
  try {
    const r = await api("open", {path});
    if (docs.length === 1 && !doc().path && !doc().content) docs = [];
    newDoc(r.path, r.content.replace(/\r\n/g, "\n"));
    remember(r.path);
  } catch (e) { print(e.message + "\n", "err"); }
}
// Glisser-déposer : le navigateur ne donne pas le chemin du fichier, seulement son contenu ; il s'ouvre donc comme copie à enregistrer.
let dragDepth = 0;
const hasFiles = e => e.dataTransfer && Array.from(e.dataTransfer.types || []).includes("Files");
function dropHint(on) {
  let h = $("dropHint");
  if (on && !h) document.body.append(el("div", {id: "dropHint", className: "drop-hint"}, el("div", {}, el("b", {textContent: "📄 Déposez vos fichiers .m ici"}), el("small", {textContent: "Ils s'ouvrent dans des onglets de cette fenêtre"}))));
  if (!on && h) h.remove();
}
document.addEventListener("dragenter", e => { if (hasFiles(e)) { e.preventDefault(); dragDepth++; dropHint(true); } }, true);
document.addEventListener("dragover", e => { if (hasFiles(e)) { e.preventDefault(); e.dataTransfer.dropEffect = "copy"; } }, true);
document.addEventListener("dragleave", e => { if (hasFiles(e) && --dragDepth <= 0) { dragDepth = 0; dropHint(false); } }, true);
document.addEventListener("drop", async e => {
  if (!hasFiles(e)) return;
  e.preventDefault(); e.stopPropagation();
  dragDepth = 0; dropHint(false);
  const all = Array.from(e.dataTransfer.files), ok = all.filter(f => /\.m$/i.test(f.name)), other = all.length - ok.length;
  for (const f of ok.slice(0, 20)) {
    if (f.size > 5_000_000) { print(`« ${f.name} » est trop volumineux pour un fichier .m (5 Mo maximum).\n`, "err"); continue; }
    const content = (await f.text()).replace(/\r\n/g, "\n").replace(/^\uFEFF/, "");
    const same = docs.findIndex(d => d.name === f.name && !d.path && d.content === content);
    if (same >= 0) { show(same); continue; }
    if (docs.length === 1 && !doc().path && !doc().content) docs = [];
    docs.push({path: null, name: f.name, content, saved: ""});
    show(docs.length - 1);
  }
  if (ok.length) toast("📄", ok.length === 1 ? `« ${ok[0].name} » ouvert. Enregistrez-le pour l'écrire sur le disque.` : `${ok.length} fichiers ouverts. Enregistrez-les pour les écrire sur le disque.`);
  if (other) print(other === 1 ? "Un fichier ignoré : seuls les fichiers .m sont acceptés.\n" : `${other} fichiers ignorés : seuls les fichiers .m sont acceptés.\n`, "err");
  tabs(); saveDrafts();
}, true);
async function open() { const p = await pick("Ouvrir un fichier .m"); if (p) openPath(p); }
function badFileName(name) {
  if (/[<>:"\/\\|?*\u0000-\u001f]/.test(name)) return "Un nom de fichier ne peut pas contenir  < > : \" / \\ | ? *";
  if (/[. ]$/.test(name)) return "Un nom de fichier ne peut pas finir par un point ou une espace.";
  if (/^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\.|$)/i.test(name)) return "Ce nom est réservé par Windows : choisissez-en un autre.";
  const m = /^(.*)\.m$/i.exec(name);
  if (m && !/^[A-Za-z][A-Za-z0-9_]{0,62}$/.test(m[1])) return "Un fichier .m doit commencer par une lettre et ne contenir que des lettres, des chiffres et _ (sans espace ni accent). Sinon Matlab ne pourra pas l'exécuter. Exemple : calcul_aire.m";
  return "";
}
async function save(as = false) {
  const d = doc();
  let path = d.path, fresh = false;
  if (!path || as) {
    path = await pick("Enregistrer sous", d.name); fresh = true; if (!path) return false;
    if (!/\.[A-Za-z0-9]+$/.test(base(path))) path += ".m";
    const bad = badFileName(base(path));
    if (bad) { message("⚠", "Nom de fichier refusé", bad); return false; }
  }
  try {
    const content = d.content;
    let r = await api("save", {path, content, new: fresh && path !== d.path, expect: path === d.path ? d.saved : null});
    if (r.changed) {
      if (!await confirmBox(`« ${base(path)} » a été modifié en dehors de cet onglet. Remplacer par votre version ?`, "Remplacer", true)) {
        print("Enregistrement annulé : le fichier du disque est conservé.\n", "err"); return false;
      }
      r = await api("save", {path, content});
    }
    if (r.exists) {
      if (!await confirmBox(`« ${base(path)} » existe déjà. Le remplacer ?`, "Remplacer", true)) return false;
      r = await api("save", {path, content});
    }
    Object.assign(d, {path: r.path, name: base(r.path), saved: content});
    toast("💾", `« ${base(r.path)} » enregistré.`);
    tabs(); files(); saveDrafts(); remember(r.path); scheduleCheck(50); return true;
  } catch (e) { print("Enregistrement impossible : " + e.message + "\n", "err"); return false; }
}
async function runFile() {
  if (busy) return;
  const d = doc();
  if (!d.content.trim()) return;
  if (d.path) {                                   // un script sans titre s'exécute tel quel, sans fenêtre « Enregistrer sous »
    if (!await save()) return;
    const dir = d.path.slice(0, d.path.length - d.name.length - 1) || "/";
    await chdir(/^[A-Za-z]:$/.test(dir) ? dir + "\\" : dir);
  }
  d.runtime = null; render();
  print(">> " + d.name.replace(/\.m$/i, "") + "\n", "echo");
  run(d.content, {file: d.name, echo: false});
}
function runSelection() {
  let code = src.value.slice(src.selectionStart, src.selectionEnd);
  if (!code) { const a = src.value.lastIndexOf("\n", src.selectionStart - 1) + 1; let b = src.value.indexOf("\n", a); code = src.value.slice(a, b < 0 ? undefined : b); }
  if (code.trim()) run(code);
}

/* ---------------------------------------------------------------- figures */
const figures = new Map();
let figCurrent = 0;
let figZoom = 0;                                  // 0 = ajusté à la fenêtre
const FIG_RS = 2;                                    // l'image reçue fait 2 × la taille affichée (netteté sur les écrans Retina)
function applyZoom() {
  const img = $("figImg"), view = $("figView");
  if (!img.naturalWidth) return;
  const nw = img.naturalWidth / FIG_RS, nh = img.naturalHeight / FIG_RS;
  if (figZoom === 0) { const k = Math.min(view.clientWidth / nw, view.clientHeight / nh, 1); img.style.width = Math.max(40, nw * k) + "px"; $("figZoom").textContent = Math.round(k * 100) + " %"; }
  else { img.style.width = nw * figZoom + "px"; $("figZoom").textContent = Math.round(figZoom * 100) + " %"; }
}
function zoomFig(step) {
  const img = $("figImg"); let z = figZoom || (img.naturalWidth ? img.clientWidth / (img.naturalWidth / FIG_RS) : 1);
  figZoom = Math.min(8, Math.max(.1, step === 1 ? z : z * step)); applyZoom();
}
function figPlace() {                                // la fenêtre de figure se rouvre là où l'utilisateur l'avait laissée
  const f = $("figures");
  try {
    const p = JSON.parse(localStorage.getItem("minilab.fig") || "null");
    if (p && p.left >= 0 && p.top >= 0 && p.left < innerWidth - 120 && p.top < innerHeight - 80) {
      Object.assign(f.style, {left: p.left + "px", top: p.top + "px", right: "auto"});
      if (p.w > 360 && p.h > 260) Object.assign(f.style, {width: Math.min(p.w, innerWidth - 20) + "px", height: Math.min(p.h, innerHeight - 20) + "px"});
    }
  } catch (e) {}
}
function figRemember() {
  const r = $("figures").getBoundingClientRect();
  try { localStorage.setItem("minilab.fig", JSON.stringify({left: Math.round(r.left), top: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height)})); } catch (e) {}
}
function showFigure(n) {
  figCurrent = n;
  $("figImg").onload = applyZoom;
  $("figImg").src = "data:image/png;base64," + figures.get(n);
  $("figTabs").replaceChildren(...[...figures.keys()].map(k => el("button", {className: k === n ? "on" : "", onclick: () => showFigure(k)},
    "Figure " + k, el("span", {className: "fx", textContent: "✕", title: "Fermer cette figure", onclick: e => { e.stopPropagation(); api("figclose", {number: k}).catch(() => {}); }}))));
  if ($("figures").hidden) figPlace();
  $("figures").hidden = false;
}
const b64Blob = (b64, mime) => { const bin = atob(b64), bytes = new Uint8Array(bin.length); for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i); return new Blob([bytes], {type: mime}); };
async function figureFile(format) {
  const r = await api("figexport", {number: figCurrent, format});
  const url = URL.createObjectURL(b64Blob(r.data, r.mime));
  const a = el("a", {href: url, download: `figure${figCurrent}.${format}`}); document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
}
async function copyFigure() {
  try {
    const r = await api("figexport", {number: figCurrent, format: "png", dpi: 200});
    const blob = b64Blob(r.data, "image/png");
    await navigator.clipboard.write([new ClipboardItem({"image/png": blob})]);
    toast("⧉", "Figure copiée : collez-la dans Word ou un autre programme.");
  } catch (e) { message("⚠", "Copie impossible", e.message || "Le navigateur a refusé l'accès au presse-papiers."); }
}
window.figureActions = {copy: copyFigure, file: figureFile, zoom: zoomFig, fit: () => { figZoom = 0; applyZoom(); }};
$("figOut").onclick = () => zoomFig(1 / 1.25); $("figIn").onclick = () => zoomFig(1.25);
$("figZoom").onclick = () => { figZoom = 0; applyZoom(); };
$("figCopy").onclick = copyFigure;
$("figSave").onclick = e => { const r = e.currentTarget.getBoundingClientRect(); window.showFigMenu ? window.showFigMenu(r.left, r.bottom) : figureFile("png"); };
$("figView").addEventListener("wheel", e => { if (e.ctrlKey || e.metaKey) { e.preventDefault(); zoomFig(e.deltaY < 0 ? 1.1 : 1 / 1.1); } }, {passive: false});
$("figView").addEventListener("dblclick", () => { figZoom = figZoom === 0 ? 1 : 0; applyZoom(); });
$("figView").onpointerdown = e => {
  if (e.button !== 0) return;
  const v = $("figView"), x = e.clientX, y = e.clientY, sl = v.scrollLeft, st = v.scrollTop; v.classList.add("pan");
  const move = ev => { v.scrollLeft = sl - (ev.clientX - x); v.scrollTop = st - (ev.clientY - y); };
  addEventListener("pointermove", move);
  addEventListener("pointerup", () => { removeEventListener("pointermove", move); v.classList.remove("pan"); }, {once: true});
};
new ResizeObserver(() => { if (!figZoom) applyZoom(); }).observe($("figView"));
$("figClose").onclick = () => $("figures").hidden = true;
$("figures").querySelector(".bar").onpointerdown = e => {
  if (e.target.closest("button,a")) return;
  const f = $("figures"), r = f.getBoundingClientRect(), dx = e.clientX - r.left, dy = e.clientY - r.top;
  const move = ev => { f.style.left = ev.clientX - dx + "px"; f.style.top = Math.max(0, ev.clientY - dy) + "px"; f.style.right = "auto"; };
  addEventListener("pointermove", move);
  addEventListener("pointerup", () => { removeEventListener("pointermove", move); figRemember(); }, {once: true});
};
new ResizeObserver(() => { if (!$("figures").hidden) figRemember(); }).observe($("figures"));
$("split").onpointerdown = () => {
  const move = ev => {
    const r = $("center").getBoundingClientRect();
    const at = $("center").classList.contains("side") ? (ev.clientX - r.left) / r.width : (ev.clientY - r.top) / r.height;
    setSplit(Math.min(.9, Math.max(.15, at))); saveSession();
  };
  addEventListener("pointermove", move);
  addEventListener("pointerup", () => removeEventListener("pointermove", move), {once: true});
};

/* ---------------------------------------------------------------- onglets, récents */
let restoring = true, sessionTimer = 0, lastSession = "", lost = false, splitRatio = 0;
function sessionData() {                       // ce qu'il faut pour retrouver son travail
  if (docs[cur]) Object.assign(docs[cur], {cursor: src.selectionStart, scroll: src.scrollTop});
  return {active: cur, untitled, recent, notices, console: consoleLog, split: splitRatio, layout, myLayouts,
    tabs: docs.map(d => ({path: d.path, name: d.name, cursor: d.cursor || 0, scroll: d.scroll || 0,
      ...(d.content !== d.saved || !d.path ? {content: d.content, saved: d.saved} : {})}))};
}
async function flushSession() {
  clearTimeout(sessionTimer); sessionTimer = 0;
  if (restoring || quitting) return;
  const text = JSON.stringify(sessionData());
  if (text === lastSession) return;
  await api("session", {session: JSON.parse(text)});
  lastSession = text;
}
function saveSession() {
  if (restoring || quitting || sessionTimer) return;
  sessionTimer = setTimeout(() => flushSession().catch(() => {}), 600);
}
const saveDrafts = saveSession, saveTabs = saveSession;
setInterval(() => { if (!document.hidden) flushSession().catch(() => {}); }, 3000);
document.addEventListener("visibilitychange", () => { if (document.hidden) flushSession().catch(() => {}); });
async function restoreSession(r) {
  let s = r.session;
  if (!s) {                                     // reprise depuis la 1.2.0
    const drafts = Array.isArray(r.drafts) ? r.drafts : [], open = Array.isArray(r.tabs.open) ? r.tabs.open : [];
    s = {recent: r.tabs.recent, console: [], tabs: [...drafts, ...open.filter(p => !drafts.some(d => d.path === p)).map(path => ({path}))]};
  }
  recent = Array.isArray(s.recent) ? s.recent : [];
  if (Array.isArray(s.notices)) { notices = s.notices.filter(n => n && typeof n.text === "string"); unread = notices.filter(n => n.unread).length; drawBell(); }
  untitled = s.untitled || 1;
  docs = [];
  for (const [key, value] of Object.entries(s.layout || {})) if (typeof value === typeof DEFAULT_LAYOUT[key]) layout[key] = value;
  if (Array.isArray(s.myLayouts)) myLayouts = s.myLayouts.filter(m => m && typeof m.name === "string" && m.layout).slice(-8);
  applyLayout();
  let active = 0, recovered = false;
  for (const [i, t] of (Array.isArray(s.tabs) ? s.tabs : []).entries()) {
    const unsaved = t && typeof t.content === "string" && t.content !== t.saved;
    if (!t || (!settings.rouvrir && !unsaved && !s.reprise)) continue;
    let d = null;
    if (typeof t.content === "string" && typeof t.name === "string") d = {path: t.path || null, name: t.name, content: t.content, saved: t.saved};
    else if (t.path) try {
      const f = await api("open", {path: t.path}), content = f.content.replace(/\r\n/g, "\n");
      d = {path: f.path, name: base(f.path), content, saved: content};
    } catch (e) {}                               // fichier déplacé ou supprimé
    if (!d) continue;
    if (i === s.active) active = docs.length;
    recovered = recovered || (unsaved && !!t.content);
    docs.push({...d, cursor: t.cursor, scroll: t.scroll});
  }
  if (settings.rouvrir) {
    for (const entry of (Array.isArray(s.console) ? s.console : [])) {
      if (entry && entry.err) showError(entry.err, true); else if (entry) print(entry.t, entry.c, false);
      consoleLog.push(entry);
    }
    if (s.split > 0) setSplit(s.split);
  }
  if (!docs.length) newDoc(); else show(Math.min(active, docs.length - 1));
  if (recovered) print("Travail non enregistré récupéré dans les onglets marqués •.\n", "", false);
}
function setSplit(p) {
  splitRatio = p; $("editor").style.flex = p; $("console").style.flex = 1 - p;
  $("center").style.setProperty("--ed", p + "fr"); $("center").style.setProperty("--co", 1 - p + "fr");
}

function remember(path) { recent = [path, ...recent.filter(p => p !== path)].slice(0, 12); saveTabs(); }
function showRecent() {
  const list = el("ul", {}, ...(recent.length ? recent.map(p => el("li", {textContent: base(p) + "  —  " + p, title: p, onclick: () => { $("dlg").finish(null); openPath(p); }})) : [el("li", {className: "empty", textContent: "Aucun fichier récent. Les fichiers que vous ouvrez ou enregistrez apparaîtront ici."})]));
  modal("Fichiers récents", list, [["Fermer", null]], "🕘");
}

/* ---------------------------------------------------------------- recherche, aide */
async function editPath(path) {
  const r = await api("resolve", {path});
  if (r.kind === "file") return openPath(r.path);
  newDoc(); Object.assign(doc(), {path: r.path, name: base(r.path), saved: null}); tabs();
}
function findNext() {
  const q = $("fText").value.toLowerCase(), v = src.value.toLowerCase();
  if (!q) return;
  let i = v.indexOf(q, src.selectionEnd);
  if (i < 0) i = v.indexOf(q);
  $("fInfo").textContent = i < 0 ? "Introuvable" : "";
  if (i < 0) return;
  src.focus(); src.setSelectionRange(i, i + q.length);
  src.scrollTop = Math.max(0, (src.value.slice(0, i).split("\n").length - 5) * lineHeight);
}
function replaceOne() {
  if (src.value.slice(src.selectionStart, src.selectionEnd).toLowerCase() === $("fText").value.toLowerCase() && $("fText").value) { src.focus(); insert($("fRepl").value); hideComplete(); }
  findNext();
}
function replaceAll() {
  const q = $("fText").value;
  if (!q) return;
  const re = new RegExp(q.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "gi");
  const n = (src.value.match(re) || []).length, repl = $("fRepl").value;
  if (n) { const text = src.value.replace(re, () => repl); src.focus(); src.select(); insert(text); hideComplete(); }
  $("fInfo").textContent = n + " remplacement(s)";
}
function openFind() { $("find").hidden = false; const sel = src.value.slice(src.selectionStart, src.selectionEnd); if (sel && !sel.includes("\n")) $("fText").value = sel; $("fText").focus(); $("fText").select(); }
async function gotoLine() {
  const input = el("input", {type: "number", min: 1});
  input.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); $("dlg").finish(input.value); } };
  const result = modal("Aller à la ligne", input, [["Annuler", null], ["Aller", () => input.value]], "↧");
  input.focus();
  const n = parseInt(await result, 10);
  if (n > 0) goLine(Math.min(n, src.value.split("\n").length));
}
const SHORTCUTS = [["Ctrl+P", "Chercher une action, un fichier ou une fonction"], ["Ctrl+C", "Arrêter l'exécution (sans texte sélectionné)"], ["F5", "Enregistrer et exécuter le fichier"],
  ["F9", "Exécuter la sélection"], ["Ctrl+S / Ctrl+Maj+S", "Enregistrer / Enregistrer sous"], ["Ctrl+O", "Ouvrir"],
  ["Ctrl+Alt+N", "Nouveau fichier"], ["Alt+W", "Fermer l'onglet"], ["Ctrl+Z / Ctrl+Y", "Annuler / Rétablir"],
  ["Ctrl+F", "Rechercher et remplacer"], ["Ctrl+G", "Aller à la ligne"], ["Ctrl+/ ou Ctrl+R", "Commenter / décommenter"], ["Ctrl+Entrée", "Exécuter la section %%"], ["Ctrl+I", "Indenter le fichier"],
  ["Ctrl+L ou clc", "Effacer la console"], ["Ctrl+ + / − / 0", "Agrandir / réduire / rétablir le texte"], ["Ctrl+Espace puis Tab", "Proposer et accepter une fonction"],
  ["Flèches haut / bas", "Historique des commandes"], ["Échap", "Vider la ligne de commande"],
  ["clear / close all", "Effacer les variables / fermer les figures"], ["edit nom / run('chemin')", "Ouvrir / exécuter un fichier"], ["exit", "Quitter MiniLab"]];
const help = () => modal("Raccourcis et commandes", el("table", {}, el("tbody", {}, ...SHORTCUTS.map(([k, t]) => el("tr", {}, el("td", {}, el("b", {textContent: k})), el("td", {textContent: t}))))), [["Fermer", null]], "⌨");
async function quit() {
  if (docs.some(d => d.content !== d.saved) && !await confirmBox("Quitter ? Les fichiers non enregistrés seront proposés au prochain démarrage.", "Quitter")) return;
  if (busy) await api("stop");
  await flushSession();
  await api("bye");
  quitting = true;
  document.body.replaceChildren(el("p", {textContent: "MiniLab est fermé. Vous pouvez fermer cette fenêtre."}));
  window.close();
}
let quitting = false;

/* ---------------------------------------------------------------- paramètres et mises à jour */
let beforeProjection = null;
function toggleProjection() {
  if (beforeProjection) { const [old, size] = beforeProjection; beforeProjection = null; useLayout(old, splitRatio || .6); quickSetting({police: size}); return; }
  beforeProjection = [{...layout}, settings.police];
  useLayout({hideLeft: true, hideRight: true}, .55); quickSetting({police: 22});
}
function applySettings() {
  showRibbon(settings.ruban !== false);
  document.body.classList.toggle("examen", !!settings.examen);
  if ($("vExam")) $("vExam").classList.toggle("on", !!settings.examen);
  if ($("vProject")) $("vProject").classList.toggle("on", !!beforeProjection);
  document.body.classList.toggle("sombre", settings.theme === "sombre");
  document.body.classList.toggle("compact", settings.densite === "compact");
  document.body.classList.toggle("sans-animation", settings.animations === false);
  $("statusbar").style.display = settings.barre_etat === false ? "none" : "";
  lineHeight = Math.round(settings.police * 1.45);
  document.documentElement.style.setProperty("--fs", settings.police + "px");
  document.documentElement.style.setProperty("--lh", lineHeight + "px");
  const changed = I18N.set(settings.langue_effective || settings.langue);
  $("bGhost").hidden = !settings.fantome;
  if (settings.fantome) $("bUpdate").hidden = true;
  render();
  if (changed) dispatchEvent(new Event("langue"));
}
/* ---------------------------------------------------------------- fenêtres présentables */
const sheet = (icon, title, subtitle, body, buttons) => modal(title, body, buttons, icon, subtitle);
const bullets = items => el("ul", {className: "bullets"}, ...items.map(t => el("li", {textContent: t})));
const message = (icon, title, text) => sheet(icon, title, "", el("p", {textContent: text}), [["Fermer", null]]);
let offered = "";
let touched = false;                     // l'utilisateur a-t-il commencé à travailler ?
addEventListener("input", () => { touched = true; }, true);
const working = () => busy || touched || $("dlg").open || !!document.querySelector("#tour:not([hidden]),#docs,#loading:not([hidden])");
async function checkUpdate(silent, atOpen) {
  try {
    const r = await api("update_check");
    $("bUpdate").hidden = !r.available || settings.fantome;
    if (r.available) {
      $("bUpdate").onclick = () => offerUpdate(r);
      $("bUpdate").textContent = "⬇ Mise à jour " + r.version;
      if (silent && !r.failed && offered !== r.version && settings.ignore_maj !== r.version) {
        offered = r.version;
        notify("⬇", `La mise à jour ${r.version} est disponible.`, null, {kind: "update"});
        // la fenêtre ne s'ouvre qu'au lancement, si rien n'est en cours ; sinon la notification suffit
        if (atOpen && !working()) offerUpdate(r);
      }
    }
    else await checkBase(silent, atOpen);
    return r;
  } catch (e) { if (!silent) throw e; }       // hors ligne : aucun message
}
// la « base » (MiniLab.exe et ses bibliothèques, Windows) : rarement, et seulement avec l'accord de l'utilisateur
async function offerBase(b) {
  const ok = await sheet("⬇", "Mise à jour de l'installation", `Version ${b.version} — installation actuelle : ${b.current}`,
    el("div", {}, el("p", {textContent: "MiniLab a besoin de renouveler son installation Windows. Il la télécharge, vérifie la signature de l'auteur, l'installe par-dessus l'ancienne puis redémarre."}),
      bullets(["Vos fichiers, paramètres et onglets ouverts sont conservés.", "Aucun droit administrateur n'est demandé."])), [["Plus tard", false], ["Installer et redémarrer", true]]);
  if (!ok) return;
  if (busy) return message("⚠", "Mise à jour impossible", "Arrêtez d'abord l'exécution en cours (Ctrl+C).");
  overlay("⬇", "Mise à jour de l'installation", "Téléchargement et vérification… MiniLab redémarrera tout seul.");
  try {
    await flushSession(); quitting = true;
    await api("base_install");
    overlay("🗗", "MiniLab redémarre", "Une nouvelle fenêtre va s'ouvrir. Vous pouvez fermer celle-ci.");
    window.close();
  } catch (e) { quitting = false; $("overlay").hidden = true; message("⚠", "Mise à jour impossible", e.message); }
}
let baseOffered = false;
async function checkBase(silent, atOpen) {
  try {
    const b = await api("base_check");
    if (!b.available) return b;
    $("bUpdate").hidden = !!settings.fantome;
    $("bUpdate").textContent = "⬇ Installation " + b.version;
    $("bUpdate").onclick = () => offerBase(b);
    if (silent && !baseOffered) { baseOffered = true; if (atOpen && !working()) offerBase(b); }
    return b;
  } catch (e) { if (!silent) throw e; return {available: false}; }
}
async function offerUpdate(r) {
  const notes = r.notes.split(/(?<=[.;])\s+|\s*;\s*|,\s+/).filter(Boolean);
  const ok = await sheet("⬇", "Mise à jour disponible", `Version ${r.version} — vous utilisez la ${r.current}`,
    el("div", {}, el("p", {textContent: "Nouveautés :"}), bullets(notes.length ? notes : ["—"])), [["Passer cette version", "skip"], ["Plus tard", false], ["Installer", true]]);
  if (ok === "skip") return quickSetting({ignore_maj: r.version});
  if (!ok) return;
  try { const version = await installWithProgress(r.version, () => api("update_online"), true); $("bUpdate").hidden = true; installed(version); }
  catch (e) { message("⚠", "Mise à jour impossible", e.message); }
}
// suit le téléchargement et l'installation ; rend la version installée
async function installWithProgress(version, action, online, cfg = null) {
  let names = {recherche: "Recherche et signature", telechargement: "Téléchargement", empreinte: "Empreinte SHA-256", contenu: "Contenu du fichier", installation: "Installation sécurisée"};
  const hints = {recherche: "Adresse officielle et signature de l'auteur", telechargement: "Fichier reçu en entier", empreinte: "Le fichier est identique à celui publié",
    contenu: "Seuls des fichiers du programme, code valide", installation: "À côté de l'ancienne version, avec retour automatique"};
  if (cfg) { names = cfg.names; Object.assign(hints, cfg.hints); }
  const order = cfg ? (online ? Object.keys(names) : cfg.offline) : online ? Object.keys(names) : ["contenu", "installation"];
  const progressApi = cfg ? "ext_progress" : "update_progress";
  const bar = el("i"), detail = el("p", {className: "detail-line", textContent: "Préparation…"});
  const notes = {}, items = order.map(key => {
    const note = el("small", {textContent: hints[key]}); notes[key] = note;
    return el("li", {}, el("b", {textContent: names[key]}), note);
  });
  if ($("dlg").open) $("dlg").close();
  document.activeElement.blur();
  $("overlay").replaceChildren(el("div", {className: "upd"},
    el("div", {className: "sheet-head upd-head"}, (() => { const t = el("span", {className: "sheet-icon"}); t.innerHTML = mlHTML(window.MiniIcons.svg("refresh", 22)); return t; })(),
      el("div", {}, el("h3", {textContent: cfg ? cfg.title : "Mise à jour de MiniLab"}), el("p", {textContent: cfg ? cfg.sub : version ? "Version " + version : "Fichier de mise à jour"}))),
    el("div", {className: "upd-body"}, el("div", {className: "progress"}, bar), detail, el("ul", {className: "steps"}, ...items),
      el("p", {className: "reassure", textContent: cfg ? "🔒 L'extension ne s'exécute que dans un processus isolé, sans accès à Internet, à vos fichiers ni à d'autres programmes." : "🔒 Rien n'est installé tant que tous les contrôles ne sont pas réussis."}))));
  $("overlay").hidden = false;
  let reached = 0, finished = false;
  const show = (at, part, text) => {
    reached = Math.max(reached, at);
    items.forEach((li, i) => li.className = i < reached ? "ok" : i === reached ? "now" : "");
    bar.style.width = Math.min(100, Math.round((reached + part) / order.length * 100)) + "%";
    detail.textContent = text;
  };
  const kb = n => Math.round(n / 1024) + " Ko";
  const poll = async () => {
    while (!finished) {
      try {
        const p = await api(progressApi), at = order.indexOf(p.step);
        for (const [key, text] of Object.entries(p.notes || {})) if (notes[key]) notes[key].textContent = text;
        if (!finished && at >= 0) {
          const loading = p.step === "telechargement";
          show(at, loading && p.total ? p.done / p.total : 0,
            loading ? (p.total ? `${kb(p.done)} sur ${kb(p.total)} (${Math.floor(p.done / p.total * 100)} %)` : `${kb(p.done)} reçus`) : names[p.step] + "…");
        }
      } catch (e) {}
      await new Promise(ok => setTimeout(ok, 150));
    }
  };
  const started = performance.now();
  show(0, 0, "Préparation…");
  try {
    const request = action();
    poll();
    const result = await request;
    try { const p = await api(progressApi); for (const [key, text] of Object.entries(p.notes || {})) if (notes[key]) notes[key].textContent = text; } catch (e) {}
    finished = true;
    await new Promise(ok => setTimeout(ok, Math.max(0, 900 - (performance.now() - started))));
    show(order.length, 0, "Tous les contrôles sont réussis. Installation terminée.");
    await new Promise(ok => setTimeout(ok, 1400));
    return result.version || result.id;
  } finally {
    finished = true;
    $("overlay").hidden = true;
  }
}
// Extensions facultatives : téléchargées seulement à la demande, vérifiées et isolées (voir minilab/extensions.py)
const EXT_STEPS = {recherche: "Recherche et signature", telechargement: "Téléchargement", empreinte: "Empreinte SHA-256", contenu: "Contrôle du contenu",
  installation: "Installation", preparation: "Préparation du moteur"};
const EXT_HINTS = {recherche: "Adresse officielle et signature de l'auteur", telechargement: "Fichier reçu en entier", empreinte: "Identique à celui qui a été signé",
  contenu: "Chaque fichier et son code sont analysés avant d'être copiés", installation: "Aucune permission accordée", preparation: "Accélère le premier calcul"};
async function installExtension(ext, files = null) {
  const cfg = {title: `Extension « ${ext.titre} »`, sub: "Installation vérifiée", names: EXT_STEPS, hints: EXT_HINTS, offline: ["empreinte", "contenu", "installation", "preparation"]};
  return installWithProgress("", () => files ? api("ext_install_file", files) : api("ext_install", {id: ext.id}), !files, cfg);
}
async function offerExtension(ext) {
  if (ext.quarantaine) return openSettings("Extensions");
  if (settings.examen) return message("🎓", "Mode examen", "Les extensions sont désactivées pendant un examen.");
  if (settings.fantome) return message("👻", "Mode fantôme actif", "Aucun téléchargement n'est permis. Désactivez le mode fantôme, ou installez l'extension depuis un fichier (Paramètres > Extensions).");
  const list = el("div", {className: "ext-facts"},
    el("p", {textContent: `Téléchargement d'environ ${ext.taille_mo} Mo depuis le dépôt officiel de MiniLab (Internet nécessaire une seule fois).`}),
    el("p", {textContent: "Signature de l'auteur et empreinte SHA-256 vérifiées avant toute installation."}),
    el("p", {textContent: "Aucune permission : pas d'Internet, pas d'accès à vos fichiers, pas de lancement de programme. Tout est exécuté dans un processus isolé."}),
    el("p", {textContent: "Retrait possible à tout moment dans Paramètres > Extensions."}));
  const yes = await sheet("🧩", `Installer « ${ext.titre} » ?`, "Cette fonction fait partie d'une extension facultative.", list, [["Plus tard", false], ["Installer", true]]);
  if (!yes) return;
  try { await installExtension(ext); await message("✅", "Extension installée", "Relancez maintenant votre commande ou votre programme."); }
  catch (e) { message("⚠", "Installation refusée", e.message); }
}
async function installed(v) {
  $("bUpdate").hidden = false; $("bUpdate").textContent = "↻ Redémarrer pour la " + v; $("bUpdate").onclick = () => installed(v);
  const now = await sheet("✅", `MiniLab ${v} est prêt`, "Redémarrez pour appliquer les changements.",
    el("p", {textContent: "Votre séance (fichiers ouverts, console, variables simples) sera restaurée."}),
    [["Plus tard", false], ["Redémarrer maintenant", true]]);
  if (now) restart();
}
function overlay(icon, title, text) {
  if ($("dlg").open) $("dlg").close();
  $("overlay").replaceChildren(el("div", {}, el("span", {className: "sheet-icon", textContent: icon}), el("h3", {textContent: title}), el("p", {textContent: text})));
  $("overlay").hidden = false;
}
async function restart() {
  try { await flushSession(); quitting = true; await api("restart"); }
  catch (e) { quitting = false; return message("⚠", "Redémarrage impossible", e.message); }
  overlay("↻", "Redémarrage de MiniLab…", "Quelques secondes.");
  await new Promise(ok => setTimeout(ok, 1500));
  for (let i = 0; i < 60; i++) {
    try { if ((await fetch("/api/ping", {method: "POST", headers: {"X-Jeton": token}, body: "{}"})).ok) return location.reload(); } catch (e) {}
    await new Promise(ok => setTimeout(ok, 500));
  }
  overlay("⚠", "Relancez MiniLab", "Fermez cette fenêtre puis rouvrez MiniLab avec son icône. Votre séance est enregistrée.");
}
async function askOpen(paths) {
  const names = paths.map(base).join(", ");
  const where = await sheet("📄", "Ouvrir " + names + " ?", "Choisissez où ouvrir le fichier.",
    el("p", {textContent: "Vous pourrez changer ce choix dans Paramètres > Séance."}),
    [["Annuler", null], ["Nouvelle fenêtre", "new"], ["Cette fenêtre", "here"]]);
  if (where === "here") for (const p of paths) await openPath(p);
  else if (where === "new") api("newwindow", {files: paths}).catch(e => print(e.message + "\n", "err"));
}
function superseded() {
  if (quitting) return;
  quitting = true;
  overlay("🗗", "MiniLab est ouvert dans une autre fenêtre", "Continuez dans la nouvelle fenêtre. Vous pouvez fermer celle-ci.");
  window.close();
}
const NEWS_KINDS = {nouveau: ["spark", "Nouveau"], "amélioré": ["gauge", "Amélioré"], "corrigé": ["check", "Corrigé"]};
const NEWS_ICONS = [[/fantôme|signature|sécur|fiable|installateur/i, "lock"], [/rapide|vitesse/i, "gauge"], [/doc/i, "book"], [/bienvenue|neuf|design|image/i, "palette"],
  [/langue/i, "language"], [/matlab|tri|cellule/i, "grid"], [/fin de ligne|erreur/i, "redo"], [/déboguer|point d.arrêt/i, "bug"], [/exercice/i, "cap"], [/donnée|csv/i, "dbLoad"], [/fichier|dossier/i, "folder"], [/graphi|courbe|figure/i, "chartLine"]];
function parseNews(items) {
  return (items && items.length ? items : ["Aucune note pour cette version."]).map(t => {
    const m = /^\[(nouveau|amélioré|corrigé)\]\s*/i.exec(t);
    const kind = m ? m[1].toLowerCase() : "nouveau", text = m ? t.slice(m[0].length) : t;
    const [head, ...rest] = text.split(" : ");
    return {kind, title: rest.length ? head : text, detail: rest.join(" : "), icon: (NEWS_ICONS.find(([re]) => re.test(text)) || [0, NEWS_KINDS[kind][0]])[1]};
  });
}
async function whatsNew(items) {
  const entries = parseNews(items);
  const sections = Object.keys(NEWS_KINDS).map(kind => {
    const list = entries.filter(e => e.kind === kind);
    if (!list.length) return "";
    return el("section", {className: "feat-group"},
      el("h4", {className: "kind " + kind}, el("span", {textContent: NEWS_KINDS[kind][1]}), el("b", {textContent: list.length})),
      ...list.map(e => el("div", {className: "feat"}, (() => { const t = el("div", {className: "ic"}); t.innerHTML = mlHTML(window.MiniIcons.svg(e.icon, 20)); return t; })(),
        el("div", {}, el("strong", {textContent: e.title}), e.detail ? el("span", {textContent: e.detail}) : ""))));
  });
  const done = modal("Quoi de neuf dans MiniLab ?", el("div", {className: "whatsnew"}, ...sections),
    [["Documentation", () => { setTimeout(() => window.openDocs(), 0); return null; }], ["Commencer", true]], "✨", "Version " + version + "|Les ajouts et améliorations de cette version.", "wide hero");
  api("seen").catch(() => {});
  return done;
}
async function integrityCheck() {
  const r = await api("integrity");
  let rows, icon, headline;
  if (!r.available) {
    icon = "ℹ"; headline = "Contrôle non disponible";
    rows = [el("p", {textContent: "Cette copie ne contient pas de liste d'empreintes : " + r.reason + "."}), el("p", {textContent: "Elle apparaît avec les versions publiées à partir de la 1.2.9."})];
  } else {
    const bad = [...r.damaged, ...r.missing, ...r.extra], good = !r.damaged.length && !r.missing.length;
    icon = good ? "✅" : "⚠"; headline = good ? "Installation intacte" : "Fichiers à réparer";
    rows = [el("p", {textContent: `${r.ok} fichiers sur ${r.listed} ont l'empreinte SHA-256 attendue (version ${r.version}).`}),
      ...(r.damaged.length ? [el("p", {className: "warn-line", textContent: "Modifiés ou abîmés : " + r.damaged.join(", ")})] : []),
      ...(r.missing.length ? [el("p", {className: "warn-line", textContent: "Manquants : " + r.missing.join(", ")})] : []),
      ...(r.extra.length ? [el("p", {textContent: "Fichiers en plus (sans danger en général) : " + r.extra.join(", ")})] : []),
      ...(bad.length && !good ? [el("p", {textContent: "Réinstallez MiniLab depuis le lien officiel ; vos données sont conservées."})] : []),
      el("small", {textContent: "Ce contrôle détecte un fichier abîmé ou modifié par erreur. La protection contre un fichier piégé reste la signature, vérifiée avant chaque installation."})];
  }
  await sheet(icon, headline, "Vérification des fichiers du programme", el("div", {}, ...rows), [["Fermer", true]]);
}
async function errorReport(draft = {text: "", technique: true}) {
  const what = el("textarea", {value: draft.text, className: "report-text", rows: 6, maxLength: 1500,
    placeholder: "Ce que vous faisiez, ce qui s'est passé, ce que vous attendiez."});
  what.setAttribute("aria-label", "Description du problème");
  const technique = el("input", {type: "checkbox", checked: draft.technique});
  const step = await sheet("🛈", "Signaler un problème", "Votre message va à l'auteur de MiniLab. N'y mettez ni mot de passe ni information personnelle.",
    el("div", {}, what, el("label", {className: "report-option"}, technique, el("span", {textContent: "Joindre la version de MiniLab et du système"})),
      el("div", {className: "buttons"}, el("button", {textContent: "Copier le rapport technique", onclick: async () => {
        const r = await api("report", {window: windowErrors});
        await navigator.clipboard.writeText(r.text); toast("✅", "Rapport copié.");
      }}), el("button", {textContent: "Voir les rapports de panne", onclick: () => { $("dlg").finish(null); showReports(); }}))),
    [["Annuler", null], ["Vérifier avant envoi", "next"]]);
  if (step !== "next") return;
  draft = {text: what.value, technique: technique.checked};
  let p;
  try { p = await api("report_preview", draft); }
  catch (e) { await message("⚠", "Message incomplet", e.message); return errorReport(draft); }
  const exact = JSON.stringify(p.message, null, 1);
  const ok = await sheet("🛈", "Voici exactement ce qui partira", p.blocked ? "Envoi désactivé en mode fantôme ou examen : vous pouvez copier le message." : "Noms d'utilisateur, chemins et adresses sont masqués.",
    el("pre", {className: "report", textContent: exact}),
    [["Modifier", "back"], ["Copier", "copy"], ...(p.blocked ? [["Fermer", null]] : [["Envoyer", "send"]])]);
  if (ok === "back") return errorReport(draft);
  if (ok === "copy") { await navigator.clipboard.writeText(exact); return void toast("✅", "Message copié."); }
  if (ok !== "send") return;
  try {
    const sent = await api("report_send", draft);
    await message("✅", "Message envoyé", "Merci. Référence à citer si vous en reparlez : " + sent.reference);
  } catch (e) { await message("⚠", "Message non envoyé", e.message); return errorReport(draft); }
}
/* Rapports de panne : rien ne part sans accord ; la fenêtre montre exactement ce qui serait envoyé. */
const reportView = list => el("div", {}, ...list.map(r => el("details", {},
  el("summary", {textContent: `${r.date} · ${r.rapport.genre}` + (r.rapport.cadres.length ? ` · ${r.rapport.cadres.at(-1).fichier}, ligne ${r.rapport.cadres.at(-1).ligne}` : "") + (r.fois > 1 ? ` · ×${r.fois}` : "")}),
  el("pre", {className: "report", textContent: r.rapport.cadres.map((c, i) => `${c.fichier}:${c.ligne}  ${r.lignes[i] || ""}`).join("\n")}),
  el("small", {textContent: "Contenu exact qui serait envoyé :"}),
  el("pre", {className: "report", textContent: JSON.stringify(r.rapport, null, 1)}))));
let askedReports = false;
async function offerReports() {
  if (settings.fantome || settings.examen || settings.rapports === "jamais" || !navigator.onLine || quitting) return;
  if (settings.rapports === "toujours") return void api("reports", {action: "auto"}).catch(() => {});
  if (askedReports || busy || $("dlg").open) return;          // on ne coupe ni un calcul ni une autre fenêtre ; une seule demande par séance
  const r = await api("reports").catch(() => null);
  if (!r || !r.pending || r.blocked) return;
  askedReports = true;
  const answer = await sheet("🛈", "MiniLab a rencontré un problème", "Voulez-vous envoyer le rapport à l'auteur ?",
    el("div", {}, el("p", {textContent: "Il contient l'endroit du code de MiniLab en cause, la version et le système. Aucun programme, fichier, nom de variable ni nom d'utilisateur."}),
      reportView(r.reports.filter(x => x.etat === "attente"))),
    [["Plus tard", "later"], ["Ne pas envoyer", "no"], ["Toujours envoyer", "always"], ["Envoyer", "yes"]]);
  if (answer === "no") return void api("reports", {action: "refuse"});
  if (answer === "always") settings = (await api("settings", {settings: {...settings, rapports: "toujours"}})).settings;
  if (answer === "always" || answer === "yes") {
    const sent = (await api("reports", {action: "send"})).sent;
    message("🛈", "Rapport", sent ? "Rapport envoyé. Merci." : "Envoi impossible pour le moment : le rapport reste sur votre ordinateur.");
  }
}
async function showReports() {
  const r = await api("reports");
  const answer = await sheet("🛈", "Rapports de problème", r.reports.length ? "Gardés sur cet ordinateur" : "Aucun problème enregistré",
    reportView(r.reports), r.reports.length ? [["Fermer", null], ["Tout effacer", "delete"]] : [["Fermer", null]]);
  if (answer === "delete") await api("reports", {action: "delete"});
}
function openSettings(startTab = 0) {
  const select = (value, options) => { const s = el("select", {}, ...options.map(([v, t]) => el("option", {value: v, textContent: t}))); s.value = value; return s; };
  const check = key => el("input", {type: "checkbox", checked: settings[key]});
  const f = {
    theme: select(settings.theme, [["clair", "Clair"], ["sombre", "Sombre"]]),
    police: el("input", {type: "number", min: 11, max: 24, value: settings.police}),
    format: select(settings.format, [["short", "short (4 décimales)"], ["long", "long (15 décimales)"]]),
    langue: select(settings.langue, [["auto", "Automatique (langue du système)"], ["fr", "Français"], ["en", "English"]]),
    fantome: check("fantome"),
    rapports: select(settings.rapports, [["demander", "Me demander à chaque fois"], ["toujours", "Toujours envoyer"], ["jamais", "Ne jamais envoyer"]]),
    economie_memoire: check("economie_memoire"),
    densite: select(settings.densite, [["confortable", "Confortable"], ["compact", "Compact"]]),
    animations: check("animations"), barre_etat: check("barre_etat"),
    tabulation: select(String(settings.tabulation || 4), [["2", "2 espaces"], ["3", "3 espaces"], ["4", "4 espaces"], ["8", "8 espaces"]]),
    limite_temps: el("input", {type: "number", min: 0, max: 86400, value: settings.limite_temps || 0}),
    fenetre_lancement: select(settings.fenetre_lancement, [["derniere", "Retrouver la dernière taille et position"], ["maximisee", "Toujours maximisée"], ["standard", "Toujours à la taille standard"]]),
    ouverture: select(settings.ouverture, [["meme", "Dans cette fenêtre (nouvel onglet)"], ["nouvelle", "Dans une nouvelle fenêtre"], ["demander", "Me demander à chaque fois"]]),
    propositions: check("propositions"), verification: check("verification"),
    rouvrir: check("rouvrir"), variables: check("variables"), historique: check("historique"),
    dossier: el("input", {value: settings.dossier, placeholder: "Documents/MiniLab", spellcheck: false}),
    maj_url: el("input", {value: settings.maj_url, readOnly: true, title: "Dépôt officiel (non modifiable)"}),
    maj_auto: check("maj_auto")};
  const row = (text, control, help) => el("label", {className: "row"}, el("span", {}, text, help ? el("small", {textContent: help}) : ""), control);
  const info = el("p", {className: "error"});
  const read = () => Object.fromEntries(Object.entries(f).map(([k, c]) => [k, c.type === "checkbox" ? c.checked : k === "police" ? parseInt(c.value, 10) || 14 : k === "tabulation" ? parseInt(c.value, 10) || 4 : k === "limite_temps" ? Math.max(0, parseInt(c.value, 10) || 0) : c.value.trim()]));
  const apply = async () => { settings = (await api("settings", {settings: read()})).settings; applySettings(); scheduleCheck(50); };
  const guard = fn => async () => { info.textContent = "Patientez…"; try { await fn(); } catch (e) { info.textContent = e.message; } };
  const button = (text, fn) => el("button", {textContent: text, onclick: guard(fn)});
  const file = el("input", {type: "file", accept: ".zip", hidden: true});
  file.onchange = guard(async () => {
    const data = await new Promise(ok => { const r = new FileReader(); r.onload = () => ok(r.result.split(",")[1]); r.readAsDataURL(file.files[0]); });
    const chosen = file.files[0].name;
    file.value = "";
    // la fenêtre des paramètres est remplacée par la confirmation
    if (!await confirmBox(`Installer « ${chosen} » ? Un fichier choisi à la main peut contenir n'importe quel programme : n'acceptez que s'il vient de la page officielle de MiniLab.`, "Installer", true)) return;
    installed(await installWithProgress("", () => api("update_file", {data}), false));
  });
  const parts = {seance: el("input", {type: "checkbox"}), reglages: el("input", {type: "checkbox"}), historique: el("input", {type: "checkbox"})};
  const reset = guard(async () => {
    const chosen = Object.keys(parts).filter(k => parts[k].checked);
    if (!chosen.length) throw new Error("Cochez ce que vous voulez réinitialiser.");
    const yes = await sheet("⚠", "Réinitialiser ?", "Cette action est définitive.",
      el("p", {textContent: chosen.includes("seance") ? "Les onglets non enregistrés seront perdus. Vos fichiers .m enregistrés ne sont pas supprimés." : "Vos fichiers .m ne sont pas supprimés."}),
      [["Annuler", false], ["Réinitialiser", true]]);
    if (!yes) return;
    await flushSession();
    quitting = true;                        // ne plus réenregistrer l'ancienne séance
    try { await api("reset", {parts: chosen}); }
    catch (e) { quitting = false; listen(); return message("⚠", "Réinitialisation impossible", e.message); }
    location.reload();
  });
  const extBox = el("div", {className: "ext-box"}), extFile = el("input", {type: "file", accept: ".zip,.json", multiple: true, hidden: true});
  const renderExt = async () => {
    let r;
    try { r = await api("ext_list"); } catch (e) { extBox.replaceChildren(el("p", {className: "error", textContent: e.message})); return; }
    const run = (fn, ok) => async () => { info.textContent = "Patientez…"; try { await fn(); info.textContent = ok || ""; } catch (e) { info.textContent = e.message; } renderExt(); };
    const cards = r.rows.map(x => {
      const state = x.quarantaine ? "⛔ Bloquée pour votre sécurité" : !x.version ? `Non installée · ≈ ${x.taille_mo} Mo` : x.actif ? `✔ Installée (version ${x.version})` : "⏸ Désactivée";
      const buttons = [];
      if (!x.version) buttons.push(el("button", {className: "primary", textContent: "Installer", onclick: run(async () => {
        if (settings.examen) throw new Error("Mode examen : les extensions sont désactivées.");
        if (settings.fantome) throw new Error("Mode fantôme actif : aucun téléchargement. Installez depuis un fichier.");
        await installExtension({id: x.id, titre: x.titre}); }, "✔ Extension installée.")}));
      if (x.version && x.quarantaine) buttons.push(el("button", {textContent: "Je comprends, réactiver", onclick: run(() => api("ext_toggle", {id: x.id, actif: true}), "Extension réactivée.")}));
      if (x.version && !x.quarantaine) buttons.push(el("button", {textContent: x.actif ? "Désactiver" : "Activer", onclick: run(() => api("ext_toggle", {id: x.id, actif: !x.actif}))}));
      if (x.version) buttons.push(el("button", {textContent: "Supprimer", className: "danger", onclick: run(async () => {
        if (await sheet("⚠", `Supprimer « ${x.titre} » ?`, "Elle pourra être réinstallée plus tard.", el("p", {textContent: "Vos programmes ne sont pas modifiés."}), [["Annuler", false], ["Supprimer", true]])) await api("ext_remove", {id: x.id}); })}));
      return el("div", {className: "ext-card" + (x.quarantaine ? " blocked" : "")},
        el("b", {textContent: x.titre}), el("small", {textContent: state}), el("p", {textContent: x.description}),
        x.quarantaine ? el("p", {className: "error", textContent: `Raison : ${x.quarantaine.raison || "comportement interdit"}. L'extension ne fonctionne plus tant que vous ne l'avez pas réactivée.`}) : "",
        el("div", {className: "buttons"}, ...buttons));
    });
    const log = r.journal.slice().reverse().map(j => el("li", {}, el("small", {textContent: `${j.t} · ${j.ext} · ${j.evt}`}), j.detail ? el("span", {textContent: " " + j.detail}) : ""));
    extBox.replaceChildren(
      el("p", {textContent: "Fonctions facultatives, téléchargées seulement si vous le demandez. Elles ne sont pas dans le fichier de base de MiniLab."}),
      el("p", {className: "badge", textContent: "🔒 Chaque extension est signée, vérifiée, analysée puis exécutée dans un processus isolé : sans Internet, sans accès à vos fichiers, sans lancement de programme."}),
      r.examen ? el("p", {className: "error", textContent: "Mode examen : les extensions sont désactivées."}) : "",
      r.ghost ? el("p", {className: "badge", textContent: "👻 Mode fantôme : téléchargement impossible ; installation depuis un fichier seulement."}) : "",
      ...cards,
      el("div", {className: "buttons"}, el("button", {textContent: "Installer depuis un fichier (.zip + .json signé)", onclick: () => extFile.click()}), extFile),
      el("details", {}, el("summary", {textContent: "Journal de sécurité (ce qui a été installé, refusé ou bloqué)"}),
        log.length ? el("ul", {className: "ext-log"}, ...log) : el("p", {textContent: "Rien à signaler."})));
  };
  extFile.onchange = async () => {
    const picked = [...extFile.files]; extFile.value = "";
    const zip = picked.find(f => f.name.toLowerCase().endsWith(".zip")), desc = picked.find(f => f.name.toLowerCase().endsWith(".json"));
    if (!zip || !desc) { info.textContent = "Choisissez ensemble l'archive .zip et sa description signée .json."; return; }
    const b64 = async f => { const bytes = new Uint8Array(await f.arrayBuffer()); let t = ""; for (let i = 0; i < bytes.length; i += 32768) t += String.fromCharCode(...bytes.subarray(i, i + 32768)); return btoa(t); };
    info.textContent = "Patientez…";
    try { await installExtension({id: "", titre: "extension"}, {data: await b64(zip), desc: await b64(desc)}); info.textContent = "✔ Extension installée."; }
    catch (e) { info.textContent = e.message; }
    renderExt();
  };
  const pages = [
    ["Apparence", [row("Langue", f.langue), row("Thème", f.theme), row("Taille du texte", f.police), row("Format des nombres", f.format),
      row("Densité de l'interface", f.densite, "Compact : plus de place pour le code sur un petit écran"),
      row("Animations", f.animations, "Mouvements légers à l'ouverture des fenêtres et au survol"),
      row("Barre d'état", f.barre_etat, "La ligne en bas de la fenêtre : dossier, variables, état du code")]],
    ["Éditeur", [row("Taille des tabulations", f.tabulation, "Espaces insérés par la touche Tab et par l'indentation automatique"),
      row("Propositions de fonctions", f.propositions), row("Signaler les erreurs pendant la frappe", f.verification)]],
    ["Séance", [row("Reprendre ma séance au démarrage", f.rouvrir, "Onglets, console, dossier courant"),
      row("Restaurer les variables", f.variables, "Nombres, booléens et textes"), row("Conserver l'historique", f.historique),
      row("Dossier de travail par défaut", f.dossier),
      row("Durée maximale d'un programme (secondes)", f.limite_temps, "0 = aucune limite ; le bouton Stop reste toujours disponible"),
      row("Fenêtre au lancement", f.fenetre_lancement, "Taille et position de MiniLab à l'ouverture"),
      row("Économiser la mémoire", f.economie_memoire, "Environ 10 % de mémoire en moins. À désactiver si l'affichage saccade. Pris en compte au prochain démarrage."),
      row("Fichier .m ouvert depuis l'Explorateur", f.ouverture, "Double-clic, « Ouvrir avec », glisser sur l'icône"),
      isWindows ? button("Associer les fichiers .m à MiniLab (double-clic + icône)", async () => {
        const r = await api("associate");
        info.textContent = r.default ? "✔ Fait : un double-clic sur un fichier .m l'ouvre dans MiniLab."
          : "Presque : Windows demande de confirmer. Clic droit sur un fichier .m > Ouvrir avec > MiniLab > Toujours.";
      }) : "",
      isWindows ? button("Ouvrir les applications par défaut de Windows", async () => { await api("defaultapps"); info.textContent = "Cherchez « .m » et choisissez MiniLab."; }) : ""]],
    ["Mises à jour", [el("p", {className: "badge", textContent: "Version installée : " + version}),
      row("Vérifier automatiquement", f.maj_auto, "Au démarrage et au retour d'Internet"), row("Source officielle", f.maj_url, "Non modifiable"),
      el("div", {className: "buttons"}, button("Vérifier maintenant", async () => { await apply(); if (settings.fantome) { info.textContent = "👻 Mode fantôme actif : aucune connexion."; return; } const r = await checkUpdate(false); if (r.available) offerUpdate(r); else info.textContent = "✔ MiniLab est à jour."; }),
        el("button", {textContent: "Installer un fichier .zip", onclick: () => file.click()}),
        button("Revenir à la version d'origine", async () => { await api("update_restore"); info.textContent = "Fait. Fermez puis rouvrez MiniLab."; }), file)]],
    ["Extensions", [extBox]],
    ["Confidentialité", [
      el("p", {textContent: "MiniLab n'envoie jamais vos programmes, vos fichiers ni aucune information personnelle. Ses seules connexions : la recherche des mises à jour, et les rapports de panne si vous les acceptez."}),
      row("Mode fantôme", f.fantome, "Coupe tout contact : aucune vérification ni téléchargement, même connecté à Internet"),
      row("Rapports de panne", f.rapports, "Uniquement les défauts de MiniLab, pas les erreurs de vos programmes"),
      el("div", {className: "buttons"}, el("button", {textContent: "Voir les rapports", onclick: showReports})),
      el("p", {className: "badge", textContent: "Le fonctionnement local (calculs, graphiques, fichiers) n'est jamais affecté."}),
      el("small", {textContent: "En mode fantôme, vous pouvez toujours installer une mise à jour reçue à la main (fichier .zip) depuis la page Mises à jour."})]],
    ["Réinitialiser", [el("p", {textContent: "Choisissez ce qu'il faut réinitialiser :"}),
      row("Séance", parts.seance, "Onglets, console, variables, fichiers récents"), row("Interface et paramètres", parts.reglages),
      row("Historique des commandes", parts.historique), el("div", {className: "buttons"}, el("button", {textContent: "Réinitialiser…", className: "danger", onclick: reset}))]],
    ["Aide", [el("div", {className: "buttons"}, el("button", {textContent: "Quoi de neuf", onclick: () => whatsNew(changes)}),
        el("button", {textContent: "Raccourcis clavier", onclick: help}), button("Signaler un problème", errorReport)),
      el("small", {textContent: "Vos données restent sur cet ordinateur : " + dataFolder})]]];
  const nav = el("nav"), content = el("div", {className: "pages"});
  let open = i => pages.forEach((_, k) => { nav.children[k].classList.toggle("on", k === i); content.children[k].hidden = k !== i; });
  pages.forEach(([name, items], i) => {
    nav.append(el("button", {onclick: () => { info.textContent = ""; open(i); }}, (() => { const t = el("i"); t.innerHTML = mlHTML(window.MiniIcons.svg(SETTINGS_ICONS[name] || "gear", 18)); return t; })(), el("span", {textContent: name})));
    content.append(el("section", {}, ...items));
  });
  let current = typeof startTab === "number" ? startTab : Math.max(0, pages.findIndex(p => p[0] === startTab));
  const open0 = open, none = el("p", {className: "none", textContent: "Aucun paramètre ne correspond à cette recherche.", hidden: true});
  const plain = t => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const search = el("input", {type: "search", className: "settings-search", placeholder: "Chercher un paramètre…", title: "Tapez un mot (langue, thème, mémoire…) pour voir les paramètres qui le contiennent"});
  search.oninput = () => {
    const q = plain(search.value.trim());
    if (!q) { for (const sec of content.children) for (const it of sec.children) it.hidden = false; none.hidden = true; open0(current); return; }
    let found = 0;
    for (const [k, sec] of [...content.children].entries()) {
      let any = 0;
      for (const it of sec.children) { const hit = plain(it.textContent).includes(q) || plain(pages[k][0]).includes(q); it.hidden = !hit; if (hit) any++; }
      sec.hidden = !any; found += any; nav.children[k].classList.remove("on");
    }
    none.hidden = found > 0;
  };
  open = i => { current = i; if (pages[i][0] === "Extensions") renderExt(); search.value = ""; for (const sec of content.children) for (const it of sec.children) it.hidden = false; none.hidden = true; open0(i); };
  open(current);
  const original = {...settings};
  for (const k of ["theme", "police", "densite", "animations", "barre_etat"]) f[k].addEventListener("change", () => { settings = {...settings, ...Object.fromEntries([k].map(x => [x, read()[x]]))}; applySettings(); });
  sheet("⚙", "Paramètres", "MiniLab " + version, el("div", {}, search, el("div", {className: "settings"}, nav, content), none, info), [["Annuler", false], ["Enregistrer", true]])
    .then(saved => { if (!saved) { settings = original; applySettings(); } });
  $("dlg").classList.add("wide");
  $("dlg").querySelector(".primary").onclick = guard(async () => { await apply(); $("dlg").finish(true); });
}

/* ---------------------------------------------------------------- sections et indentation */
function sectionBounds(lines, at) {
  let a = at, b = at + 1;
  while (a > 0 && !SECTION.test(lines[a])) a--;
  while (b < lines.length && !SECTION.test(lines[b]) && !/^\s*function\b/.test(lines[b])) b++;
  return [a, b];
}
async function runSection(advance = false) {
  if (busy) return;
  const d = doc(), lines = src.value.split("\n");
  const at = src.value.slice(0, src.selectionStart).split("\n").length - 1;
  const [a, b] = sectionBounds(lines, at);
  const firstFunction = lines.findIndex(l => /^\s*function\b/.test(l));
  // les lignes hors section sont vidées : les numéros des erreurs restent exacts
  const code = lines.map((l, i) => (i >= a && i < b) || (firstFunction >= 0 && i >= firstFunction) ? l : "").join("\n");
  d.runtime = null; render();
  print(`>> section : ${SECTION.test(lines[a]) ? lines[a].replace(/^\s*%%\s*/, "") || "ligne " + (a + 1) : "début du fichier"}\n`, "echo");
  if (advance && b < lines.length && SECTION.test(lines[b])) goLine(b + 1, 1);
  run(code, {file: d.name, echo: false});
}
function stripCode(line) {                    // retire textes et commentaires avant d'analyser
  return line.replace(/(^|[=(\[{,;:+\-*\/\s])'(?:[^'\n]|'')*'/g, "$1''").replace(/"(?:[^"\n]|"")*"/g, "''").replace(/(%|#|\.\.\.).*/, "");
}
function indentCode(text) {
  const lines = text.split("\n"), words = /\b(if|for|while|switch|try|function|end)\b/g;
  let opens = 0, ends = 0, depth0 = 0;
  for (const l of lines) {                    // les fonctions sont-elles fermées par « end » ?
    for (const m of stripCode(l).matchAll(/[()\[\]{}]|\b(if|for|while|switch|try|function|end)\b/g)) {
      if ("([{".includes(m[0])) depth0++; else if (")]}".includes(m[0])) depth0--; else if (!depth0) m[0] === "end" ? ends++ : opens++;
    }
  }
  const closedFunctions = ends >= opens;
  const stack = [];
  let brackets = 0, comment = false, continued = false;
  return lines.map(raw => {
    const t = raw.trim();
    if (comment) { if (t === "%}") comment = false; return raw; }
    if (t === "%{") { comment = true; return IND().repeat(stack.reduce((n, k) => n + (k === "switch" ? 2 : 1), 0)) + t; }
    if (brackets > 0) { for (const c of stripCode(t)) brackets += "([{".includes(c) ? 1 : ")]}".includes(c) ? -1 : 0; return raw; }
    const code = stripCode(t);
    const level = () => stack.reduce((n, k) => n + (k === "switch" ? 2 : k === "bare" ? 0 : 1), 0);
    if (/^function\b/.test(code) && !closedFunctions) stack.length = 0;
    let own = null, depth = 0, first = true;
    if (/^(else|elseif|catch)\b/.test(code)) own = level() - 1;
    else if (/^(case|otherwise)\b/.test(code)) own = level() - 1;
    for (const m of code.matchAll(/[()\[\]{}]|\b(if|for|while|switch|try|function|end)\b/g)) {
      const w = m[0];
      if ("([{".includes(w)) { depth++; continue; }
      if (")]}".includes(w)) { depth--; continue; }
      if (depth > 0) continue;
      if (w === "end") {
        const closed = stack.pop();
        if (first && m.index === 0) own = level();
      } else {
        if (own === null && first && m.index === 0) own = level();
        stack.push(w === "function" && !closedFunctions ? "bare" : w);
      }
      first = false;
    }
    if (own === null) own = level();
    if (!closedFunctions && stack.at(-1) === "bare" && !/^function\b/.test(code)) own = Math.max(own, 0);
    const extra = continued ? 1 : 0;
    continued = /\.\.\./.test(t.replace(/'[^']*'/g, "")) && !/^%/.test(t);
    brackets = Math.max(0, depth);
    return t ? IND().repeat(Math.max(0, own + extra)) + t : "";
  }).join("\n");
}
// ne remplace que la partie modifiée : « Rétablir » reste fiable dans la zone de texte
function rewrite(text) {
  const old = src.value;
  let a = 0, b = 0;
  while (a < old.length && a < text.length && old[a] === text[a]) a++;
  while (b < old.length - a && b < text.length - a && old[old.length - 1 - b] === text[text.length - 1 - b]) b++;
  if (old === text) return;
  src.focus(); src.setSelectionRange(a, old.length - b);
  const part = text.slice(a, text.length - b);
  if (part) insert(part); else document.execCommand("delete");
  if (src.value !== text) { src.setRangeText(part, a, old.length - b, "end"); src.dispatchEvent(new Event("input")); }   // repli si le navigateur refuse la commande
  hideComplete();
}
function indentFile() {
  const text = indentCode(src.value);
  if (text === src.value) return;
  const line = src.value.slice(0, src.selectionStart).split("\n").length;
  rewrite(text);
  goLine(line, 1);
}
function comment(on) {
  const v = src.value, a = v.lastIndexOf("\n", src.selectionStart - 1) + 1;
  let b = v.indexOf("\n", Math.max(src.selectionStart, src.selectionEnd - 1)); if (b < 0) b = v.length;
  const lines = v.slice(a, b).split("\n");
  const changed = lines.map(l => on ? "% " + l : SECTION.test(l) ? l : l.replace(/^(\s*)% ?/, "$1")).join("\n");
  rewrite(v.slice(0, a) + changed + v.slice(b));
  src.setSelectionRange(a, a + changed.length);
}
/* ---- Édition : opérations sur les lignes ; Exécution : outils de séance */
function lineRange() {
  const v = src.value, a = v.lastIndexOf("\n", src.selectionStart - 1) + 1;
  const last = src.selectionEnd > src.selectionStart ? src.selectionEnd - 1 : src.selectionStart;
  let b = v.indexOf("\n", Math.max(last, a)); if (b < 0) b = v.length;
  return [a, b];
}
function lineOp(kind) {
  src.focus();
  const v = src.value, [a, b] = lineRange(), text = v.slice(a, b);
  if (kind === "dup") { rewrite(v.slice(0, b) + "\n" + text + v.slice(b)); src.setSelectionRange(b + 1, b + 1 + text.length); }
  else if (kind === "del") { const end = b < v.length ? b + 1 : b, start = end === b && a > 0 ? a - 1 : a; rewrite(v.slice(0, start) + v.slice(end)); src.setSelectionRange(start, start); }
  else if (kind === "up") { if (a === 0) return; const pa = v.lastIndexOf("\n", a - 2) + 1; rewrite(v.slice(0, pa) + text + "\n" + v.slice(pa, a - 1) + v.slice(b)); src.setSelectionRange(pa, pa + text.length); }
  else if (kind === "down") { if (b >= v.length) return; let nb = v.indexOf("\n", b + 1); if (nb < 0) nb = v.length; const next = v.slice(b + 1, nb); rewrite(v.slice(0, a) + next + "\n" + text + v.slice(nb)); const na = a + next.length + 1; src.setSelectionRange(na, na + text.length); }
  saveSession();
}
function cleanFile() {
  const cleaned = src.value.replace(/[ \t]+$/gm, "").replace(/\n{3,}/g, "\n\n");
  if (cleaned === src.value) return toast("Rien à nettoyer");
  rewrite(cleaned); toast("Fichier nettoyé (Ctrl+Z pour annuler)");
}
async function runUntilHere() {
  if (busy) return;
  const end = src.value.indexOf("\n", src.selectionStart), code = src.value.slice(0, end < 0 ? undefined : end);
  if (code.trim()) { print(">> (jusqu'à la ligne " + (code.split("\n").length) + ")\n", "echo"); run(code, {echo: false}); }
}
function runTimed() {
  if (busy) return; const d = doc();
  if (!d.content.trim()) return;
  run("tic;\n" + d.content + "\nfprintf('Durée : %.3f s\\n', toc);", {file: d.name, echo: false});
}
async function askLimit() {
  const v = await askText("Limite de temps", String(settings.limite_temps || 0), "Secondes (0 = aucune limite, 86400 au plus)", "Appliquer");
  if (v === null || v === undefined || v === "") return;
  const n = Math.round(Number(v));
  if (!(n >= 0 && n <= 86400)) return message("⚠", "Valeur invalide", "Entrez un nombre de secondes entre 0 et 86400.");
  await quickSetting({limite_temps: n}); toast(n ? `Limite : ${n} s` : "Aucune limite de temps");
}
async function showVersions() {
  const d = doc();
  if (!d.path) return message("🕘", "Fichier non enregistré", "Enregistrez d'abord ce fichier : MiniLab garde ensuite ses 10 dernières versions à chaque enregistrement.");
  const r = await api("versions", {path: d.path});
  if (!r.versions.length) return message("🕘", "Aucune ancienne version", "Elles apparaissent quand vous enregistrez une modification de ce fichier.");
  const when = id => { const m = /^(\d{4})(\d\d)(\d\d)-(\d\d)(\d\d)(\d\d)/.exec(id); return m ? `${m[3]}/${m[2]}/${m[1]} ${m[4]}:${m[5]}:${m[6]}` : id; };
  const list = el("ul", {className: "bullets"}, ...r.versions.map(v => el("li", {}, el("a", {href: "#", textContent: `${when(v.id)} — ${v.size} octets`, onclick: async e => {
    e.preventDefault();
    try {
      const old = (await api("version_read", {path: d.path, id: v.id})).content.replace(/\r\n/g, "\n");
      $("dlg").close(); show(docs.indexOf(d)); rewrite(old); toast("Version restaurée dans l'éditeur (Ctrl+Z pour annuler, Ctrl+S pour l'enregistrer)");
    } catch (x) { message("⚠", "Lecture impossible", x.message); }
  }}))));
  modal("Anciennes versions de " + d.name, el("div", {}, el("p", {textContent: "Cliquez sur une version pour la remettre dans l'éditeur. Le fichier sur le disque ne change qu'à votre prochain enregistrement."}), list), [["Fermer", null]], "🕘", "10 versions au plus");
}
const EX = {
  eVersions: showVersions,
  eDup: () => lineOp("dup"), eDel: () => lineOp("del"), eUp: () => lineOp("up"), eDown: () => lineOp("down"),
  eTrim: cleanFile, eAll: () => { src.focus(); src.select(); },
  eCopyAll: async () => { try { await navigator.clipboard.writeText(src.value); toast("Fichier copié"); } catch (e) { src.focus(); src.select(); document.execCommand("copy"); } },
  xUntil: runUntilHere, xTime: runTimed,
  xAgain: () => { const c = history.length ? history[history.length - 1] : ""; if (c) run(c, {}); else toast("Aucune commande à relancer"); },
  xClearVars: async () => { if (await confirmBox("Effacer toutes les variables ?", "Effacer", true)) run("clear", {}); },
  xClearCon: () => run("clc", {}), xCloseFigs: () => run("close all", {}),
  xCd: async () => { const p = await pick("Choisir le dossier de travail", ""); if (p) chdir(p); },
  xLimit: askLimit};
for (const [id, f] of Object.entries(EX)) { const e = document.getElementById(id); if (e) e.onclick = () => { try { const r = f(); if (r && r.catch) r.catch(x => message("⚠", "Erreur", x.message)); } catch (x) { message("⚠", "Erreur", x.message); } }; }
function newSection() {
  src.focus();
  const a = src.value.lastIndexOf("\n", src.selectionStart - 1) + 1;
  src.setSelectionRange(a, a); insert("%% Nouvelle section\n"); hideComplete();
}

/* ---------------------------------------------------------------- valeur au survol */
let hoverTimer = 0, charWidth = 0;
function hideHover() { clearTimeout(hoverTimer); $("hover").hidden = true; }
function wordAt(x, y) {
  const r = src.getBoundingClientRect(), cs = getComputedStyle(src);
  const ctx = document.createElement("canvas").getContext("2d");
  ctx.font = `${cs.fontSize} ${cs.fontFamily}`; charWidth = ctx.measureText("m").width;
  const row = Math.floor((y - r.top - parseFloat(cs.paddingTop) + src.scrollTop) / lineHeight);
  const col = Math.floor((x - r.left - parseFloat(cs.paddingLeft) + src.scrollLeft) / charWidth);
  const line = src.value.split("\n")[row];
  if (line === undefined || col < 0) return "";
  for (const m of line.matchAll(/[A-Za-z_]\w*/g)) if (col >= m.index && col < m.index + m[0].length) {
    const before = stripCode(line.slice(0, m.index));
    return /%/.test(line.slice(0, m.index)) || (before.split("'").length % 2 === 0) ? "" : m[0];
  }
  return "";
}
src.addEventListener("mousemove", e => {
  hideHover();
  const x = e.clientX, y = e.clientY;
  hoverTimer = setTimeout(async () => {
    const name = wordAt(x, y), v = variables.find(v => v.name === name);
    if (!v) return;
    try {
      const r = await api("variable", {name});
      const tip = $("hover");
      tip.replaceChildren(el("b", {textContent: `${name}  ·  ${v.size} ${v.class}`}), el("pre", {textContent: r.text.split("\n").slice(0, 12).join("\n").slice(0, 900)}));
      tip.hidden = false;
      tip.style.left = Math.min(x + 12, innerWidth - tip.offsetWidth - 8) + "px";
      tip.style.top = Math.min(y + 16, innerHeight - tip.offsetHeight - 8) + "px";
    } catch (e) {}
  }, 450);
});
for (const type of ["mouseleave", "mousedown", "keydown", "scroll"]) src.addEventListener(type, hideHover);

/* ---------------------------------------------------------------- graphiques en un clic */
function plotVariable(kind) {
  const name = $("gVar").value;
  if (!name) return message("📈", "Aucun tableau à tracer", "Créez d'abord un vecteur, par exemple : y = (1:10).^2");
  const call = {plot: `plot(${name})`, bar: `bar(${name})`, hist: `hist(${name})`, scatter: `scatter(1:numel(${name}), ${name})`,
    pie: `pie(abs(${name}(:)))`, area: `area(${name})`, surf: `surf(${name})`, contour: `contour(${name})`}[kind];
  run(`figure; ${call}; title('${name}')${kind === "pie" || kind === "surf" ? "" : "; grid on"}`, {record: true});
}

/* ---------------------------------------------------------------- aide des fonctions */
let categories = [], operators = {};          // classement des fiches d'aide

/* ---------------------------------------------------------------- disposition */
const DEFAULT_LAYOUT = {left: 200, right: 330, hideLeft: false, hideRight: false, hideConsole: false, hideEditor: false, side: false};
const PRESETS = [                                   // nom, panneaux, part de l'éditeur
  ["Par défaut", {}, .6],
  ["Deux colonnes", {side: true}, .5],
  ["Éditeur et console", {hideLeft: true, hideRight: true}, .6],
  ["Éditeur seul", {hideLeft: true, hideRight: true, hideConsole: true}, .6],
  ["Fenêtre de commande seule", {hideLeft: true, hideRight: true, hideEditor: true}, .6],
  ["Console et variables", {hideEditor: true}, .6]];
let layout = {...DEFAULT_LAYOUT}, myLayouts = [], beforeZoom = null;
function applyLayout() {
  if (layout.hideEditor && layout.hideConsole) layout.hideConsole = false;
  $("left").hidden = $("splitLeft").hidden = layout.hideLeft;
  $("right").hidden = $("splitRight").hidden = layout.hideRight;
  $("console").hidden = layout.hideConsole;
  $("split").hidden = layout.hideConsole || layout.hideEditor;
  $("center").classList.toggle("noeditor", layout.hideEditor);
  $("center").classList.toggle("noconsole", layout.hideConsole);
  $("center").classList.toggle("side", layout.side && !layout.hideEditor && !layout.hideConsole);
  document.documentElement.style.setProperty("--left", (layout.hideLeft ? 0 : layout.left) + "px");
  document.documentElement.style.setProperty("--right", (layout.hideRight ? 0 : layout.right) + "px");
  for (const [id, key] of [["vLeft", "hideLeft"], ["vRight", "hideRight"], ["vConsole", "hideConsole"], ["vEditor", "hideEditor"]]) $(id).classList.toggle("on", !layout[key]);
}
function toggle(key) {
  layout[key] = !layout[key];
  if (key === "hideConsole" && layout.hideConsole) layout.hideEditor = false;
  if (key === "hideEditor" && layout.hideEditor) layout.hideConsole = false;
  applyLayout(); saveSession();
}
function useLayout(panels, split) {
  layout = {...DEFAULT_LAYOUT, left: layout.left, right: layout.right, ...panels};
  beforeZoom = null;
  applyLayout(); setSplit(split); saveSession();
}
// un fichier ouvert doit être visible, même si l'éditeur était masqué
function revealEditor() { if (!restoring && layout.hideEditor) { layout.hideEditor = false; applyLayout(); saveSession(); } }
// double-clic sur un titre : agrandir ce panneau, puis revenir
function zoom(panels) {
  if (beforeZoom) { const [old, split] = beforeZoom; useLayout(old, split); return; }
  const old = [{...layout}, splitRatio || .6];
  useLayout({hideLeft: true, hideRight: true, ...panels}, old[1]);
  beforeZoom = old;
}
function thumbnail(panels) {
  const l = {...DEFAULT_LAYOUT, ...panels};
  const center = el("span", {className: "c" + (l.side ? " side" : "")}, ...(l.hideEditor ? [] : [el("i", {className: "ed"})]), ...(l.hideConsole ? [] : [el("i", {className: "co"})]));
  return el("span", {className: "thumb"}, ...(l.hideLeft ? [] : [el("i", {className: "side-panel"})]), center, ...(l.hideRight ? [] : [el("i", {className: "side-panel wide-panel"})]));
}
function chooseLayout() {
  const card = (name, panels, split, remove) => {
    const b = el("button", {className: "layout-card", onclick: () => { $("dlg").finish(null); useLayout(panels, split); }}, thumbnail(panels), el("span", {textContent: name, className: remove ? "nofr" : ""}));
    return remove ? el("div", {className: "mine"}, b, el("button", {textContent: "✕", title: "Supprimer", className: "del", onclick: remove})) : b;
  };
  const mine = el("div", {className: "layouts"});
  const drawMine = () => mine.replaceChildren(...(myLayouts.length ? myLayouts.map((m, i) => card(m.name, m.layout, m.split, () => { myLayouts.splice(i, 1); saveSession(); drawMine(); }))
    : [el("p", {className: "muted", textContent: "Aucune disposition enregistrée."})]));
  const name = el("input", {placeholder: "Nom de la disposition", maxLength: 30});
  const keep = () => {
    const title = name.value.trim(); if (!title) return name.focus();
    myLayouts = [...myLayouts.filter(m => m.name !== title), {name: title, layout: {...layout}, split: splitRatio || .6}].slice(-8);
    name.value = ""; saveSession(); drawMine();
  };
  name.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); keep(); } };
  drawMine();
  modal("Dispositions des fenêtres", el("div", {}, el("div", {className: "layouts"}, ...PRESETS.map(p => card(...p))),
    el("h4", {textContent: "Mes dispositions"}), mine,
    el("div", {className: "save-layout"}, name, el("button", {textContent: "Enregistrer la disposition actuelle", onclick: keep})),
    el("p", {className: "muted", textContent: "Astuce : double-cliquez sur « Fenêtre de commande » ou sur la barre des onglets pour agrandir, puis encore pour revenir."})),
    [["Fermer", null]], "▦");
  $("dlg").classList.add("wide");
}
$("console").querySelector("h2").ondblclick = () => zoom({hideEditor: true});
$("tabs").addEventListener("dblclick", e => { if (e.target === $("tabs")) zoom({hideConsole: true}); });
for (const side of ["Left", "Right"]) $("split" + side).onpointerdown = e => {
  e.preventDefault();
  const move = ev => {
    const width = side === "Left" ? ev.clientX : innerWidth - ev.clientX;
    layout[side.toLowerCase()] = Math.round(Math.max(130, Math.min(width, innerWidth * .4)));
    applyLayout();
  };
  addEventListener("pointermove", move);
  addEventListener("pointerup", () => { removeEventListener("pointermove", move); saveSession(); }, {once: true});
};
async function quickSetting(changes) {
  try { settings = (await api("settings", {settings: {...settings, ...changes}})).settings; applySettings(); }
  catch (e) { message("⚠", "Réglage impossible", e.message); }
}

/* ---------------------------------------------------------------- barre à onglets */
function showRibbon(open) {
  document.body.classList.toggle("ruban-ferme", !open);
  $("bRibbon").setAttribute("aria-expanded", String(open));
}
function setRibbon(open) { showRibbon(open); if (settings.ruban !== open) void quickSetting({ruban: open}); }
const toggleRibbon = () => setRibbon(document.body.classList.contains("ruban-ferme"));
$("bRibbon").onclick = toggleRibbon;
for (const tab of $("menu").children) tab.ondblclick = toggleRibbon;
for (const tab of $("menu").children) tab.onclick = () => {
  setRibbon(true);
  for (const other of $("menu").children) other.classList.toggle("on", other === tab);
  for (const panel of document.querySelectorAll(".ribbon")) panel.hidden = panel.dataset.panel !== tab.dataset.tab;
};
const actions = {
  bRun2: runFile, bStop2: () => api("stop"), bClearVars: () => run("clear", {}), bUndo: () => { src.focus(); document.execCommand("undo"); },
  bRedo: () => { src.focus(); document.execCommand("redo"); }, bGoto: gotoLine, bComment: () => comment(true), bUncomment: () => comment(false),
  bIndent: indentFile, bSection: newSection, bRunSection: () => runSection(false), bNextSection: () => runSection(true),
  gPie: () => plotVariable("pie"), gArea: () => plotVariable("area"), gSurf: () => plotVariable("surf"), gContour: () => plotVariable("contour"),
  gPlot: () => plotVariable("plot"), gBar: () => plotVariable("bar"), gHist: () => plotVariable("hist"), gScatter: () => plotVariable("scatter"),
  gShow: () => figures.size ? showFigure(figures.has(figCurrent) ? figCurrent : [...figures.keys()][0]) : message("🖼", "Aucune figure", "Tracez d'abord un graphique."),
  gClose: () => run("close all", {}), vLeft: () => toggle("hideLeft"), vRight: () => toggle("hideRight"), vConsole: () => toggle("hideConsole"),
  vReset: () => useLayout({left: 200, right: 330}, .6), vLayout: chooseLayout, vEditor: () => toggle("hideEditor"),
  vTheme: () => quickSetting({theme: settings.theme === "sombre" ? "clair" : "sombre"}),
  bDiag: async () => {
    const r = await api("diagnostic"), en = I18N.lang === "en", icons = {ok: "✅", warn: "⚠", bad: "❌"};
    const worst = r.rows.some(x => x.level === "bad") ? "bad" : r.rows.some(x => x.level === "warn") ? "warn" : "ok";
    const table = el("table", {className: "data-table"}, ...r.rows.map(x => el("tr", {}, el("td", {textContent: icons[x.level]}), el("td", {}, el("b", {textContent: x.label[en ? 1 : 0]})), el("td", {textContent: x.detail}))));
    const copy = async () => { try { await navigator.clipboard.writeText("MiniLab " + version + "\n" + r.text); toast("Rapport copié"); } catch (e) { toast("Copie impossible"); } return false; };
    modal("Diagnostic", el("div", {}, el("div", {className: "data-scroll"}, table), el("small", {textContent: "Contrôle en lecture seule : rien n'est modifié ni envoyé."})),
      [["Copier le rapport", () => { copy(); return undefined; }], ["Fermer", null]], worst === "ok" ? "✅" : worst === "warn" ? "⚠" : "❌", "État de MiniLab");
  },
  bAbout: () => modal("MiniLab " + version, el("dl", {className: "about"},
    ...[["Données", dataFolder], ["Vie privée", "Tout reste sur votre ordinateur : aucun compte, aucune télémétrie."],
      ["Indépendance", "MiniLab est un logiciel indépendant, non affilié à The MathWorks, Inc. Matlab est une marque déposée de The MathWorks, Inc."],
      ["Composants libres", "Composants libres utilisés : voir le fichier THIRD_PARTY_NOTICES.md."]].flatMap(([k, v]) => [el("dt", {textContent: k}), el("dd", {textContent: v})])),
    [["Fermer", null]], "ℹ", "Calcul scientifique, libre et hors ligne"),
  bLookfor: async () => { const w = await askText("Chercher une fonction", "", "Mot-clé (ex. moyenne, matrix, plot)", "Chercher"); if (w) { $("cmd").value = "lookfor " + w.replace(/[^\wÀ-ÿ ]/g, ""); $("cmd").focus(); } },
  vFontReset: () => quickSetting({police: 14}),
  vSide: () => { layout.side = !layout.side; applyLayout(); saveSession(); },
  vFocus: () => zoom({hideConsole: true}),
  vProject: toggleProjection,
  vFull: () => { try { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); } catch (e) { toast("Plein écran indisponible"); } },
  vExam: () => quickSetting(settings.examen ? {examen: false, propositions: true, verification: true} : {examen: true, propositions: false, verification: false}),
  vBigger: () => quickSetting({police: settings.police + 1}), vSmaller: () => quickSetting({police: settings.police - 1}),
  bNews: () => whatsNew(changes), bIntegrity: () => integrityCheck().catch(e => message("⚠", "Vérification impossible", e.message)), bReport: () => errorReport().catch(e => message("⚠", "Rapport impossible", e.message)),
  bCheck: () => openSettings("Mises à jour")};
for (const [id, action] of Object.entries(actions)) { $(id).onclick = action; $(id).addEventListener("mousedown", e => e.preventDefault()); }

/* ---------------------------------------------------------------- notifications (locales, jamais envoyées) */
let notices = [], unread = 0, busySince = 0;
function drawBell() { $("bellCount").hidden = !unread; $("bellCount").textContent = unread; $("bBell").classList.toggle("news", unread > 0); }
addEventListener("langue", () => $("toasts").replaceChildren());   // pas de message dans l'ancienne langue
// Une icône de notification : dessin du jeu d'icônes si on le connaît, texte sinon.
// Une ligne de la liste de fichiers : icône dessinée + nom (le nom reste du texte simple).
function entryLi(isDir, name, handlers) {
  const i = el("i"); i.innerHTML = mlHTML(window.MiniIcons.svg(isDir ? "folder" : "file", 16));
  const li = el("li", handlers, i, el("span", {textContent: name, title: name}));
  li.dataset.dir = isDir ? "1" : "0";
  return li;
}
const SETTINGS_ICONS = {"Apparence": "palette", "Éditeur": "file", "Séance": "history", "Mises à jour": "refresh", "Extensions": "gear", "Confidentialité": "lock", "Réinitialiser": "reset", "Aide": "infoCircle"};
function glyph(icon) {
  const i = el("i");
  if (window.MiniIcons && window.MiniIcons.known(icon)) i.innerHTML = mlHTML(window.MiniIcons.byEmoji(icon, 18)); else i.textContent = icon;
  return i;
}
function toast(icon, text, action) {
  const box = el("div", {onclick: () => { box.remove(); if (action) action(); }},
    glyph(icon), el("span", {textContent: I18N.t(text)}));
  box.className = "nofr";
  $("toasts").append(box);
  while ($("toasts").children.length > 3) $("toasts").firstChild.remove();
  setTimeout(() => box.remove(), 6000);
}
// go : ce que fait un clic. Il est décrit (et non une fonction) pour survivre à un redémarrage.
function notify(icon, text, action, go = null) {
  const notice = {icon, text, at: Date.now(), time: new Date().toLocaleTimeString("fr-FR", {hour: "2-digit", minute: "2-digit"}), go, unread: true};
  if (action) Object.defineProperty(notice, "action", {value: action});
  if (go && go.kind === "update") notices = notices.filter(n => !(n.go && n.go.kind === "update"));
  notices.unshift(notice);
  notices.length = Math.min(notices.length, 30);
  unread = notices.filter(n => n.unread).length; drawBell(); drawNotices(); saveSession();
  if (!(go && go.kind === "news")) toast(icon, text, action || (go && (() => follow(go))));
}
async function follow(go) {
  if ($("dlg").open) $("dlg").finish(null);
  if (go.kind === "news") return whatsNew(changes);
  if (go.kind === "update") { const r = await checkUpdate(false); return r.available ? offerUpdate(r) : message("⬇", "Mises à jour", "✔ MiniLab est à jour."); }
  if (go.kind === "line") {
    try { if (!docs.some(d => d.name === go.file)) await openPath(join(folder, go.file)); } catch (e) { return; }
    const i = docs.findIndex(d => d.name === go.file);
    if (i >= 0) { revealEditor(); show(i); goLine(go.line, go.col); }
  }
}
const NOTICE_ACTIONS = {news: "Voir les nouveautés", update: "Voir la mise à jour", line: "Aller à la ligne"};
const NOTICE_KINDS = {"⚠": "warn", "✖": "warn", "✔": "ok", "⬇": "update", "✨": "update"};
function drawNotices() {
  const panel = $("notifPanel");
  if (panel.hidden) return;
  const close = () => { panel.hidden = true; };
  const today = new Date().toDateString();
  const row = n => {
    const act = n.action || (n.go && (() => follow(n.go)));
    const day = n.at && new Date(n.at).toDateString() !== today ? new Date(n.at).toLocaleDateString(I18N.lang === "en" ? "en-GB" : "fr-FR", {day: "numeric", month: "short"}) + " · " : "";
    const label = n.go ? NOTICE_ACTIONS[n.go.kind] : n.action ? "Ouvrir" : "";
    return el("li", {className: (NOTICE_KINDS[n.icon] || "info") + (n.fresh ? " fresh" : "")},
      glyph(n.icon),
      el("div", {}, el("p", {textContent: I18N.t(n.text), className: "nofr"}), el("small", {textContent: day + n.time, className: "nofr"}),
        label && act ? el("button", {className: "act", textContent: label, onclick: () => { close(); act(); }}) : ""),
      el("button", {className: "del", textContent: "✕", title: "Supprimer", onclick: e => { e.stopPropagation(); notices = notices.filter(x => x !== n); saveSession(); drawNotices(); }}));
  };
  panel.replaceChildren(el("div", {className: "head"}, el("strong", {textContent: "Notifications"}),
    notices.length ? el("button", {textContent: "Tout effacer", onclick: e => { e.stopPropagation(); notices = []; saveSession(); drawNotices(); }}) : ""),
    notices.length ? el("ul", {}, ...notices.map(row)) : el("p", {className: "empty", textContent: "Aucune notification pour le moment."}));
}
$("bGhost").onclick = () => openSettings("Confidentialité");
$("bBell").onclick = e => {
  e.stopPropagation();
  const panel = $("notifPanel");
  panel.hidden = !panel.hidden;
  if (panel.hidden) return;
  for (const n of notices) { Object.defineProperty(n, "fresh", {value: !!n.unread, writable: true, configurable: true}); n.unread = false; }
  unread = 0; drawBell(); drawNotices(); saveSession();
};
document.addEventListener("pointerdown", e => { if (!$("notifPanel").hidden && !e.target.closest("#notifPanel,#bBell")) $("notifPanel").hidden = true; });
addEventListener("keydown", e => { if (e.key === "Escape" && !$("notifPanel").hidden) { e.preventDefault(); e.stopImmediatePropagation(); $("notifPanel").hidden = true; } }, true);
// un calcul de plus de 5 secondes signale sa fin
function trackBusy(b) {
  if (b) busySince = busySince || Date.now();
  else {
    if (busySince && Date.now() - busySince > 30000 && !document.hasFocus()) {
      notify("✔", "Calcul terminé.");
      { document.title = "✔ " + I18N.t("Calcul terminé.") + " — MiniLab"; addEventListener("focus", () => document.title = "MiniLab", {once: true}); }
    }
    busySince = 0;
  }
}

/* ---------------------------------------------------------------- démarrage */
$("bNew").onclick = () => newDoc();
$("bOpen").onclick = open;
$("bRecent").onclick = showRecent;
$("bSave").onclick = () => save();
$("bSaveAs").onclick = () => save(true);
$("bRun").onclick = runFile;
$("bSel").onclick = runSelection;
$("bStop").onclick = () => api("stop");
$("bFind").onclick = openFind;
$("bSettings").onclick = () => openSettings(0);
$("bHelp").onclick = help;
$("fNext").onclick = findNext;
$("fOne").onclick = replaceOne;
$("fAll").onclick = replaceAll;
$("fClose").onclick = () => { $("find").hidden = true; src.focus(); };
$("fText").onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); findNext(); } if (e.key === "Escape") $("fClose").onclick(); };
$("folder").onkeydown = async e => { if (e.key !== "Enter") return; const t = e.target.value; e.target.blur(); await chdir(t.trim().replace(/^"|"$/g, "")); files(); };
$("bClc").onclick = clearConsole;
$("sbFolder").onclick = () => $("xCd").click();
$("bConCopy").onclick = () => navigator.clipboard.writeText($("out").innerText).then(() => toast("Console copiée"), () => toast("Copie impossible"));
$("bConClear").onclick = clearConsole;
$("bHist").onclick = async () => { await api("clear_history"); history = []; histPos = 0; drawHistory(); };
addEventListener("keydown", e => {
  const k = e.key.toLowerCase(), ctrl = e.ctrlKey || e.metaKey, t = document.activeElement;
  // Ctrl+C arrête l'exécution, sauf si du texte est sélectionné (alors il est copié)
  const selected = (t && t.selectionStart !== undefined && t.selectionStart !== t.selectionEnd) || String(getSelection()) !== "";
  if (busy && (e.key === "Pause" || (ctrl && k === "c" && !selected))) {
    e.preventDefault(); print("^C\n"); if ($("dlg").open) $("dlg").finish(null); api("stop"); return;
  }
  if (ctrl && ["s", "o", "f", "g", "l", "r", "p"].includes(k) || ["F1", "F3", "F5", "F9"].includes(e.key)) e.preventDefault();
  if ($("dlg").open) return;
  if (e.key === "F5") runFile();
  else if (e.key === "F9") runSelection();
  else if (ctrl && e.key === "F1") toggleRibbon();
  else if (e.key === "F1") (window.helpAt || help)();
  else if (e.key === "F3") findNext();
  else if (ctrl && k === "s") save(e.shiftKey);
  else if (ctrl && k === "o") open();
  else if (ctrl && e.altKey && k === "n") { e.preventDefault(); newDoc(); }
  else if (e.altKey && k === "w") { e.preventDefault(); closeDoc(cur); }
  else if (ctrl && k === "f") openFind();
  else if (ctrl && k === "g") gotoLine();
  else if (ctrl && k === "i") { e.preventDefault(); indentFile(); }
  else if (ctrl && e.key === "Enter" && t === src) { e.preventDefault(); runSection(false); }
  else if (ctrl && k === "l") clearConsole();
  else if (ctrl && k === "r" && t === src) src.dispatchEvent(new KeyboardEvent("keydown", {key: "/", ctrlKey: true}));
});
// taille et position de la fenêtre : mémorisées pour la prochaine ouverture (envoyées seulement si elles changent)
let geoLast = "", geoTimer = 0;
function reportGeometry() {
  if (quitting || document.hidden) return;
  const max = outerWidth >= screen.availWidth - 4 && outerHeight >= screen.availHeight - 4;
  const g = {w: outerWidth, h: outerHeight, x: screenX, y: screenY, max};
  const key = JSON.stringify(g);
  if (key !== geoLast) { geoLast = key; api("geometry", g).catch(() => {}); }
}
addEventListener("resize", () => { clearTimeout(geoTimer); geoTimer = setTimeout(reportGeometry, 700); });
setInterval(reportGeometry, 4000);      // un déplacement ne déclenche aucun événement
// Pas d'invite d'Edge à la fermeture : la séance (fichiers non enregistrés compris) est sauvegardée en continu
// puis proposée au prochain démarrage. Les raccourcis propres au navigateur sont remplacés par ceux de MiniLab.
addEventListener("keydown", e => {
  const k = e.key.toLowerCase(), c = e.ctrlKey || e.metaKey;
  if (k === "f12" || (c && e.shiftKey && "ijcdn".includes(k)) || (c && "pujdhg".includes(k) && !e.shiftKey && !e.altKey && !"g".includes(k))) { e.preventDefault(); return; }
  if (c && (k === "+" || k === "=" )) { e.preventDefault(); quickSetting({police: settings.police + 1}); }
  else if (c && (k === "-" || k === "_")) { e.preventDefault(); quickSetting({police: settings.police - 1}); }
  else if (c && k === "0") { e.preventDefault(); quickSetting({police: 14}); }
}, true);
let wheelAt = 0;
addEventListener("wheel", e => { if (e.ctrlKey) { e.preventDefault(); if (Date.now() - wheelAt < 150) return; wheelAt = Date.now(); quickSetting({police: settings.police + (e.deltaY < 0 ? 1 : -1)}); } }, {passive: false});
addEventListener("pagehide", () => {
  if (quitting) return;
  const headers = {"X-Jeton": token, "X-Fenetre": windowId};
  const body = JSON.stringify({session: sessionData()});
  if (!restoring && body.length < 60000) fetch("/api/session", {method: "POST", keepalive: true, headers, body}).catch(() => {});
  fetch("/api/bye", {method: "POST", keepalive: true, headers, body: "{}"}).catch(() => {});
});
const autoCheck = atOpen => { if (settings.maj_url && settings.maj_auto && !settings.fantome && navigator.onLine && !quitting) checkUpdate(true, atOpen === true); };
addEventListener("online", () => { autoCheck(); offerReports(); });
setTimeout(() => offerReports(), 8000);
setInterval(() => autoCheck(), 6 * 3600 * 1000);

// l'écran de chargement reste au moins un court instant, pour éviter un simple clignotement
async function hideSplash() {
  const splash = $("splash");
  await new Promise(ok => setTimeout(ok, Math.max(0, 900 - performance.now())));
  splash.classList.add("gone");
  setTimeout(() => splash.remove(), 400);
}
// Barre d'état : où je travaille, ce que j'ai en mémoire, l'état du code ouvert.
function drawStatusBar() {
  const base = folder ? folder.replace(/[\\/]+$/, "").split(/[\\/]/).pop() || folder : "";
  $("sbFolder").textContent = base; $("sbFolder").title = folder ? folder : "";
  $("sbVars").textContent = variables.length ? `${variables.length} variable${variables.length > 1 ? "s" : ""}` : "Aucune variable";
  const list = problemsOf(doc()).filter(p => !p.soft), errors = list.filter(p => p.severity === "error").length, warns = list.length - errors;
  const el_ = $("sbIssues");
  el_.className = errors ? "bad" : warns ? "warn" : "ok";
  el_.textContent = errors ? `${errors} erreur${errors > 1 ? "s" : ""}` : warns ? `${warns} avertissement${warns > 1 ? "s" : ""}` : "Code sans remarque";
  $("sbExam").hidden = !settings.examen;
}
function drawPosition() {
  const before = src.value.slice(0, src.selectionStart);
  const line = before.split("\n").length, col = before.length - before.lastIndexOf("\n");
  const picked = src.selectionEnd - src.selectionStart;
  $("pos").textContent = `Ligne ${line}, colonne ${col}` + (picked ? ` · ${picked} caractères sélectionnés` : "");
}
let lastCaretLine = 0;
document.addEventListener("selectionchange", () => {
  if (document.activeElement !== src) return;
  drawPosition();
  const n = caretLine();
  if (n !== lastCaretLine) { lastCaretLine = n; const d = doc(); if (d && d.problems && d.problems.length) renderSoon(); }
});
src.addEventListener("input", drawPosition);

(async () => {
  try {
    const r = await api("init");
    $("splashStep").textContent = "Restauration de votre travail…";
    ({functions, keywords, history, variables, folder, settings, version, places, changes} = r);
    isWindows = r.windows; dataFolder = r.data;
    since = r.next; histPos = history.length; categories = r.categories; operators = r.operators; window.DOC_DATA = {results: r.results || {}, notes: r.notes || {}};
    applySettings(); drawHistory(); drawVars(); files();
    await restoreSession(r);
    print(`Bienvenue dans MiniLab ${version}. Tapez une commande, « help », ou F1 pour les raccourcis.\n`, "", false);
    for (const f of r.files) await openPath(f);
    restoring = false; saveSession(); scheduleCheck(50);
    cmd.focus(); listen();
    drawPosition();
    api("ready").catch(() => {});
    if (r.failed) {
      print(`La mise à jour ${r.failed} n'a pas démarré correctement : MiniLab est resté sur la version ${r.version}.\n`, "err", false);
      notify("⚠", `La mise à jour ${r.failed} n'a pas démarré correctement : MiniLab est resté sur la version ${r.version}.`);
    }
    if (r.news) notify("✨", `MiniLab ${r.version} est installée : voir les nouveautés.`, null, {kind: "news"});
    await hideSplash();
    const welcomed = window.startPlus ? await window.startPlus() : false;
    if (r.news && !welcomed) await whatsNew(r.news);
    autoCheck(true);
  } catch (e) { $("splash").remove(); document.body.textContent = e.message; }
})();

/* Boîtes demandées par un script (inputdlg, questdlg, listdlg, uigetfile, msgbox…). Le texte du script est
   toujours posé en textContent, jamais interprété comme du HTML. */
window.scriptDialog = async ev => {
  const body = el("div", {className: "script-dialog"});
  const line = text => el("p", {textContent: text, style: "white-space:pre-wrap;margin:0 0 8px"});
  const stacked = "display:flex;flex-direction:column;gap:4px;margin:0 0 12px";
  if (ev.text) body.append(line(ev.text));
  let buttons = [["OK", () => null], ["Annuler", () => null]];
  if (ev.box === "input") {
    const fields = ev.prompts.map((p, i) => el("input", {type: "text", value: ev.defaults[i] || ""}));
    body.append(...fields.map((f, i) => el("label", {style: stacked}, ev.prompts[i], f)));
    buttons = [["OK", () => fields.map(f => f.value)], ["Annuler", () => null]];
    body.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); $("dlg").finish(fields.map(f => f.value)); } });
  } else if (ev.box === "buttons") {
    buttons = ev.buttons.map(b => [b, () => b]);
  } else {
    const files = ev.box === "file";
    const items = files ? ev.files : ev.items;
    const list = el("select", {size: Math.min(12, Math.max(4, items.length)), multiple: !files && ev.multiple, style: "width:100%"},
      ...items.map((t, i) => el("option", {value: String(i), textContent: t})));
    if (files) {
      const name = el("input", {type: "text", value: ev.default || "", style: "width:100%"});
      list.onchange = () => { if (list.selectedIndex >= 0) name.value = items[list.selectedIndex]; };
      body.append(line(ev.folder), list, el("label", {style: stacked}, "Nom", name));
      buttons = [[ev.save ? "Enregistrer" : "Ouvrir", () => name.value.trim() || null], ["Annuler", () => null]];
    } else {
      body.append(list);
      buttons = [["OK", () => [...list.selectedOptions].map(o => Number(o.value) + 1)], ["Annuler", () => null]];
    }
  }
  $("status").textContent = "En attente d'une réponse";
  const answer = await modal(ev.title, body, buttons);
  api("input", {text: JSON.stringify(answer === undefined ? null : answer)});
};
window.scriptNotice = ev => {
  modal(ev.title, el("p", {textContent: ev.text, style: "white-space:pre-wrap"}), [["Fermer", () => null]]);
};
