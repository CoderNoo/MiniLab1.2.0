"""Fabrique le site vitrine complet (FR + EN) dans site-genere/ :
accueil, Télécharger, Apprendre, Nouveautés, Sécurité, documentation (une page par fonction), 404, plan du site.
Entrées : site/ (images, style, scripts, verifier.html), site/donnees.json (créé par outils/exporter_donnees_site.py), version.json.
Ne demande aucun module externe. Usage : python outils/generer_site.py   puis   python outils/site_adresse.py https://adresse"""
import html, json, os, re, shutil, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, "site"), os.path.join(ROOT, "site-genere")
D = json.load(open(os.path.join(SRC, "donnees.json"), encoding="utf-8"))
try: LASTMOD = subprocess.run(["git", "log", "-1", "--format=%cs"], capture_output=True, text=True, cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip() or None
except Exception: LASTMOD = None
VERSION = json.load(open(os.path.join(ROOT, "version.json"), encoding="utf-8"))["version"]
REPO = "CoderNoo/MiniLab1.2.0"
FUNCS, CATS, REL = D["functions"], D["categories"], D["releases"]
NFUNC = len(FUNCS)
import hashlib
ASSETV = hashlib.md5(b"".join(open(os.path.join(SRC, f), "rb").read() for f in ("style.css", "site.js"))).hexdigest()[:8]  # change à chaque modification : les téléphones ne gardent pas une ancienne feuille de style
esc = html.escape
slug = lambda n: re.sub(r"\W", "_", n)

PATHS = {  # clé -> (dossier FR, dossier EN)
    "home": ("", ""), "dl": ("telecharger/", "download/"), "learn": ("apprendre/", "learn/"),
    "news": ("nouveautes/", "whats-new/"), "sec": ("securite/", "security/"), "doc": ("documentation/", "documentation/")}
NAV = [("learn", "Apprendre", "Learn"), ("doc", "Documentation", "Documentation"),
       ("news", "Nouveautés", "What's new"), ("sec", "Sécurité", "Security")]
pages = []  # (url relatif depuis la racine, priorité)


class Ctx:
    def __init__(self, L, key, sub=""):
        self.L, self.key, self.sub = L, key, sub
        self.dir = ("en/" if L == "en" else "") + PATHS[key][L == "en"] + sub
        self.depth = self.dir.count("/")
        self.root = "../" * self.depth
    def t(self, fr, en): return fr if self.L == "fr" else en
    def link(self, key, sub="", lang=None):
        lang = lang or self.L
        return self.root + ("en/" if lang == "en" else "") + PATHS[key][lang == "en"] + sub
    def alt(self, lang):  # même page dans l'autre langue
        return self.link(self.key, self.sub, lang)
    def asset(self, p): return self.root + p


def head(c, title, desc, extra_ld="", kw="", noindex=False):
    url = "{{URL}}/" + c.dir
    alt = lambda l: "{{URL}}/" + ("en/" if l == "en" else "") + PATHS[c.key][l == "en"] + c.sub
    crumb_ld = "" if c.key == "home" else ',{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"MiniLab","item":"{{URL}}/%s"},{"@type":"ListItem","position":2,"name":%s,"item":"%s"}]}' % (("en/" if c.L == "en" else ""), json.dumps(title.split(" – ")[0], ensure_ascii=False), url)
    ld = ('{"@context":"https://schema.org","@graph":[{"@type":"SoftwareApplication","name":"MiniLab","applicationCategory":"EducationalApplication",'
          '"operatingSystem":"Windows, Linux","softwareVersion":"%s","inLanguage":["fr","en"],"description":%s,"url":"{{URL}}/","image":"{{URL}}/img/partage.png",'
          '"offers":{"@type":"Offer","price":"0","priceCurrency":"USD"},"isAccessibleForFree":true,"downloadUrl":"https://github.com/%s/releases/tag/telechargement",'
          '"license":"https://polyformproject.org/licenses/noncommercial/1.0.0/","screenshot":"{{URL}}/img/capture-editeur.png","softwareHelp":"{{URL}}/documentation/",'
          '"publisher":{"@type":"Organization","name":"MiniLab","url":"{{URL}}/","logo":"{{URL}}/img/icone.png"}},'
          '{"@type":"WebSite","name":"MiniLab","url":"{{URL}}/","inLanguage":"%s"}%s%s]}') % (VERSION, json.dumps(desc, ensure_ascii=False), REPO, c.L, extra_ld, crumb_ld)
    return f'''<!doctype html>
<html lang="{c.L}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}">{f'<meta name="keywords" content="{esc(kw)}">' if kw else ""}
{'<meta name="robots" content="noindex">' if noindex else ""}<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="fr" href="{alt("fr")}"><link rel="alternate" hreflang="en" href="{alt("en")}"><link rel="alternate" hreflang="x-default" href="{alt("fr")}">
<meta property="og:type" content="website"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:site_name" content="MiniLab"><meta property="og:locale" content="{"en_US" if c.L == "en" else "fr_FR"}"><meta property="og:image" content="{{{{URL}}}}/img/partage.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(title)}"><meta name="twitter:image" content="{{{{URL}}}}/img/partage.png"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#10279a"><meta name="color-scheme" content="light dark"><link rel="preload" as="font" type="font/woff" href="{c.asset("fonts/bitter.woff")}" crossorigin><link rel="preload" as="font" type="font/woff" href="{c.asset("fonts/sourcesans.woff")}" crossorigin><link rel="icon" href="{c.asset("favicon.png")}"><link rel="stylesheet" href="{c.asset("style.css")}?v={ASSETV}"><script>document.documentElement.classList.add("js")</script>
<script type="application/ld+json">{ld}</script></head>'''


def top(c):
    items = "".join(f'<a href="{c.link(k)}"{" aria-current=page" if k == c.key else ""}>{c.t(fr, en)}</a>' for k, fr, en in NAV)
    return f'''<body><a class="skip" href="#main">{c.t("Aller au contenu", "Skip to content")}</a>
<header class="top"><div class="wrap bar"><a class="brand" href="{c.link("home")}"><img src="{c.asset("img/icone.png")}" alt="" width="32" height="32"><strong>MiniLab</strong></a>
<button class="burger" aria-label="Menu" aria-expanded="false">☰</button>
<nav id="nav">{items}<a class="dl-link" href="{c.link("dl")}?auto=1">⬇ {c.t("Télécharger", "Download")}</a><a class="lang" href="{c.alt("en" if c.L == "fr" else "fr")}" hreflang="{"en" if c.L == "fr" else "fr"}">{"English" if c.L == "fr" else "Français"}</a></nav></div></header>
<main id="main">'''


def foot(c):
    col = lambda title, links: f'<div><h4>{title}</h4><ul>{"".join(f"<li><a href=\"{h}\">{t}</a></li>" for h, t in links)}</ul></div>'
    g = f"https://github.com/{REPO}"
    return f'''</main>
<footer><div class="wrap"><div class="fcols">
<div><h4>MiniLab {VERSION}</h4><p>{c.t("Logiciel gratuit et hors ligne qui exécute vos programmes .m. Projet indépendant.", "Free, offline software that runs your .m programs. Independent project.")}</p></div>
{col(c.t("Découvrir", "Discover"), [(c.link("home") + "#visite", c.t("Visite guidée", "Guided tour")), (c.link("home") + "#comparaison", c.t("MiniLab et Matlab", "MiniLab and Matlab")), (c.link("home") + "#faq", "FAQ")])}
{col(c.t("Utiliser", "Use"), [(c.link("dl"), c.t("Télécharger", "Download")), (c.link("learn"), c.t("Apprendre", "Learn")), (c.link("doc"), "Documentation"), (c.link("news"), c.t("Nouveautés", "What's new"))])}
{col(c.t("Projet", "Project"), [(c.link("sec"), c.t("Sécurité et vie privée", "Security and privacy")), (c.asset("verifier.html") + ("?lang=en" if c.L == "en" else ""), c.t("Vérifier un fichier", "Check a file")), (g, "GitHub"), (g + "/issues", c.t("Signaler un problème", "Report an issue"))])}
</div><p class="legal">{c.t("MiniLab est un logiciel indépendant, non affilié à The MathWorks, Inc. Matlab est une marque déposée de The MathWorks, Inc.", "MiniLab is independent software, not affiliated with The MathWorks, Inc. Matlab is a registered trademark of The MathWorks, Inc.")}</p></div></footer>
<script>window.MINILAB_REPO="{REPO}";window.MINILAB_L={json.dumps({"sha": c.t("Empreinte SHA-256 :", "SHA-256 fingerprint:"), "reco": c.t("Recommandé pour votre système", "Recommended for your system"), "auto": c.t("Votre téléchargement démarre… sinon,", "Your download is starting… if not,"), "autoLink": c.t("cliquez ici.", "click here.")}, ensure_ascii=False)};</script>
<script src="{c.asset("site.js")}?v={ASSETV}" defer></script></body></html>'''


def write(c, body_html, prio="0.8"):
    path = os.path.join(OUT, c.dir, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(body_html)
    pages.append((c.dir, prio, c.key, c.sub))


def pagehead(c, title, sub, crumbs=()):
    cr = f'<p class="crumbs"><a href="{c.link("home")}">MiniLab</a>' + "".join(f" › {x}" for x in crumbs) + "</p>"
    return f'<section class="pagehead"><div class="wrap">{cr}<h1>{title}</h1><p>{sub}</p></div></section>'


def faq_items(c):
    return [(c.t("MiniLab est-il vraiment gratuit ?", "Is MiniLab really free?"), c.t("Oui. Gratuit, sans publicité, sans abonnement et sans compte.", "Yes. Free, no ads, no subscription and no account.")),
        (c.t("MiniLab remplace-t-il Matlab ?", "Does MiniLab replace Matlab?"), c.t("Pour apprendre, faire des exercices et exécuter des scripts courants, oui. Pour Simulink et les boîtes à outils spécialisées, non.", "For learning, exercises and everyday scripts, yes. For Simulink and specialised toolboxes, no.")),
        (c.t("Puis-je ouvrir mes fichiers .m ?", "Can I open my .m files?"), c.t("Oui : double-clic sur le fichier, glisser-déposer dans la fenêtre, ou menu Ouvrir. Les programmes qui utilisent les fonctions courantes fonctionnent généralement sans modification.", "Yes: double-click the file, drag it into the window, or use Open. Programs that use common functions generally run unchanged.")),
        (c.t("Faut-il Internet ?", "Do I need the Internet?"), c.t("Non. MiniLab fonctionne hors ligne ; Internet ne sert qu'à vérifier les mises à jour, et le mode fantôme l'interdit complètement.", "No. MiniLab works offline; the Internet is only used to check for updates, and ghost mode forbids it completely.")),
        (c.t("Sur quels systèmes fonctionne-t-il ?", "Which systems does it run on?"), c.t("Windows 10 et 11 (installateur) et la plupart des distributions Linux (.deb ou .tar.gz).", "Windows 10 and 11 (installer) and most Linux distributions (.deb or .tar.gz).")),
        (c.t("Windows me met en garde, est-ce dangereux ?", "Windows warns me — is it dangerous?"), c.t("L'avertissement SmartScreen apparaît pour les logiciels récents sans certificat commercial. Comparez l'empreinte SHA-256 du fichier avec celle publiée sur la page Télécharger.", "The SmartScreen warning appears for recent software without a commercial certificate. Compare the file's SHA-256 fingerprint with the one published on the Download page.")),
        (c.t("Puis-je déboguer mes programmes ?", "Can I debug my programs?"), c.t("Oui : points d'arrêt, exécution pas à pas, entrée dans les fonctions et variables locales visibles pendant la pause.", "Yes: breakpoints, step-by-step execution, stepping into functions and local variables shown while paused.")),
        (c.t("Quelle est la licence de MiniLab ?", "What licence does MiniLab use?"), c.t("Le code source est ouvert à la lecture et l'usage non commercial est libre (licence PolyForm Noncommercial 1.0.0). L'usage commercial et l'utilisation du nom MiniLab pour un autre produit nécessitent l'accord de l'auteur.", "The source code is readable and non-commercial use is free (PolyForm Noncommercial 1.0.0 licence). Commercial use and using the MiniLab name for another product require the author's permission.")),
        (c.t("Comment signaler un problème ?", "How do I report a problem?"), c.t("Dans MiniLab : Aide > Signaler un problème (un texte anonyme à copier), puis ouvrez une discussion sur GitHub.", "In MiniLab: Help > Report a problem (an anonymous text to copy), then open an issue on GitHub."))]


DL = f"https://github.com/{REPO}/releases/download/telechargement/"


def dl_cards(c, full=False):
    return f'''<div class="dl">
<div class="card" data-os="win"><div class="os">🪟</div><h3>Windows</h3><p>{c.t("Installateur (.exe) · Windows 10 et 11", "Installer (.exe) · Windows 10 and 11")}</p>
<a class="btn primary" id="dl-win" href="{DL}MiniLab-Setup.exe" download>⬇ {c.t("Télécharger pour Windows", "Download for Windows")}</a><small id="sha-win"></small></div>
<div class="card" data-os="linux"><div class="os">🐧</div><h3>Linux</h3><p>{c.t(".deb (Debian, Ubuntu, Mint) ou archive .tar.gz", ".deb (Debian, Ubuntu, Mint) or .tar.gz archive")}</p>
<a class="btn primary" id="dl-deb" href="{DL}minilab.deb" download>⬇ {c.t("Paquet .deb", ".deb package")}</a> <a class="btn outline" id="dl-tgz" href="{DL}minilab.tar.gz" download>⬇ .tar.gz</a></div></div>
<p class="center" id="auto-msg" hidden></p>
<p class="muted small center"><a href="https://github.com/{REPO}/releases/tag/telechargement">{c.t("Page des fichiers et empreintes", "Files and fingerprints page")}</a> · <a href="{c.asset("verifier.html")}{"?lang=en" if c.L == "en" else ""}">{c.t("Vérifier le fichier téléchargé", "Check the downloaded file")}</a></p>'''


def home(c):
    shots = [("editeur", c.t("Éditeur, console et graphiques", "Editor, console and plots"), c.t("Un environnement complet, comme vous l'attendez", "A complete environment, just as you expect"),
              c.t("Écrivez vos scripts .m avec coloration, indentation et complétion. Exécutez tout, une section %% ou la sélection, lisez la console et les graphiques d'un coup d'œil.", "Write .m scripts with highlighting, indentation and completion. Run everything, a %% section or the selection, and read the console and plots at a glance."),
              [c.t("Fichiers .m : double-clic, glisser-déposer, plusieurs fenêtres", ".m files: double-click, drag and drop, several windows"), c.t("Espace de variables en direct", "Live variable workspace"), c.t("Messages d'erreur expliqués, avec suggestions", "Error messages explained, with suggestions")]),
             ("debogage", c.t("Débogage", "Debugging"), c.t("Trouvez vos erreurs en regardant le programme s'exécuter", "Find your bugs by watching the program run"),
              c.t("Posez un point d'arrêt en cliquant sur le numéro de ligne, avancez pas à pas, entrez dans vos fonctions et observez les variables locales pendant la pause.", "Set a breakpoint by clicking the line number, step through the code, step into your functions and watch local variables while paused."),
              [c.t("Points d'arrêt, pas à pas, entrer / sortir", "Breakpoints, step, step into / out"), c.t("Variables locales visibles", "Local variables visible"), c.t("Fonctionne avec vos propres fonctions", "Works with your own functions")]),
             ("exercices", c.t("Exercices", "Exercises"), c.t("Apprenez en pratiquant, corrigé automatiquement", "Learn by doing, graded automatically"),
              c.t(f"{D['exercises']} exercices progressifs, du premier calcul à la suite de Fibonacci. Chaque réponse est vérifiée par MiniLab, avec des indices si vous bloquez.", f"{D['exercises']} progressive exercises, from a first calculation to the Fibonacci sequence. MiniLab checks each answer, with hints when you are stuck."),
              [c.t("Corrigé instantanément", "Graded instantly"), c.t("Indices progressifs", "Progressive hints"), c.t("Votre progression est mémorisée", "Your progress is remembered")]),
             ("donnees", c.t("Données", "Data"), c.t("Importez, regardez, modifiez vos données", "Import, inspect, edit your data"),
              c.t("Importez un CSV ou un fichier texte avec aperçu avant import, éditez un tableau dans une grille et récupérez le code Matlab correspondant.", "Import a CSV or text file with a preview before import, edit a table in a grid and get the matching Matlab code."),
              [c.t("Aperçu avant import (CSV, texte)", "Preview before import (CSV, text)"), c.t("Grille d'édition qui génère le code", "Edit grid that generates the code"), "readcell, importdata, dlmread, writecell…"]),
             ("documentation", "Documentation", c.t("Chaque fonction expliquée, en français et en anglais", "Every function explained, in French and English"),
              c.t(f"{NFUNC} fonctions documentées : à quoi elles servent, toutes leurs formes d'appel, des exemples avec leur résultat réel et les erreurs fréquentes.", f"{NFUNC} documented functions: what they are for, every calling form, examples with their real output and common mistakes."),
              [c.t("Exemples exécutables d'un clic", "Examples you can run in one click"), c.t("Résultats réels, pas des approximations", "Real output, not approximations"), c.t("Aussi consultable ici, sur le site", "Also browsable here on the site")])]
    tour = ""
    for i, (img, tag, h, p, ul) in enumerate(shots):
        tour += f'<div class="tour{" rev" if i % 2 else ""}"><div class="tx"><h3>{h}</h3><p class="muted">{p}</p><ul>{"".join(f"<li>{x}</li>" for x in ul)}</ul></div><img src="{c.asset("img/capture-" + img + ".png")}" alt="{esc(tag)} — MiniLab" width="1280" height="772" loading="lazy"></div>'
    feats = [("📝", c.t("Éditeur de scripts", "Script editor"), c.t("Coloration, indentation, complétion, sections, recherche, plusieurs fichiers.", "Highlighting, indentation, completion, sections, search, multiple files.")),
             ("🧮", c.t("Calcul numérique", "Numerical computing"), c.t("Matrices, algèbre linéaire, statistiques, intégrales, interpolation, cellules, structures.", "Matrices, linear algebra, statistics, integrals, interpolation, cells, structs.")),
             ("📊", c.t("Graphiques", "Plots"), c.t("plot, surface, histogrammes, sous-figures, légendes, export d'images.", "plot, surface, histograms, subplots, legends, image export.")),
             ("🛡", c.t("Détection d'erreurs", "Error detection"), c.t("Fautes de frappe, parenthèses, fonctions inconnues : MiniLab explique et propose.", "Typos, brackets, unknown functions: MiniLab explains and suggests.")),
             ("🔒", c.t("Privé et hors ligne", "Private and offline"), c.t("Aucune donnée personnelle collectée. Seule la recherche de mises à jour contacte GitHub ; le mode fantôme coupe tout contact avec Internet.", "No personal data collected. Only the update check contacts GitHub; ghost mode cuts all Internet contact.")),
             ("🗂", c.t("Tables et dates", "Tables and dates"), c.t("table, sortrows, summary, readtable, datenum, datestr : travaillez sur des données réelles.", "table, sortrows, summary, readtable, datenum, datestr: work on real data.")),
             ("🎨", c.t("Interface repensée", "Redesigned interface"), c.t("Icônes plus claires, barre d'état, erreurs discrètes pendant la frappe, recherche dans les paramètres.", "Clearer icons, status bar, calm errors while typing, settings search.")),
             ("🔁", c.t("Mises à jour signées", "Signed updates"), c.t("Chaque mise à jour est vérifiée avant installation et ne peut pas être falsifiée.", "Every update is verified before installation and cannot be forged.")),
             ("🌐", c.t("Français et anglais", "French and English"), c.t("La langue suit celle de votre système, modifiable à tout moment.", "The language follows your system's, changeable at any time.")),
             ("⚡", c.t("Simple à installer", "Easy to install"), c.t("Un installateur, aucune dépendance à installer vous-même, mises à jour intégrées.", "One installer, nothing to install yourself, built-in updates."))]
    featg = "".join(f'<article class="feat"><h3>{t}</h3><p>{d}</p></article>' for i, t, d in feats)
    Y, N, M = '<span class="yes">✔</span>', '<span class="no">✘</span>', '<span class="mid">≈</span>'
    rows = [(c.t("Prix", "Price"), c.t("Gratuit", "Free"), c.t("Payant (licence)", "Paid (licence)"), c.t("Gratuit", "Free")),
            (c.t("Fonctionne hors ligne", "Works offline"), Y, Y, Y),
            (c.t("Exécute des fichiers .m", "Runs .m files"), c.t(f"{Y} usages courants", f"{Y} everyday use"), Y, c.t(f"{Y} très large", f"{Y} very broad")),
            (c.t("Compatibilité Matlab complète", "Full Matlab compatibility"), N, Y, M),
            (c.t("Simulink et boîtes à outils", "Simulink and toolboxes"), N, Y, c.t(f"{M} paquets", f"{M} packages")),
            (c.t("Débogueur intégré", "Built-in debugger"), Y, Y, Y),
            (c.t("Exercices corrigés intégrés", "Built-in graded exercises"), c.t(f"{Y} {D['exercises']}", f"{Y} {D['exercises']}"), N, N),
            (c.t("Documentation et erreurs en français", "Docs and errors in French"), Y, M, M),
            (c.t("Installation", "Installation"), c.t(f"{Y} simple et rapide", f"{Y} simple and quick"), c.t(f"{N} volumineuse", f"{N} large"), M),
            (c.t("Aucune donnée personnelle collectée", "No personal data collected"), Y, M, Y)]
    tbl = "".join(f'<tr><th scope="row">{a}</th><td class="us">{b}</td><td>{m}</td><td>{o}</td></tr>' for a, b, m, o in rows)
    faq = faq_items(c)
    faq_ld = ',{"@type":"FAQPage","mainEntity":[%s]}' % ",".join(json.dumps({"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}, ensure_ascii=False) for q, a in faq)
    title = c.t("MiniLab – alternative gratuite à Matlab : exécutez vos fichiers .m sur PC", "MiniLab – free Matlab alternative: run your .m files on your PC")
    desc = c.t("MiniLab est un logiciel gratuit, hors ligne, qui exécute des programmes écrits avec la syntaxe Matlab (.m) : éditeur, débogueur, exercices, graphiques, documentation intégrée. Pour Windows et Linux.",
               "MiniLab is a free, offline application that runs programs written in Matlab syntax (.m): editor, debugger, exercises, plots, built-in documentation. For Windows and Linux.")
    kw = c.t("alternative gratuite à Matlab, logiciel gratuit fichiers .m, compatible syntaxe Matlab, télécharger MiniLab, calcul numérique gratuit, éditeur .m", "free Matlab alternative, free .m file software, Matlab syntax compatible, download MiniLab, free numerical computing, .m editor")
    aud = [("🎓", c.t("Étudiants", "Students"), c.t("Faites vos travaux pratiques chez vous, sans licence, avec des erreurs expliquées en clair.", "Do your lab work at home, without a licence, with errors explained clearly.")),
           ("👩‍🏫", c.t("Enseignants", "Teachers"), c.t("Distribuez un outil gratuit à toute la classe, hors ligne, avec exercices corrigés.", "Give the whole class a free, offline tool with graded exercises.")),
           ("🧑‍🔬", c.t("Autodidactes", "Self-learners"), c.t("Découvrez le calcul numérique à votre rythme : guides, exemples, exercices.", "Discover numerical computing at your own pace: guides, examples, exercises.")),
           ("🧰", c.t("Ingénieurs", "Engineers"), c.t("Ouvrez et lancez un script .m rapidement, sur n'importe quel PC.", "Open and run a .m script quickly on any PC."))]
    audg = "".join(f'<dt>{t}</dt><dd>{d}</dd>' for i, t, d in aud)
    faqh = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in faq)
    return head(c, title, desc, faq_ld, kw) + top(c) + f'''
<section class="hero"><div class="wrap"><div>
<p class="souffle">{c.t("Pour tous ceux qui apprennent.", "For everyone who is learning.")}</p>
<h1>{c.t("Le calcul scientifique à la Matlab, gratuit et sans Internet", "Matlab-style scientific computing, free and without the Internet")}</h1>
<p class="lead">{c.t("MiniLab exécute vos programmes écrits en syntaxe Matlab (.m) : éditeur, débogueur, console, variables, graphiques et une documentation qui explique chaque fonction. Sans compte, sans abonnement, sans connexion.", "MiniLab runs programs written in Matlab syntax (.m): editor, debugger, console, workspace, plots and documentation that explains every function. No account, no subscription, no connection.")}</p>
<p class="buttons"><a class="btn primary" href="{c.link("dl")}?auto=1">{c.t("Télécharger gratuitement", "Download for free")}</a><a class="btn ghost" href="#visite">{c.t("Voir en images", "See screenshots")}</a></p>
<p class="badges">{c.t("Version", "Version")} {VERSION} · Windows 10/11 · Linux. {c.t("Hors ligne, sans compte.", "Offline, no account.")}</p></div>
<figure class="print"><img class="shotf" src="{c.asset("img/capture-editeur.png")}" alt="{c.t("Capture de MiniLab : éditeur de script, fenêtre de commande et graphique", "MiniLab screenshot: script editor, command window and plot")}" width="1280" height="772">
<span class="note-p np1"><svg viewBox="0 0 54 38" aria-hidden="true"><path d="M8 34 C10 18 24 10 46 6 M36 3 L46 6 L40 16"/></svg>{c.t("la console explique chaque erreur, en français", "the console explains every error")}</span>
<span class="note-p np2"><svg viewBox="0 0 54 38" aria-hidden="true"><path d="M46 4 C44 20 30 30 9 32 M17 24 L8 32 L19 37"/></svg>{c.t("vos courbes, tracées par votre code", "your curves, drawn by your code")}</span>
<span class="note-p np3"><svg viewBox="0 0 54 38" aria-hidden="true"><path d="M8 34 C10 18 24 10 46 6 M36 3 L46 6 L40 16"/></svg>{c.t("et tout ça sans connexion", "and all of it offline")}</span></figure></div>
<svg class="trace" viewBox="0 0 1200 72" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false"><line class="axe" x1="0" y1="32" x2="1200" y2="32"/><path class="courbe" pathLength="1" d="M0.0 32.0 L7.5 29.9 L15.0 27.8 L22.5 25.8 L30.0 23.8 L37.5 22.0 L45.0 20.3 L52.5 18.8 L60.0 17.4 L67.5 16.3 L75.0 15.4 L82.5 14.7 L90.0 14.2 L97.5 14.0 L105.0 14.1 L112.5 14.3 L120.0 14.9 L127.5 15.7 L135.0 16.7 L142.5 17.9 L150.0 19.3 L157.5 20.9 L165.0 22.6 L172.5 24.5 L180.0 26.4 L187.5 28.5 L195.0 30.6 L202.5 32.7 L210.0 34.8 L217.5 36.9 L225.0 38.9 L232.5 40.8 L240.0 42.6 L247.5 44.2 L255.0 45.7 L262.5 47.0 L270.0 48.0 L277.5 48.9 L285.0 49.5 L292.5 49.9 L300.0 50.0 L307.5 49.9 L315.0 49.5 L322.5 48.9 L330.0 48.0 L337.5 47.0 L345.0 45.7 L352.5 44.2 L360.0 42.6 L367.5 40.8 L375.0 38.9 L382.5 36.9 L390.0 34.8 L397.5 32.7 L405.0 30.6 L412.5 28.5 L420.0 26.4 L427.5 24.5 L435.0 22.6 L442.5 20.9 L450.0 19.3 L457.5 17.9 L465.0 16.7 L472.5 15.7 L480.0 14.9 L487.5 14.3 L495.0 14.1 L502.5 14.0 L510.0 14.2 L517.5 14.7 L525.0 15.4 L532.5 16.3 L540.0 17.4 L547.5 18.8 L555.0 20.3 L562.5 22.0 L570.0 23.8 L577.5 25.8 L585.0 27.8 L592.5 29.9 L600.0 32.0 L607.5 34.1 L615.0 36.2 L622.5 38.2 L630.0 40.2 L637.5 42.0 L645.0 43.7 L652.5 45.2 L660.0 46.6 L667.5 47.7 L675.0 48.6 L682.5 49.3 L690.0 49.8 L697.5 50.0 L705.0 49.9 L712.5 49.7 L720.0 49.1 L727.5 48.3 L735.0 47.3 L742.5 46.1 L750.0 44.7 L757.5 43.1 L765.0 41.4 L772.5 39.5 L780.0 37.6 L787.5 35.5 L795.0 33.4 L802.5 31.3 L810.0 29.2 L817.5 27.1 L825.0 25.1 L832.5 23.2 L840.0 21.4 L847.5 19.8 L855.0 18.3 L862.5 17.0 L870.0 16.0 L877.5 15.1 L885.0 14.5 L892.5 14.1 L900.0 14.0 L907.5 14.1 L915.0 14.5 L922.5 15.1 L930.0 16.0 L937.5 17.0 L945.0 18.3 L952.5 19.8 L960.0 21.4 L967.5 23.2 L975.0 25.1 L982.5 27.1 L990.0 29.2 L997.5 31.3 L1005.0 33.4 L1012.5 35.5 L1020.0 37.6 L1027.5 39.5 L1035.0 41.4 L1042.5 43.1 L1050.0 44.7 L1057.5 46.1 L1065.0 47.3 L1072.5 48.3 L1080.0 49.1 L1087.5 49.7 L1095.0 49.9 L1102.5 50.0 L1110.0 49.8 L1117.5 49.3 L1125.0 48.6 L1132.5 47.7 L1140.0 46.6 L1147.5 45.2 L1155.0 43.7 L1162.5 42.0 L1170.0 40.2 L1177.5 38.2 L1185.0 36.2 L1192.5 34.1 L1200.0 32.0"/><circle cx="30" cy="23.8" r="4.5" style="--i:0"/><circle cx="105" cy="14.1" r="4.5" style="--i:1"/><circle cx="180" cy="26.4" r="4.5" style="--i:2"/><circle cx="255" cy="45.7" r="4.5" style="--i:3"/><circle cx="330" cy="48.0" r="4.5" style="--i:4"/><circle cx="405" cy="30.6" r="4.5" style="--i:5"/><circle cx="480" cy="14.9" r="4.5" style="--i:6"/><circle cx="555" cy="20.3" r="4.5" style="--i:7"/><circle cx="630" cy="40.2" r="4.5" style="--i:8"/><circle cx="705" cy="49.9" r="4.5" style="--i:9"/><circle cx="780" cy="37.6" r="4.5" style="--i:10"/><circle cx="855" cy="18.3" r="4.5" style="--i:11"/><circle cx="930" cy="16.0" r="4.5" style="--i:12"/><circle cx="1005" cy="33.4" r="4.5" style="--i:13"/><circle cx="1080" cy="49.1" r="4.5" style="--i:14"/><circle cx="1155" cy="43.7" r="4.5" style="--i:15"/><text x="440" y="60">plot(x, sin(x))</text></svg></section>
<section class="stats"><div class="wrap"><div class="stat"><b>{NFUNC}</b><span>{c.t("fonctions documentées", "documented functions")}</span></div><div class="stat"><b>{D["exercises"]}</b><span>{c.t("exercices corrigés", "graded exercises")}</span></div><div class="stat"><b>0</b><span>{c.t("donnée personnelle collectée", "personal data collected")}</span></div><div class="stat"><b>FR · EN</b><span>{c.t("interface bilingue", "bilingual interface")}</span></div></div></section>
<section class="why"><div class="wrap"><h2>{c.t("Pourquoi MiniLab existe", "Why MiniLab exists")}</h2><div>
<p>{c.t("Pour apprendre le calcul scientifique, il faut un outil. L'outil habituel coûte cher et dépend souvent d'une bonne connexion. MiniLab existe pour qu'un étudiant puisse travailler chez lui avec un simple ordinateur, sans licence, sans abonnement et sans forfait de données.", "Learning scientific computing takes a tool. The usual one is expensive and often depends on a good connection. MiniLab exists so that a student can work at home on an ordinary computer, with no licence, no subscription and no data plan.")}</p>
<p>{c.t("Tout est pensé pour celui qui débute : une erreur est expliquée en français avec une suggestion, chaque fonction a sa fiche et ses exemples, et les exercices se corrigent tout seuls. Ce qui est à vous reste chez vous : aucun compte, aucun envoi, aucune publicité.", "Everything is made for the beginner: an error is explained in plain words with a suggestion, every function has its page and examples, and exercises grade themselves. What is yours stays with you: no account, nothing sent, no ads.")}</p>
<p class="marge">{c.t("Projet indépendant, ouvert à tous.", "An independent project, open to everyone.")}</p></div></div></section>
<section id="visite"><div class="wrap"><div class="sec-head"><h2>{c.t("Une visite en cinq écrans", "A tour in five screens")}</h2><p>{c.t("Captures réelles de MiniLab " + VERSION + ".", "Real screenshots of MiniLab " + VERSION + ".")}</p></div>{tour}</div></section>
<section class="alt"><div class="wrap"><div class="sec-head"><h2>{c.t("Tout ce qu'il faut pour programmer et comprendre", "Everything you need to program and understand")}</h2></div><div class="grid">{featg}</div></div></section>
<section><div class="wrap"><div class="sec-head"><h2>{c.t("Pour qui ?", "Who is it for?")}</h2></div><dl class="who">{audg}</dl></div></section>
<section class="alt" id="comparaison"><div class="wrap"><div class="sec-head"><h2>{c.t("MiniLab, Matlab ou Octave ?", "MiniLab, Matlab or Octave?")}</h2><p>{c.t("Ce que MiniLab fait, et ce qu'il ne fait pas.", "What MiniLab does, and what it does not.")}</p></div>
<div class="tablewrap"><table class="cmp"><thead><tr><th></th><th class="us">MiniLab</th><th>Matlab</th><th>GNU Octave</th></tr></thead><tbody>{tbl}</tbody></table></div>
<div class="note"><b>{c.t("Vous cherchez à télécharger Matlab gratuitement ?", "Looking to download Matlab for free?")}</b><p>{c.t("Matlab est un logiciel commercial : il n'existe pas de version gratuite légale, et les copies piratées exposent à des virus et à des poursuites. MiniLab est une alternative gratuite et légale pour exécuter des .m, apprendre et faire des travaux pratiques. Pour une compatibilité très large, GNU Octave est aussi une excellente solution libre.", "Matlab is commercial software: there is no legal free version, and pirated copies expose you to malware and legal risk. MiniLab is a free, legal alternative to run .m files, learn and do lab work. For very broad compatibility, GNU Octave is also an excellent free option.")}</p></div></div></section>
<section id="faq"><div class="wrap narrow"><div class="sec-head"><h2>{c.t("Questions fréquentes", "Frequently asked questions")}</h2></div>{faqh}</div></section>
<section class="cta-band"><div class="wrap"><div class="etiquette"><h2>{c.t("Prêt à essayer ?", "Ready to try it?")}</h2><p>{c.t("Gratuit, sans inscription, fonctionne hors ligne.", "Free, no sign-up, works offline.")}</p><p class="buttons"><a class="btn primary" href="{c.link("dl")}?auto=1">{c.t("Télécharger MiniLab", "Download MiniLab")}</a><a class="btn ghost" href="{c.link("learn")}">{c.t("Premiers pas", "First steps")}</a></p></div></div></section>''' + foot(c)


def download(c):
    t = c.t
    body = head(c, t("Télécharger MiniLab – gratuit pour Windows et Linux", "Download MiniLab – free for Windows and Linux"),
                t("Téléchargez MiniLab gratuitement : installateur Windows, paquet .deb et archive .tar.gz pour Linux, avec empreintes SHA-256 et guide d'installation.", "Download MiniLab for free: Windows installer, .deb package and .tar.gz archive for Linux, with SHA-256 fingerprints and an installation guide.")) + top(c)
    body += pagehead(c, t("Télécharger MiniLab", "Download MiniLab"), t(f"Version {VERSION} · gratuit, sans inscription.", f"Version {VERSION} · free, no sign-up."), [t("Télécharger", "Download")])
    body += f'<article class="doc"><div class="wrap narrow">{dl_cards(c)}'
    body += f'''<h2>{t("Installer sous Windows", "Install on Windows")}</h2><ol class="steps">
<li><b>{t("Téléchargez l'installateur", "Download the installer")}</b>{t("Cliquez sur le bouton Windows ci-dessus.", "Click the Windows button above.")}</li>
<li><b>{t("Lancez-le", "Run it")}</b>{t("Double-cliquez sur le fichier .exe. Aucun droit d'administrateur n'est nécessaire.", "Double-click the .exe file. No administrator rights are needed.")}</li>
<li><b>{t("Choisissez les options", "Choose the options")}</b>{t("Vous pouvez associer les fichiers .m à MiniLab : un double-clic sur un .m l'ouvrira, avec leur propre icône.", "You can associate .m files with MiniLab: double-clicking a .m will open it, with its own icon.")}</li>
<li><b>{t("Ouvrez MiniLab", "Open MiniLab")}</b>{t("Depuis le menu Démarrer ou le raccourci du bureau. La première ouverture affiche une page de bienvenue.", "From the Start menu or the desktop shortcut. The first launch shows a welcome page.")}</li></ol>
<div class="note warn"><b>{t("Windows affiche un avertissement ?", "Windows shows a warning?")}</b><p>{t("MiniLab est un logiciel jeune et indépendant, sans certificat commercial payant : Windows SmartScreen peut demander confirmation. Cliquez sur « Informations complémentaires » puis « Exécuter quand même ». Vérifiez d'abord l'empreinte SHA-256 si vous voulez être certain du fichier.", "MiniLab is young, independent software without a paid commercial certificate, so Windows SmartScreen may ask for confirmation. Click “More info” then “Run anyway”. Check the SHA-256 fingerprint first if you want to be certain about the file.")}</p></div>
<h2>{t("Installer sous Linux", "Install on Linux")}</h2>
<p>{t("Paquet .deb (Debian, Ubuntu, Mint) :", ".deb package (Debian, Ubuntu, Mint):")}</p><pre class="code">sudo apt install ./minilab.deb</pre>
<p>{t("Archive .tar.gz (Fedora, Arch, openSUSE… : tout est inclus) :", ".tar.gz archive (Fedora, Arch, openSUSE…: everything included):")}</p><pre class="code">tar xzf minilab.tar.gz\nsh MiniLab-*/installer.sh</pre>
<h2>{t("Vérifier le fichier", "Verify the file")}</h2><p>{t("Chaque installateur est publié avec son empreinte SHA-256. Calculez celle de votre fichier dans le navigateur (rien n'est envoyé) et comparez :", "Every installer is published with its SHA-256 fingerprint. Compute your file's in the browser (nothing is uploaded) and compare:")} <a href="{c.asset("verifier.html")}{"?lang=en" if c.L == "en" else ""}">{t("vérificateur d'empreinte", "fingerprint checker")}</a>.</p>
<pre class="code"># Windows (PowerShell)\nGet-FileHash .\\MiniLab-Setup.exe -Algorithm SHA256\n# Linux\nsha256sum minilab.deb</pre>
<h2>{t("Configuration requise", "System requirements")}</h2><ul class="checks"><li>{t("Windows 10 ou 11, ou Linux récent", "Windows 10 or 11, or a recent Linux")}</li><li>{t("Navigateur Edge ou Chrome (déjà présent sur Windows)", "Edge or Chrome browser (already on Windows)")}</li><li>{t("Environ 300 Mo d'espace disque, 2 Go de mémoire", "About 300 MB of disk space, 2 GB of memory")}</li><li>{t("Aucune connexion Internet requise", "No Internet connection required")}</li></ul>
<h2>{t("Mises à jour", "Updates")}</h2><p>{t("MiniLab vérifie les mises à jour au démarrage et propose de les installer. Chaque mise à jour est signée numériquement : un fichier modifié est refusé. Le mode fantôme (Paramètres > Confidentialité) désactive toute vérification.", "MiniLab checks for updates at start-up and offers to install them. Each update is digitally signed: a modified file is refused. Ghost mode (Settings > Privacy) disables any check.")} <a href="{c.link("sec")}">{t("En savoir plus", "Learn more")}</a>.</p>
<h2>{t("Désinstaller", "Uninstall")}</h2><p>{t("Windows : Paramètres > Applications > MiniLab > Désinstaller. Linux : sudo apt remove minilab. Vos fichiers .m ne sont jamais supprimés.", "Windows: Settings > Apps > MiniLab > Uninstall. Linux: sudo apt remove minilab. Your .m files are never deleted.")}</p></div></article>'''
    write(c, body + foot(c), "0.9")


LEARN = [("fr", "en")]


def learn(c):
    t = c.t
    code = lambda s: f'<pre class="code">{esc(s)}</pre>'
    out = lambda s: f'<pre class="out">{esc(s)}</pre>'
    body = head(c, t("Apprendre MiniLab : exécuter un fichier .m sans Matlab", "Learn MiniLab: run a .m file without Matlab"),
                t("Premiers pas avec MiniLab : créer et exécuter un script .m, utiliser la fenêtre de commande, tracer un graphique et déboguer, sans Matlab.", "First steps with MiniLab: create and run a .m script, use the command window, draw a plot and debug, without Matlab.")) + top(c)
    body += pagehead(c, t("Premiers pas", "First steps"), t("De l'installation à votre premier graphique, en dix minutes.", "From installation to your first plot, in ten minutes."), [t("Apprendre", "Learn")])
    body += f'<article class="doc"><div class="wrap narrow"><h2>{t("1. La fenêtre de commande", "1. The command window")}</h2><p>{t("Tapez une opération et validez : le résultat s'affiche. Une variable créée reste disponible dans l'espace de variables.", "Type an operation and press Enter: the result appears. A variable you create stays in the workspace.")}</p>'
    body += code("x = 3 + 4\ny = x^2") + out("x =\n     7\n\ny =\n    49")
    body += f'<p>{t("Ajoutez un point-virgule pour cacher l'affichage :", "Add a semicolon to hide the display:")}</p>' + code("z = x * y;")
    body += f'<h2>{t("2. Votre premier script .m", "2. Your first .m script")}</h2><p>{t("Ouvrez l'éditeur, écrivez le programme suivant, enregistrez-le (par exemple carres.m) puis appuyez sur Exécuter.", "Open the editor, write the following program, save it (for example squares.m) then press Run.")}</p>'
    body += code("n = 5;\nfor k = 1:n\n    fprintf('%d au carré = %d\\n', k, k^2);\nend") + out("1 au carré = 1\n2 au carré = 4\n3 au carré = 9\n4 au carré = 16\n5 au carré = 25")
    body += f'<div class="note"><b>{t("Ouvrir un fichier .m existant", "Opening an existing .m file")}</b><p>{t("Double-cliquez dessus (si l'association a été choisie à l'installation), glissez-le dans la fenêtre de MiniLab ou utilisez Fichier > Ouvrir. Un réglage permet de choisir entre la même fenêtre ou une nouvelle fenêtre.", "Double-click it (if the association was chosen at install), drag it into the MiniLab window or use File > Open. A setting lets you choose between the same window or a new window.")}</p></div>'
    body += f'<h2>{t("3. Une fonction à vous", "3. Your own function")}</h2><p>{t("Une fonction se définit avec function. Enregistrez-la sous le nom de la fonction (maximum.m), puis appelez-la depuis la console.", "A function is defined with function. Save it under the function's name (maximum.m), then call it from the console.")}</p>'
    body += code("function m = maximum(a, b)\n    if a > b\n        m = a;\n    else\n        m = b;\n    end\nend") + code("maximum(3, 8)") + out("ans =\n     8")
    body += f'<h2>{t("4. Un graphique", "4. A plot")}</h2>' + code("x = linspace(0, 2*pi, 100);\nplot(x, sin(x));\ntitle('Sinus'); xlabel('x'); grid on")
    body += f'<img class="shot" src="{c.asset("img/capture-editeur.png")}" alt="{t("Éditeur, console et graphique", "Editor, console and plot")}" width="1280" height="772" loading="lazy">'
    body += f'<h2>{t("5. Déboguer", "5. Debugging")}</h2><p>{t("Cliquez sur le numéro d'une ligne pour poser un point d'arrêt, puis lancez le programme depuis l'onglet Déboguer : il s'arrête à cette ligne. Avancez pas à pas et regardez les variables locales.", "Click a line number to set a breakpoint, then run the program from the Debug tab: it stops on that line. Step through and watch the local variables.")}</p>'
    body += f'<h2>{t("6. Pour aller plus loin", "6. Going further")}</h2><ul class="checks"><li>{t("Faites les ", "Do the ")}{D["exercises"]} {t("exercices de l'onglet Exercices", "exercises in the Exercises tab")}</li><li>{t("Consultez la ", "Browse the ")}<a href="{c.link("doc")}">{t("documentation des fonctions", "function documentation")}</a></li><li>{t("Tapez help nom dans la console pour une aide rapide", "Type help name in the console for quick help")}</li><li>{t("Importez vos données CSV avec l'onglet Données", "Import your CSV data with the Data tab")}</li></ul>'
    body += f'<p class="center"><a class="btn primary" href="{c.link("dl")}">⬇ {t("Télécharger MiniLab", "Download MiniLab")}</a></p></div></article>'
    write(c, body + foot(c), "0.8")


def news(c):
    t = c.t
    lab = {"nouveau": ("n", t("Nouveau", "New")), "amélioré": ("i", t("Amélioré", "Improved")), "corrigé": ("c", t("Corrigé", "Fixed"))}
    body = head(c, t("Nouveautés de MiniLab – historique des versions", "What's new in MiniLab – version history"), t("Toutes les nouveautés, améliorations et corrections de chaque version de MiniLab.", "All new features, improvements and fixes in every MiniLab version.")) + top(c)
    body += pagehead(c, t("Nouveautés", "What's new"), t("L'historique des versions récentes.", "The recent version history."), [t("Nouveautés", "What's new")])
    body += '<article class="doc"><div class="wrap narrow"><div class="timeline">'
    for r in REL:
        li = ""
        for it in r["items"]:
            k, name = lab.get(it["kind"], lab["amélioré"])
            ti, tx = it["fr" if c.L == "fr" else "en"]
            li += f'<li><span class="k {k}">{name}</span>{"<b>" + esc(ti) + "</b> — " if ti else ""}{esc(tx)}</li>'
        body += f'<div class="rel" id="v{r["version"]}"><h2>MiniLab {r["version"]}</h2><div class="d">{r["date"]} · {esc(r["notes"] if c.L == "fr" else r["notes_en"])}</div><ul>{li}</ul></div>'
    body += '</div></div></article>'
    write(c, body + foot(c), "0.7")


def security(c):
    t = c.t
    body = head(c, t("Sécurité et vie privée – MiniLab", "Security and privacy – MiniLab"), t("MiniLab n'envoie aucune donnée, vérifie la signature de chaque mise à jour et publie l'empreinte SHA-256 de ses installateurs.", "MiniLab sends no data, verifies the signature of every update and publishes its installers' SHA-256 fingerprints.")) + top(c)
    body += pagehead(c, t("Sécurité et vie privée", "Security and privacy"), t("Votre travail reste chez vous.", "Your work stays with you."), [t("Sécurité", "Security")])
    body += f'''<article class="doc"><div class="wrap narrow"><h2>{t("Vie privée", "Privacy")}</h2><ul class="checks"><li>{t("Aucune télémétrie, aucun compte, aucun envoi de vos programmes ou fichiers.", "No telemetry, no account, nothing sent from your programs or files.")}</li><li>{t("Seule connexion possible : la recherche de mises à jour.", "The only possible connection: checking for updates.")}</li><li>{t("Le rapport d'erreur est un texte anonyme que vous copiez vous-même, sans fichier ni code.", "The error report is an anonymous text you copy yourself, with no file or code.")}</li></ul>
<h2>{t("Mode fantôme", "Ghost mode")}</h2><p>{t("Un interrupteur dans Paramètres > Confidentialité coupe tout contact avec Internet, même si vous êtes connecté. MiniLab devient strictement local.", "A switch in Settings > Privacy cuts all Internet contact, even when you are online. MiniLab becomes strictly local.")}</p>
<h2>{t("Mises à jour signées", "Signed updates")}</h2><ol class="steps"><li><b>{t("Adresse officielle", "Official address")}</b>{t("MiniLab ne télécharge que depuis le dépôt officiel.", "MiniLab only downloads from the official repository.")}</li><li><b>{t("Signature de l'auteur", "Author's signature")}</b>{t("Le manifeste est signé avec une clé Ed25519 ; la clé publique est intégrée à MiniLab. Sans la clé privée de l'auteur, aucune mise à jour ne peut être acceptée.", "The manifest is signed with an Ed25519 key; the public key is built into MiniLab. Without the author's private key, no update can be accepted.")}</li><li><b>{t("Empreintes des fichiers", "File fingerprints")}</b>{t("Chaque fichier de l'archive est comparé à une liste d'empreintes SHA-256. Une différence : rien n'est installé.", "Every file in the archive is compared to a SHA-256 fingerprint list. Any difference: nothing is installed.")}</li><li><b>{t("Liste blanche", "Allow-list")}</b>{t("Seuls les fichiers de l'application (programme et interface) peuvent être remplacés.", "Only application files (program and interface) can be replaced.")}</li></ol>
<h2>{t("Vérifier un téléchargement", "Verify a download")}</h2><p>{t("Comparez l'empreinte SHA-256 publiée sur la page Télécharger avec celle de votre fichier :", "Compare the SHA-256 fingerprint published on the Download page with your file's:")} <a href="{c.asset("verifier.html")}{"?lang=en" if c.L == "en" else ""}">{t("vérificateur d'empreinte (local, rien n'est envoyé)", "fingerprint checker (local, nothing uploaded)")}</a>.</p>
<h2>{t("Code ouvert à l'inspection", "Open to inspection")}</h2><p>{t("Le dépôt GitHub contient le code des mises à jour et les outils de vérification.", "The GitHub repository contains the update code and verification tools.")} <a href="https://github.com/{REPO}">github.com/{REPO}</a></p>
<h2>{t("Signaler une faille", "Report a vulnerability")}</h2><p>{t("Ouvrez une discussion sur GitHub ou écrivez à l'auteur via le dépôt.", "Open an issue on GitHub or contact the author through the repository.")}</p></div></article>'''
    write(c, body + foot(c), "0.6")


def docs_index(c):
    t = c.t
    body = head(c, t(f"Documentation de {NFUNC} fonctions Matlab dans MiniLab", f"Documentation of {NFUNC} Matlab functions in MiniLab"), t(f"Liste des {NFUNC} fonctions de MiniLab avec leur syntaxe, des exemples et leur résultat.", f"List of the {NFUNC} MiniLab functions with syntax, examples and output.")) + top(c)
    body += pagehead(c, "Documentation", t(f"{NFUNC} fonctions, chacune avec ses formes d'appel, un exemple et son résultat réel.", f"{NFUNC} functions, each with its calling forms, an example and its real output."), ["Documentation"])
    body += f'<article class="doc"><div class="wrap"><input class="search" id="fsearch" type="search" placeholder="{t("Rechercher une fonction…", "Search a function…")}" aria-label="{t("Rechercher", "Search")}"><p class="muted small" id="fcount"></p>'
    for cid, fr, en in CATS:
        names = [n for n, f in FUNCS.items() if f["cat"] == cid]
        if not names: continue
        body += f'<h2 class="cat">{t(fr, en)} <small class="muted">({len(names)})</small></h2><div class="fn-grid">' + "".join(
            f'<a href="{slug(n)}.html" data-n="{esc(n.lower())} {esc(FUNCS[n][c.L].lower())}">{esc(n)}</a>' for n in names) + "</div>"
    body += "</div></article>"
    write(c, body + foot(c), "0.8")
    for n, f in FUNCS.items():
        fn_page(Ctx(c.L, "doc"), n, f)


def fn_page(c, n, f):
    t = c.t; L = c.L; i = 0 if L == "fr" else 1
    desc = f[L]
    cat = next((t(a, b) for cid, a, b in CATS if cid == f["cat"]), "")
    body = head(c, f"{n} – {t('fonction Matlab dans MiniLab', 'Matlab function in MiniLab')}", f"{n} : {desc}")
    body = body.replace('<link rel="canonical" href="{{URL}}/' + c.dir + '">', '<link rel="canonical" href="{{URL}}/' + c.dir + slug(n) + '.html">')
    body = re.sub(r'<link rel="alternate" hreflang="(fr|en)" href="([^"]*)">', lambda m: f'<link rel="alternate" hreflang="{m.group(1)}" href="{m.group(2)}{slug(n)}.html">', body)
    body += top(c) + pagehead(c, f'<code>{esc(n)}</code>', esc(desc), [f'<a href="./">Documentation</a>', esc(cat)])
    body += '<article class="doc"><div class="wrap narrow">'
    if f.get("but"): body += f'<p style="font-size:18px">{esc(f["but"][i])}</p>'
    body += f'<h2>{t("Syntaxe", "Syntax")}</h2>' + "".join(f'<div class="sig"><code>{esc(s)}</code></div>' for s in f["syntax"])
    if f.get("formes"):
        body += f'<h2>{t("Formes d'appel", "Ways to call it")}</h2><ul>' + "".join(f'<li><code>{esc(a)}</code> — {esc(b if L == "fr" else e)}</li>' for a, b, e in f["formes"]) + "</ul>"
    if f.get("inputs"): body += f'<h2>{t("Arguments", "Inputs")}</h2><p>{esc(f["inputs"][i])}</p>'
    if f.get("outputs"): body += f'<h2>{t("Résultat", "Output")}</h2><p>{esc(f["outputs"][i])}</p>'
    if f["example"]:
        body += f'<h2>{t("Exemple", "Example")}</h2><pre class="code">{esc(f["example"])}</pre>'
        if f["out"]: body += f'<pre class="out">{esc(f["out"])}</pre>'
    if f.get("pas"):
        body += f'<h2>{t("Pas à pas", "Step by step")}</h2><ul>' + "".join(f'<li><code>{esc(a)}</code> — {esc(b if L == "fr" else e)}</li>' for a, b, e in f["pas"]) + "</ul>"
    pit = [(p[0 if L == "fr" else 1], p[2 if L == "fr" else 3]) for p in f.get("erreurs", [])] if f.get("erreurs") else []
    if pit:
        body += f'<h2>{t("Erreurs fréquentes", "Common mistakes")}</h2><ul>' + "".join(f"<li><b>{esc(a)}</b> {esc(b)}</li>" for a, b in pit) + "</ul>"
    elif f.get("pitfalls"): body += f'<h2>{t("À savoir", "Good to know")}</h2><p>{esc(f["pitfalls"][i])}</p>'
    if f["see"]:
        body += f'<h2>{t("Voir aussi", "See also")}</h2><div class="chips">' + "".join(f'<a href="{slug(s)}.html">{esc(s)}</a>' for s in f["see"] if s in FUNCS) + "</div>"
    body += f'<p style="margin-top:30px"><a class="btn primary" href="{c.link("dl")}">⬇ {t("Essayer dans MiniLab", "Try it in MiniLab")}</a></p></div></article>'
    path = os.path.join(OUT, c.dir, slug(n) + ".html")
    open(path, "w", encoding="utf-8").write(body + foot(c))
    pages.append((c.dir + slug(n) + ".html", "0.4", None, None))


def not_found():
    c = Ctx("fr", "home")
    body = head(c, "Page introuvable – MiniLab", "Cette page n'existe pas.", noindex=True).replace("{{URL}}/", "{{URL}}/")
    page = body + top(c) + f'<section class="pagehead"><div class="wrap"><h1>404</h1><p>Page introuvable · Page not found</p></div></section><div class="wrap narrow" style="padding:50px 22px"><p><a class="btn primary" href="{c.link("home")}">MiniLab</a></p></div>' + foot(c)
    page = re.sub(r'(href|src)="(?!https?:|#|\{\{)(?:\.\./)*', r'\1="{{URL}}/', page)  # la 404 est servie depuis n'importe quel dossier
    open(os.path.join(OUT, "404.html"), "w", encoding="utf-8").write(page)


if os.path.isdir(OUT): shutil.rmtree(OUT)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns("donnees.json", "index.html", "en", "sitemap.xml"))
for L in ("fr", "en"):
    write_ctx = lambda k: Ctx(L, k)
    c = write_ctx("home"); write(c, home(c), "1.0")
    download(write_ctx("dl")); learn(write_ctx("learn")); news(write_ctx("news")); security(write_ctx("sec")); docs_index(write_ctx("doc"))
not_found()
sm = ['<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for url, prio, key, sub in sorted(pages):
    sm.append(f"<url><loc>{{{{URL}}}}/{url}</loc>{f"<lastmod>{LASTMOD}</lastmod>" if LASTMOD else ""}<priority>{prio}</priority></url>")
sm.append("</urlset>")
open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))
print("site généré :", len(pages), "pages ->", OUT)
