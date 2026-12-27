"""Rend un dessin SVG à la taille exacte demandée (lissage vectoriel : bords nets et doux, sans réduction d'une grande image)."""
import io
from PIL import Image
from playwright.sync_api import sync_playwright


def rendre(svg, tailles):
    """svg(taille) -> texte SVG ; renvoie une image RGBA par taille."""
    images = []
    with sync_playwright() as p:
        navigateur = p.chromium.launch()
        page = navigateur.new_page()
        for t in tailles:
            page.set_viewport_size({"width": t, "height": t})
            page.set_content("<style>html,body{margin:0;background:transparent}svg{display:block}</style>" + svg(t))
            images.append(Image.open(io.BytesIO(page.screenshot(omit_background=True))).convert("RGBA"))
        navigateur.close()
    return images
