/* Onglets Données, Exercices et Déboguer (1.2.9). Utilise les fonctions de app.js. */
"use strict";
const quote = s => "'" + String(s).replace(/'/g, "''") + "'";
const lang = () => settings.langue_effective === "en" ? 1 : 0;
const identifier = s => (s.replace(/\.[^.]*$/, "").replace(/[^A-Za-z0-9_]/g, "_").replace(/^(\d)/, "x$1") || "A");
// fenêtre avec un bouton d'action qui ne ferme que si la saisie est valide (handler renvoie undefined sinon)
function ask(title, body, label, icon, sub, handler) {
  const p = modal(title, body, [["Annuler", null]], icon, sub);
  $("dlg").querySelector(".actions").append(el("button", {textContent: label, className: "primary", onclick: () => { const v = handler(); if (v !== undefined) $("dlg").finish(v); }}));
  return p;
}
const validName = s => /^[A-Za-z]\w*$/.test(s) && !keywords.includes(s);

/* ================================================================ Données */
function refreshDataVars() {
  const previous = $("dVar").value;
  $("dVar").replaceChildren(...(variables.length ? variables.map(v => el("option", {value: v.name, textContent: `${v.name} (${v.size})`})) : [el("option", {value: "", textContent: "aucune variable"})]));
  if (variables.some(v => v.name === previous)) $("dVar").value = previous;
}
$("dVar").addEventListener("mousedown", refreshDataVars);
for (const tab of $("menu").children) if (tab.dataset.tab === "donnees") tab.addEventListener("click", refreshDataVars);

function table(rows, {header = false} = {}) {
  const t = el("table", {className: "data-table"});
  rows.forEach((r, i) => t.append(el("tr", {}, ...r.map(c => el(header && i === 0 ? "th" : "td", {textContent: c})))));
  return el("div", {className: "data-scroll"}, t);
}
async function importData() {
  const path = await pick("Importer un fichier de données", "", ".csv,.txt,.dat,.tsv");
  if (!path) return;
  let p;
  try { p = await api("dataprev", {path}); } catch (e) { return message("⚠", "Lecture impossible", e.message); }
  const sep = {",": "virgule", ";": "point-virgule", "\t": "tabulation", "|": "barre verticale", " ": "espace"}[p.delimiter] || p.delimiter;
  const name = el("input", {value: identifier(base(p.path)), spellcheck: false});
  const modes = [["readmatrix", "Matrice de nombres (readmatrix)", p.numeric || p.header], ["readcell", "Tableau de cellules : textes et nombres (readcell)", true],
    ["importdata", "Structure avec les en-têtes (importdata)", p.header]];
  const radios = modes.filter(m => m[2]).map(([v, text], i) => el("label", {className: "row choice"}, el("span", {textContent: text}), el("input", {type: "radio", name: "mode", value: v, checked: i === 0})));
  const info = el("p", {className: "badge", textContent: `${p.nrows} lignes × ${p.ncols} colonnes · séparateur : ${sep}` + (p.header ? " · en-têtes détectés" : "")});
  const err = el("p", {className: "error"});
  const ok = await ask("Importer " + base(p.path), el("div", {}, info, table(p.rows, {header: p.header}),
    p.nrows > 25 ? el("small", {textContent: `Aperçu des 25 premières lignes sur ${p.nrows}.`}) : "",
    el("label", {className: "row"}, el("span", {textContent: "Nom de la variable"}), name), ...radios, err),
    "Importer", "📥", "Vérifiez l'aperçu, puis choisissez la forme",
    () => validName(name.value.trim()) ? true : (err.textContent = "Nom invalide : lettres, chiffres et _, en commençant par une lettre.", undefined));
  if (!ok) return;
  const mode = document.querySelector('#dlg input[name="mode"]:checked').value;
  run(`${name.value.trim()} = ${mode}(${quote(p.path)});`, {record: true});
}
// grille éditable : sert à voir/modifier une variable et à saisir une nouvelle matrice
function gridEditor(rows) {
  const box = el("div", {className: "data-scroll"}), t = el("table", {className: "data-table edit"});
  const cell = v => el("td", {}, el("input", {value: v, spellcheck: false, size: 6}));
  const draw = () => {};
  for (const r of rows) t.append(el("tr", {}, ...r.map(cell)));
  box.append(t);
  return {box, addRow: () => t.append(el("tr", {}, ...Array.from({length: t.rows[0] ? t.rows[0].cells.length : 1}, () => cell("0")))),
    addCol: () => { for (const tr of t.rows) tr.append(cell("0")); if (!t.rows.length) t.append(el("tr", {}, cell("0"))); },
    delRow: () => { if (t.rows.length > 1) t.deleteRow(-1); }, delCol: () => { if (t.rows[0] && t.rows[0].cells.length > 1) for (const tr of t.rows) tr.deleteCell(-1); },
    values: () => Array.from(t.rows, tr => Array.from(tr.cells, td => td.firstChild.value.trim()))};
}
function matrixCode(name, values) {
  for (const r of values) for (const c of r) if (!/^[-+]?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$|^(NaN|Inf|-Inf)$/.test(c)) throw new Error(`« ${c} » n'est pas un nombre.`);
  return `${name} = [${values.map(r => r.join(" ")).join("; ")}];`;
}
async function editVariable(name, start, isNew) {
  const grid = gridEditor(start), err = el("p", {className: "error"});
  const nameBox = el("input", {value: name, spellcheck: false, disabled: !isNew});
  const tools = el("div", {className: "buttons"}, ...[["+ ligne", grid.addRow], ["+ colonne", grid.addCol], ["− ligne", grid.delRow], ["− colonne", grid.delCol]].map(([t, f]) => el("button", {textContent: t, onclick: f})));
  const ok = await ask(isNew ? "Nouvelle matrice" : "Modifier « " + name + " »", el("div", {}, isNew ? el("label", {className: "row"}, el("span", {textContent: "Nom"}), nameBox) : "", tools, grid.box, err),
    "Appliquer", "▦", "Chaque case doit contenir un nombre", () => {
      try { if (!validName(nameBox.value.trim())) throw new Error("Nom invalide : lettres, chiffres et _, en commençant par une lettre."); err.textContent = ""; return matrixCode(nameBox.value.trim(), grid.values()); }
      catch (e) { err.textContent = e.message; return undefined; } });
  if (ok) run(ok, {record: true});
}
async function viewVariable() {
  const name = $("dVar").value;
  if (!name) return message("🔎", "Aucune variable", "Créez d'abord une variable, ou importez un fichier.");
  let t;
  try { t = await api("vartable", {name}); } catch (e) { return message("⚠", "Lecture impossible", e.message); }
  if (t.editable) return editVariable(name, t.rows, false);
  const big = t.size[0] > 200 || t.size[1] > 40;
  await modal(`« ${name} » — ${t.size[0]}×${t.size[1]} (${t.class})`, el("div", {}, table(t.rows), big ? el("small", {textContent: "Aperçu : 200 lignes et 40 colonnes au plus. Modification impossible au-delà."}) : (t.class === "cell" || t.class === "char" ? el("small", {textContent: "Ce type se modifie dans la fenêtre de commande ou l'éditeur."}) : "")),
    [["Fermer", null]], "🔎", "Contenu de la variable");
}
async function exportVariable() {
  const name = $("dVar").value, v = variables.find(x => x.name === name);
  if (!v) return message("📤", "Aucune variable", "Choisissez la variable à enregistrer.");
  const path = await pick("Enregistrer en CSV", name + ".csv", ".csv,.txt");
  if (path) run(`${v.class === "cell" ? "writecell" : "writematrix"}(${name}, ${quote(path)});`, {record: true});
}
function summarize() {
  const n = $("dVar").value, v = variables.find(x => x.name === n);
  if (!v || ["cell", "char", "struct", "function_handle"].includes(v.class)) return message("∑", "Résumé impossible", "Choisissez une variable numérique.");
  run(`fprintf('%s : taille %s, min %g, max %g, moyenne %g, médiane %g, écart type %g\\n', ${quote(n)}, mat2str(size(${n})), min(${n}(:)), max(${n}(:)), mean(${n}(:)), median(${n}(:)), std(${n}(:)));`, {record: true});
}
/* ---- Données : gérer, transformer, analyser (les résultats vont dans une NOUVELLE variable : l'original n'est jamais écrasé) */
function currentVar(numeric = true) {
  const n = $("dVar").value, v = variables.find(x => x.name === n);
  if (!v) { message("🔎", "Aucune variable", "Choisissez d'abord une variable dans la liste."); return null; }
  if (numeric && ["cell", "char", "struct", "function_handle"].includes(v.class)) { message("∑", "Variable non numérique", "Cette opération demande une variable numérique."); return null; }
  return v;
}
function freeName(base) { let n = base, i = 2; while (variables.some(v => v.name === n)) n = base + i++; return n; }
const transform = (suffix, expr, note) => () => {
  const v = currentVar(); if (!v) return;
  const out = freeName(v.name + "_" + suffix);
  run(`${out} = ${expr.replace(/\$/g, v.name)};`, {record: true});
  toast(`« ${out} » créée (${note})`);
};
const DT = {
  dSort: transform("trie", "sort($)", "triée"), dUnique: transform("uniq", "unique($)", "valeurs distinctes"),
  dNoNaN: transform("sansnan", "rmmissing($)", "sans valeurs manquantes"), dZ: transform("z", "zscore($)", "centrée-réduite"),
  dCum: transform("cumul", "cumsum($)", "somme cumulée"), dDiff: transform("diff", "diff($)", "différences"),
  async dSmooth() {
    const v = currentVar(); if (!v) return;
    const w = await askText("Lisser", "3", "Largeur de la fenêtre (entier ≥ 2)", "Lisser");
    const k = Math.round(Number(w)); if (!w) return;
    if (!(k >= 2 && k <= 10000)) return message("⚠", "Largeur invalide", "Entrez un entier entre 2 et 10000.");
    const out = freeName(v.name + "_lisse"); run(`${out} = movmean(${v.name}, ${k});`, {record: true});
  },
  async dRename() {
    const v = currentVar(false); if (!v) return;
    const n = await askText("Renommer « " + v.name + " »", v.name, "Nouveau nom", "Renommer");
    if (!n || n === v.name) return;
    if (!validName(n)) return message("⚠", "Nom invalide", "Lettres, chiffres et _, en commençant par une lettre.");
    if (variables.some(x => x.name === n) && !await confirmBox(`« ${n} » existe déjà. La remplacer ?`, "Remplacer", true)) return;
    run(`${n} = ${v.name}; clear ${v.name}`, {record: true});
  },
  async dCopy() {
    const v = currentVar(false); if (!v) return;
    const n = await askText("Dupliquer « " + v.name + " »", freeName(v.name + "_copie"), "Nom de la copie", "Dupliquer");
    if (!n) return;
    if (!validName(n)) return message("⚠", "Nom invalide", "Lettres, chiffres et _, en commençant par une lettre.");
    if (variables.some(x => x.name === n) && !await confirmBox(`« ${n} » existe déjà. La remplacer ?`, "Remplacer", true)) return;
    run(`${n} = ${v.name};`, {record: true});
  },
  async dDelete() {
    const v = currentVar(false); if (!v) return;
    if (await confirmBox(`Supprimer la variable « ${v.name} » ?`, "Supprimer", true)) run(`clear ${v.name}`, {record: true});
  },
  dInfo: () => run("whos", {record: true}),
  async dCorr() {
    const v = currentVar(); if (!v) return;
    const others = variables.filter(x => x.name !== v.name && !["cell", "char", "struct", "function_handle"].includes(x.class));
    if (!others.length) return message("⟷", "Deuxième variable absente", "Créez une seconde variable numérique de même taille.");
    const n = await askText("Corrélation de « " + v.name + " » avec…", others[0].name, "Nom de l'autre variable", "Calculer");
    if (!n) return;
    if (!others.some(x => x.name === n)) return message("⚠", "Variable inconnue", `« ${n} » n'est pas une variable numérique existante.`);
    run(`c = corrcoef(${v.name}(:), ${n}(:)); fprintf('corrélation(%s, %s) = %.4f\\n', ${quote(v.name)}, ${quote(n)}, c(1,2));`, {record: true});
  },
  async dFit() {
    const v = currentVar(); if (!v) return;
    const d = await askText("Ajuster une courbe à « " + v.name + " »", "1", "Degré (0 à 10) ; x = 1, 2, 3…", "Ajuster");
    if (!d) return;
    const k = Math.round(Number(d));
    if (!(k >= 0 && k <= 10)) return message("⚠", "Degré invalide", "Entrez un entier entre 0 et 10.");
    const out = freeName(v.name + "_coef");
    run(`${out} = polyfit(1:numel(${v.name}), ${v.name}(:)', ${k}); disp(${out})`, {record: true});
  },
  async dSave() {
    if (!variables.length) return message("💾", "Rien à enregistrer", "Aucune variable n'existe.");
    const path = await pick("Enregistrer les variables", "variables.mat", ".mat");
    if (path) run(`save(${quote(path)});`, {record: true});
  },
  async dLoad() {
    const path = await pick("Charger des variables", "", ".mat");
    if (path) run(`load(${quote(path)});`, {record: true});
  }};
Object.entries(DT).forEach(([id, f]) => { $(id).onclick = () => { try { const r = f(); if (r && r.catch) r.catch(e => message("⚠", "Erreur", e.message)); } catch (e) { message("⚠", "Erreur", e.message); } }; });
Object.entries({dImport: importData, dExport: exportVariable, dView: viewVariable, dStats: summarize,
  dNew: () => editVariable("A", [["0", "0", "0"], ["0", "0", "0"], ["0", "0", "0"]], true)}).forEach(([id, f]) => { $(id).onclick = () => f().catch ? f().catch(e => message("⚠", "Erreur", e.message)) : f(); });

/* ================================================================ Exercices */
let exercises = [];
const exOf = d => { const m = /^exercice_(\w+)\.m$/.exec(d.name || ""); return m && exercises.find(e => e.id === m[1]); };
async function loadExercises() { exercises = (await api("exlist")).exercises; $("xProgress").textContent = `${exercises.filter(e => e.done).length} / ${exercises.length} réussis`; }
for (const tab of $("menu").children) if (tab.dataset.tab === "exercices") tab.addEventListener("click", () => loadExercises().catch(() => {}));
async function chooseExercise() {
  await loadExercises();
  const items = exercises.map(e => el("li", {className: "ex-item", onclick: () => { $("dlg").finish(e); }},
    (() => { const m = el("span", {className: "ex-mark" + (e.done ? " done" : "")}); m.innerHTML = mlHTML(window.MiniIcons.svg(e.done ? "check" : "circle", 16)); return m; })(),
    el("b", {textContent: e.title[lang()]}), el("span", {className: "stars", textContent: " " + "★".repeat(e.level) + "☆".repeat(3 - e.level)}),
    el("small", {textContent: e.statement[lang()]})));
  const e = await modal("Exercices guidés", el("ul", {className: "ex-list"}, ...items), [["Fermer", null]], "🎓", "Choisissez un exercice : il s'ouvre dans l'éditeur avec son énoncé");
  if (!e) return;
  const head = (await api("exheader", {id: e.id, lang: settings.langue_effective})).header;
  const name = `exercice_${e.id}.m`, i = docs.findIndex(d => d.name === name);
  if (i >= 0) return show(i);
  newDoc(null, head + e.start);
  doc().name = name; tabs(); saveDrafts();
  toast("🎓", "Écrivez votre solution, puis cliquez sur « Vérifier ».");
}
async function checkExercise() {
  const d = doc();
  if (!exercises.length) await loadExercises();
  const e = exOf(d);
  if (!e) return message("🎓", "Pas d'exercice dans cet onglet", "Ouvrez un exercice avec le bouton « Exercices » : l'onglet s'appelle alors exercice_….m");
  const r = await api("excheck", {id: e.id, code: d.content});
  await loadExercises();
  const list = el("ul", {className: "ex-result"}, ...r.results.map(x => el("li", {className: x.ok ? "ok" : "ko", textContent: (x.ok ? "✔ " : "✘ ") + x.text})));
  const next = exercises.find(x => !x.done);
  const go = await modal(r.ok ? "Bravo, c'est juste !" : "Pas encore…", el("div", {}, list, r.ok ? "" : el("small", {textContent: "Relisez l'énoncé en haut du fichier, ou cliquez sur « Indice »."})),
    r.ok && next ? [["Fermer", null], ["Exercice suivant", true]] : [["Fermer", null]], r.ok ? "🎉" : "🔍", e.title[lang()]);
  if (go) chooseExercise();
}
function exerciseHint() {
  const e = exOf(doc());
  if (!e) return message("💡", "Pas d'exercice dans cet onglet", "Ouvrez un exercice avec le bouton « Exercices ».");
  message("💡", e.title[lang()], e.hint[lang()]);
}
async function openExercise(e) {
  const head = (await api("exheader", {id: e.id, lang: settings.langue_effective})).header;
  const name = `exercice_${e.id}.m`, i = docs.findIndex(d => d.name === name);
  if (i >= 0) return show(i);
  newDoc(null, head + e.start);
  doc().name = name; tabs(); saveDrafts();
}
async function nextExercise(random) {
  await loadExercises();
  const left = exercises.filter(x => !x.done);
  if (!left.length) return message("🏆", "Tout est réussi", "Vous avez terminé tous les exercices. Bravo !");
  openExercise(random ? left[Math.floor(Math.random() * left.length)] : left[0]);
}
async function exerciseExpected() {
  if (!exercises.length) await loadExercises();
  const e = exOf(doc());
  if (!e) return message("🎯", "Pas d'exercice dans cet onglet", "Ouvrez un exercice avec le bouton « Exercices ».");
  const r = await api("exexpected", {id: e.id});
  const lines = r.kind === "vars" ? r.items.map(([k, v]) => `${k} = ${v}`) : r.kind === "fn" ? [`Fonction : ${r.name}`, ...r.items.map(([c, v]) => `${c}  →  ${v}`)] : [`Le programme doit afficher : ${r.items[0][1]}`];
  message("🎯", e.title[lang()], lines.join("\n"));
}
async function restartExercise() {
  if (!exercises.length) await loadExercises();
  const d = doc(), e = exOf(d);
  if (!e) return message("🎓", "Pas d'exercice dans cet onglet", "Ouvrez un exercice avec le bouton « Exercices ».");
  if (!await confirmBox("Remettre le code de départ ? Ce que vous avez écrit dans cet exercice sera remplacé.", "Remettre le code", true)) return;
  const head = (await api("exheader", {id: e.id, lang: settings.langue_effective})).header;
  d.content = head + e.start; src.value = d.content; tabs(); saveDrafts();
}
async function exerciseStats() {
  await loadExercises();
  const rows = [1, 2, 3].map(l => { const all = exercises.filter(e => e.level === l), ok = all.filter(e => e.done).length;
    return el("li", {textContent: `${["Débutant", "Intermédiaire", "Avancé"][l - 1]} ${"★".repeat(l)} : ${ok} / ${all.length}`}); });
  await modal("Bilan des exercices", el("ul", {}, ...rows), [["Fermer", null]], "📊");
}
async function resetExercises() {
  if (!await confirmBox("Réinitialiser la progression ? Les exercices redeviennent « à faire ». Vos fichiers ne sont pas touchés.", "Réinitialiser", true)) return;
  await api("exreset"); await loadExercises();
}
Object.entries({xNext: () => nextExercise(false), xRandom: () => nextExercise(true), xExpected: exerciseExpected, xRestart: restartExercise, xStats: exerciseStats, xReset: resetExercises})
  .forEach(([id, f]) => { $(id).onclick = () => f().catch(e => message("⚠", "Erreur", e.message)); });
$("xList").onclick = () => chooseExercise().catch(e => message("⚠", "Erreur", e.message));
$("xCheck").onclick = () => checkExercise().catch(e => message("⚠", "Erreur", e.message));
$("xHint").onclick = () => { (exercises.length ? Promise.resolve() : loadExercises()).then(exerciseHint); };

/* ================================================================ Déboguer */
let debugging = false, paused = false, panel = null;
const dbgButtons = ["dbgContinue", "dbgOver", "dbgInto", "dbgOut", "dbgStop"];
function setPaused(on) { paused = on; for (const id of dbgButtons) $(id).disabled = !on && id !== "dbgStop" || (id === "dbgStop" && !debugging); }
function breaksOf(d) { return d.breaks || (d.breaks = new Set()); }
const activeBreaks = d => d.breaksOff ? [] : [...breaksOf(d)];
function syncBreaks() { if (debugging) api("debug_breaks", {breaks: activeBreaks(debugDoc)}).catch(() => {}); }
function toggleBreak(line) {
  const d = doc(), b = breaksOf(d);
  b.has(line) ? b.delete(line) : b.add(line);
  render(); syncBreaks();
}
$("gutter").addEventListener("mousedown", e => {
  const top = $("gutter").getBoundingClientRect().top, pad = parseFloat(getComputedStyle($("gutter")).paddingTop) || 0;
  const line = Math.floor((e.clientY - top - pad + $("gutter").scrollTop) / lineHeight) + 1;
  if (line >= 1 && line <= src.value.split("\n").length) { e.preventDefault(); toggleBreak(line); }
});
$("dbgToggle").onclick = () => { const line = src.value.slice(0, src.selectionStart).split("\n").length; toggleBreak(line); };
$("dbgClear").onclick = () => { breaksOf(doc()).clear(); render(); syncBreaks(); };
async function startDebug(first, until = 0) {
  if (busy) return message("🐞", "Une exécution est en cours", "Arrêtez-la d'abord (Ctrl+C).");
  const d = doc();
  if (!d.content.trim() || !await save()) return;
  const dir = d.path.slice(0, d.path.length - d.name.length - 1) || "/";
  await chdir(/^[A-Za-z]:$/.test(dir) ? dir + "\\" : dir);
  d.runtime = null; debugDoc = d; debugging = true;
  print(">> " + (first ? "pas à pas : " : "débogage : ") + d.name.replace(/\.m$/i, "") + "\n", "echo");
  setBusy(true); setPaused(false);
  try { if (!(await api("debug_run", {code: d.content, file: d.name, breaks: [...new Set([...activeBreaks(d), ...(until ? [until] : [])])], first, libs: otherTabs()})).ok) { debugging = false; setBusy(false); } }
  catch (e) { debugging = false; setBusy(false); print(e.message + "\n", "err"); }
}
let lastPause = null;
function drawPanel(ev) {
  lastPause = ev;
  if (!panel) { panel = el("div", {id: "debugPanel"}); $("pos").before(panel); }
  panel.hidden = false;
  const rows = ev.vars.map(v => el("tr", {}, el("td", {textContent: v.name}), el("td", {textContent: v.value}), el("td", {textContent: v.size}), el("td", {textContent: v.class})));
  panel.replaceChildren(el("b", {textContent: `⏸ Pause, ligne ${ev.line}`}), el("span", {className: "stack", textContent: "Pile : " + ev.stack.join(" › ")}),
    el("div", {className: "data-scroll"}, el("table", {className: "data-table"}, el("tr", {}, ...["Variable", "Valeur", "Taille", "Classe"].map(h => el("th", {textContent: h}))),
      ...(rows.length ? rows : [el("tr", {}, el("td", {colSpan: 4, textContent: "Aucune variable locale pour l'instant."}))]))));
}
window.onDebugEvent = ev => {
  if (ev.type === "debug_end") {
    debugging = false; setPaused(false); debugLine = 0; if (panel) panel.hidden = true; render(); return;
  }
  debugging = true; setPaused(true); debugLine = ev.line;
  const i = docs.indexOf(debugDoc); if (i >= 0 && i !== cur) show(i);
  drawPanel(ev); render(); goLine(ev.line);
  $("status").textContent = `En pause, ligne ${ev.line}`;
};
const dbg = cmd => () => { if (!paused) return; setPaused(false); if (panel) panel.hidden = true; debugLine = 0; render(); $("status").textContent = "Exécution en cours…"; api("debug_cmd", {cmd}).catch(() => {}); };
$("dbgRun").onclick = () => startDebug(false);
$("dbgUntil").onclick = () => startDebug(false, src.value.slice(0, src.selectionStart).split("\n").length);
$("dbgOnOff").onclick = () => {
  const d = doc(); if (!breaksOf(d).size) return toast("Aucun point d'arrêt dans ce fichier");
  d.breaksOff = !d.breaksOff; syncBreaks(); render(); toast(d.breaksOff ? "Points d'arrêt suspendus" : "Points d'arrêt actifs");
};
$("dbgList").onclick = () => {
  const d = doc(), lines = [...breaksOf(d)].sort((a, b) => a - b), text = src.value.split("\n");
  if (!lines.length) return message("☰", "Aucun point d'arrêt", "Cliquez sur un numéro de ligne (ou Ctrl+B) pour en poser un.");
  modal("Points d'arrêt" + (d.breaksOff ? " (suspendus)" : ""), el("ul", {className: "bullets"}, ...lines.map(n => el("li", {}, el("a", {href: "#", textContent: `Ligne ${n}`, onclick: e => { e.preventDefault(); goLine(n); $("dlg") && $("dlg").close && $("dlg").close(); }}), el("code", {textContent: "  " + (text[n - 1] || "").trim().slice(0, 60)})))), [["Fermer", null]], "☰", d.name);
};
$("dbgGoto").onclick = () => { if (debugging && debugLine) goLine(debugLine); else toast("Aucune pause en cours"); };
$("dbgCopy").onclick = async () => {
  if (!debugging || !lastPause) return toast("Aucune pause en cours");
  const tsv = ["Variable\tValeur\tTaille\tClasse", ...lastPause.vars.map(v => [v.name, v.value, v.size, v.class].join("\t"))].join("\n");
  try { await navigator.clipboard.writeText(tsv); toast("Variables copiées"); } catch (e) { toast("Copie impossible"); }
};
$("dbgFirst").onclick = () => startDebug(true);
$("dbgContinue").onclick = dbg("continue"); $("dbgOver").onclick = dbg("over"); $("dbgInto").onclick = dbg("step"); $("dbgOut").onclick = dbg("out");
$("dbgStop").onclick = () => { if (debugging) { if (paused) api("debug_cmd", {cmd: "stop"}); else api("stop"); } };
document.addEventListener("keydown", e => {
  if (paused && ["F8", "F10", "F11"].includes(e.key)) { e.preventDefault(); (e.key === "F8" ? dbg("continue") : e.key === "F10" ? dbg("over") : e.shiftKey ? dbg("out") : dbg("step"))(); }
  else if (e.ctrlKey && e.key === "F5") { e.preventDefault(); startDebug(false); }
  else if (e.ctrlKey && !e.shiftKey && !e.altKey && e.key.toLowerCase() === "b" && document.activeElement === src) { e.preventDefault(); $("dbgToggle").click(); }
}, true);
for (const id of dbgButtons) $(id).addEventListener("mousedown", e => e.preventDefault());

/* ================================================================ Graphiques : mise en forme, figures, export */
const askText = (title, initial, hint, action = "OK") => { const input = el("input", {type: "text", value: initial, style: "width:100%"}); setTimeout(() => { input.focus(); input.select(); }, 50);
  return ask(title, el("div", {}, input, hint ? el("small", {textContent: hint}) : ""), action, "✎", "", () => input.value.trim() || undefined); };
const needFigure = () => { if (figures.size) return true; message("🖼", "Aucune figure", "Tracez d'abord quelque chose (bouton Courbe, ou la commande plot)."); return false; };
let gridOn = false, holdOn = false;
const num = t => t.split(/[\s,;]+/).filter(Boolean).map(Number);
const G = {
  gTitle: async () => { const v = await askText("Titre du graphique", "", "", "Appliquer"); if (v) run(`title(${quote(v)})`, {record: true}); },
  gXLabel: async () => { const v = await askText("Nom de l'axe x", "", "", "Appliquer"); if (v) run(`xlabel(${quote(v)})`, {record: true}); },
  gYLabel: async () => { const v = await askText("Nom de l'axe y", "", "", "Appliquer"); if (v) run(`ylabel(${quote(v)})`, {record: true}); },
  gLegend: async () => { const v = await askText("Légende", "Série 1, Série 2", "Un nom par courbe, séparés par des virgules.", "Appliquer"); if (v) run(`legend(${v.split(",").map(x => quote(x.trim())).join(", ")})`, {record: true}); },
  gGrid: () => { gridOn = !gridOn; run(gridOn ? "grid on" : "grid off", {record: true}); },
  gLimits: async () => { const v = await askText("Limites des axes", "0 10 0 10", "xmin xmax ymin ymax", "Appliquer"); const n = v && num(v);
    if (n && (n.length !== 4 || n.some(isNaN))) return message("📐", "Quatre nombres attendus", "Écrivez par exemple : 0 10 -1 1"); if (n) run(`axis([${n.join(" ")}])`, {record: true}); },
  gLog: async () => { const r = await modal("Échelle logarithmique", el("div", {}, ...[["x", "Axe x"], ["y", "Axe y"], ["xy", "Les deux axes"], ["lin", "Retour à l'échelle normale"]].map(([k, t]) =>
      el("button", {className: "wide", textContent: t, onclick: () => $("dlg").finish(k)}))), [["Annuler", null]], "㏒");
    if (!r) return; const sc = a => a ? "log" : "linear"; run(`set(gca, 'XScale', '${sc(r.includes("x"))}'); set(gca, 'YScale', '${sc(r.includes("y"))}')`, {record: true}); },
  gColors: async () => { const r = await modal("Palette de couleurs", el("div", {}, ...["viridis", "parula", "jet", "hot", "cool", "gray"].map(k =>
      el("button", {className: "wide", textContent: k, onclick: () => $("dlg").finish(k)}))), [["Annuler", null]], "🎨", "S'applique aux surfaces, contours et images"); if (r) run(`colormap('${r}')`, {record: true}); },
  gNew: () => run("figure", {record: true}),
  gSubplot: async () => { const v = await askText("Grille de graphiques", "2 1", "Lignes et colonnes : « 2 1 » = deux graphiques l'un sous l'autre", "Créer"); const n = v && num(v);
    if (n && (n.length !== 2 || n.some(x => !(x >= 1 && x <= 6)))) return message("▤", "Deux nombres entre 1 et 6", "Exemple : 2 2"); if (n) run(`subplot(${n[0]}, ${n[1]}, 1)`, {record: true}); },
  gHold: () => { holdOn = !holdOn; run(holdOn ? "hold on" : "hold off", {record: true}); toast("⧉", holdOn ? "Superposition activée : les prochains tracés s'ajoutent." : "Superposition désactivée."); },
  gCloseOne: () => needFigure() && api("figclose", {number: figCurrent}),
  gCopy: () => needFigure() && window.figureActions.copy(),
  gPng: () => needFigure() && window.figureActions.file("png"),
  gSvg: () => needFigure() && window.figureActions.file("svg"),
  gPdf: () => needFigure() && window.figureActions.file("pdf")};
Object.entries(G).forEach(([id, f]) => { $(id).onclick = () => Promise.resolve(f()).catch(e => message("⚠", "Erreur", e.message)); });
