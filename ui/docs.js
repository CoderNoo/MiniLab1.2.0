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
      ["save et load gardent des variables dans un fichier .mat. readtable, readmatrix et writetable lisent et écrivent les fichiers .csv et .xlsx ; audioread et audiowrite les sons .wav.", "save and load keep variables in a .mat file. readtable, readmatrix and writetable read and write .csv and .xlsx files; audioread and audiowrite handle .wav sounds."],
      ["La mention %% sépare un script en sections exécutables avec Ctrl+Entrée.", "A %% line splits a script into sections that run with Ctrl+Enter."],
      ["Un script venu d'ailleurs demande votre accord avant d'écrire ou de supprimer un fichier en dehors de son dossier.", "A script that comes from elsewhere asks for your agreement before writing or deleting a file outside its folder."]]],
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
      ["MiniLab exécute les programmes écrits avec la syntaxe de Matlab : scripts, fonctions (varargin, varargout, nargin, nargout, persistent, sous-fonctions), fonctions anonymes, cellules, structures (s.(nom)), containers.Map, try/catch et MException, eval, fichiers (fopen, fgetl, fscanf…), graphiques avec identifiants (set, get, gcf, gca), entiers typés, formats d'affichage (short, long, short e, long g, bank, rat, hex…).", "MiniLab runs programs written in Matlab syntax: scripts, functions (varargin, varargout, nargin, nargout, persistent, subfunctions), anonymous functions, cells, structures (s.(name)), containers.Map, try/catch and MException, eval, files (fopen, fgetl, fscanf…), plots with handles (set, get, gcf, gca), typed integers, display formats (short, long, short e, long g, bank, rat, hex…)."],
      ["Ce qui n'existe pas (encore) : les tableaux à plus de deux dimensions (donc les images en couleur), les tableaux de chaînes string, categorical, les fuseaux horaires, classdef (programmation objet), le calcul parallèle (parpool), Simulink et les boîtes à outils. Le calcul symbolique (syms) vient d'une extension, sans dsolve.", "What does not exist (yet): arrays with more than two dimensions (so no colour images), string arrays, categorical, time zones, classdef (object-oriented programming), parallel computing (parpool), Simulink and toolboxes. Symbolic math (syms) comes from an extension, without dsolve."],
      ["Par sécurité, system, dos, unix, getenv et les accès réseau ne sont volontairement pas disponibles. Écraser ou supprimer un fichier demande votre confirmation.", "For safety, system, dos, unix, getenv and network access are deliberately not available. Overwriting or deleting a file asks for your confirmation."],
      ["Les dates et les durées fonctionnent comme dans Matlab (datetime, duration, calendarDuration, NaT) : help datetime donne les formes d'appel.", "Dates and durations work as in Matlab (datetime, duration, calendarDuration, NaT): help datetime gives the call forms."],
      ["Les messages d'erreur sont ceux de MiniLab, rédigés pour être clairs ; ils ne reprennent pas mot pour mot ceux de Matlab. Un programme qui réussit dans Matlab donne ici le même résultat ; seul l'affichage peut être un peu plus soigné.", "Error messages are MiniLab's own, written to be clear; they are not word for word those of Matlab. A program that succeeds in Matlab gives the same result here; only the display may be a little tidier."],
      ["single est calculé en double. Les fonctions des boîtes à outils (traitement du signal, statistiques avancées…) ne sont reprises que pour les plus courantes (fft, interp1, spline, corrcoef…).", "single is computed in double. Toolbox functions (signal processing, advanced statistics…) are only provided for the most common ones (fft, interp1, spline, corrcoef…)."],
      ["La liste complète des fonctions, classée par thème, est dans la colonne de gauche.", "The full list of functions, grouped by topic, is in the left column."]]],
    ["Leçon 1 : variables et calculs", "Lesson 1: variables and calculations", [
      ["Une variable est un nom qui garde une valeur. Le signe = range la valeur de droite dans le nom de gauche. Sans point-virgule, MiniLab affiche le résultat ; la variable ans garde le dernier résultat sans nom.", "A variable is a name that keeps a value. The = sign stores the value on the right in the name on the left. Without a semicolon MiniLab shows the result; the variable ans keeps the last unnamed result."],
      {c: "prix = 12.5;\nquantite = 4;\ntotal = prix * quantite\n3 + 4\nans * 2"},
      ["Priorités : ^ d'abord, puis * et /, puis + et -. Les parenthèses forcent l'ordre. Constantes utiles : pi, i (nombre complexe), Inf, NaN, eps.", "Priorities: ^ first, then * and /, then + and -. Parentheses force the order. Useful constants: pi, i (complex number), Inf, NaN, eps."],
      {c: "2 + 3 * 4^2\n(2 + 3) * 4^2\nsqrt(-4)"},
      ["format change l'affichage sans changer les calculs : format long (15 chiffres), format short e (puissances de 10), format bank (2 décimales), format rat (fractions), format short (retour au début). who et whos listent vos variables, clear les efface.", "format changes the display, not the computations: format long (15 digits), format short e (powers of 10), format bank (2 decimals), format rat (fractions), format short (back to the start). who and whos list your variables, clear erases them."],
      {c: "x = 1/3\nformat long\nx\nformat rat\nx\nformat short"}]],
    ["Leçon 2 : vecteurs et matrices", "Lesson 2: vectors and matrices", [
      ["Un vecteur ligne s'écrit [1 2 3], un vecteur colonne [1; 2; 3]. Une matrice se décrit ligne par ligne, séparées par des points-virgules. L'apostrophe transpose.", "A row vector is written [1 2 3], a column vector [1; 2; 3]. A matrix is described row by row, separated by semicolons. The apostrophe transposes."],
      {c: "v = [1 2 3]\nw = v'\nA = [1 2 3; 4 5 6]\nsize(A)"},
      ["Indexation : A(ligne, colonne). Les indices commencent à 1. : désigne tout, end le dernier. On peut modifier un élément, ajouter une ligne ou supprimer avec [].", "Indexing: A(row, column). Indices start at 1. : means all, end the last one. You can change an element, add a row or delete with []."],
      {c: "A = magic(4);\nA(2, 3)\nA(:, 1)'\nA(end, end)\nA(2, :) = []\nA(1, 1:2) = [0 0]"},
      ["Les fonctions de création : zeros, ones, eye, rand, linspace, repmat. Les opérations élément par élément utilisent un point : .*  ./  .^", "Creation functions: zeros, ones, eye, rand, linspace, repmat. Element-wise operations use a dot: .*  ./  .^"],
      {c: "t = linspace(0, 1, 5);\ny = t.^2 + 1\nM = repmat([1 2], 2, 2)"}]],
    ["Leçon 3 : conditions et logique", "Lesson 3: conditions and logic", [
      ["Une comparaison donne 1 (vrai) ou 0 (faux), élément par élément pour un vecteur. Un vecteur sert alors de filtre : x(x > 2) garde les éléments qui vérifient la condition.", "A comparison gives 1 (true) or 0 (false), element by element for a vector. A vector then works as a filter: x(x > 2) keeps the elements that satisfy the condition."],
      {c: "x = [5 1 8 3 9];\nx > 4\nx(x > 4)\nnnz(x > 4)\nx(x > 4) = 0"},
      ["if / elseif / else / end choisit un bloc. switch compare une valeur à plusieurs cas. Utilisez && et || pour combiner des conditions simples.", "if / elseif / else / end picks a block. switch compares a value to several cases. Use && and || to combine simple conditions."],
      {c: "n = 7;\nif mod(n, 2) == 0 && n > 5\n  disp('pair et grand')\nelseif mod(n, 2) == 1\n  disp('impair')\nend\njour = 'lundi';\nswitch jour\n  case {'samedi', 'dimanche'}\n    disp('week-end')\n  otherwise\n    disp('semaine')\nend"}]],
    ["Leçon 4 : boucles", "Lesson 4: loops", [
      ["for répète pour chaque colonne d'une suite ; while répète tant qu'une condition est vraie ; break sort de la boucle, continue passe au tour suivant. Quand c'est possible, une opération sur tout le vecteur (sum, cumsum, .*) est plus courte et plus rapide.", "for repeats for each column of a sequence; while repeats as long as a condition is true; break leaves the loop, continue skips to the next pass. When possible, an operation on the whole vector (sum, cumsum, .*) is shorter and faster."],
      {c: "f = zeros(1, 10);\nf(1) = 1; f(2) = 1;\nfor k = 3:10\n  f(k) = f(k-1) + f(k-2);\nend\nf"},
      {c: "n = 27; pas = 0;\nwhile n ~= 1\n  if mod(n, 2) == 0, n = n/2; else, n = 3*n + 1; end\n  pas = pas + 1;\nend\npas"},
      ["Préparez le résultat avec zeros avant la boucle (pré-allocation) : c'est plus rapide et plus lisible.", "Prepare the result with zeros before the loop (pre-allocation): it is faster and more readable."]]],
    ["Leçon 5 : fonctions", "Lesson 5: functions", [
      ["Une fonction est un fichier nom.m qui commence par function. Elle peut renvoyer plusieurs valeurs, recevoir un nombre variable d'arguments (varargin), en renvoyer un nombre variable (varargout), connaître le nombre d'arguments reçus (nargin) ou demandés (nargout) et se souvenir d'une valeur entre deux appels (persistent). Des sous-fonctions peuvent suivre dans le même fichier.", "A function is a file name.m that starts with function. It can return several values, receive a variable number of arguments (varargin), return a variable number (varargout), know how many arguments were received (nargin) or requested (nargout) and remember a value between two calls (persistent). Subfunctions can follow in the same file."],
      {c: "function [m, s] = stats(varargin)\n  if nargin == 0, error('stats:vide', 'Donnez au moins une valeur.'); end\n  v = [varargin{:}];\n  m = mean(v);\n  if nargout > 1, s = std(v); end\nend", file: true},
      {c: "function n = compteur()\n  persistent c\n  if isempty(c), c = 0; end\n  c = c + 1; n = c;\nend", file: true},
      ["Les fonctions anonymes @(x) ... se passent à d'autres fonctions : cellfun, arrayfun, fzero, integral, ode45.", "Anonymous functions @(x) ... are passed to other functions: cellfun, arrayfun, fzero, integral, ode45."],
      {c: "f = @(x, a) a * x.^2;\ng = @(x) f(x, 3);\ng(2)\ncellfun(@(s) numel(s), {'a', 'bcd', 'ef'})\nintegral(g, 0, 1)"}]],
    ["Leçon 6 : texte, cellules et structures", "Lesson 6: text, cells and structures", [
      ["Un texte est un vecteur de caractères : on peut l'indexer, le coller avec [ ], le comparer avec strcmp, le découper avec strsplit et le convertir avec num2str / str2double. sprintf construit un texte formaté.", "A text is a vector of characters: you can index it, glue it with [ ], compare it with strcmp, split it with strsplit and convert it with num2str / str2double. sprintf builds a formatted text."],
      {c: "s = 'Bonjour le monde';\nupper(s(1:7))\nmots = strsplit(s, ' ')\nnumel(mots)\nsprintf('%s a %d lettres', mots{1}, numel(mots{1}))"},
      ["Une cellule {…} range des éléments de types différents ; une structure range des champs nommés ; containers.Map associe une valeur à une clé (texte ou nombre).", "A cell {…} holds elements of different types; a structure holds named fields; containers.Map associates a value to a key (text or number)."],
      {c: "c = {1, 'deux', [3 3 3]};\nclass(c{2})\netu = struct('nom', 'Ana', 'notes', [12 15]);\nmean(etu.notes)\nm = containers.Map();\nm('pomme') = 3;\nm('poire') = 5;\nkeys(m)\nm('pomme') + m('poire')"}]],
    ["Leçon 7 : graphiques", "Lesson 7: plots", [
      ["plot trace une courbe et renvoie un identifiant : avec set(h, 'LineWidth', 2, 'Color', 'r') ou get(h, 'Color') on règle le tracé ; gca et gcf donnent le repère et la figure courants. subplot découpe la figure ; hold on superpose.", "plot draws a curve and returns a handle: with set(h, 'LineWidth', 2, 'Color', 'r') or get(h, 'Color') you adjust the plot; gca and gcf give the current axes and figure. subplot splits the figure; hold on overlays."],
      {c: "x = linspace(0, 2*pi, 100);\nsubplot(1, 2, 1)\nh = plot(x, sin(x), 'b');\nset(h, 'LineWidth', 2)\ntitle('sinus'); grid on\nsubplot(1, 2, 2)\nplot(x, cos(x), 'r--')\nxlim([0 2*pi]); title('cosinus')"},
      {c: "[X, Y] = meshgrid(-2:0.25:2);\nZ = X.^2 - Y.^2;\nsurf(X, Y, Z)\ncolormap(jet)\nshading interp\ncolorbar"}]],
    ["Leçon 8 : lire et écrire des fichiers", "Lesson 8: reading and writing files", [
      ["Écrire : fopen(nom, 'w'), fprintf(fid, …), fclose(fid). Lire ligne par ligne : fgetl dans une boucle while ~feof(fid), ou tout d'un coup avec fileread. Pour des nombres : fscanf, readmatrix, writematrix. Écraser ou supprimer demande votre confirmation.", "Write: fopen(name, 'w'), fprintf(fid, …), fclose(fid). Read line by line: fgetl in a while ~feof(fid) loop, or all at once with fileread. For numbers: fscanf, readmatrix, writematrix. Overwriting or deleting asks for your confirmation."],
      {c: "fid = fopen('notes_lecon.txt', 'w');\nfor k = 1:3\n  fprintf(fid, 'ligne %d : %d\\n', k, k^2);\nend\nfclose(fid);\nfid = fopen('notes_lecon.txt', 'r');\nwhile ~feof(fid)\n  disp(fgetl(fid))\nend\nfclose(fid);"},
      ["save('fichier.mat', 'x', 'y') garde des variables et load('fichier.mat') les restaure.", "save('file.mat', 'x', 'y') keeps variables and load('file.mat') restores them."]]],
    ["Leçon 9 : erreurs et programmes robustes", "Lesson 9: errors and robust programs", [
      ["error lance une erreur (avec un identifiant 'module:cas' et un message formaté) ; try / catch la rattrape et donne un objet avec message et identifiant ; rethrow la relance ; assert vérifie une condition ; MException construit une erreur à lancer avec throw.", "error raises an error (with an identifier 'module:case' and a formatted message); try / catch catches it and gives an object with message and identifier; rethrow raises it again; assert checks a condition; MException builds an error to raise with throw."],
      {c: "function r = racine(x)\n  if x < 0\n    error('maths:negatif', 'x = %g est négatif.', x);\n  end\n  r = sqrt(x);\nend", file: true},
      {c: "try\n  v = [1 2 3];\n  v(7)\ncatch err\n  disp(err.message)\nend"},
      ["Dans la console, une ligne rouge indique la ligne fautive ; cliquez dessus pour y aller.", "In the console a red line shows the faulty line; click it to jump there."]]],
    ["Leçon 10 : des programmes de toute sorte", "Lesson 10: programs of every kind", [
      ["Quelques modèles courts, écrits comme dans Matlab : un tri à la main, un nombre premier, un dictionnaire de fréquences, une intégration numérique et une équation différentielle.", "A few short patterns, written as in Matlab: a hand-written sort, a prime test, a frequency dictionary, a numerical integration and a differential equation."],
      {c: "v = [5 2 9 1 7];\nn = numel(v);\nfor i = 1:n-1\n  for j = 1:n-i\n    if v(j) > v(j+1), t = v(j); v(j) = v(j+1); v(j+1) = t; end\n  end\nend\nv"},
      {c: "isprime(97)\nprimes(30)\nfactor(360)"},
      {c: "texte = 'abracadabra';\nm = containers.Map('KeyType', 'char', 'ValueType', 'double');\nfor c = texte\n  if isKey(m, c), m(c) = m(c) + 1; else, m(c) = 1; end\nend\nfor k = keys(m)\n  fprintf('%s : %d\\n', k{1}, m(k{1}));\nend"},
      {c: "f = @(t, y) -2*y;\n[t, y] = ode45(f, [0 2], 1);\nplot(t, y, 'o-'); hold on\nplot(t, exp(-2*t), 'r')\nlegend('ode45', 'exacte')"}]],
    ["Mises à jour et vie privée", "Updates and privacy", [
      ["MiniLab fonctionne hors ligne. Il ne contacte Internet que pour chercher et télécharger ses mises à jour sur son dépôt officiel.", "MiniLab works offline. It only uses the Internet to look for and download its updates from its official repository."],
      ["Vos fichiers, paramètres, historique et notifications restent sur votre ordinateur.", "Your files, settings, history and notifications stay on your computer."],
      ["Depuis la version 1.2.8, chaque mise à jour en ligne est signée par l'auteur : MiniLab vérifie la signature avant d'installer et refuse tout fichier non signé ou modifié. Une mise à jour défaillante est annulée toute seule : MiniLab revient à la version qui fonctionnait.", "Since version 1.2.8, every online update is signed by the author: MiniLab checks the signature before installing and refuses any unsigned or modified file. A faulty update is cancelled automatically: MiniLab goes back to the version that worked."],
      ["Vos programmes et fichiers ne sont jamais envoyés. Un rapport de panne de MiniLab ne part qu'avec votre accord, et la fenêtre montre son contenu exact.", "Your programs and files are never sent. A MiniLab crash report is only sent with your consent, and the window shows its exact content."]]]];

  let box = null, current = {chapter: 0}, query = "";
  const L = (fr, en) => I18N.lang === "en" ? en : fr;
  const button = (text, onclick) => el("button", {textContent: text, onclick});
  function codeBlock(code, file) {
    const tryIt = () => { if (busy) return toast("⏳", "Une exécution est déjà en cours."); close(); run(code, {record: true}); };
    const insertIt = () => { close(); if (file) newDoc(); src.focus(); insert(code + "\n"); hideComplete(); };
    return el("div", {className: "code"}, el("pre", {textContent: code}), el("div", {className: "try"},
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
    const isLesson = i => /^Leçon /.test(CHAPTERS[i][0]);
    const list = (title, ids) => ids.length ? [el("h4", {textContent: title}), ...ids.map(i => entry(L(CHAPTERS[i][0], CHAPTERS[i][1]).replace(/^(Leçon|Lesson) (\d+) ?: (.)/, (m, _, n, c) => n + ". " + c.toUpperCase()), current.chapter === i, {chapter: i}))] : [];
    nav.replaceChildren(...list("Guide", chapters.filter(i => !isLesson(i))), ...list(L("Leçons", "Lessons"), chapters.filter(isLesson)),
      el("h4", {textContent: L("Fonctions par thème", "Functions by topic")}),
      ...categories.flatMap(([key, fr, en]) => group(L(fr, en), Object.keys(functions).filter(n => functions[n].cat === key))),
      ...group(L("Opérateurs et mots-clés", "Operators and keywords"), Object.keys(operators)));
    nav.scrollTop = scroll;
    if (current.name) {
      const n = current.name, f = entryOf(n), category = categories.find(c => c[0] === f.cat);
      const data = window.DOC_DATA || {results: {}, notes: {}};
      const pair = p => Array.isArray(p) ? L(p[0], p[1]) : "";
      const example = code => {
        const out = data.results[code];
        const block = codeBlock(code);
        if (out === undefined || out === "") return block;
        const shown = out === "(graphique)" ? L("Trace un graphique dans la fenêtre Graphiques.", "Draws a plot in the Plots window.") : out.replace(/^\s*\n|\s+$/g, "").replace(/\n\s*\n/g, "\n");
        block.insertBefore(el("pre", {className: "result", textContent: shown}), block.querySelector(".try"));
        block.querySelector(".result").setAttribute("aria-label", L("Résultat", "Result"));
        return block;
      };
      const g = f.guide || null;
      const syntaxes = (f.syntax || [f.usage]);
      const list = f.examples && f.examples.length ? f.examples : (f.example ? [f.example] : []);
      const note = category && data.notes[f.cat] ? pair(data.notes[f.cat]) : "";
      const sections = [];
      const section = (cls, short, title, ...kids) => { const box_ = el("section", {className: cls}, el("h3", {textContent: title}), ...kids); sections.push([short, box_]); return box_; };
      const forms = g && g.formes.length ? g.formes : syntaxes.map(sx => [sx, "", ""]);
      const steps = g && g.pas.length ? g.pas : list.map(code => [code, "", ""]);
      const body = [
        ...(g ? [el("p", {className: "purpose", textContent: L(g.but[0], g.but[1])})] : []),
        section("", L("Syntaxe", "Syntax"), g && g.formes.length ? L("Façons de l'appeler", "Ways to call it") : L("Comment l'écrire", "How to write it"),
          el("dl", {className: "forms"}, ...forms.flatMap(([sx, fr, en]) => [el("dt", {textContent: sx}), el("dd", {textContent: L(fr, en)})]))),
        ...(f.inputs ? [section("io", L("Entrées et sorties", "Inputs and outputs"), L("Entrées et sorties", "Inputs and outputs"),
          el("dl", {className: "forms"}, el("dt", {textContent: L("Ce qu'on lui donne", "What you give it")}), el("dd", {textContent: pair(f.inputs)}),
            el("dt", {textContent: L("Ce qu'elle renvoie", "What it returns")}), el("dd", {textContent: pair(f.outputs)})))] : []),
        ...(steps.length ? [section("", L("Exemples", "Examples"), steps.length > 1 ? L("Exemples", "Examples") : L("Exemple", "Example"),
          ...steps.map(([code, fr, en]) => el("div", {className: "sample"}, fr ? el("p", {textContent: L(fr, en)}) : "", example(code))))] : []),
        ...(g && g.erreurs.length ? [section("warn", L("Erreurs fréquentes", "Common mistakes"), L("Erreurs fréquentes", "Common mistakes"),
          ...g.erreurs.map(([sf, se, rf, re]) => el("div", {className: "mistake"}, el("strong", {textContent: L(sf, se)}), el("p", {textContent: L(rf, re)}))))] :
          f.pitfalls ? [section("warn", L("Pièges", "Pitfalls"), L("Pièges à éviter", "Pitfalls to avoid"), el("p", {textContent: pair(f.pitfalls)}))] : []),
        ...(note ? [el("section", {className: "note"}, el("p", {textContent: note}))] : []),
        ...(f.see && f.see.length ? [section("", L("Voir aussi", "See also"), L("Voir aussi", "See also"),
          el("ul", {className: "see"}, ...f.see.filter(entryOf).map(other => el("li", {}, entry(other, false, {name: other}), el("span", {textContent: text(other)})))))] : [])];
      const jumps = sections.length > 2 ? el("div", {className: "jumps"}, ...sections.map(([short, box_]) => button(short, () => box_.scrollIntoView({block: "start"})))) : "";
      page.replaceChildren(
        el("div", {className: "hero"},
          category ? el("span", {className: "topic", textContent: L(category[1], category[2])}) : "",
          el("h2", {textContent: n}),
          el("p", {textContent: text(n)}), jumps),
        ...body);
    } else {
      const [fr, en, blocks] = CHAPTERS[current.chapter];
      page.replaceChildren(el("h2", {textContent: L(fr, en)}), el("div", {className: "lesson"}, ...blocks.map(b => b.c ? codeBlock(b.c, b.file) : el("p", {textContent: L(b[0], b[1])}))), pager());
    }
    page.scrollTop = 0;
    if (!calm() && page.animate) page.animate([{opacity: 0, transform: "translateY(6px)"}, {opacity: 1, transform: "none"}], {duration: 180, easing: "cubic-bezier(.22,1,.36,1)"});
  }
  // précédent / suivant : les leçons se lisent à la suite
  function pager() {
    const step = (k, label) => { const c = CHAPTERS[k];
      return c ? el("button", {onclick: () => { current = {chapter: k}; draw(); }}, el("small", {textContent: label}), L(c[0], c[1])) : ""; };
    return el("div", {className: "pager"}, step(current.chapter - 1, L("Précédent", "Previous")), step(current.chapter + 1, L("Suivant", "Next")));
  }
  async function exportPdf() {
    const article = box.querySelector("article");
    const kind = {H1: "titre", H2: "titre", H3: "sous", H4: "sous", PRE: "code"};
    const wanted = "h1,h2,h3,h4,p,li,pre,tr";
    const blocks = [...article.querySelectorAll(wanted)].filter(e => !e.parentElement.closest("p,li,pre,tr"))
      .map(e => [kind[e.tagName] || "texte", e.tagName === "TR" ? [...e.cells].map(c => c.innerText).join("   ") : e.innerText]);
    const title = (article.querySelector("h1,h2") || {}).textContent || "Documentation";
    try {
      const done = await api("doc_pdf", {title, blocks});
      if (done.error) throw new Error(done.error);
      await modal(L("PDF enregistré", "PDF saved"), el("p", {textContent: done.path, style: "word-break:break-all"}), [["OK", () => null]]);
    } catch (e) { await modal(L("Le PDF n'a pas pu être créé", "The PDF could not be created"), el("p", {textContent: e.message}), [["OK", () => null]]); }
  }
  const calm = () => document.body.classList.contains("sans-animation") || matchMedia("(prefers-reduced-motion: reduce)").matches;
  function close(now) {                           // la fenêtre s'efface en douceur, sauf si on la rouvre aussitôt
    const old = box; box = null;
    if (old) {
      if (now === true || calm()) old.remove();
      else { old.classList.add("closing"); old.removeAttribute("aria-live"); setTimeout(() => old.remove(), 160); }
    }
    cmd.focus();
  }
  function open(name) {
    document.querySelectorAll("#docs").forEach(old => old.remove());
    box = null;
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
      el("div", {className: "bar"}, (() => { const title = el("strong"); title.innerHTML = mlHTML(window.MiniIcons.byEmoji("📘", 18)); title.append("Documentation"); return title; })(), search,
        el("button", {textContent: L("Exporter en PDF", "Export as PDF"), title: L("Enregistre la page affichée en PDF dans le dossier courant", "Saves the displayed page as a PDF in the current folder"), onclick: exportPdf}),
        button(L("Fermer", "Close"), () => close())),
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
