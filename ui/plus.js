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
  async function showWelcome() {
    const first = !settings.visite;
    const then = action => () => { closeWelcome(); if (first) quickSetting({visite: true}); action(); };
    const tile = (icon, text, action) => el("button", {className: "tile", onclick: then(action)}, el("i", {textContent: icon}), el("span", {textContent: text}));
    const language = el("select", {}, el("option", {value: "fr", textContent: "Français"}), el("option", {value: "en", textContent: "English"}));
    language.className = "nofr";
    language.value = settings.langue;
    language.onchange = () => quickSetting({langue: language.value});
    const again = el("input", {type: "checkbox", checked: settings.accueil, onchange: () => quickSetting({accueil: again.checked})});
    let examples = [];
    try { examples = (await api("list", {folder})).files.filter(f => /^(demo_|aire_)/.test(f)); } catch (e) {}
    welcome.replaceChildren(el("div", {className: "card"},
      el("div", {className: "head"}, el("img", {src: "/icone.png", width: 56, height: 56, alt: ""}),
        el("div", {}, el("h2", {textContent: "Bienvenue dans MiniLab"}), el("p", {textContent: "Écrivez, exécutez et comprenez vos calculs."})), language),
      el("div", {className: "tiles"}, tile("📄", "Nouveau script", () => newDoc()), tile("📂", "Ouvrir un fichier", open),
        tile("🕘", "Fichiers récents", showRecent), tile("📘", "Documentation", () => window.openDocs())),
      examples.length ? el("div", {className: "examples"}, el("span", {textContent: "Exemples :"}),
        ...examples.slice(0, 4).map(f => { const b = button(f, then(() => openExample(f))); b.className = "nofr"; return b; })) : "",
      el("label", {className: "again"}, again, el("span", {textContent: "Afficher cette page au démarrage"})),
      el("div", {className: "foot"}, ...(first
        ? [button("Passer", then(() => {})), button("Commencer la prise en main", then(startTour), "primary")]
        : [button("Revoir la prise en main", then(startTour)), button("Fermer", closeWelcome, "primary")]))));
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
    ["#menu button[data-tab=aide]", "L'aide", "Documentation, exemples et cette visite. F1 sur le nom d'une fonction ouvre sa fiche."]];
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
        if (d.content !== d.saved && !await confirmBox(`Recharger « ${d.name} » et perdre vos changements non enregistrés ?`)) return;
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
  window.startPlus = async () => { if (!settings.visite || (settings.accueil && docs.every(d => !d.content))) await showWelcome(); };
})();
