"""Fabrique un PDF A4 à partir d'une page de la documentation, sans passer par l'impression du navigateur."""
import re
import textwrap

STYLES = {"titre": (17, "bold", "sans-serif", 62, 0.018), "sous": (12.5, "bold", "sans-serif", 84, 0.012),
          "texte": (10, "normal", "sans-serif", 96, 0.004), "code": (9, "normal", "monospace", 86, 0.004)}
LARGEUR, HAUTEUR = 8.27, 11.69
HORS_POLICE = re.compile("[\U00010000-\U0010FFFF\u2600-\u27BF\uFE0F]")


def lignes(blocs):
    for style, texte in blocs:
        taille, graisse, police, largeur, avant = STYLES.get(style, STYLES["texte"])
        yield None, avant
        for brute in HORS_POLICE.sub("", str(texte)).expandtabs(4).split("\n"):
            for morceau in textwrap.wrap(brute, largeur, drop_whitespace=style != "code",
                                         replace_whitespace=False) or [""]:
                yield (morceau, taille, graisse, police), taille * 1.45 / 72 / HAUTEUR


def ecrire(chemin, blocs):
    """Écrit le PDF et renvoie le nombre de pages."""
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.figure import Figure
    pages, figure, y = [], None, 0.0
    for ligne, hauteur in lignes(blocs):
        if figure is None or y - hauteur < 0.06:
            figure, y = Figure(figsize=(LARGEUR, HAUTEUR)), 0.94
            pages.append(figure)
        y -= hauteur
        if ligne and ligne[0]:
            texte, taille, graisse, police = ligne
            figure.text(0.09, y, texte, fontsize=taille, fontweight=graisse, family=police, parse_math=False)
    with PdfPages(chemin) as pdf:
        for page in pages:
            pdf.savefig(page)
    return len(pages)
