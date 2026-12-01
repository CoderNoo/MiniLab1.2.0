/* Documentation intégrée (hors ligne), en français et en anglais.
   Chaque chapitre : [titre fr, titre en, blocs]. Un bloc est [texte fr, texte en] ou {c: code à essayer}. */
"use strict";
(() => {
  const CHAPTERS = [
    ["Premiers pas", "Getting started", [
      ["La fenêtre de commande exécute une ligne dès que vous appuyez sur Entrée. L'éditeur sert à écrire un script, un fichier .m que vous relancez avec F5.", "The command window runs a line as soon as you press Enter. The editor is for writing a script, a .m file that you can run again with F5."],
      {c: "x = 3\ny = 2*x + 1"},
      ["Un point-virgule à la fin d'une ligne cache le résultat. Le signe % commence un commentaire.", "A semicolon at the end of a line hides the result. The % sign starts a comment."],
      {c: "% r = 2\nr = 2;\nA = pi * r^2"},
      ["Un nom de variable commence par une lettre. Les majuscules comptent : A et a sont différents.", "A variable name starts with a letter. Capitals matter: A and a are different."]]],
    ["Vecteurs et matrices", "Vectors and matrices", [
      ["Les crochets créent une matrice. Une espace ou une virgule sépare les colonnes, un point-virgule sépare les lignes.", "Square brackets create a matrix. A space or a comma separates columns, a semicolon separates rows."],
      {c: "v = [3 1 4 1 5]\nA = [1 2; 3 4]"},
      ["Les indices commencent à 1. A(2,1) est la ligne 2, colonne 1. Le signe : prend toute une ligne ou colonne.", "Indices start at 1. A(2,1) is row 2, column 1. The : sign takes a whole row or column."],
      {c: "A = magic(3)\nA(2,1)\nA(:,2)\nA(end,:)"},
      ["Pour créer des suites : début:pas:fin, ou linspace(début, fin, nombre de points).", "To build sequences: start:step:end, or linspace(start, end, number of points)."],
      {c: "t = 0:0.5:2\nu = linspace(0, 1, 5)"}]],
    ["Opérations", "Operations", [
      ["* est le produit matriciel. Avec un point (.* ./ .^), l'opération se fait élément par élément.", "* is the matrix product. With a dot (.* ./ .^), the operation is done element by element."],
      {c: "a = [1 2 3];\nb = [4 5 6];\na .* b\na .^ 2"},
      ["Pour résoudre le système A x = b, écrivez x = A \\ b.", "To solve the system A x = b, write x = A \\ b."],
      {c: "A = [4 1; 2 3];\nb = [1; 2];\nx = A \\ b"},
      ["Comparaisons : == ~= < <= > >=. Logique : & | ~ (et && || pour une seule condition).", "Comparisons: == ~= < <= > >=. Logic: & | ~ (and && || for a single condition)."]]],
    ["Conditions et boucles", "Conditions and loops", [
      ["Chaque bloc se termine par end.", "Every block finishes with end."],
      {c: "note = 14;\nif note >= 16\n  disp('Excellent')\nelseif note >= 10\n  disp('OK')\nelse\n  disp('--')\nend"},
      {c: "s = 0;\nfor k = 1:10\n  s = s + k;\nend\ns"},
      {c: "n = 1;\nwhile 2^n < 1000\n  n = n + 1;\nend\nn"},
      ["Ctrl+C ou le bouton Arrêter interrompt une boucle trop longue.", "Ctrl+C or the Stop button interrupts a loop that runs too long."]]],
    ["Écrire des fonctions", "Writing functions", [
      ["Enregistrez la fonction dans un fichier portant son nom (rectangle_.m), dans le dossier courant.", "Save the function in a file with its name (rectangle_.m here), in the current folder."],
      {c: "function [aire, perimetre] = rectangle_(l, h)\n  aire = l * h;\n  perimetre = 2 * (l + h);\nend", file: true},
      ["Une fonction courte peut s'écrire en une ligne avec @.", "A short function can be written on one line with @."],
      {c: "f = @(x) x.^2 - 2;\nf(3)\nfzero(f, 1)"}]],
    ["Graphiques", "Plots", [
      ["plot(x, y) trace une courbe. Ajoutez un titre, des noms d'axes et une grille.", "plot(x, y) draws a line. Add a title, axis names and a grid."],
      {c: "x = linspace(0, 2*pi, 100);\nplot(x, sin(x))\ntitle('sin(x)')\nxlabel('x')\nylabel('y')\ngrid on"},
      ["hold on superpose les tracés ; legend les nomme.", "hold on overlays plots; legend names them."],
      {c: "x = 0:0.1:5;\nplot(x, x)\nhold on\nplot(x, x.^2)\nlegend('x', 'x^2')"},
      {c: "bar([5 3 8])"},
      ["L'onglet Graphiques trace aussi une variable en un clic.", "The Plots tab also plots a variable in one click."]]],
    ["Texte et affichage", "Text and output", [
      ["disp affiche une valeur. fprintf met en forme : %d pour un entier, %.2f pour deux décimales, \\n pour aller à la ligne.", "disp shows a value. fprintf formats it: %d for an integer, %.2f for two decimals, \\n for a new line."],
      {c: "name = 'MiniLab';\ndisp(['Hello ' name])\nfprintf('pi = %.2f\\n', pi)"},
      ["input demande une saisie dans la fenêtre de commande.", "input asks for a value in the command window."],
      {c: "n = input('n = ');\ndisp(n^2)"}]],
    ["Fichiers et séance", "Files and session", [
      ["Ctrl+S enregistre, Ctrl+O ouvre. MiniLab retrouve vos onglets au démarrage (réglable dans Paramètres).", "Ctrl+S saves, Ctrl+O opens. MiniLab restores your tabs at start-up (see Settings)."],
      ["save et load gardent des variables dans un fichier .mat.", "save and load keep variables in a .mat file."],
      ["La mention %% sépare un script en sections exécutables avec Ctrl+Entrée.", "A %% line splits a script into sections that run with Ctrl+Enter."]]],
    ["Comprendre les erreurs", "Understanding errors", [
      ["Un message d'erreur indique la ligne et propose un conseil. Cliquez sur « Aller à la ligne ».", "An error message gives the line and a tip. Click “Go to line”."],
      ["Causes fréquentes : un indice 0 (le premier est 1), des tailles incompatibles (essayez size), un end oublié, ou * au lieu de .*.", "Common causes: an index of 0 (the first is 1), incompatible sizes (try size), a missing end, or * instead of .*."]]],
    ["Trouver de l'aide", "Finding help", [
      ["help affiche les catégories. help suivi d'un nom explique une fonction, un opérateur, un mot-clé ou votre propre fichier .m (grâce aux commentaires placés en tête).", "help lists the topics. help followed by a name explains a function, an operator, a keyword or your own .m file (from the comments at its top)."],
      {c: "help linspace"},
      ["doc suivi d'un nom ouvre sa page ici. lookfor cherche une fonction à partir d'un mot.", "doc followed by a name opens its page here. lookfor searches for a function from a word."],
      {c: "lookfor racine"}]],
    ["Disposer les fenêtres", "Arranging the windows", [
      ["Onglet Affichage, bouton Dispositions : choisissez une disposition (deux colonnes, fenêtre de commande seule…) ou enregistrez la vôtre.", "View tab, Layouts button: pick a layout (two columns, command window only…) or save your own."],
      ["Faites glisser les séparations pour régler les tailles. Double-cliquez sur « Fenêtre de commande » ou sur la barre des onglets pour agrandir, puis encore pour revenir.", "Drag the separators to resize. Double-click “Command Window” or the tab bar to enlarge, and again to go back."]]],
    ["Différences avec Matlab", "Differences from Matlab", [
      ["MiniLab reprend les bases du langage pour les cours préliminaires. Ce n'est pas Matlab : pas de boîtes à outils ni de Simulink.", "MiniLab covers the basics of the language for introductory courses. It is not Matlab: no toolboxes and no Simulink."],
      ["Matrices à une ou deux dimensions seulement. Pas de classes (classdef), de types table ou containers.Map, ni de datestr.", "One or two dimensional matrices only. No classes (classdef), no table or containers.Map types and no datestr."],
      ["Les entiers typés (int8 à uint64), les tableaux de structures et les graphiques 3D courants sont pris en charge. single est calculé en double.", "Typed integers (int8 to uint64), struct arrays and the common 3-D plots are supported. single is computed as double."],
      ["Les messages d'erreur sont ceux de MiniLab, rédigés pour être clairs ; ils ne reprennent pas mot pour mot ceux de Matlab.", "Error messages are MiniLab's own, written to be clear; they are not word for word those of Matlab."],
      ["La liste complète des fonctions, classée par thème, est dans la colonne de gauche.", "The full list of functions, grouped by topic, is in the left column."]]],
    ["Mises à jour et vie privée", "Updates and privacy", [
      ["MiniLab fonctionne hors ligne. Il ne contacte Internet que pour chercher et télécharger ses mises à jour sur son dépôt officiel.", "MiniLab works offline. It only uses the Internet to look for and download its updates from its official repository."],
      ["Vos fichiers, réglages, historique et notifications restent sur votre ordinateur.", "Your files, settings, history and notifications stay on your computer."]]]];

  let box = null, current = {chapter: 0}, query = "";
  const L = (fr, en) => I18N.lang === "en" ? en : fr;
  const button = (text, onclick) => el("button", {textContent: text, onclick});
  function codeBlock(code, file) {
    const tryIt = () => { if (busy) return toast("⏳", "Une exécution est déjà en cours."); close(); run(code, {record: true}); };
    const insertIt = () => { close(); if (file) newDoc(); src.focus(); insert(code + "\n"); hideComplete(); };
    return el("div", {}, el("pre", {textContent: code}), el("div", {className: "try"},
      file ? "" : button(L("▶ Essayer", "▶ Try it"), tryIt), button(L("Insérer dans l'éditeur", "Insert into the editor"), insertIt)));
  }
  const lang = () => I18N.lang === "en" ? "en" : "fr";
  const entryOf = name => Object.hasOwn(functions, name) ? functions[name] : Object.hasOwn(operators, name) ? operators[name] : null;
  const text = name => { const f = entryOf(name); return lang() === "en" ? f.en || I18N.t(f.doc) : f.fr || f.doc; };
  function draw() {
    const nav = box.querySelector("nav"), page = box.querySelector("article");
    const q = query.trim().toLowerCase();
    const has = s => String(s || "").toLowerCase().includes(q);
    const matches = n => { const f = entryOf(n); return !q || has(n) || has(f.fr || f.doc) || has(f.en); };
    const chapters = CHAPTERS.map((c, i) => i).filter(i => !q || has(L(CHAPTERS[i][0], CHAPTERS[i][1])) ||
      CHAPTERS[i][2].some(b => has(b.c || L(b[0], b[1]))));
    const entry = (label, on, go) => el("button", {textContent: label, className: on ? "on" : "", onclick: () => { current = go; draw(); }});
    const scroll = nav.scrollTop;
    const group = (title, names) => {
      const found = names.filter(matches).sort((a, b) => (b.toLowerCase() === q) - (a.toLowerCase() === q) || a.localeCompare(b));
      if (!found.length) return [];
      const folded = el("details", {open: !!q || found.includes(current.name)}, el("summary", {textContent: `${title} (${found.length})`}),
        ...found.map(n => entry(n, current.name === n, {name: n})));
      return [folded];
    };
    nav.replaceChildren(el("h4", {textContent: "Guide"}), ...chapters.map(i => entry(L(CHAPTERS[i][0], CHAPTERS[i][1]), current.chapter === i, {chapter: i})),
      el("h4", {textContent: L("Fonctions par thème", "Functions by topic")}),
      ...categories.flatMap(([key, fr, en]) => group(L(fr, en), Object.keys(functions).filter(n => functions[n].cat === key))),
      ...group(L("Opérateurs et mots-clés", "Operators and keywords"), Object.keys(operators)));
    nav.scrollTop = scroll;
    if (current.name) {
      const n = current.name, f = entryOf(n), category = categories.find(c => c[0] === f.cat);
      const heading = title => el("h3", {textContent: title});
      page.replaceChildren(el("h2", {textContent: n}),
        category ? el("small", {textContent: L(category[1], category[2])}) : "",
        heading(L("À quoi ça sert", "What it is for")), el("p", {textContent: text(n)}),
        heading(L("Comment l'utiliser", "How to use it")), el("pre", {textContent: (f.syntax || [f.usage]).join("\n")}),
        ...(f.example ? [heading(L("Exemple", "Example")), codeBlock(f.example)] : []),
        ...(f.see && f.see.length ? [heading(L("Voir aussi", "See also")), el("div", {className: "see"}, ...f.see.map(other => entry(other, false, {name: other})))] : []));
    } else {
      const [fr, en, blocks] = CHAPTERS[current.chapter];
      page.replaceChildren(el("h2", {textContent: L(fr, en)}), ...blocks.map(b => b.c ? codeBlock(b.c, b.file) : el("p", {textContent: L(b[0], b[1])})));
    }
    page.scrollTop = 0;
  }
  function close() { if (box) box.remove(); box = null; cmd.focus(); }
  function open(name) {
    close();
    if ($("dlg").open) $("dlg").finish(null);
    query = "";
    current = name && entryOf(name) ? {name} : {chapter: 0};
    const search = el("input", {placeholder: L("Rechercher dans la documentation…", "Search the documentation…"), spellcheck: false});
    search.oninput = () => {
      query = search.value;
      const exact = query.trim();
      if (entryOf(exact)) current = {name: exact};
      draw();
    };
    box = el("div", {id: "docs", className: "nofr"},
      el("div", {className: "bar"}, el("strong", {textContent: "📘 Documentation"}), search, button(L("✕ Fermer", "✕ Close"), close)),
      el("div", {className: "body"}, el("nav"), el("article")));
    document.body.append(box);
    draw();
    search.focus();
  }
  addEventListener("keydown", e => {
    if (!box || $("dlg").open) return;
    if (e.key === "Escape") { e.preventDefault(); e.stopImmediatePropagation(); close(); }
    else if (/^F\d+$/.test(e.key) || (e.ctrlKey && !["c", "v", "a", "x"].includes(e.key.toLowerCase()))) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);
  addEventListener("langue", () => { if (box) open(current.name); });
  window.openDocs = open;
  window.DOC_CHAPTERS = CHAPTERS;
})();
