"""Fabrique le site vitrine (site/index.html et site/en/index.html) à partir d'un seul fichier de textes.
Usage : python outils/generer_site.py            -> écrit dans site/
        python outils/site_adresse.py https://mon-site.exemple  -> copie prête à publier dans site-pret/"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = json.load(open(os.path.join(ROOT, "version.json"), encoding="utf-8"))["version"]
REPO = "CoderNoo/MiniLab1.2.0"

T = {
"fr": {
 "lang": "fr", "dir": "", "other": "en/", "other_label": "English", "base": "",
 "title": "MiniLab – alternative gratuite à Matlab : exécutez vos fichiers .m sur PC",
 "desc": "MiniLab est un logiciel gratuit, hors ligne, qui exécute des programmes écrits avec la syntaxe Matlab (.m) : éditeur, console, variables, graphiques, documentation intégrée. Téléchargement direct pour Windows et Linux.",
 "kw": "alternative gratuite à Matlab, logiciel gratuit fichiers .m, compatible syntaxe Matlab, télécharger MiniLab, calcul numérique gratuit, éditeur .m",
 "nav": [("#telecharger", "Télécharger"), ("#fonctions", "Fonctionnalités"), ("#matlab", "MiniLab et Matlab"), ("#faq", "Questions"), ("#confidentialite", "Confidentialité")],
 "h1": "Le calcul scientifique à la Matlab, gratuit et hors ligne",
 "lead": "MiniLab exécute vos programmes écrits en syntaxe Matlab (.m) : un éditeur, une fenêtre de commande, l'espace de variables, des graphiques et une documentation qui explique chaque fonction. Sans compte, sans abonnement, sans connexion.",
 "cta": "Télécharger gratuitement", "cta2": "Voir les fonctionnalités", "ver": "Version",
 "dl_h": "Télécharger MiniLab", "dl_p": "Gratuit, sans inscription. Le téléchargement démarre directement.",
 "win": "Windows", "win_sub": "Installateur (.exe) · Windows 10 et 11", "lin": "Linux", "lin_sub": "Paquet .deb (Debian, Ubuntu, Mint) ou archive .tar.gz",
 "soon": "Bientôt disponible", "loading": "Recherche du fichier…", "all": "Toutes les versions et empreintes",
 "sha": "Empreinte SHA-256 :", "check": "Vérifier le fichier téléchargé",
 "smart_h": "Windows affiche un avertissement ?",
 "smart": "MiniLab est un logiciel jeune et indépendant, sans certificat commercial payant : Windows SmartScreen peut donc demander confirmation. Cliquez sur « Informations complémentaires » puis « Exécuter quand même ». Vous pouvez comparer l'empreinte SHA-256 du fichier avec celle publiée ci-dessus.",
 "f_h": "Tout ce qu'il faut pour programmer et comprendre", 
 "feats": [("📝", "Éditeur de scripts .m", "Coloration, indentation, complétion, sections %%, recherche et remplacement, plusieurs fichiers."),
  ("⌨", "Fenêtre de commande", "Tapez, exécutez, retrouvez l'historique. Les erreurs sont expliquées en clair."),
  ("📊", "Graphiques", "plot, surface, histogrammes, sous-figures, légendes, export d'images."),
  ("🧮", "Calcul numérique", "Matrices, algèbre linéaire, statistiques, intégrales, équations, interpolation, cellules, structures."),
  ("📘", "Documentation intégrée", "Chaque fonction : à quoi elle sert, toutes ses formes d'appel, exemples avec résultats, erreurs fréquentes."),
  ("🔒", "Privé et hors ligne", "Aucune donnée envoyée. Un mode fantôme coupe tout contact avec Internet."),
  ("🌐", "Français et anglais", "La langue suit celle de votre système, modifiable à tout moment."),
  ("🔁", "Mises à jour signées", "Chaque mise à jour est vérifiée avant installation et ne peut pas être falsifiée.")],
 "m_h": "Vous cherchez à télécharger Matlab gratuitement ?",
 "m_p": "Matlab est un logiciel commercial payant ; il n'existe pas de version gratuite légale à télécharger, et les copies « crackées » exposent à des virus et à des poursuites. Si votre besoin est d'exécuter des programmes .m, d'apprendre le calcul numérique ou de faire des travaux pratiques, MiniLab est une alternative gratuite et légale qui comprend la même syntaxe pour les usages courants.",
 "m_good_h": "Ce que MiniLab fait bien", "m_good": ["Exécuter des scripts et fonctions .m courants (boucles, conditions, fonctions, cellules, structures)", "Matrices, algèbre linéaire, statistiques, tracés 2D et surfaces", "Apprendre : documentation et messages d'erreur en français", "Fonctionner sans Internet, sur un PC modeste"],
 "m_lim_h": "Ce qu'il ne fait pas (encore)", "m_lim": ["Les boîtes à outils spécialisées (Simulink, Toolbox…)", "Les tableaux à plus de deux dimensions, les tables et dates (prévus)", "Une compatibilité à 100 % : certains programmes avancés peuvent différer"],
 "m_note": "MiniLab est un projet indépendant, non affilié à The MathWorks. Matlab est une marque de The MathWorks, Inc.",
 "p_h": "Votre travail reste chez vous", 
 "p_list": ["Aucune télémétrie, aucun compte, aucun envoi de vos programmes ou fichiers.", "Seule connexion possible : la recherche de mises à jour. Le mode fantôme la coupe entièrement.", "Mises à jour signées numériquement : un fichier modifié est refusé.", "Installateurs publiés avec leur empreinte SHA-256 pour vérification."],
 "faq_h": "Questions fréquentes",
 "faq": [("MiniLab est-il vraiment gratuit ?", "Oui. Gratuit, sans publicité, sans abonnement et sans compte."),
  ("MiniLab remplace-t-il Matlab ?", "Pour apprendre, faire des exercices et exécuter des scripts courants, oui. Pour les boîtes à outils spécialisées ou Simulink, non."),
  ("Puis-je ouvrir mes fichiers .m ?", "Oui. MiniLab ouvre et exécute les fichiers .m ; les programmes qui utilisent les fonctions de base fonctionnent généralement sans modification."),
  ("Faut-il Internet ?", "Non. MiniLab fonctionne entièrement hors ligne ; Internet ne sert qu'à vérifier les mises à jour, et vous pouvez l'interdire avec le mode fantôme."),
  ("Sur quels systèmes fonctionne-t-il ?", "Windows 10 et 11 (installateur) et la plupart des distributions Linux (.deb ou .tar.gz)."),
  ("Windows me met en garde, est-ce dangereux ?", "L'avertissement SmartScreen apparaît pour les logiciels récents sans certificat payant. Comparez l'empreinte SHA-256 du fichier avec celle indiquée sur cette page."),
  ("Comment signaler un problème ?", "Dans MiniLab, Aide > Rapport d'erreur : un texte anonyme à copier ; aucun fichier ni code n'est inclus.")],
 "foot": "MiniLab est un logiciel indépendant. Matlab est une marque déposée de The MathWorks, Inc., qui n'est pas affiliée à ce projet.",
 "shot_alt": "Capture de MiniLab : éditeur de script, fenêtre de commande et graphique",
 "shot_h": "Un environnement familier",
},
"en": {
 "lang": "en", "dir": "en/", "other": "../", "other_label": "Français", "base": "../",
 "title": "MiniLab – free Matlab alternative: run your .m files on your PC",
 "desc": "MiniLab is a free, offline application that runs programs written in Matlab syntax (.m): editor, command window, workspace, plots and built-in documentation. Direct download for Windows and Linux.",
 "kw": "free Matlab alternative, free .m file software, Matlab syntax compatible, download MiniLab, free numerical computing, .m editor",
 "nav": [("#download", "Download"), ("#features", "Features"), ("#matlab", "MiniLab and Matlab"), ("#faq", "FAQ"), ("#privacy", "Privacy")],
 "h1": "Matlab-style scientific computing, free and offline",
 "lead": "MiniLab runs programs written in Matlab syntax (.m): an editor, a command window, a variable workspace, plots and documentation that explains every function. No account, no subscription, no connection needed.",
 "cta": "Download for free", "cta2": "See the features", "ver": "Version",
 "dl_h": "Download MiniLab", "dl_p": "Free, no sign-up. The download starts directly.",
 "win": "Windows", "win_sub": "Installer (.exe) · Windows 10 and 11", "lin": "Linux", "lin_sub": ".deb package (Debian, Ubuntu, Mint) or .tar.gz archive",
 "soon": "Coming soon", "loading": "Looking for the file…", "all": "All versions and checksums",
 "sha": "SHA-256 fingerprint:", "check": "Verify the downloaded file",
 "smart_h": "Does Windows show a warning?",
 "smart": "MiniLab is a young, independent application without a paid commercial certificate, so Windows SmartScreen may ask for confirmation. Click “More info” then “Run anyway”. You can compare the file's SHA-256 fingerprint with the one published above.",
 "f_h": "Everything you need to program and understand",
 "feats": [("📝", ".m script editor", "Syntax colouring, indentation, completion, %% sections, find and replace, multiple files."),
  ("⌨", "Command window", "Type, run, browse your history. Errors are explained in plain language."),
  ("📊", "Plots", "plot, surfaces, histograms, subplots, legends, image export."),
  ("🧮", "Numerical computing", "Matrices, linear algebra, statistics, integrals, equations, interpolation, cells, structs."),
  ("📘", "Built-in documentation", "Every function: what it is for, every way to call it, examples with results, common mistakes."),
  ("🔒", "Private and offline", "No data is sent. Ghost mode cuts all contact with the Internet."),
  ("🌐", "French and English", "The language follows your system and can be changed at any time."),
  ("🔁", "Signed updates", "Every update is verified before installation and cannot be tampered with.")],
 "m_h": "Looking to download Matlab for free?",
 "m_p": "Matlab is paid commercial software; there is no legal free version to download, and cracked copies expose you to malware and legal risk. If you need to run .m programs, learn numerical computing or do lab work, MiniLab is a free, legal alternative that understands the same syntax for everyday uses.",
 "m_good_h": "What MiniLab does well", "m_good": ["Running common .m scripts and functions (loops, conditions, functions, cells, structs)", "Matrices, linear algebra, statistics, 2D plots and surfaces", "Learning: documentation and clear error messages", "Working without Internet, on a modest PC"],
 "m_lim_h": "What it does not do (yet)", "m_lim": ["Specialised toolboxes (Simulink, Toolboxes…)", "Arrays above two dimensions, tables and dates (planned)", "100% compatibility: some advanced programs may differ"],
 "m_note": "MiniLab is an independent project, not affiliated with The MathWorks. Matlab is a trademark of The MathWorks, Inc.",
 "p_h": "Your work stays with you",
 "p_list": ["No telemetry, no account, nothing sent from your programs or files.", "The only possible connection is the update check. Ghost mode switches it off completely.", "Digitally signed updates: a modified file is refused.", "Installers published with their SHA-256 fingerprint for verification."],
 "faq_h": "Frequently asked questions",
 "faq": [("Is MiniLab really free?", "Yes. Free, with no ads, no subscription and no account."),
  ("Does MiniLab replace Matlab?", "For learning, exercises and running common scripts, yes. For specialised toolboxes or Simulink, no."),
  ("Can I open my .m files?", "Yes. MiniLab opens and runs .m files; programs that use the core functions generally run unchanged."),
  ("Do I need Internet?", "No. MiniLab works fully offline; the Internet is only used to check for updates, and ghost mode forbids even that."),
  ("Which systems are supported?", "Windows 10 and 11 (installer) and most Linux distributions (.deb or .tar.gz)."),
  ("Windows warns me, is it dangerous?", "The SmartScreen warning appears for recent software without a paid certificate. Compare the file's SHA-256 fingerprint with the one on this page."),
  ("How do I report a problem?", "In MiniLab, Help > Error report: an anonymous text to copy; no file or code is included.")],
 "foot": "MiniLab is an independent application. Matlab is a registered trademark of The MathWorks, Inc., which is not affiliated with this project.",
 "shot_alt": "MiniLab screenshot: script editor, command window and plot",
 "shot_h": "A familiar environment",
}}

def page(c):
    L = c["lang"]; b = c["base"]
    url = "{{URL}}/" + c["dir"]
    faq_ld = ",".join(json.dumps({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}, ensure_ascii=False) for q, a in c["faq"])
    ld = ('{"@context":"https://schema.org","@graph":[{"@type":"SoftwareApplication","name":"MiniLab","applicationCategory":"EducationalApplication","operatingSystem":"Windows, Linux",'
          '"softwareVersion":"%s","inLanguage":["fr","en"],"description":%s,"url":"%s","image":"{{URL}}/img/partage.png","offers":{"@type":"Offer","price":"0","priceCurrency":"USD"}},'
          '{"@type":"FAQPage","mainEntity":[%s]}]}') % (VERSION, json.dumps(c["desc"], ensure_ascii=False), url, faq_ld)
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in c["nav"])
    feats = "".join(f'<article class="feat"><div class="ic">{i}</div><h3>{t}</h3><p>{d}</p></article>' for i, t, d in c["feats"])
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in c["faq"])
    li = lambda xs: "".join(f"<li>{x}</li>" for x in xs)
    ids = [h[1:] for h, _ in c["nav"]]
    return f'''<!doctype html>
<html lang="{L}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{c["title"]}</title>
<meta name="description" content="{c["desc"]}"><meta name="keywords" content="{c["kw"]}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="fr" href="{{{{URL}}}}/"><link rel="alternate" hreflang="en" href="{{{{URL}}}}/en/"><link rel="alternate" hreflang="x-default" href="{{{{URL}}}}/">
<meta property="og:type" content="website"><meta property="og:title" content="{c["title"]}"><meta property="og:description" content="{c["desc"]}">
<meta property="og:image" content="{{{{URL}}}}/img/partage.png"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1f3a5f"><link rel="icon" href="{b}favicon.png">
<link rel="stylesheet" href="{b}style.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="top"><div class="wrap bar"><a class="brand" href="{b or "./"}"><img src="{b}img/icone.png" alt="" width="32" height="32"><strong>MiniLab</strong></a>
<nav>{nav}<a class="lang" href="{c["other"]}" hreflang="{"en" if L == "fr" else "fr"}">{c["other_label"]}</a></nav></div></header>
<main>
<section class="hero"><div class="wrap">
<span class="pill">{c["ver"]} {VERSION}</span>
<h1>{c["h1"]}</h1><p class="lead">{c["lead"]}</p>
<p class="buttons"><a class="btn primary" href="#{ids[0]}">{c["cta"]}</a><a class="btn ghost" href="#{ids[1]}">{c["cta2"]}</a></p>
</div></section>
<section class="wrap shot"><h2 class="sr">{c["shot_h"]}</h2><img src="{b}img/capture-editeur.png" alt="{c["shot_alt"]}" width="1360" height="800"></section>
<section id="{ids[0]}" class="wrap"><h2>{c["dl_h"]}</h2><p class="muted">{c["dl_p"]}</p>
<div class="dl">
<div class="card"><div class="os">🪟</div><h3>{c["win"]}</h3><p>{c["win_sub"]}</p><a class="btn primary" id="dl-win" href="https://github.com/{REPO}/releases">{c["soon"]}</a><small id="sha-win"></small></div>
<div class="card"><div class="os">🐧</div><h3>{c["lin"]}</h3><p>{c["lin_sub"]}</p><a class="btn primary" id="dl-deb" href="https://github.com/{REPO}/releases">{c["soon"]}</a><a class="btn ghost" id="dl-tgz" href="https://github.com/{REPO}/releases" hidden>.tar.gz</a></div>
</div>
<p class="muted"><a href="https://github.com/{REPO}/releases">{c["all"]}</a> · <a href="{b}verifier.html{"?lang=en" if L == "en" else ""}">{c["check"]}</a></p>
<aside class="note"><h3>{c["smart_h"]}</h3><p>{c["smart"]}</p></aside></section>
<section id="{ids[1]}" class="wrap"><h2>{c["f_h"]}</h2><div class="grid">{feats}</div></section>
<section id="{ids[2]}" class="wrap"><h2>{c["m_h"]}</h2><p>{c["m_p"]}</p>
<div class="two"><div class="card"><h3>✅ {c["m_good_h"]}</h3><ul>{li(c["m_good"])}</ul></div><div class="card"><h3>🚧 {c["m_lim_h"]}</h3><ul>{li(c["m_lim"])}</ul></div></div>
<p class="muted small">{c["m_note"]}</p></section>
<section id="{ids[3]}" class="wrap"><h2>{c["faq_h"]}</h2>{faq}</section>
<section id="{ids[4]}" class="wrap"><h2>{c["p_h"]}</h2><ul class="checks">{li(c["p_list"])}</ul></section>
</main>
<footer><div class="wrap"><p>{c["foot"]}</p><p>© MiniLab</p></div></footer>
<script>window.MINILAB_REPO="{REPO}";window.MINILAB_L={json.dumps({"sha": c["sha"], "soon": c["soon"]}, ensure_ascii=False)};</script>
<script src="{b}site.js" defer></script>
</body></html>'''

os.makedirs(os.path.join(ROOT, "site", "en"), exist_ok=True)
for key, c in T.items():
    open(os.path.join(ROOT, "site", c["dir"], "index.html"), "w", encoding="utf-8").write(page(c))
print("site généré")
