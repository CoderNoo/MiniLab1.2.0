/* Bienvenue, prise en main, fenêtres de chargement, aide sur un mot (F1), fichiers modifiés ailleurs. */
"use strict";
(() => {
  const button = (text, onclick, className = "") => el("button", {textContent: text, onclick, className});

  /* ------------------------------------------------------------ bienvenue */
  const welcome = el("div", {id: "welcome", hidden: true});
  const tourLayer = el("div", {id: "tour", hidden: true});
  const loading = el("div", {id: "loading", hidden: true});
  loading.setAttribute("role", "status");
  document.body.append(welcome, tourLayer, loading);

  const closeWelcome = () => { welcome.hidden = true; cmd.focus(); };
  async function openExample(name) {
    try { await openPath(join(folder, name)); }
    catch (e) { message("📂", "Exemple introuvable", "Les exemples se trouvent dans le dossier MiniLab de vos documents."); }
  }
  const start = el("div", {id: "start", hidden: src.value !== ""},
    el("p", {textContent: "Écrivez votre programme ici, puis appuyez sur F5."}),
    el("div", {}, el("span", {textContent: "Ou partez d'un exemple :"}),
      ...["demo_bases.m", "aire_cercle.m", "demo_graphique.m"].map(f => el("button", {type: "button", className: "link nofr", textContent: f, onclick: () => openExample(f)}))));
  $("code").append(start);

  async function showWelcome() {
    const first = !settings.visite;
    const then = action => () => { closeWelcome(); if (first) quickSetting({visite: true}); action(); };
    const tile = (icon, text, action) => el("button", {className: "tile", onclick: then(action)}, (() => { const i = el("i"); i.innerHTML = mlHTML(window.MiniIcons.byEmoji(icon, 26)); return i; })(), el("span", {textContent: text}));
    const language = el("select", {}, el("option", {value: "fr", textContent: "Français"}), el("option", {value: "en", textContent: "English"}));
    language.className = "nofr";
    language.insertBefore(el("option", {value: "auto", textContent: "Auto"}), language.firstChild);
    language.value = settings.langue;
    language.onchange = () => quickSetting({langue: language.value});
    const again = el("input", {type: "checkbox", checked: settings.accueil, onchange: () => quickSetting({accueil: again.checked})});
    let examples = [];
    try { examples = (await api("list", {folder})).files.filter(f => /^(demo_|aire_)/.test(f)); } catch (e) {}
    const highlights = (changes || []).filter(t => !/^\[(amélioré|corrigé)\]/i.test(t)).slice(0, 4);
    const updateButton = !$("bUpdate").hidden ? button("⬇ " + $("bUpdate").textContent.replace("⬇ ", ""), then(() => $("bUpdate").click()), "primary") : "";
    const ic = (name, size = 26) => { const i = el("i"); i.innerHTML = mlHTML(window.MiniIcons.svg(name, size)); return i; };
    const tile2 = (name, text, hint, action) => el("button", {className: "tile", onclick: then(action)}, ic(name), el("span", {}, el("b", {textContent: text}), el("small", {textContent: hint})));
    const last = recent.length ? recent[0] : "";
    const others = recent.slice(1, 4);
    const dirOf = p => p.slice(0, Math.max(0, p.length - base(p).length - 1)) || "/";
    const link = (text, action) => el("button", {className: "link", textContent: text, onclick: then(action)});
    const resume = last
      ? el("div", {className: "resume"}, ic("play", 22), el("div", {className: "who"}, el("small", {textContent: "Reprendre où vous en étiez"}), el("b", {textContent: base(last), title: last}), el("small", {className: "nofr", textContent: dirOf(last)})),
          button("Rouvrir", then(() => openPath(last)), "primary"))
      : null;
    const TIPS = ["F5 exécute le fichier ; Ctrl+Entrée exécute seulement la section en cours (entre deux lignes %%).",
      "Un point-virgule à la fin d'une ligne cache son résultat.", "Survolez un nom de variable dans l'éditeur pour voir sa valeur.",
      "F1 sur le nom d'une fonction ouvre sa fiche dans la documentation.", "Double-cliquez sur une commande de l'historique pour la relancer.",
      "Cliquez sur un numéro de ligne pour poser un point d'arrêt, puis lancez Déboguer."];
    const tip = TIPS[Math.floor(Date.now() / 86400000) % TIPS.length];
    welcome.replaceChildren(el("div", {className: "card hero v2"},
      el("div", {className: "banner hero-banner"},
        el("img", {src: "/icone.png", width: 64, height: 64, alt: ""}),
        el("div", {className: "titles"}, el("h2", {textContent: "Bienvenue dans MiniLab"}), el("p", {textContent: "Écrivez, exécutez et comprenez vos calculs."}),
          el("span", {className: "ver", textContent: "Version " + version}))),
      el("div", {className: "inner"},
        ...(resume ? [resume] : []),
        el("div", {className: "tiles"},
          tile2("filePlus", "Nouveau script", "Un fichier vide", () => newDoc()),
          tile2("folder", "Ouvrir un fichier", "Un script .m", open),
          tile2("book", "Documentation", "Chaque fonction expliquée", () => window.openDocs()),
          tile2("compass", "Prise en main", "Visite en 8 étapes", startTour)),
        el("div", {className: "more"},
          link("Nouveau projet", () => newProject()),
          link("Fichiers récents", showRecent),
          link("Importer des données", () => { document.querySelector('#menu button[data-tab="donnees"]').click(); $("dImport").click(); }),
          link("Exercices", () => { document.querySelector('#menu button[data-tab="exercices"]').click(); $("xNext").click(); })),
        el("div", {className: "cols"},
          el("div", {className: "col"},
            others.length ? el("div", {className: "mini"}, el("h4", {textContent: "Autres fichiers récents"}),
              ...others.map(p => { const b = button(base(p), then(() => openPath(p))); b.title = p; b.className = "link nofr"; return b; })) : "",
            examples.length ? el("div", {className: "mini"}, el("h4", {textContent: "Exemples"}),
              ...examples.slice(0, 4).map(f => { const b = button(f, then(() => openExample(f))); b.className = "link nofr"; return b; })) : "",
            el("div", {className: "tip"}, ic("bulb", 16), el("span", {}, el("b", {textContent: "Astuce du jour"}), el("small", {textContent: tip})))),
          el("div", {className: "col"},
            highlights.length ? el("div", {className: "news"},
              el("h3", {}, (() => { const i = el("span", {className: "h-ic"}); i.innerHTML = mlHTML(window.MiniIcons.svg("spark", 16)); return i; })(), "Ajouts et améliorations"),
              el("ul", {}, ...highlights.map(t => el("li", {textContent: t.replace(/^\[[^\]]+\]\s*/, "").split(" : ")[0].replace(/\.$/, "")}))),
              el("div", {className: "buttons"}, button("Tout voir", () => whatsNew(changes)), updateButton)) : "")),
        el("div", {className: "foot"}, el("label", {className: "again"}, again, el("span", {textContent: "Afficher cette page au démarrage"})), language,
          ...(first ? [button("Passer", then(() => {})), button("Commencer la prise en main", then(startTour), "primary")] : [button("Fermer", closeWelcome, "primary")])))));
    welcome.hidden = false;
    welcome.querySelector(".primary").focus();
  }

  /* ------------------------------------------------------------ prise en main */
  const STEPS = [
    ["#editor", "L'éditeur", "Écrivez ici votre script. Les erreurs sont signalées pendant la frappe."],
    ["#bRun", "Exécuter", "Lance le fichier ouvert (F5). Le bouton voisin l'arrête (Ctrl+C)."],
    ["#console", "La fenêtre de commande", "Tapez une commande puis Entrée pour obtenir le résultat tout de suite."],
    ["#vars", "Vos variables", "Leur valeur, leur taille et leur type. Survolez un nom dans l'éditeur pour voir sa valeur."],
    ["#left", "Vos fichiers", "Le dossier courant : cliquez sur un fichier pour l'ouvrir."],
    ["#menu", "Les onglets", "Édition, exécution, graphiques, affichage : chaque onglet réunit ses outils."],
    ["#bBell", "Les notifications", "Erreurs, calculs terminés et mises à jour. Cliquez sur un message pour agir."],
    ["#menu button[data-tab=aide]", "L'aide", "Documentation, exemples, cette visite, et le Diagnostic si quelque chose ne va pas. F1 sur le nom d'une fonction ouvre sa fiche."]];
  let steps = [], at = 0;
  function startTour() {
    steps = STEPS.filter(([selector]) => { const r = document.querySelector(selector).getBoundingClientRect(); return r.width > 0 && r.height > 0; });
    at = 0;
    tourLayer.hidden = false;
    drawStep();
  }
  const endTour = () => { tourLayer.hidden = true; if (!settings.visite) quickSetting({visite: true}); cmd.focus(); };
  function drawStep() {
    const [selector, title, text] = steps[at];
    const r = document.querySelector(selector).getBoundingClientRect();
    const spot = el("div", {className: "spot"});
    Object.assign(spot.style, {left: r.left - 4 + "px", top: r.top - 4 + "px", width: r.width + 8 + "px", height: r.height + 8 + "px"});
    const next = button(at === steps.length - 1 ? "Terminer" : "Suivant", () => at === steps.length - 1 ? endTour() : (at++, drawStep()), "primary");
    const card = el("div", {className: "card"}, el("small", {textContent: `${at + 1} / ${steps.length}`}), el("h3", {textContent: title}), el("p", {textContent: text}),
      el("div", {className: "foot"}, button("Passer", endTour), at ? button("Précédent", () => { at--; drawStep(); }) : "", next));
    tourLayer.replaceChildren(spot, card);
    // la fiche se place là où il reste de la place
    const w = card.offsetWidth, h = card.offsetHeight;
    const below = r.bottom + 12 + h < innerHeight, above = r.top - 12 - h > 0;
    card.style.top = (below ? r.bottom + 12 : above ? r.top - 12 - h : Math.max(12, (innerHeight - h) / 2)) + "px";
    const beside = r.right + 12 + w < innerWidth ? r.right + 12 : r.left - 12 - w;
    card.style.left = Math.max(12, Math.min(below || above ? r.left : beside, innerWidth - w - 12)) + "px";
    next.focus();
  }
  addEventListener("resize", () => { if (!tourLayer.hidden) drawStep(); });
  addEventListener("keydown", e => {
    const front = !tourLayer.hidden ? "tour" : !welcome.hidden ? "welcome" : "";
    if (!front || $("dlg").open) return;
    if (e.key === "Escape") { e.preventDefault(); e.stopImmediatePropagation(); front === "tour" ? endTour() : closeWelcome(); }
    else if (/^F\d+$/.test(e.key) || e.ctrlKey) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);

  /* ------------------------------------------------------------ chargements */
  let card = null;                                  // ce que montre la fenêtre en ce moment
  function showLoading(owner, text, detail, stop) {
    if (!card || card.owner !== owner) {
      const label = el("b"), info = el("small");
      loading.replaceChildren(el("i", {className: "spinner"}), el("div", {}, label, info),
        stop ? button("Arrêter", stop, "danger") : "", button("Passer", () => { loading.hidden = true; card.skipped = true; }));
      card = {owner, label, info, skipped: false};
    }
    if (card.label.textContent !== I18N.t(text)) card.label.textContent = text;
    card.info.textContent = detail;
    loading.hidden = card.skipped;
  }
  function hideLoading(owner) { if (card && card.owner === owner) { card = null; loading.hidden = true; } }

  let started = 0, run_ = 0;
  setInterval(() => {                               // un calcul qui dure
    if (!busy || awaiting) { hideLoading("run" + run_); if (!busy) started = 0; return; }
    if (!started) { started = Date.now(); run_++; }
    const seconds = Math.floor((Date.now() - started) / 1000);
    if (seconds >= 1) showLoading("run" + run_, "Calcul en cours…", seconds + " s", () => api("stop"));
  }, 250);

  const SLOW = {open: "Ouverture du fichier…", save: "Enregistrement…", list: "Lecture du dossier…", report: "Préparation du rapport…",
    update_check: "Recherche d'une mise à jour…", update_restore: "Retour à la version d'origine…", reset: "Réinitialisation…",
    associate: "Association des fichiers .m…"};
  let clicked = 0, calls = 0;
  addEventListener("pointerdown", () => clicked = Date.now(), true);
  const call = api;
  api = async (name, data) => {
    // les vérifications automatiques en arrière-plan restent silencieuses
    if (!SLOW[name] || Date.now() - clicked > 3000) return call(name, data);
    const owner = "api" + ++calls;
    const timer = setTimeout(() => showLoading(owner, SLOW[name], ""), 500);
    try { return await call(name, data); }
    finally { clearTimeout(timer); hideLoading(owner); }
  };

  /* ------------------------------------------------------------ menus clic droit */
  const ctx = el("div", {id: "ctx", hidden: true, role: "menu"});
  document.body.append(ctx);
  const closeCtx = () => { ctx.hidden = true; ctx.replaceChildren(); };
  function showCtx(x, y, items) {
    ctx.replaceChildren(...items.filter(Boolean).map(it => it === "-" ? el("hr") :
      el("button", {role: "menuitem", disabled: !!it.off, onclick: () => { closeCtx(); it.run(); }},
        (() => { const m = el("span", {className: "mi"}); if (window.MiniIcons.known(it.icon)) m.innerHTML = mlHTML(window.MiniIcons.byEmoji(it.icon, 16)); else m.textContent = it.icon || ""; return m; })(), el("span", {className: "ml", textContent: it.label}), el("kbd", {textContent: it.key || ""}))));
    ctx.hidden = false;
    const r = ctx.getBoundingClientRect();
    ctx.style.left = Math.max(4, Math.min(x, innerWidth - r.width - 4)) + "px";
    ctx.style.top = Math.max(4, Math.min(y, innerHeight - r.height - 4)) + "px";
    const first = ctx.querySelector("button:not(:disabled)"); if (first) first.focus();
  }
  const askText = (title, initial, action = "OK") => { const input = el("input", {type: "text", value: initial, style: "width:100%"}); setTimeout(() => { input.focus(); input.select(); }, 50);
    return ask(title, input, action, "✎", "", () => input.value.trim() || undefined); };
  async function fsAsk(title, op, path, initial) {
    const n = await askText(title, initial, {mkdir: "Créer", newfile: "Créer", rename: "Renommer"}[op] || "OK"); if (!n) return;
    try {
      if (op === "mkdir") await api("mkdir", {name: n, folder: path}); else await api("fsop", {op, path, name: n});
      files();
    } catch (e) { message("⚠", "Impossible", e.message); }
  }
  async function fsTrash(path, name) {
    if (!await confirmBox("Mettre « " + name + " » à la corbeille de MiniLab ? Vous pourrez le récupérer dans le dossier « corbeille » des données.", "Mettre à la corbeille", true)) return;
    try { await api("fsop", {op: "trash", path}); files(); } catch (e) { message("⚠", "Impossible", e.message); }
  }
  window.showFigMenu = (x, y) => showCtx(x, y, [{icon: "💾", label: "Enregistrer en PNG", run: () => window.figureActions.file("png")},
    {icon: "💾", label: "Enregistrer en SVG (vectoriel)", run: () => window.figureActions.file("svg")}, {icon: "💾", label: "Enregistrer en PDF", run: () => window.figureActions.file("pdf")}]);
  const clip = {
    copy: t => { if (t.selectionStart !== t.selectionEnd) { t.focus(); document.execCommand("copy"); } },
    cut: t => { t.focus(); document.execCommand("cut"); },
    paste: async t => { t.focus(); try { const text = await navigator.clipboard.readText(); document.execCommand("insertText", false, text); } catch (e) { document.execCommand("paste"); } },
    all: t => { t.focus(); t.select(); }};
  const textItems = (t, readonly = false) => {
    const sel = t.selectionStart !== t.selectionEnd;
    return [!readonly && {icon: "✂", label: "Couper", key: "Ctrl+X", off: !sel, run: () => clip.cut(t)}, {icon: "⧉", label: "Copier", key: "Ctrl+C", off: !sel, run: () => clip.copy(t)},
      !readonly && {icon: "📋", label: "Coller", key: "Ctrl+V", run: () => clip.paste(t)}, {icon: "▦", label: "Sélectionner tout", key: "Ctrl+A", run: () => clip.all(t)}];
  };
  const wordAt = t => {
    const left = /[A-Za-z_]\w*$/.exec(t.value.slice(0, t.selectionStart)), right = /^\w*/.exec(t.value.slice(t.selectionStart));
    return (left ? left[0] : "") + right[0];
  };
  addEventListener("contextmenu", e => {
    const t = e.target;
    if (t.closest("#ctx")) { e.preventDefault(); return; }
    let items = null;
    if (t === src) {
      const word = wordAt(src), hasSel = src.selectionStart !== src.selectionEnd;
      const line = src.value.slice(0, src.selectionStart).split("\n").length;
      const defined = word && new RegExp("^\\s*function\\b[^\\n]*\\b" + word + "\\s*(\\(|$|\\n)", "m").test(src.value);
      const caseOf = f => () => { const a = src.selectionStart, b = src.selectionEnd; src.focus(); document.execCommand("insertText", false, f(src.value.slice(a, b))); src.setSelectionRange(a, b); };
      items = [{icon: "↶", label: "Annuler la modification", key: "Ctrl+Z", run: () => { src.focus(); document.execCommand("undo"); }}, {icon: "↷", label: "Rétablir", key: "Ctrl+Y", run: () => { src.focus(); document.execCommand("redo"); }}, "-",
        ...textItems(src), "-",
        {icon: "▶", label: hasSel ? "Exécuter la sélection" : "Exécuter le fichier", key: hasSel ? "F9" : "F5", run: () => hasSel ? runSelection() : runFile()},
        {icon: "●", label: "Point d'arrêt sur la ligne " + line, run: () => toggleBreak(line)}, "-",
        {icon: "％", label: "Commenter / décommenter", key: "Ctrl+/", run: () => { src.focus(); src.dispatchEvent(new KeyboardEvent("keydown", {key: "/", ctrlKey: true, bubbles: true, cancelable: true})); }},
        {icon: "⇥", label: "Indenter le fichier", key: "Ctrl+I", run: () => indentFile()},
        hasSel && {icon: "A", label: "MAJUSCULES", run: caseOf(x => x.toUpperCase())}, hasSel && {icon: "a", label: "minuscules", run: caseOf(x => x.toLowerCase())},
        (defined || (word && Object.hasOwn(functions, word))) && "-",
        defined && {icon: "➜", label: "Aller à la définition de « " + word + " »", run: () => { const m = new RegExp("^\\s*function\\b[^\\n]*\\b" + word + "\\s*(\\(|$|\\n)", "m").exec(src.value); src.focus(); src.setSelectionRange(m.index, m.index); src.scrollTop = Math.max(0, (src.value.slice(0, m.index).split("\n").length - 3) * lineHeight); }},
        Object.hasOwn(functions, word) && {icon: "📘", label: "Aide sur « " + word + " »", key: "F1", run: () => window.openDocs(word)}];
    } else if (t === cmd) {
      const word = wordAt(cmd);
      items = [...textItems(cmd), Object.hasOwn(functions, word) && "-", Object.hasOwn(functions, word) && {icon: "📘", label: "Aide sur « " + word + " »", key: "F1", run: () => window.openDocs(word)}];
    } else if (t.closest("#out")) {
      const text = String(getSelection());
      items = [{icon: "⧉", label: "Copier", key: "Ctrl+C", off: !text, run: () => document.execCommand("copy")},
        {icon: "▦", label: "Sélectionner tout", run: () => { const r = document.createRange(); r.selectNodeContents($("out")); const g = getSelection(); g.removeAllRanges(); g.addRange(r); }}, "-",
        {icon: "⧉", label: "Copier toute la console", run: () => navigator.clipboard.writeText($("out").innerText).catch(() => {})},
        {icon: "🧹", label: "Effacer la console", key: "Ctrl+L", run: () => clearConsole()}];
    } else if (t.closest("#files li")) {
      const li = t.closest("li"), name = li.textContent.trim();
      const isDir = li.dataset.dir === "1", full = name === ".." ? "" : join(folder, name);
      if (name !== "..") items = [{icon: isDir ? "📂" : "📄", label: isDir ? "Ouvrir le dossier" : "Ouvrir dans l'éditeur", run: () => li.click()},
        !isDir && /\.m$/i.test(name) && {icon: "▶", label: "Exécuter", run: () => run("run('" + full.replace(/'/g, "''") + "')", {record: false})},
        isDir && {icon: "➜", label: "Définir comme dossier courant", run: () => chdir(full)},
        "-", {icon: "✎", label: "Renommer…", run: () => fsAsk("Renommer", "rename", full, name)},
        {icon: "🗑", label: "Mettre à la corbeille", run: () => fsTrash(full, name)},
        {icon: "⧉", label: "Copier le chemin", run: () => navigator.clipboard.writeText(full).catch(() => {})}, "-",
        {icon: "📄", label: "Nouveau fichier .m ici…", run: () => fsAsk("Nouveau fichier .m", "newfile", folder, "nouveau.m")},
        {icon: "📁", label: "Nouveau dossier…", run: () => fsAsk("Nouveau dossier", "mkdir", folder, "dossier")},
        {icon: "↻", label: "Actualiser la liste", run: () => files()}];
      else items = [{icon: "📄", label: "Nouveau fichier .m ici…", run: () => fsAsk("Nouveau fichier .m", "newfile", folder, "nouveau.m")},
        {icon: "📁", label: "Nouveau dossier…", run: () => fsAsk("Nouveau dossier", "mkdir", folder, "dossier")}, {icon: "↻", label: "Actualiser la liste", run: () => files()}];
    } else if (t.closest("#files")) {
      items = [{icon: "📄", label: "Nouveau fichier .m ici…", run: () => fsAsk("Nouveau fichier .m", "newfile", folder, "nouveau.m")},
        {icon: "📁", label: "Nouveau dossier…", run: () => fsAsk("Nouveau dossier", "mkdir", folder, "dossier")}, {icon: "↻", label: "Actualiser la liste", run: () => files()}];
    } else if (t.closest("#vars tbody tr")) {
      const row = t.closest("tr"), name = row.firstChild.textContent;
      items = [{icon: "🔍", label: "Afficher le contenu", run: () => row.click()},
        {icon: "✎", label: "Modifier dans une grille…", run: () => { refreshDataVars(); $("dVar").value = name; viewVariable(); }},
        {icon: "📈", label: "Tracer", run: () => run("figure; plot(" + name + ")", {record: false})},
        {icon: "⎘", label: "Dupliquer…", run: async () => { const n = await askText("Dupliquer « " + name + " »", name + "_copie", "Dupliquer"); if (n && validName(n)) run(n + " = " + name + ";", {record: false, echo: false}); }},
        {icon: "✎", label: "Renommer…", run: async () => { const n = await askText("Renommer « " + name + " »", name, "Renommer"); if (n && n !== name && validName(n)) run(n + " = " + name + "; clear " + name, {record: false, echo: false}); }},
        {icon: "💾", label: "Enregistrer dans un fichier .mat", run: () => run("save('" + name + ".mat', '" + name + "')", {record: false})},
        "-", {icon: "⧉", label: "Copier le nom", run: () => navigator.clipboard.writeText(name).catch(() => {})},
        {icon: "🗑", label: "Supprimer la variable", run: () => run("clear " + name, {record: false, echo: false})}];
    } else if (t.closest("#history li")) {
      const li = t.closest("li");
      items = [{icon: "↩", label: "Réutiliser cette commande", run: () => setCmd(li.textContent)}, {icon: "▶", label: "Exécuter à nouveau", run: () => { setCmd(""); run(li.textContent, {record: true}); }},
        {icon: "📝", label: "Insérer dans l'éditeur", run: () => { src.focus(); document.execCommand("insertText", false, li.textContent + "\n"); }},
        {icon: "⧉", label: "Copier", run: () => navigator.clipboard.writeText(li.textContent).catch(() => {})}];
    } else if (t.closest("#figView")) {
      const fa = window.figureActions;
      items = [{icon: "⧉", label: "Copier l'image", run: () => fa.copy()}, "-",
        {icon: "💾", label: "Enregistrer en PNG", run: () => fa.file("png")}, {icon: "💾", label: "Enregistrer en SVG (vectoriel)", run: () => fa.file("svg")}, {icon: "💾", label: "Enregistrer en PDF", run: () => fa.file("pdf")}, "-",
        {icon: "＋", label: "Zoom avant", run: () => fa.zoom(1.25)}, {icon: "－", label: "Zoom arrière", run: () => fa.zoom(1 / 1.25)}, {icon: "⤢", label: "Ajuster à la fenêtre", run: () => fa.fit()}];
    } else if (t.closest("#tabs .tab")) {
      const tab = t.closest(".tab"), i = Array.from($("tabs").children).indexOf(tab), d = docs[i];
      const dir = d && d.path ? d.path.replace(/[\\/][^\\/]*$/, "") : "";
      items = [{icon: "💾", label: "Enregistrer", key: "Ctrl+S", run: () => { show(i); save(); }}, "-",
        {icon: "✕", label: "Fermer", run: () => closeDoc(i)},
        docs.length > 1 && {icon: "⊟", label: "Fermer les autres", run: async () => { const keep = docs[i]; for (let k = docs.length - 1; k >= 0; k--) if (docs[k] !== keep) await closeDoc(k); }},
        d && d.path && "-", d && d.path && {icon: "⧉", label: "Copier le chemin", run: () => navigator.clipboard.writeText(d.path).catch(() => {})},
        d && d.path && {icon: "📂", label: "Aller dans son dossier", run: () => chdir(dir)},
        d && d.path && {icon: "🗗", label: "Ouvrir dans une nouvelle fenêtre MiniLab", run: () => api("newwindow", {files: [d.path]}).catch(() => {})}];
    } else if (t.closest("#docs pre")) {
      const pre = t.closest("pre"), code = pre.textContent, isRes = pre.classList.contains("result");
      items = [{icon: "⧉", label: "Copier", run: () => navigator.clipboard.writeText(code).catch(() => {})},
        !isRes && {icon: "📝", label: "Insérer dans l'éditeur", run: () => { src.focus(); document.execCommand("insertText", false, code + "\n"); }},
        !isRes && {icon: "▶", label: "Exécuter dans la console", run: () => run(code, {record: true})}];
    } else if (t.matches("input,textarea")) { return; }      // champs de saisie : menu du navigateur
    else if (t.closest("dialog,#docs,#welcome,#tour")) { return; }
    e.preventDefault();
    if (items) showCtx(e.clientX, e.clientY, items); else closeCtx();
  });
  addEventListener("pointerdown", e => { if (!ctx.hidden && !e.target.closest("#ctx")) closeCtx(); }, true);
  addEventListener("blur", closeCtx); addEventListener("resize", closeCtx); addEventListener("scroll", closeCtx, true);
  ctx.addEventListener("keydown", e => {
    const b = [...ctx.querySelectorAll("button:not(:disabled)")], i = b.indexOf(document.activeElement);
    if (e.key === "Escape") { e.stopPropagation(); closeCtx(); cmd.focus(); }
    else if (e.key === "ArrowDown") { e.preventDefault(); b[(i + 1) % b.length].focus(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); b[(i - 1 + b.length) % b.length].focus(); }
  });

  /* ------------------------------------------------------------ F1 sur un mot */
  window.helpAt = () => {
    const t = document.activeElement;
    if (t === src || t === cmd) {
      const left = /[A-Za-z_]\w*$/.exec(t.value.slice(0, t.selectionStart)), right = /^\w*/.exec(t.value.slice(t.selectionStart));
      const word = (left ? left[0] : "") + right[0];
      if (Object.hasOwn(functions, word)) return window.openDocs(word);
    }
    help();
  };

  /* ------------------------------------------------------------ fichier modifié par un autre programme */
  const clean = s => s.replace(/\r\n/g, "\n");
  addEventListener("focus", async () => {
    for (const d of docs.filter(d => d.path)) {
      let disk;
      try { disk = clean((await call("open", {path: d.path})).content); } catch (e) { continue; }
      if (disk === clean(d.saved) || disk === d.warned || disk === clean(d.content)) continue;
      d.warned = disk;
      notify("🔄", `« ${d.name} » a été modifié par un autre programme. Cliquez pour le recharger.`, async () => {
        const i = docs.indexOf(d);
        if (i < 0) return;
        if (d.content !== d.saved && !await confirmBox(`Recharger « ${d.name} » et perdre vos changements non enregistrés ?`, "Recharger", true)) return;
        d.content = d.saved = disk;
        if (i === cur) { src.value = disk; render(); }
        show(i);
      });
    }
  });

  /* ------------------------------------------------------------ boutons et démarrage */
  $("bDocs").onclick = () => window.openDocs();
  $("bWelcome").onclick = showWelcome;
  $("bTour").onclick = startTour;
  window.startPlus = async () => { if (!settings.visite || (settings.accueil && docs.every(d => !d.content))) { await showWelcome(); return true; } return false; };

  /* ------------------------------------------------------------ palette « Que voulez-vous faire ? » (Ctrl+P) */
  const palette = el("div", {id: "palette", hidden: true});
  document.body.append(palette);
  const plainText = x => String(x || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  let palSel = 0, palItems = [], palInput = null, palList = null;
  const closePalette = () => { palette.hidden = true; palette.replaceChildren(); };
  function paletteSources() {
    const tabName = {}; for (const b of $("menu").children) tabName[b.dataset.tab] = b.textContent;
    const acts = [...document.querySelectorAll(".ribbon button[id]")].filter(b => !b.disabled && b.querySelector("span")).map(b => ({
      kind: "action", icon: (window.MiniIcons.map || {})[b.id] || "dot", label: b.querySelector("span").textContent.trim(),
      hint: tabName[b.closest(".ribbon").dataset.panel] || "", extra: b.title || "", run: () => b.click()}));
    const files = recent.map(p => ({kind: "file", icon: "file", label: base(p), hint: "Fichier récent", extra: p, run: () => openPath(p)}));
    const fns = Object.keys(functions).map(n => ({kind: "function", icon: "fx", label: n, hint: "Fonction", extra: functions[n].usage || "", run: () => window.openDocs(n)}));
    return {acts, files, fns};
  }
  function paletteFilter(q) {
    const {acts, files, fns} = paletteSources(), words = plainText(q).split(/\s+/).filter(Boolean);
    const score = it => { const hay = plainText(it.label + " " + it.hint + " " + it.extra); if (!words.every(w => hay.includes(w))) return -1;
      const l = plainText(it.label); return (l === words.join(" ") ? 5 : 0) + (words.some(w => l.startsWith(w)) ? 3 : 0) + (words.every(w => l.includes(w)) ? 2 : 0); };
    if (!words.length) return [...acts.slice(0, 6), ...files.slice(0, 3)];
    const rank = list => list.map(it => [score(it), it]).filter(([s]) => s >= 0).sort((a, b) => b[0] - a[0]).map(([, it]) => it);
    return [...rank(acts).slice(0, 7), ...rank(files).slice(0, 3), ...(words.join("").length >= 2 ? rank(fns).slice(0, 5) : [])].slice(0, 12);
  }
  function drawPalette() {
    palItems = paletteFilter(palInput.value); palSel = Math.min(palSel, Math.max(0, palItems.length - 1));
    palList.replaceChildren(...(palItems.length ? palItems.map((it, i) => {
      const ico = el("i"); ico.innerHTML = mlHTML(window.MiniIcons.has(it.icon) ? window.MiniIcons.svg(it.icon, 18) : window.MiniIcons.svg("dot", 18));
      return el("li", {className: i === palSel ? "on" : "", onclick: () => choosePalette(i), onmousemove: () => { if (palSel !== i) { palSel = i; drawPalette(); } }},
        ico, el("span", {className: "lb nofr", textContent: it.label}), el("small", {textContent: it.hint}));
    }) : [el("li", {className: "empty", textContent: "Rien ne correspond. Essayez un autre mot (exécuter, graphique, importer…)."})]));
    const cur = palList.querySelector(".on"); if (cur) cur.scrollIntoView({block: "nearest"});
  }
  function choosePalette(i) { const it = palItems[i]; if (!it) return; closePalette(); setTimeout(() => it.run(), 0); }
  function openPalette() {
    if ($("dlg").open || !$("welcome").hidden) return;
    palInput = el("input", {type: "search", placeholder: "Tapez une action, un fichier ou une fonction…", spellcheck: false, autocomplete: "off", "aria-label": "Que voulez-vous faire ?"});
    palList = el("ul", {role: "listbox"});
    palInput.oninput = () => { palSel = 0; drawPalette(); };
    palInput.onkeydown = e => {
      if (e.key === "ArrowDown") { e.preventDefault(); palSel = Math.min(palItems.length - 1, palSel + 1); drawPalette(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); palSel = Math.max(0, palSel - 1); drawPalette(); }
      else if (e.key === "Enter") { e.preventDefault(); choosePalette(palSel); }
      else if (e.key === "Escape") { e.preventDefault(); closePalette(); cmd.focus(); }
    };
    palette.onclick = e => { if (e.target === palette) closePalette(); };
    palette.replaceChildren(el("div", {className: "pal-card"}, palInput, palList,
      el("div", {className: "pal-foot"}, el("span", {textContent: "↑↓ pour choisir"}), el("span", {textContent: "Entrée pour valider"}), el("span", {textContent: "Échap pour fermer"}))));
    palette.hidden = false; palSel = 0; drawPalette(); palInput.focus();
  }
  $("bPalette").querySelector("i").innerHTML = mlHTML(window.MiniIcons.svg("search", 16));
  $("bPalette").onclick = openPalette;
  addEventListener("keydown", e => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "p") { e.preventDefault(); palette.hidden ? openPalette() : closePalette(); } });
})();
