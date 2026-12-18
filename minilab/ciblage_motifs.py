"""Motifs des messages d'erreur reconnus par ciblage.py (expressions régulières, pas du texte affiché)."""
STATIQUES = [
    r"attend un seul argument",
    r"doit être une chaîne de caractères",
    r"attend une structure",
    r"attend un tableau de cellules",
    r"nombre d'éléments doit rester le même",
    r"définie positive",
    r"ne peut pas être indexée",
    r"Temps maximal",
]
REGLES = [
    ("_indice_invalide", r"Indice invalide \(([^)]*)\)"),
    ("_limites", r"L'indice (\d+) dépasse les limites du tableau \(taille (\d+)\)"),
    ("_dimensions", r"Dimensions incompatibles pour « (.+?) » : (\d+)x(\d+) et (\d+)x(\d+)"),
    ("_produit", r"Produit matriciel impossible : (\d+)x(\d+) \* (\d+)x(\d+)"),
    ("_non_reconnue", r"« (\w+) » non reconnue"),
    ("_nb_args", r"Nombre d'arguments insuffisant ou invalide pour « (\w+) »|Pas assez d'arguments pour « (\w+) »"),
    ("_accolades", r"L'indexation \{\} est réservée"),
    ("_point", r"L'accès par « \. » nécessite une structure"),
    ("_champ", r"Champ « (\w+) » inexistant"),
    ("_fichier", r"fichier introuvable : (.+)$"),
    ("_carree", r"doit être carrée"),
    ("_incomplete", r"Expression incomplète ou invalide"),
]
