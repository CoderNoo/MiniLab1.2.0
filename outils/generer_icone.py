"""Génère l'icône de MiniLab : ui/icone.png, ui/icone.ico, site/favicon.png et site/img/icone.png.
Dessin : fond bleu nuit en dégradé, une onde (le calcul) et une invite de commande avec son curseur (la console).
Usage : python3 outils/generer_icone.py"""
import math, os
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 1024


def gradient(size, top, bottom, angle_vertical=True):
    w, h = size
    img = Image.new("RGBA", size)
    px = img.load()
    for y in range(h):
        t = y / (h - 1)
        c = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,)
        for x in range(w):
            px[x, y] = c
    return img


def stroke(draw, points, width, fill=255):
    for a, b in zip(points, points[1:]):
        draw.line([a, b], fill=fill, width=width)
    for x, y in points:
        draw.ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=fill)


def render():
    # fond : carré arrondi en dégradé
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([40, 40, S - 40, S - 40], radius=230, fill=255)
    base = gradient((S, S), (38, 84, 140), (16, 36, 70))
    # lueur douce en haut
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-200, -520, S + 200, 420], fill=(255, 255, 255, 22))
    base = Image.alpha_composite(base, glow.filter(ImageFilter.GaussianBlur(90)))
    icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    icon.paste(base, (0, 0), mask)

    def layer(draw_fn, colors):
        m = Image.new("L", (S, S), 0)
        draw_fn(ImageDraw.Draw(m))
        fill = gradient((S, S), *colors) if isinstance(colors[0], tuple) else Image.new("RGBA", (S, S), colors)
        out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        out.paste(fill, (0, 0), m)
        return out

    # onde
    wave = [(190 + i * 6.4, 345 - 125 * math.sin(i / 100 * 2 * math.pi)) for i in range(0, 101)]
    icon = Image.alpha_composite(icon, layer(lambda d: stroke(d, wave, 78), ((255, 196, 84), (255, 128, 52))))
    # invite « > » et curseur
    icon = Image.alpha_composite(icon, layer(lambda d: stroke(d, [(250, 560), (390, 665), (250, 770)], 76), (255, 255, 255, 255)))
    icon = Image.alpha_composite(icon, layer(lambda d: d.rounded_rectangle([470, 722, 790, 790], radius=34, fill=255), (110, 214, 130, 255)))
    return icon


def render_small(size):
    """16 à 32 px : dessiné pour sa taille (traits plus épais, sans lueur), sinon la réduction rend l'icône floue."""
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=200, fill=255)
    icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    icon.paste(gradient((S, S), (38, 84, 140), (16, 36, 70)), (0, 0), mask)

    def paint(color, fn):
        m = Image.new("L", (S, S), 0)
        fn(ImageDraw.Draw(m))
        icon.paste(Image.new("RGBA", (S, S), color), (0, 0), m)

    paint((255, 170, 60, 255), lambda d: stroke(d, [(140 + i * 7.44, 310 - 130 * math.sin(i / 100 * 2 * math.pi)) for i in range(101)], 128))
    paint((255, 255, 255, 255), lambda d: stroke(d, [(160, 560), (370, 715), (160, 870)], 128))
    paint((110, 214, 130, 255), lambda d: d.rectangle([512, 768, 896, 896], fill=255))
    return icon.resize((size, size), Image.BOX)


def main():
    big = render()
    png = big.resize((256, 256), Image.LANCZOS)
    png.save(os.path.join(ROOT, "ui", "icone.png"))
    sizes = [16, 24, 32, 48, 64, 128, 256]
    frames = [render_small(s) if s <= 32 else big.resize((s, s), Image.LANCZOS) for s in sizes]
    frames[-1].save(os.path.join(ROOT, "ui", "icone.ico"), sizes=[(s, s) for s in sizes], append_images=frames[:-1])
    big.resize((64, 64), Image.LANCZOS).save(os.path.join(ROOT, "site", "favicon.png"))
    img_dir = os.path.join(ROOT, "site", "img")
    if os.path.isdir(img_dir):
        png.save(os.path.join(img_dir, "icone.png"))
    print("icônes générées")


if __name__ == "__main__":
    main()
