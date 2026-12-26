"""Copies installées sans les modules PDF et SVG de matplotlib : l'export doit quand même marcher, ou s'expliquer."""
import io, os, re, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.modules["matplotlib.backends.backend_pdf"] = None          # simule le module absent
sys.modules["matplotlib.backends.backend_svg"] = None
import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure  # noqa: E402
from minilab import pdf  # noqa: E402

bad = []
def check(nom, ok):
    print(("OK    " if ok else "ECHEC ") + nom)
    if not ok: bad.append(nom)

def valide(data):
    """En-tête, fin, et chaque position de la table pointe bien sur son objet."""
    debut = int(re.search(rb"startxref\n(\d+)", data).group(1))
    pos = [int(p) for p in re.findall(rb"(\d{10}) 00000 n", data[debut:])]
    return data.startswith(b"%PDF-1.4") and data.endswith(b"%%EOF\n") and data[debut:debut + 4] == b"xref" \
        and all(data[p:].startswith(b"%d 0 obj" % i) for i, p in enumerate(pos, 1))

with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, "doc.pdf")
    n = pdf.ecrire(f, [["titre", "Essai é à"]] + [["texte", "ligne"]] * 150)
    data = open(f, "rb").read()
    check("documentation en PDF sans le module", n > 1 and valide(data) and data.count(b"/Type /Page ") == n)
fig = Figure(); fig.subplots().plot([1, 2, 3])
avant = (fig.dpi, fig.canvas)
buf = io.BytesIO(); pdf.enregistrer(fig, buf, "pdf")
check("figure en PDF sans le module", valide(buf.getvalue()))
check("la figure affichée n'est pas modifiée", (fig.dpi, fig.canvas) == avant)
try: pdf.enregistrer(fig, io.BytesIO(), "svg"); check("SVG absent : message clair", False)
except ValueError as e: check("SVG absent : message clair", "PNG ou PDF" in str(e))
print(bad if bad else "secours PDF : tout est bon")
sys.exit(1 if bad else 0)
