"""Fabrique un PDF A4 à partir d'une page de la documentation, sans passer par l'impression du navigateur."""
import re
import textwrap
import zlib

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
    try:
        from matplotlib.backends.backend_pdf import PdfPages
    except ImportError:                     # copies installées avant la 1.3.4 : module absent, pages écrites en images
        ecrire_images(chemin, pages)
    else:
        with PdfPages(chemin) as pdf:
            for page in pages:
                pdf.savefig(page)
    return len(pages)


def enregistrer(figure, cible, fmt, dpi=200):
    """figure.savefig, avec une solution de secours quand l'installation n'a pas le module du format."""
    try:
        figure.savefig(cible, format=fmt, dpi=dpi)
    except ImportError:
        if fmt != "pdf":
            raise ValueError(f"Cette installation ne sait pas écrire en {fmt.upper()} : choisissez PNG ou PDF.")
        ecrire_images(cible, [figure], dpi if isinstance(dpi, (int, float)) else 200)


def ecrire_images(cible, figures, dpi=150):
    """PDF minimal (une image compressée par page) : n'a besoin que du moteur d'affichage et de zlib."""
    import numpy as np
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    objets, pages = [b"<< /Type /Catalog /Pages 2 0 R >>", b""], []

    def flux(entete, donnees):
        objets.append(b"<< %s /Length %d >>\nstream\n%s\nendstream" % (entete, len(donnees), donnees))
        return len(objets)

    for figure in figures:
        toile, ancien = figure.canvas, figure.dpi
        try:
            figure.set_dpi(dpi)
            rendu = FigureCanvasAgg(figure)
            rendu.draw()
            rgba = np.asarray(rendu.buffer_rgba()).astype(float)
        finally:
            figure.set_dpi(ancien)
            figure.set_canvas(toile)
        alpha = rgba[..., 3:] / 255
        rgb = (rgba[..., :3] * alpha + 255 * (1 - alpha)).round().astype(np.uint8)
        haut, large = rgb.shape[:2]
        l, h = (float(v) * 72 for v in figure.get_size_inches())
        image = flux(b"/Type /XObject /Subtype /Image /Width %d /Height %d /ColorSpace /DeviceRGB "
                     b"/BitsPerComponent 8 /Filter /FlateDecode" % (large, haut), zlib.compress(rgb.tobytes(), 6))
        dessin = flux(b"", b"q %.2f 0 0 %.2f 0 0 cm /Im Do Q" % (l, h))
        objets.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.2f %.2f] /Contents %d 0 R "
                      b"/Resources << /XObject << /Im %d 0 R >> >> >>" % (l, h, dessin, image))
        pages.append(len(objets))
    objets[1] = b"<< /Type /Pages /Count %d /Kids [%s] >>" % (len(pages), b" ".join(b"%d 0 R" % p for p in pages))
    sortie, positions = bytearray(b"%PDF-1.4\n"), []
    for numero, corps in enumerate(objets, 1):
        positions.append(len(sortie))
        sortie += b"%d 0 obj\n%s\nendobj\n" % (numero, corps)
    table = len(sortie)
    sortie += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objets) + 1)
    sortie += b"".join(b"%010d 00000 n \n" % p for p in positions)
    sortie += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objets) + 1, table)
    if hasattr(cible, "write"):
        cible.write(bytes(sortie))
    else:
        with open(cible, "wb") as f:
            f.write(sortie)
