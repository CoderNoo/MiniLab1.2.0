"""« help », « doc » et « lookfor ». Les textes viennent de fiches.py, dans la langue choisie."""
import difflib
import os
import re
import textwrap

from .fiches import CATEGORIES, FUNCTIONS, LANGUAGE_HELP
from .fonctions import MError, builtin, text_of

# noms de catégories utilisés par MATLAB
ALIASES = {"elfun": "elementaire", "elmat": "creation", "datafun": "statistiques", "matfun": "algebre", "strfun": "texte",
           "graph2d": "graphiques", "graph3d": "graphiques3d", "polyfun": "polynomes", "funfun": "analyse",
           "lang": "programmation", "datatypes": "conversion", "general": "session", "iofun": "fichiers"}
# noms affichés en anglais (les noms français restent acceptés, et inversement)
ENGLISH_KEYS = {"elementaire": "elfun", "arrondi": "rounding", "trigonometrie": "trig", "complexes": "complex",
                "constantes": "constants", "creation": "elmat", "tableaux": "arrays", "recherche": "sorting",
                "statistiques": "datafun", "algebre": "matfun", "polynomes": "polyfun", "analyse": "funfun",
                "logique": "logic", "texte": "strfun", "cellules": "datastruct", "programmation": "lang",
                "fichiers": "iofun", "graphiques": "graph2d", "graphiques3d": "graph3d"}
ALIASES.update({english: key for key, english in ENGLISH_KEYS.items()})
OPERATORS = ("ops", "operators", "operateurs", "lang_keywords", "keywords", "motscles")


def say(it, fr, en):
    return en if getattr(it, "lang", "fr") == "en" else fr


def names_in(category):
    return [n for n, f in FUNCTIONS.items() if f["cat"] == category]


def sheet(it, name, entry):
    lang = "en" if getattr(it, "lang", "fr") == "en" else "fr"
    lines = [f"  {name} — {entry[lang]}", "", "  " + say(it, "Syntaxe", "Syntax") + " :"]
    lines += ["      " + s for s in entry["syntax"]]
    if entry["example"]:
        lines += ["", "  " + say(it, "Exemple", "Example") + " :", "      >> " + entry["example"]]
    if entry.get("see"):
        lines += ["", "  " + say(it, "Voir aussi", "See also") + " : " + ", ".join(entry["see"])]
    if name in FUNCTIONS:
        lines += ["", f"  doc {name}  " + say(it, "ouvre la documentation détaillée.", "opens the detailed documentation.")]
    return "\n".join(lines) + "\n"


def file_help(it, name):
    """Commentaires en tête d'un fichier .m de l'utilisateur (comme dans MATLAB)."""
    path = os.path.join(it.cwd, name if name.endswith(".m") else name + ".m")
    if not re.fullmatch(r"[^\W\d]\w*(\.m)?", name) or not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        lines = f.read(20_000).splitlines()
    if lines and lines[0].lstrip().startswith("function"):
        lines = lines[1:]
    comments = []
    for line in lines:
        line = line.strip()
        if line.startswith("%"):
            comments.append("  " + line.lstrip("%").rstrip())
        elif comments or line:
            break
    if comments:
        return "\n".join(comments) + "\n"
    return say(it, f"  « {name} » ne contient pas de commentaire d'aide (lignes commençant par % en tête du fichier).",
               f"  “{name}” has no help comment (lines starting with % at the top of the file).") + "\n"


def overview(it):
    fr = getattr(it, "lang", "fr") != "en"
    lines = [say(it, "Catégories d'aide (tapez « help catégorie » ou « help nom ») :",
                 "Help topics (type “help topic” or “help name”):"), ""]
    lines += [f"  {key if fr else ENGLISH_KEYS.get(key, key):<16}{a if fr else b}" for key, a, b in CATEGORIES]
    lines += [f"  {'operators':<16}" + say(it, "Opérateurs et mots-clés", "Operators and keywords"), "",
              say(it, "« doc nom » ouvre la documentation, « lookfor mot » cherche une fonction.",
                  "“doc name” opens the documentation, “lookfor word” searches for a function.")]
    return "\n".join(lines) + "\n"


def category_list(it, key):
    fr = getattr(it, "lang", "fr") != "en"
    title = next(a if fr else b for k, a, b in CATEGORIES if k == key)
    lines = [f"  {title}", ""]
    for name in names_in(key):
        summary = FUNCTIONS[name]["fr" if fr else "en"]
        lines.append(f"  {name:<14}{textwrap.shorten(summary, 64, placeholder='…')}")
    return "\n".join(lines) + "\n"


@builtin("help", "help nom", "Aide sur une fonction")
def _help(it, a, n):
    if getattr(it, "exam", False):
        raise MError(say(it, "Mode examen : l\'aide est désactivée.", "Exam mode: help is disabled."))
    if not a:
        it.write(overview(it))
        return
    name = text_of(a[0]).strip()
    key = ALIASES.get(name.lower(), name.lower())
    mine = file_help(it, name)
    if mine is not None:
        it.write(mine)
    elif name in FUNCTIONS:
        it.write(sheet(it, name, FUNCTIONS[name]))
    elif name in LANGUAGE_HELP:
        it.write(sheet(it, name, LANGUAGE_HELP[name]))
    elif key in (k for k, _, _ in CATEGORIES):
        it.write(category_list(it, key))
    elif key in OPERATORS:
        fr = getattr(it, "lang", "fr") != "en"
        it.write("".join(f"  {k:<11}{textwrap.shorten(v['fr' if fr else 'en'], 70, placeholder='…')}\n"
                         for k, v in LANGUAGE_HELP.items()))
    else:
        close = difflib.get_close_matches(name, list(FUNCTIONS) + list(LANGUAGE_HELP), 3)
        it.write(say(it, f"  Aucune aide pour « {name} ».", f"  No help found for “{name}”.")
                 + (say(it, " Voir peut-être : ", " Perhaps: ") + ", ".join(close) if close else "") + "\n")


@builtin("doc", "doc nom")
def _doc(it, a, n):
    if getattr(it, "exam", False):
        raise MError(say(it, "Mode examen : l\'aide est désactivée.", "Exam mode: help is disabled."))
    name = text_of(a[0]).strip() if a else ""
    if name and name not in FUNCTIONS:
        _help(it, a, n)
        return
    if it.on_doc:
        it.on_doc(name)
    elif name:
        it.write(sheet(it, name, FUNCTIONS[name]))
    else:
        it.write(overview(it))


@builtin("lookfor", "lookfor mot")
def _lookfor(it, a, n):
    if getattr(it, "exam", False):
        raise MError(say(it, "Mode examen : l\'aide est désactivée.", "Exam mode: help is disabled."))
    if not a:
        raise MError("lookfor attend un mot à chercher.")
    word = " ".join(text_of(v) for v in a).lower()
    lang = "en" if getattr(it, "lang", "fr") == "en" else "fr"
    found = [(name, f[lang]) for name, f in FUNCTIONS.items() if word in (name + " " + f["fr"] + " " + f["en"]).lower()]
    if not found:
        it.write(say(it, f"  Rien trouvé pour « {word} ».", f"  Nothing found for “{word}”.") + "\n")
    for name, summary in found[:40]:
        it.write(f"  {name:<14}{textwrap.shorten(summary, 64, placeholder='…')}\n")
