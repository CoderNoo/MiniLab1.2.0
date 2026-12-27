"""Génère l'icône de MiniLab : ui/icone.png, ui/icone.ico, site/favicon.png et site/img/icone.png.
Dessin : fond bleu nuit en dégradé, une onde (le calcul) et une invite de commande avec son curseur (la console).
Chaque taille est rendue directement depuis le même dessin vectoriel.
Usage : python3 outils/generer_icone.py"""
import math, os
from rendu_svg import rendre

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONDE = " ".join(f"{190 + i * 6.4:.1f},{345 - 125 * math.sin(i / 100 * 2 * math.pi):.1f}" for i in range(101))


def svg(t):
    trait = 'fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{t}" height="{t}" viewBox="0 0 1024 1024">
<defs>
 <linearGradient id="fond" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b5a93"/><stop offset="1" stop-color="#11274a"/></linearGradient>
 <linearGradient id="onde" gradientUnits="userSpaceOnUse" x1="0" y1="200" x2="0" y2="500"><stop offset="0" stop-color="#ffc861"/><stop offset="1" stop-color="#ff9440"/></linearGradient>
 <radialGradient id="lueur" gradientUnits="userSpaceOnUse" cx="512" cy="-60" r="640"><stop offset="0" stop-color="#fff" stop-opacity=".13"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
</defs>
<rect x="40" y="40" width="944" height="944" rx="230" fill="url(#fond)"/>
<rect x="40" y="40" width="944" height="944" rx="230" fill="url(#lueur)"/>
<polyline points="{ONDE}" {trait} stroke="url(#onde)" stroke-width="78"/>
<polyline points="250,560 390,665 250,770" {trait} stroke="#fff" stroke-width="76"/>
<rect x="470" y="722" width="320" height="68" rx="34" fill="#6ed682"/>
</svg>'''


def main():
    tailles = [16, 24, 32, 48, 64, 128, 256]
    images = rendre(svg, tailles)
    par_taille = dict(zip(tailles, images))
    par_taille[256].save(os.path.join(ROOT, "ui", "icone.png"))
    images[-1].save(os.path.join(ROOT, "ui", "icone.ico"), sizes=[(s, s) for s in tailles], append_images=images[:-1])
    par_taille[64].save(os.path.join(ROOT, "site", "favicon.png"))
    img_dir = os.path.join(ROOT, "site", "img")
    if os.path.isdir(img_dir):
        par_taille[256].save(os.path.join(img_dir, "icone.png"))
    print("icônes générées")


if __name__ == "__main__":
    main()
