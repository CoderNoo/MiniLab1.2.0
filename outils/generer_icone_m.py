"""Génère ui/fichier_m.ico : l'icône des fichiers .m (page cornée, onde orange, « .m » bleu nuit).
Même palette que l'icône de l'application, mais une silhouette de document pour qu'on les distingue."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVY, ORANGE, GREEN, PAGE, EDGE, FOLD = (31, 58, 95), (255, 179, 51), (92, 184, 92), (255, 255, 255), (150, 163, 184), (222, 229, 240)
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]


def font(size):
    for f in FONTS:
        if os.path.isfile(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def draw(size):
    S = 1024                                         # dessin grand, puis réduit : bords lisses
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1, fold, r = 150, 40, 874, 984, 230, 50
    outline = [(x0, y0 + r), (x0 + r, y0), (x1 - fold, y0), (x1, y0 + fold), (x1, y1 - r), (x1 - r, y1), (x0 + r, y1), (x0, y1 - r)]
    d.polygon(outline, fill=PAGE, outline=EDGE, width=14)
    d.polygon([(x1 - fold, y0), (x1 - fold, y0 + fold), (x1, y0 + fold)], fill=FOLD, outline=EDGE, width=14)
    d.rectangle([x0 + 7, 700, x1 - 7, y1 - r], fill=NAVY)           # bandeau bleu en bas
    d.rounded_rectangle([x0 + 7, 700, x1 - 7, y1 - 7], radius=r, fill=NAVY)
    d.rectangle([x0 + 7, 700, x1 - 7, 760], fill=NAVY)
    small = size <= 32
    if not small:                                    # onde orange comme sur l'icône de l'application
        pts = [(x0 + 120 + i * 1.5, 400 + math.sin(i / 300 * 2 * math.pi) * -95) for i in range(0, 301)]
        for p in pts:
            d.ellipse([p[0] - 31, p[1] - 31, p[0] + 31, p[1] + 31], fill=ORANGE)
        d.rounded_rectangle([x0 + 120, 560, x0 + 330, 600], radius=20, fill=GREEN)
    text, f = ".m", font(300 if not small else 420)
    box = d.textbbox((0, 0), text, font=f)
    cy = (700 + y1 - 7) / 2 + (0 if not small else -10)
    d.text(((x0 + x1) / 2 - (box[0] + box[2]) / 2, cy - (box[1] + box[3]) / 2), text, font=f, fill=PAGE)
    if small:                                        # très petit : la page seule, plus grande
        pass
    return im.resize((size, size), Image.LANCZOS)


SIZES = [16, 20, 24, 32, 40, 48, 64, 96, 128, 256]
images = [draw(s) for s in SIZES]
dest = os.path.join(ROOT, "ui", "fichier_m.ico")
images[-1].save(dest, format="ICO", sizes=[(s, s) for s in SIZES], append_images=images[:-1])
draw(256).save(os.path.join(ROOT, "ui", "fichier_m.png"))
print("écrit", dest)
