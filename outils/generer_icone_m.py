"""Génère ui/fichier_m.ico : l'icône des fichiers .m (page cornée, onde orange, « .m » bleu nuit).
Même palette que l'icône de l'application, mais une silhouette de document pour qu'on les distingue.
Le même dessin à toutes les tailles, rendu directement depuis le vectoriel."""
import math, os
from rendu_svg import rendre

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONDE = " ".join(f"{270 + i * 1.5:.1f},{400 - 95 * math.sin(i / 300 * 2 * math.pi):.1f}" for i in range(0, 301, 3))


def svg(t):
    petit = t <= 24                                   # mêmes formes ; traits et « .m » un peu plus pleins pour rester lisibles
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{t}" height="{t}" viewBox="0 0 1024 1024">
<path d="M150 90 Q150 40 200 40 H644 L874 270 V934 Q874 984 824 984 H200 Q150 984 150 934 Z" fill="#fff"/>
<path d="M157 700 H867 V934 Q867 977 824 977 H200 Q157 977 157 934 Z" fill="#1f3a5f"/>
<path d="M644 40 L874 270 H690 Q644 270 644 224 Z" fill="#dee5f0" stroke="#96a3b8" stroke-width="14" stroke-linejoin="round"/>
<path d="M150 90 Q150 40 200 40 H644 L874 270 V934 Q874 984 824 984 H200 Q150 984 150 934 Z" fill="none" stroke="#96a3b8" stroke-width="14" stroke-linejoin="round"/>
<polyline points="{ONDE}" fill="none" stroke="#ffb333" stroke-width="{84 if petit else 62}" stroke-linecap="round" stroke-linejoin="round"/>
<rect x="270" y="560" width="210" height="40" rx="20" fill="#5cb85c"/>
<text x="512" y="{940 if petit else 920}" font-family="DejaVu Sans, Liberation Sans, sans-serif" font-weight="bold" font-size="{390 if petit else 330 if t <= 32 else 290}" text-anchor="middle" fill="#fff">.m</text>
</svg>'''


TAILLES = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]
images = rendre(svg, TAILLES)
dest = os.path.join(ROOT, "ui", "fichier_m.ico")
images[-1].save(dest, format="ICO", sizes=[(s, s) for s in TAILLES], append_images=images[:-1])
images[-1].save(os.path.join(ROOT, "ui", "fichier_m.png"))
print("écrit", dest)
