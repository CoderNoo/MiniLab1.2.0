"""Conseils d'erreur ciblés : ils s'appuient sur la ligne fautive, les variables existantes et le dossier courant.
Il y a toujours un conseil : si aucune règle ne reconnaît l'erreur, un conseil de secours indique quoi faire."""
import difflib
import os
import re

from .valeurs import Struct, class_of, size_of

SECOURS = ("Relisez la ligne indiquée. Pour isoler le problème, tapez seule l'instruction fautive dans la fenêtre de commande "
           "et affichez les tailles avec size(). Si l'erreur vous paraît anormale, copiez le rapport (Aide) et signalez-la.")


def _sans_textes(ligne):
    return re.sub(r"'[^']*'|\"[^\"]*\"", " ", ligne.split("%", 1)[0])


def _vars_utilisees(source, variables):
    """Variables existantes citées dans la ligne, dans l'ordre d'apparition."""
    vus = []
    for nom in re.findall(r"[A-Za-z_]\w*", _sans_textes(source)):
        if nom in variables and nom not in vus:
            vus.append(nom)
    return vus


def _forme(v):
    r, c = size_of(v)
    return f"{r}x{c}"


def _indice_invalide(m, source, **_):
    brut = m.group(1)
    try:
        val = float(brut.replace(",", "."))
    except ValueError:
        return None
    if val == 0:
        if re.search(r"for\s+\w+\s*=\s*0\b", source):
            return "Votre boucle commence à 0 : MiniLab et Matlab comptent à partir de 1. Écrivez « for k = 1:… »."
        return ("Le premier élément est x(1), pas x(0). Si l'indice est calculé, vérifiez qu'il ne tombe jamais à 0 "
                "(par exemple k-1 quand k vaut 1).")
    if val < 0:
        return "Un indice ne peut pas être négatif. Pour le dernier élément écrivez x(end), pour l'avant-dernier x(end-1)."
    if val != int(val):
        return (f"Un indice doit être un entier, et {brut} n'en est pas un. Si vous le calculez (par exemple n/2), "
                "arrondissez avec round, floor ou ceil.")
    return None


def _limites(m, source, variables, **_):
    k, n = int(m.group(1)), int(m.group(2))
    appels = [v for v in re.findall(r"\b([A-Za-z_]\w*)\s*[({]", _sans_textes(source)) if v in variables]
    nom = next((v for v in appels if n in size_of(variables[v])), appels[0] if appels else None)
    debut = f"« {nom} » mesure {_forme(variables[nom])} ; l'indice demandé est {k}, la limite est {n}. " if nom else \
        f"L'indice demandé est {k}, la limite est {n}. "
    if re.search(r"\bend\s*\+", source):
        return debut + "x(end+1) sert à ajouter un élément en écriture (x(end+1) = v), pas à le lire."
    if k == n + 1:
        return debut + "Cause la plus fréquente : une boucle qui va un cran trop loin. Utilisez 1:numel(x) comme borne."
    return debut + "Vérifiez comment l'indice est calculé, ou bornez-le avec min(k, numel(x))."


def _dimensions(m, source, variables, **_):
    op, r1, c1, r2, c2 = m.group(1), *map(int, m.groups()[1:])
    noms = _vars_utilisees(source, variables)
    def qui(r, c):
        return next((x for x in noms if tuple(size_of(variables[x])) == (r, c)), None)
    a, b = qui(r1, c1), qui(r2, c2)
    desc = f"« {a} » est {r1}x{c1} et « {b} » est {r2}x{c2}. " if a and b and a != b else f"Les tailles sont {r1}x{c1} et {r2}x{c2}. "
    if (r1, c1) == (c2, r2):
        return desc + "Une ligne face à une colonne : transposez l'un des deux avec l'apostrophe (a')."
    if r1 * c1 != r2 * c2 and min(r1 * c1, r2 * c2) > 1:
        return (desc + f"Les longueurs diffèrent ({r1 * c1} contre {r2 * c2} éléments) : vérifiez comment chacun est créé "
                "(linspace, 1:n, taille de la variable d'origine).")
    return desc + "Les tailles doivent être identiques (ou l'un des deux être un nombre seul)."


def _produit(m, **_):
    r1, c1, r2, c2 = map(int, m.groups())
    if (r1, c1) == (r2, c2) and 1 in (r1, c1):
        return ("Deux vecteurs de même forme ne se multiplient pas en matrice. Terme à terme : a .* b. "
                "Produit scalaire : a*b' (ligne par colonne) ou dot(a, b).")
    if c1 == c2:
        return f"Transposez le second facteur : b' est {c2}x{r2}, ce qui rend le produit possible."
    if r1 == r2:
        return f"Transposez le premier facteur : a' est {c1}x{r1}, ce qui rend le produit possible."
    return (f"Pour a*b, le nombre de colonnes de a ({c1}) doit égaler le nombre de lignes de b ({r2}). "
            "Pour multiplier terme à terme, écrivez .*")


def _non_reconnue(m, source, code, line, variables, noms_connus, cwd, message, **_):
    nom = m.group(1)
    for i, texte in enumerate((code or "").split("\n"), 1):
        if re.match(rf"\s*{re.escape(nom)}\s*=(?!=)", texte):
            if line and i > line:
                return f"« {nom} » est définie à la ligne {i}, mais utilisée dès la ligne {line} : déplacez sa définition avant."
            break
    casse = next((x for x in list(variables) + list(noms_connus) if x.lower() == nom.lower() and x != nom), None)
    if casse:
        return f"Vous avez écrit « {nom} », mais le nom existant est « {casse} » : MiniLab distingue majuscules et minuscules."
    proches = difflib.get_close_matches(nom, list(variables) + list(noms_connus), n=2, cutoff=0.75)
    appel = re.search(rf"\b{re.escape(nom)}\s*\(", _sans_textes(source))
    if proches and "Voul" not in message:
        return f"Vouliez-vous écrire « {proches[0]} » ou « {proches[1]} » ?" if len(proches) > 1 else f"Vouliez-vous écrire « {proches[0]} » ?"
    if appel:
        dossier = os.path.basename(cwd or "") or "courant"
        return (f"« {nom} » n'est pas une fonction de MiniLab. Si c'est la vôtre, le fichier « {nom}.m » doit être dans le dossier "
                f"« {dossier} » ou ouvert dans l'éditeur. Pour chercher une fonction : lookfor mot.")
    return (f"Aucune variable « {nom} » n'existe à cet instant. Elle est peut-être créée dans un autre script (exécutez-le d'abord) "
            "ou a été effacée par « clear ».")


def _nb_args(m, **_):
    from .fonctions import HELP
    nom = m.group(1) or m.group(2)
    usage = HELP.get(nom, ("", ""))[0]
    return (f"Forme attendue : {usage}. " if usage else "") + f"Tapez « help {nom} » pour voir des exemples."


def _accolades(m, source, variables, **_):
    nom = next((v for v in re.findall(r"\b([A-Za-z_]\w*)\s*\{", _sans_textes(source)) if v in variables), None)
    if nom:
        return (f"« {nom} » est de type {class_of(variables[nom])}, pas une cellule : lisez-la avec {nom}(1). "
                "Les accolades servent aux cellules créées avec {…}.")
    return "Les accolades ne servent que pour les cellules créées avec {…}. Pour un tableau ordinaire, utilisez des parenthèses."


def _point(m, source, variables, **_):
    nom = next((v for v in re.findall(r"\b([A-Za-z_]\w*)\s*\.\s*[A-Za-z_]", _sans_textes(source)) if v in variables), None)
    if nom:
        return (f"« {nom} » est de type {class_of(variables[nom])}, pas une structure. Créez une structure avec "
                f"{nom}.champ = valeur (après avoir effacé l'ancienne valeur avec clear {nom}).")
    return "Le point sert aux champs d'une structure : s.champ. Créez-la avec s.champ = valeur ou struct('champ', valeur)."


def _champ(m, source, variables, **_):
    champ = m.group(1)
    for nom in re.findall(r"\b([A-Za-z_]\w*)\s*\.", _sans_textes(source)):
        v = variables.get(nom)
        if isinstance(v, Struct):
            existants = list(v.f)
            proche = difflib.get_close_matches(champ, existants, n=1, cutoff=0.6) if len(existants) > 1 else []
            texte = f"Les champs de « {nom} » sont : {', '.join(existants) or '(aucun)'}."
            return texte + (f" Vouliez-vous écrire « {proche[0]} » ?" if proche else "")
    return "Affichez les champs d'une structure avec fieldnames(s)."


def _fichier(m, **_):
    chemin = m.group(1).strip()
    dossier, nom = os.path.split(chemin)
    ext = os.path.splitext(nom)[1].lower()
    try:
        voisins = sorted(f for f in os.listdir(dossier or ".") if not ext or f.lower().endswith(ext))[:8]
    except OSError:
        return f"Le dossier « {dossier} » n'existe pas. Changez de dossier avec cd, ou donnez le chemin complet."
    if voisins:
        proche = difflib.get_close_matches(nom, voisins, n=1, cutoff=0.5)
        return ("Fichiers de ce type dans ce dossier : " + ", ".join(voisins) + ". "
                + (f"Vouliez-vous « {proche[0]} » ? " if proche else "") + "Vérifiez l'orthographe et le dossier courant (pwd).")
    return f"Aucun fichier de ce type dans « {dossier or '.'} ». Changez de dossier (cd) ou donnez le chemin complet."


def _carree(m, source, variables, **_):
    plats = [v for v in _vars_utilisees(source, variables) if (lambda s: s[0] != s[1])(size_of(variables[v]))]
    if plats:
        return f"« {plats[0]} » mesure {_forme(variables[plats[0]])} : une matrice carrée a autant de lignes que de colonnes."
    return "Une matrice carrée a autant de lignes que de colonnes. Vérifiez size(A)."


def _incomplete(m, source, **_):
    s = _sans_textes(source)
    if s.count("(") > s.count(")") or s.count("[") > s.count("]"):
        return "Une parenthèse ou un crochet ouvert n'est pas refermé sur cette ligne."
    if re.search(r"[+\-*/^=,(\[]\s*$", s.rstrip()):
        return "La ligne se termine par un opérateur : il manque la valeur suivante. Pour continuer sur la ligne d'après, terminez par « ... »."
    if re.search(r"\d[A-Za-z(]", s):
        return "Il manque probablement un « * » entre un nombre et une variable : 2*x et non 2x."
    return "Il manque probablement une valeur, une parenthèse ou un « end » ; relisez la ligne et celle qui la précède."


from .ciblage_motifs import REGLES as _MR, STATIQUES as _MS

STATIQUES = [
    (_MS[0], "Cette fonction prend une valeur ; pour en traiter plusieurs, rangez-les dans un tableau : sin([1 2 3])."),
    (_MS[1], "Un texte s'écrit entre apostrophes : 'abc'. Pour convertir un nombre en texte, utilisez num2str(x)."),
    (_MS[2], "Créez une structure avec s.champ = valeur, ou struct('champ', valeur)."),
    (_MS[3], "Créez une cellule avec {1, 'a'} ou cell(2, 3), puis lisez-la avec des accolades."),
    (_MS[4], "Le produit des nouvelles dimensions doit égaler numel(x). Laissez MiniLab calculer l'une d'elles avec [] : reshape(x, 2, [])."),
    (_MS[5], "chol exige une matrice symétrique dont toutes les valeurs propres sont positives : vérifiez avec eig(A)."),
    (_MS[6], "Cette valeur n'est pas un tableau : vérifiez son type avec class(x) avant d'écrire x(…)."),
    (_MS[7], "Cherchez une boucle qui ne se termine pas (while sans changement de condition). La limite se règle dans les Paramètres."),
]

REGLES = [(motif, globals()[nom]) for nom, motif in _MR]


def conseil(message, code="", line=None, source=None, variables=None, noms_connus=(), cwd=None, examen=False):
    """Conseil adapté à l'erreur et à la ligne fautive ; ne retourne jamais une chaîne vide."""
    from .conseils import advice
    if examen:            # mode examen : ni aide ni suggestions, donc seulement l'indication générale
        return advice(message) or SECOURS
    lignes = (code or "").split("\n")
    if source is None:
        source = lignes[line - 1] if line and 0 < line <= len(lignes) else ""
    variables = variables or {}
    contexte = dict(source=source, code=code, line=line, variables=variables, noms_connus=noms_connus, cwd=cwd, message=message)
    try:
        for motif, regle in REGLES:
            m = re.search(motif, message)
            if m:
                texte = regle(m, **contexte)
                if texte:
                    return texte
        for motif, texte in STATIQUES:
            if re.search(motif, message):
                return texte
        if re.search(r"\berror\s*\(", source or ""):
            return "Ce message vient de votre propre instruction error(…) : cherchez la condition qui la déclenche."
    except Exception:       # un conseil ne doit jamais empêcher d'afficher l'erreur
        pass
    return advice(message) or SECOURS
