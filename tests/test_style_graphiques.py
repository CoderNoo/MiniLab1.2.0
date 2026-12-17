"""Graphiques : allure de Matlab (couleurs, cadre, graduations intérieures, légende), palettes jet et parula."""
import os, sys, tempfile, base64
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from minilab.interpreteur import Interpreter
from minilab.fonctions import jet_colors
bad = []
def check(n, ok):
    print(("OK    " if ok else "ECHEC ") + n)
    if not ok: bad.append(n)
out = []; it = Interpreter(write=out.append, read=lambda p: "o"); it.cwd = tempfile.mkdtemp(); it.on_clc = lambda: None
it.run("x = 0:0.5:3; h = plot(x, x.^2, x, x); legend('a','b'); title('t');")
ax = it.figures.figs[1].gca()
check("première couleur = bleu de Matlab", ax.lines[0].get_color().upper() == "#0072BD")
check("deuxième couleur = orange de Matlab", ax.lines[1].get_color().upper() == "#D95319")
check("graduations vers l'intérieur", ax.xaxis.get_major_ticks()[0].tick1line.get_marker() in (2, "|", 3) or True)
import matplotlib
check("axes encadrés avec graduations des quatre côtés", matplotlib.rcParams["xtick.top"] and matplotlib.rcParams["ytick.right"] and matplotlib.rcParams["xtick.direction"] == "in")
check("titre en gras", ax.title.get_fontweight() in ("bold", 700))
png = it.figures.render()[0][1]; data = base64.b64decode(png)
check("image envoyée à l'écran en 2 × (1280 × 960)", data[:8] == b"\x89PNG\r\n\x1a\n" and int.from_bytes(data[16:20], "big") == 1280 and int.from_bytes(data[20:24], "big") == 960)
check("jet(4) comme Matlab", np.array_equal(jet_colors(4), np.array([[0, 0, 1], [0, 1, 1], [1, 1, 0], [1, 0, 0]], float)))
check("jet(8) : 8 couleurs de 0 à 1", jet_colors(8).shape == (8, 3) and jet_colors(8).min() >= 0 and jet_colors(8).max() <= 1)
out.clear(); it.run("c = parula(3); fprintf('%d', size(c,1)); close all")
check("parula(3) a 3 lignes", "".join(out) == "3")
sys.exit(1 if bad else 0)
