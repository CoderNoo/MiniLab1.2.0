"""Fabrique les images et les démonstrations de l'accueil à partir de vraies exécutions de MiniLab.
  site/img/fig-*.webp : figures dessinées par MiniLab (galerie)
  site/demos.json     : code, console et tracés (points réellement calculés) de la démonstration animée
Usage : python3 outils/visuels_site.py   (matplotlib et Pillow ; aucune donnée n'est envoyée)."""
import base64, io, json, os, sys
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RACINE)
from matplotlib.colors import to_hex
from PIL import Image, ImageChops, ImageOps
from minilab.interpreteur import Interpreter

GALERIE = {          # uniquement des fonctions de la version publiée : le code affiché doit marcher chez la personne
    "surface": "[X, Y] = meshgrid(-2.5:0.12:2.5);\nZ = 3*X.*exp(-X.^2 - Y.^2);\nsurf(X, Y, Z)\ntitle('surf')",
    "contours": "[X, Y] = meshgrid(-3:0.05:3);\nZ = sin(X).*cos(Y) + 0.2*X;\ncontourf(X, Y, Z, 14)\ncolorbar\ntitle('contourf')",
    "polaire": "t = linspace(0, 2*pi, 600);\npolarplot(t, 1 + cos(7*t))\nhold on\npolarplot(t, 0.6*abs(sin(3*t)))\ntitle('polarplot')",
    "histogramme": "rng(4)\nhistogram(randn(1, 4000), 36)\ntitle('histogram')",
    "batons": "n = 0:30;\nstem(n, exp(-0.1*n).*cos(0.6*n))\ntitle('stem')",
}

DEMOS = [
    ("oscillations.m", "Oscillations", "Oscillations",
     "t = linspace(0, 10, 300);\nfor k = 1:3\n    y = exp(-0.3*t) .* cos(2*k*t);\n    plot(t, y), hold on\nend\nA = magic(4);\ndisp(sum(A))"),
    ("lissajous.m", "Courbes", "Curves",
     "t = linspace(0, 2*pi, 500);\nfor k = [1 3 5]\n    plot((k+1)/6*cos(3*t), (k+1)/6*sin(4*t))\n    hold on\nend\nrayon = max(sqrt(cos(3*t).^2 + sin(4*t).^2))"),
    ("fourier.m", "Séries de Fourier", "Fourier series",
     "x = linspace(-pi, pi, 400);\ns = 0*x;\nfor n = [1 3 5 7 9]\n    s = s + 4/pi * sin(n*x)/n;\n    if any(n == [1 3 9]), plot(x, s), hold on, end\nend\ncrete = max(abs(s))"),
]


def lancer(code):
    sortie = []
    it = Interpreter(write=sortie.append, read=lambda p: "")
    it.run(code)
    return it, "".join(sortie).strip("\n")


def galerie():
    tailles = {}
    for nom, code in GALERIE.items():
        it, _ = lancer(code)
        (_, b64), = it.figures.render()
        im = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
        boite = ImageChops.difference(im, Image.new("RGB", im.size, im.getpixel((0, 0)))).getbbox()   # sans les grandes marges vides
        im = ImageOps.expand(im.crop(boite), 24, im.getpixel((0, 0)))
        im.thumbnail((960, 960), Image.LANCZOS)
        tailles[nom] = im.size
        im.save(os.path.join(RACINE, "site", "img", f"fig-{nom}.webp"), "WEBP", quality=88, method=6)

    return tailles


def demos(tailles):
    out = []
    for fichier, fr, en, code in DEMOS:
        it, console = lancer(code)
        ax = it.figures.figs[it.figures.current].axes[0]
        courbes = [(to_hex(l.get_color()), l.get_xdata(), l.get_ydata()) for l in ax.lines]
        xs = [float(v) for _, x, _y in courbes for v in x]
        ys = [float(v) for _, _x, y in courbes for v in y]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        paths = []
        for couleur, x, y in courbes:      # repère 600 × 360, marge de 12
            pts = [f"{12 + (float(a) - x0) / (x1 - x0) * 576:.1f} {348 - (float(b) - y0) / (y1 - y0) * 336:.1f}" for a, b in zip(x, y)]
            paths.append([couleur, "M" + "L".join(pts)])
        out.append({"file": fichier, "fr": fr, "en": en, "code": code, "console": console, "paths": paths,
                    "zero": round(348 - (0 - y0) / (y1 - y0) * 336, 1)})
    legendes = {nom: "\n".join(l for l in code.split("\n") if not l.startswith(("title", "legend", "rng"))) for nom, code in GALERIE.items()}
    json.dump({"demos": out, "galerie": legendes, "tailles": tailles}, open(os.path.join(RACINE, "site", "demos.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for d in out:
        print(d["file"], len(d["paths"]), repr(d["console"]))


demos(galerie())
