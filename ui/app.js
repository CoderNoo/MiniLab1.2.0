"use strict";
const $ = id => document.getElementById(id);
const token = location.hash.slice(1) || sessionStorage.getItem("jeton") || "";
try { sessionStorage.setItem("jeton", token); } catch (e) {}

async function api(name, data = {}) {
  const r = await fetch("/api/" + name, {method: "POST", headers: {"X-Jeton": token}, body: JSON.stringify(data)});
  if (!r.ok) throw new Error("Accès refusé : relancez MiniLab.");
  const j = await r.json();
  if (j.error) throw new Error(j.error);
  return j;
}
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e; };
const esc = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

let functions = {}, keywords = [], history = [], histPos = 0, variables = [], folder = "";
let busy = false, awaiting = false, since = 0;
let isWindows = false;
let settings = {}, version = "", dataFolder = "", places = [], lineHeight = 20;

/* ---------------------------------------------------------------- coloration */
const TOKEN = /(%.*|#.*)|(\.\.\..*)|("(?:[^"\n]|"")*"?)|('(?:[^'\n]|'')*'?)|([A-Za-z_À-ÿ][\wÀ-ÿ]*)|((?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?[ij]?)/g;
let marks = new Map();
function highlight(code, withMarks = true) {
  if (!withMarks) marks = new Map();
  let block = false;
  const userVars = new Set(variables.map(v => v.name));
  for (const m of code.matchAll(/^\s*([A-Za-z_]\w*)\s*=(?!=)/gm)) userVars.add(m[1]);
  return code.split("\n").map((line, index) => {
    const mark = marks.get(index + 1);
    const wrap = html => mark ? `<span class="${mark === "error" ? "le" : "lw"}">${html || " "}</span>` : html;
    const t = line.trim();
    if (t === "%{") block = true;
    if (block) { if (t === "%}") block = false; return wrap(`<span class="c">${esc(line)}</span>`); }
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
  cur = i;
  src.value = doc().content;
  src.scrollTop = src.scrollLeft = 0;
  render(); tabs(); src.focus(); scheduleCheck(50); saveTabs();
}
function tabs() {
  $("tabs").replaceChildren(...docs.map((d, i) => {
    const x = el("span", {textContent: "✕", onclick: e => { e.stopPropagation(); closeDoc(i); }});
    return el("div", {className: "tab" + (i === cur ? " on" : ""), onclick: () => show(i), title: d.path || ""},
      d.name + (d.content !== d.saved ? " •" : ""), x);
  }));
}
async function closeDoc(i) {
  if (docs[i].content !== docs[i].saved && !await confirmBox(`Fermer « ${docs[i].name} » sans enregistrer ?`)) return;
  docs.splice(i, 1);
  saveDrafts(); saveTabs();
  if (!docs.length) return newDoc();
  show(Math.min(i < cur ? cur - 1 : cur, docs.length - 1));
}
function render() {
  const d = doc(), list = problemsOf(d);
  marks = new Map();
  for (const p of list) if (marks.get(p.line) !== "error") marks.set(p.line, p.severity);
  $("hl").innerHTML = highlight(src.value) + "\n\n";
  const n = src.value.split("\n").length;
  $("gutter").innerHTML = Array.from({length: n}, (_, i) => {
    const m = marks.get(i + 1);
    if (!m) return i + 1;
    const tip = esc(list.filter(p => p.line === i + 1).map(p => p.message).join(" | ")).replace(/"/g, "&quot;");
    return `<span class="${m === "error" ? "bad" : "warn"}" title="${tip}">${i + 1}</span>`;
  }).join("\n");
  drawProblems(list);
  sync();
}
function problemsOf(d) { return d ? [...(d.runtime ? [d.runtime] : []), ...(settings.verification ? d.problems || [] : [])] : []; }
function drawProblems(list) {
  const panel = $("problems");
  panel.hidden = !list.length;
  panel.replaceChildren(...list.map(p => {
    const row = el("div", {className: p.severity, onclick: () => goLine(p.line, p.col)},
      el("b", {textContent: (p.severity === "error" ? "✖ " : "⚠ ") + "Ligne " + p.line}),
      el("span", {}, p.message + " ", el("small", {textContent: p.advice || ""})));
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
function scheduleCheck(delay = 600) {          // vérification pendant la frappe
  clearTimeout(checkTimer);
  checkTimer = setTimeout(async () => {
    const d = doc(), code = d.content;
    if (!settings.verification) return;
    try {
      const r = await api("check", {code, path: d.path});
      if (d.content === code) { d.problems = r.problems; if (d === doc()) render(); }
    } catch (e) {}
  }, delay);
}
function sync() { $("hl").scrollTop = src.scrollTop; $("hl").scrollLeft = src.scrollLeft; $("gutter").scrollTop = src.scrollTop; }
function insert(text) { if (!document.execCommand("insertText", false, text)) { src.setRangeText(text, src.selectionStart, src.selectionEnd, "end"); src.dispatchEvent(new Event("input")); } }
function goLine(n, col) {
  const [start, end] = lineRange(n);
  src.focus();
  if (col) src.setSelectionRange(Math.min(start + col - 1, end), end); else src.setSelectionRange(start, end);
  src.scrollTop = Math.max(0, (n - 5) * lineHeight); sync();
}
src.addEventListener("input", () => { doc().content = src.value; doc().runtime = null; render(); tabs(); complete(src); saveDrafts(); scheduleCheck(); showSignature(src); });
src.addEventListener("scroll", () => { sync(); hideComplete(); });
src.addEventListener("click", hideComplete);
src.addEventListener("keydown", e => {
  if (completeKey(e, true)) return;
  const a = src.selectionStart, v = src.value;
  const lineStart = v.lastIndexOf("\n", a - 1) + 1;
  if (e.key === "Tab" && !e.shiftKey) { e.preventDefault(); insert("    "); }
  else if (e.key === "Enter" && !e.ctrlKey) {                     // indentation automatique
    e.preventDefault();
    const line = v.slice(lineStart, a);
    let indent = line.match(/^\s*/)[0];
    if (/^\s*(if|for|while|switch|function|try|else|elseif|case|otherwise|catch)\b/.test(line) && !/\bend\s*[;,]?\s*(%.*)?$/.test(line)) indent += "    ";
    insert("\n" + indent);
  } else if (e.ctrlKey && (e.key === "/" || e.key === ":")) {      // commenter / décommenter
    e.preventDefault();
    let end = v.indexOf("\n", Math.max(a, src.selectionEnd - 1)); if (end < 0) end = v.length;
    const lines = v.slice(lineStart, end).split("\n");
    const off = lines.every(l => /^\s*%/.test(l));
    src.setSelectionRange(lineStart, end);
    insert(lines.map(l => off ? l.replace(/^(\s*)% ?/, "$1") : "% " + l).join("\n"));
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
  const prefix = [...names.keys()].filter(n => n.toLowerCase().startsWith(w) && n !== word).sort((a, b) => a.length - b.length || a.localeCompare(b));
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
  tip.textContent = functions[name].usage + " — " + functions[name].doc;
  tip.hidden = false;
  const [x, y] = caretXY(t);
  tip.style.left = Math.max(0, Math.min(x, innerWidth - tip.offsetWidth - 8)) + "px";
  tip.style.top = Math.max(0, y - lineHeight - tip.offsetHeight - 2) + "px";
}
for (const type of ["blur", "scroll"]) addEventListener(type, () => { $("signature").hidden = true; }, true);

/* ---------------------------------------------------------------- fenêtre de commande */
const cmd = $("cmd");
function print(text, cls) {
  const out = $("out");
  const n = el("span", {textContent: text, className: cls || ""});
  out.append(n);
  while (out.childNodes.length > 3000) out.firstChild.remove();
  $("scroll").scrollTop = $("scroll").scrollHeight;
  return n;
}
function fit() { cmd.rows = cmd.value.split("\n").length; }
function setCmd(v) { cmd.value = v; fit(); cmd.focus(); cmd.setSelectionRange(v.length, v.length); }
function setBusy(b) {
  busy = b;
  $("bRun").disabled = $("bSel").disabled = b;
  $("bStop").disabled = !b;
  $("status").textContent = b ? "Exécution en cours…" : "Prêt";
  if (!b) { awaiting = false; $("prompt").textContent = ">>"; }
}
async function run(code, {file = null, record = false, echo = true} = {}) {
  if (busy) return;
  setBusy(true);
  if (echo) print(">> " + code.replace(/\n/g, "\n   ") + "\n", "echo");
  if (record) { history.push(code); drawHistory(); }
  histPos = history.length;
  try { if (!(await api("run", {code, file, record})).ok) print("Une exécution est déjà en cours.\n", "err"); }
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
    } catch (e) {
      $("status").textContent = "MiniLab est fermé — relancez-le.";
      await new Promise(ok => setTimeout(ok, 3000));
    }
  }
}
function showError(ev) {
  if (!ev.message) return;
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
  const mine = {severity: "error", line: ev.line, col: ev.col, message: "À l'exécution : " + ev.message, advice: ev.advice, fix: ev.fix};
  const reveal = async () => {
    if (find() < 0) await openPath(join(folder, ev.file));
    const i = find();
    if (i >= 0) { docs[i].runtime = mine; show(i); goLine(ev.line, ev.col); }
  };
  if (inFile && ev.line) {
    block.append(el("button", {textContent: "Aller à la ligne", onclick: e => { e.stopPropagation(); reveal(); }}));
    const i = find();
    if (i >= 0) { docs[i].runtime = mine; if (i === cur) render(); }
  }
  if (ev.fix) for (const word of ev.fix[1].slice(0, 3)) {
    const [bad] = ev.fix;
    block.append(el("button", {textContent: `Remplacer ${bad} par ${word}`, onclick: async e => {
      e.stopPropagation();
      if (inFile) { await reveal(); applyFix(ev.line, bad, word); }
      else setCmd(ev.command.replace(new RegExp(`(?<![\\w.])${bad}(?!\\w)`), word));
    }}));
  }
  $("out").append(block);
  $("scroll").scrollTop = $("scroll").scrollHeight;
}
function handle(ev) {
  if (ev.type === "out") print(ev.text);
  else if (ev.type === "clc") $("out").replaceChildren();
  else if (ev.type === "edit") ev.path ? editPath(ev.path) : newDoc();
  else if (ev.type === "input") { awaiting = true; $("prompt").textContent = ev.prompt || "? "; $("status").textContent = "En attente d'une saisie"; cmd.focus(); }
  else if (ev.type === "error") showError(ev);
  else if (ev.type === "figure") { figures.set(ev.number, ev.png); showFigure(ev.number); }
  else if (ev.type === "figures") { for (const n of [...figures.keys()]) if (!ev.open.includes(n)) figures.delete(n); if (!figures.has(figCurrent)) figures.size ? showFigure([...figures.keys()][0]) : $("figures").hidden = true; }
  else if (ev.type === "done") {
    setBusy(false); variables = ev.variables; drawVars(); render();
    folder = ev.folder; files();
  }
}

/* ---------------------------------------------------------------- panneaux */
function drawVars() {
  $("vars").querySelector("tbody").replaceChildren(...variables.map(v => el("tr", {onclick: async () => {
    const r = await api("variable", {name: v.name});
    modal(v.name, el("pre", {textContent: r.text}), [["Fermer", null]]);
  }}, ...[v.name, v.value, v.size, v.class].map(t => el("td", {textContent: t, title: t})))));
}
function drawHistory() {
  const h = $("history");
  h.replaceChildren(...history.slice(-200).map(c => el("li", {textContent: c, title: c, onclick: () => setCmd(c), ondblclick: () => { setCmd(""); run(c, {record: true}); }})));
  h.scrollTop = h.scrollHeight;
}
async function files() {
  try {
    const r = await api("list", {folder});
    if (document.activeElement !== $("folder")) $("folder").value = r.folder;
    $("files").replaceChildren(
      el("li", {textContent: "📁 ..", onclick: () => chdir(r.parent)}),
      ...r.dirs.map(d => el("li", {textContent: "📁 " + d, onclick: () => chdir(join(r.folder, d))})),
      ...r.files.map(f => el("li", {textContent: "📄 " + f, onclick: () => openPath(join(r.folder, f))})));
  } catch (e) { $("files").replaceChildren(el("li", {textContent: e.message})); }
}
async function chdir(path) { if (busy) return; try { folder = (await api("chdir", {folder: path})).folder; files(); } catch (e) { print(e.message + "\n", "err"); } }

/* ---------------------------------------------------------------- fichiers */
function modal(title, body, buttons) {
  const d = $("dlg");
  if (d.open) d.close();
  return new Promise(done => {
    const finish = v => { d.close(); done(v); };
    d.replaceChildren(el("h3", {textContent: title}), body,
      el("div", {className: "actions"}, ...buttons.map(([label, value]) => el("button", {textContent: label, onclick: () => finish(typeof value === "function" ? value() : value)}))));
    d.oncancel = () => done(null);
    d.showModal();
    d.finish = finish;
  });
}
const confirmBox = text => modal("Confirmation", el("p", {textContent: text}), [["Annuler", false], ["Oui", true]]);

async function pick(title, saveName) {
  let at = folder;
  const where = el("input", {spellcheck: false, placeholder: "Collez le chemin d'un dossier ou d'un fichier"});
  const list = el("ul"), error = el("p", {className: "error"});
  const input = el("input", {value: saveName || "", placeholder: "nom_du_fichier.m ou chemin complet", spellcheck: false});
  const fail = e => { error.textContent = e.message; };
  async function fill(path) {
    try {
      const r = await api("list", {folder: path});
      at = where.value = r.folder; error.textContent = "";
      list.replaceChildren(el("li", {textContent: "📁 ..", onclick: () => fill(r.parent)}),
        ...r.dirs.map(d => el("li", {textContent: "📁 " + d, onclick: () => fill(join(at, d))})),
        ...r.files.map(f => el("li", {textContent: "📄 " + f, onclick: () => { input.value = f; }, ondblclick: () => { input.value = f; submit(); }})));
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
      const r = await api("resolve", {path: name.replace(/(\.m)?$/i, ".m"), base: at});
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
  const result = modal(title, body, [["Annuler", null]]);
  const actions = $("dlg").querySelector(".actions");
  if (saveName) actions.prepend(el("button", {textContent: "Nouveau dossier", onclick: newFolder}));
  actions.append(el("button", {textContent: saveName ? "Enregistrer" : "Ouvrir", className: "run", onclick: submit}));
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
async function open() { const p = await pick("Ouvrir un fichier .m"); if (p) openPath(p); }
async function save(as = false) {
  const d = doc();
  let path = d.path, fresh = false;
  if (!path || as) { path = await pick("Enregistrer sous", d.name); fresh = true; if (!path) return false; }
  try {
    const content = d.content;
    let r = await api("save", {path, content, new: fresh && path !== d.path});
    if (r.exists) {
      if (!await confirmBox(`« ${base(path)} » existe déjà. Le remplacer ?`)) return false;
      r = await api("save", {path, content});
    }
    Object.assign(d, {path: r.path, name: base(r.path), saved: content});
    tabs(); files(); saveDrafts(); remember(r.path); scheduleCheck(50); return true;
  } catch (e) { print("Enregistrement impossible : " + e.message + "\n", "err"); return false; }
}
async function runFile() {
  if (busy) return;
  const d = doc();
  if (!d.content.trim() || !await save()) return;
  const dir = d.path.slice(0, d.path.length - d.name.length - 1) || "/";
  await chdir(/^[A-Za-z]:$/.test(dir) ? dir + "\\" : dir);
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
function showFigure(n) {
  figCurrent = n;
  $("figImg").src = $("figSave").href = "data:image/png;base64," + figures.get(n);
  $("figSave").download = `figure${n}.png`;
  $("figTabs").replaceChildren(...[...figures.keys()].map(k => el("button", {textContent: "Figure " + k, className: k === n ? "on" : "", onclick: () => showFigure(k)})));
  $("figures").hidden = false;
}
$("figClose").onclick = () => $("figures").hidden = true;
$("figures").querySelector(".bar").onpointerdown = e => {
  if (e.target.closest("button,a")) return;
  const f = $("figures"), r = f.getBoundingClientRect(), dx = e.clientX - r.left, dy = e.clientY - r.top;
  const move = ev => { f.style.left = ev.clientX - dx + "px"; f.style.top = Math.max(0, ev.clientY - dy) + "px"; f.style.right = "auto"; };
  addEventListener("pointermove", move);
  addEventListener("pointerup", () => removeEventListener("pointermove", move), {once: true});
};
$("split").onpointerdown = () => {
  const move = ev => { const r = $("center").getBoundingClientRect(); const p = Math.min(.9, Math.max(.15, (ev.clientY - r.top) / r.height)); $("editor").style.flex = p; $("console").style.flex = 1 - p; };
  addEventListener("pointermove", move);
  addEventListener("pointerup", () => removeEventListener("pointermove", move), {once: true});
};

/* ---------------------------------------------------------------- onglets, récents */
let tabsTimer = 0, restoring = true;
function saveTabs() {
  if (restoring) return;
  clearTimeout(tabsTimer);
  tabsTimer = setTimeout(() => api("tabs", {open: docs.map(d => d.path).filter(Boolean), recent}).catch(() => {}), 500);
}
function remember(path) { recent = [path, ...recent.filter(p => p !== path)].slice(0, 12); saveTabs(); }
function showRecent() {
  const list = el("ul", {}, ...(recent.length ? recent.map(p => el("li", {textContent: base(p) + "  —  " + p, title: p, onclick: () => { $("dlg").finish(null); openPath(p); }})) : [el("li", {textContent: "Aucun fichier récent."})]));
  modal("Fichiers récents", list, [["Fermer", null]]);
}

/* ---------------------------------------------------------------- brouillons, recherche, aide */
let draftTimer = 0;
function saveDrafts() {                    // protège le travail non enregistré (panne, coupure)
  clearTimeout(draftTimer);
  draftTimer = setTimeout(() => api("drafts", {drafts: docs.filter(d => d.content !== d.saved)
    .map(({path, name, content, saved}) => ({path, name, content, saved}))}).catch(() => {}), 700);
}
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
  const result = modal("Aller à la ligne", input, [["Annuler", null], ["Aller", () => input.value]]);
  input.focus();
  const n = parseInt(await result, 10);
  if (n > 0) goLine(Math.min(n, src.value.split("\n").length));
}
const SHORTCUTS = [["Ctrl+C", "Arrêter l'exécution (sans texte sélectionné)"], ["F5", "Enregistrer et exécuter le fichier"],
  ["F9", "Exécuter la sélection"], ["Ctrl+S / Ctrl+Maj+S", "Enregistrer / Enregistrer sous"], ["Ctrl+O", "Ouvrir"],
  ["Ctrl+Alt+N", "Nouveau fichier"], ["Alt+W", "Fermer l'onglet"], ["Ctrl+Z / Ctrl+Y", "Annuler / Rétablir"],
  ["Ctrl+F", "Rechercher et remplacer"], ["Ctrl+G", "Aller à la ligne"], ["Ctrl+/ ou Ctrl+R", "Commenter / décommenter"],
  ["Ctrl+L ou clc", "Effacer la console"], ["Ctrl+Espace puis Tab", "Proposer et accepter une fonction"],
  ["Flèches haut / bas", "Historique des commandes"], ["Échap", "Vider la ligne de commande"],
  ["clear / close all", "Effacer les variables / fermer les figures"], ["edit nom / run('chemin')", "Ouvrir / exécuter un fichier"], ["exit", "Quitter MiniLab"]];
const help = () => modal("Raccourcis et commandes", el("table", {}, el("tbody", {}, ...SHORTCUTS.map(([k, t]) => el("tr", {}, el("td", {}, el("b", {textContent: k})), el("td", {textContent: t}))))), [["Fermer", null]]);
async function quit() {
  if (docs.some(d => d.content !== d.saved) && !await confirmBox("Quitter ? Les fichiers non enregistrés seront proposés au prochain démarrage.")) return;
  if (busy) await api("stop");
  await api("bye");
  quitting = true;
  document.body.replaceChildren(el("p", {textContent: "MiniLab est fermé. Vous pouvez fermer cette fenêtre."}));
  window.close();
}
let quitting = false;

/* ---------------------------------------------------------------- paramètres et mises à jour */
function applySettings() {
  document.body.classList.toggle("sombre", settings.theme === "sombre");
  lineHeight = Math.round(settings.police * 1.45);
  document.documentElement.style.setProperty("--fs", settings.police + "px");
  document.documentElement.style.setProperty("--lh", lineHeight + "px");
  render();
}
async function checkUpdate(silent) {
  try {
    const r = await api("update_check");
    $("bUpdate").hidden = !r.available;
    if (r.available) {
      $("bUpdate").onclick = () => offerUpdate(r);
      if (silent) offerUpdate(r);
    }
    return r;
  } catch (e) { if (!silent) throw e; }       // hors ligne : aucun message
}
async function offerUpdate(r) {
  const ok = await modal("Mise à jour " + r.version, el("div", {},
    el("p", {textContent: `Votre version : ${r.current}. Nouveautés :`}), el("pre", {textContent: r.notes || "—"})),
    [["Plus tard", false], ["Installer", true]]);
  if (!ok) return;
  try { const done = await api("update_online"); $("bUpdate").hidden = true; installed(done.version); }
  catch (e) { modal("Mise à jour impossible", el("p", {textContent: e.message}), [["Fermer", null]]); }
}
const installed = v => modal("Mise à jour installée", el("p", {textContent: `La version ${v} sera active après avoir fermé puis rouvert MiniLab. Enregistrez votre travail.`}), [["D'accord", null]]);
function openSettings() {
  const select = (value, options) => { const s = el("select", {}, ...options.map(([v, t]) => el("option", {value: v, textContent: t}))); s.value = value; return s; };
  const f = {
    theme: select(settings.theme, [["clair", "Clair"], ["sombre", "Sombre"]]),
    police: el("input", {type: "number", min: 11, max: 24, value: settings.police}),
    format: select(settings.format, [["short", "short (4 décimales)"], ["long", "long (15 décimales)"]]),
    dossier: el("input", {value: settings.dossier, placeholder: "Documents/MiniLab", spellcheck: false}),
    propositions: el("input", {type: "checkbox", checked: settings.propositions}),
    historique: el("input", {type: "checkbox", checked: settings.historique}),
    verification: el("input", {type: "checkbox", checked: settings.verification}),
    rouvrir: el("input", {type: "checkbox", checked: settings.rouvrir}),
    maj_url: el("input", {value: settings.maj_url, placeholder: "https://…/manifest.json", spellcheck: false}),
    maj_auto: el("input", {type: "checkbox", checked: settings.maj_auto})};
  const row = (text, control) => el("label", {}, el("span", {textContent: text}), control);
  const info = el("p", {className: "error"});
  const read = () => Object.fromEntries(Object.entries(f).map(([k, c]) => [k, c.type === "checkbox" ? c.checked : k === "police" ? parseInt(c.value, 10) || 14 : c.value.trim()]));
  const apply = async () => { settings = (await api("settings", {settings: read()})).settings; applySettings(); scheduleCheck(50); };
  const guard = fn => async () => { info.textContent = "Patientez…"; try { await fn(); } catch (e) { info.textContent = e.message; } };
  const file = el("input", {type: "file", accept: ".zip", hidden: true});
  file.onchange = guard(async () => {
    const data = await new Promise(ok => { const r = new FileReader(); r.onload = () => ok(r.result.split(",")[1]); r.readAsDataURL(file.files[0]); });
    file.value = "";
    installed((await api("update_file", {data})).version);
  });
  const body = el("div", {},
    row("Thème", f.theme), row("Taille du texte", f.police), row("Format des nombres", f.format),
    row("Dossier de travail au démarrage", f.dossier), row("Propositions de fonctions", f.propositions),
    row("Conserver l'historique", f.historique),
    row("Signaler les erreurs pendant la frappe", f.verification), row("Rouvrir les fichiers au démarrage", f.rouvrir),
    isWindows ? el("button", {textContent: "Proposer MiniLab pour ouvrir les fichiers .m", onclick: guard(async () => { await api("associate"); info.textContent = "Fait. Clic droit sur un fichier .m > Ouvrir avec > MiniLab (cochez « Toujours »)."; })}) : "",
    el("fieldset", {}, el("legend", {textContent: "Mises à jour — version " + version}),
      row("Adresse de mise à jour", f.maj_url), row("Vérifier au démarrage", f.maj_auto),
      el("button", {textContent: "Vérifier maintenant", onclick: guard(async () => {
        await apply();
        if (!settings.maj_url) throw new Error("Indiquez d'abord l'adresse de mise à jour (voir LISEZMOI).");
        const r = await checkUpdate(false);
        if (r.available) offerUpdate(r); else info.textContent = "MiniLab est à jour.";
      })}), " ",
      el("button", {textContent: "Installer depuis un fichier .zip", onclick: () => file.click()}), " ",
      el("button", {textContent: "Revenir à la version d'origine", onclick: guard(async () => { await api("update_restore"); info.textContent = "Fait. Fermez puis rouvrez MiniLab."; })}), file),
    el("small", {textContent: "Vos données restent sur cet ordinateur : " + dataFolder}), info);
  modal("Paramètres", body, [["Annuler", false], ["Enregistrer", true]]).then(() => {});
  const ok = $("dlg").querySelector(".actions button:last-child");
  ok.onclick = guard(async () => { await apply(); $("dlg").finish(true); });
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
$("bSettings").onclick = openSettings;
$("bHelp").onclick = help;
$("fNext").onclick = findNext;
$("fOne").onclick = replaceOne;
$("fAll").onclick = replaceAll;
$("fClose").onclick = () => { $("find").hidden = true; src.focus(); };
$("fText").onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); findNext(); } if (e.key === "Escape") $("fClose").onclick(); };
$("folder").onkeydown = async e => { if (e.key !== "Enter") return; const t = e.target.value; e.target.blur(); await chdir(t.trim().replace(/^"|"$/g, "")); files(); };
$("bClc").onclick = () => $("out").replaceChildren();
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
  else if (e.key === "F1") help();
  else if (e.key === "F3") findNext();
  else if (ctrl && k === "s") save(e.shiftKey);
  else if (ctrl && k === "o") open();
  else if (ctrl && e.altKey && k === "n") { e.preventDefault(); newDoc(); }
  else if (e.altKey && k === "w") { e.preventDefault(); closeDoc(cur); }
  else if (ctrl && k === "f") openFind();
  else if (ctrl && k === "g") gotoLine();
  else if (ctrl && k === "l") $("out").replaceChildren();
  else if (ctrl && k === "r" && t === src) src.dispatchEvent(new KeyboardEvent("keydown", {key: "/", ctrlKey: true}));
});
addEventListener("beforeunload", e => { if (!quitting && docs.some(d => d.content !== d.saved)) e.preventDefault(); });
addEventListener("pagehide", () => { fetch("/api/bye", {method: "POST", keepalive: true, headers: {"X-Jeton": token}, body: "{}"}).catch(() => {}); });

(async () => {
  try {
    const r = await api("init");
    ({functions, keywords, history, variables, folder, settings, version, places} = r);
    isWindows = r.windows; recent = Array.isArray(r.tabs.recent) ? r.tabs.recent : [];
    dataFolder = r.data;
    since = r.next; histPos = history.length;
    const drafts = (Array.isArray(r.drafts) ? r.drafts : []).filter(d => d && typeof d.content === "string" && typeof d.name === "string");
    docs = drafts.map(d => ({...d}));
    docs.length ? show(0) : newDoc();
    applySettings(); drawHistory(); drawVars(); files();
    print(`Bienvenue dans MiniLab ${version}. Tapez une commande, « help », ou F1 pour les raccourcis.\n`);
    if (drafts.length) print("Travail non enregistré récupéré dans les onglets marqués •.\n");
    if (settings.rouvrir && Array.isArray(r.tabs.open)) for (const path of r.tabs.open) {
      if (docs.some(d => d.path === path)) continue;
      try {
        const f = await api("open", {path});
        if (docs.length === 1 && !doc().path && !doc().content) docs = [];
        newDoc(f.path, f.content.replace(/\r\n/g, "\n"));
      } catch (e) {}                            // fichier déplacé ou supprimé
    }
    for (const f of r.files) await openPath(f);
    restoring = false; saveTabs(); scheduleCheck(50);
    cmd.focus(); listen();
    if (settings.maj_url && settings.maj_auto && navigator.onLine) checkUpdate(true);
  } catch (e) { document.body.textContent = e.message; }
})();
