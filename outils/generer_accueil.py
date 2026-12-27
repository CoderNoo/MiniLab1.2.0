"""Génère ui/accueil.png (bandeau de bienvenue et écran de démarrage) : la surface peaks(), calculée et non dessinée,
dans les couleurs de MiniLab. La moitié gauche reste sombre et calme : le titre s'y pose.
Usage : python3 outils/generer_accueil.py"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, DPI = 1520, 380, 100
FOND = np.array([20, 38, 63]) / 255                      # #14263f, le fond de l'écran de démarrage


def peaks(n):
    x, y = np.meshgrid(np.linspace(-3, 3, n), np.linspace(-3, 3, n))
    z = (3 * (1 - x) ** 2 * np.exp(-x ** 2 - (y + 1) ** 2) - 10 * (x / 5 - x ** 3 - y ** 5) * np.exp(-x ** 2 - y ** 2)
         - np.exp(-(x + 1) ** 2 - y ** 2) / 3)
    return x, y, z


fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=FOND)
ax = fig.add_axes([0.44, -0.36, 0.56, 1.75], projection="3d", computed_zorder=False)
ax.set_facecolor((0, 0, 0, 0))
ax.set_axis_off()
x, y, z = peaks(49)
teintes = LinearSegmentedColormap.from_list("minilab", ["#2f6fb8", "#5aa9e6", "#6ed682", "#ffc454", "#ff8034"])
surf = ax.plot_surface(x, y, z, rstride=1, cstride=1, cmap=teintes, linewidth=0.5, antialiased=True, shade=False)
couleurs = teintes((z[:-1, :-1] + z[1:, 1:]) / 2 / (z.max() - z.min()) - z.min() / (z.max() - z.min())).reshape(-1, 4)
remplissage, traits = couleurs.copy(), couleurs.copy()
remplissage[:, :3] = 0.22 * couleurs[:, :3] + 0.78 * FOND      # faces sombres, maillage clair : lisible et discret
remplissage[:, 3], traits[:, 3] = 1.0, 0.9
surf.set_array(None)
surf.set_facecolor(remplissage)
surf.set_edgecolor(traits)
ax.view_init(elev=27, azim=-48)
ax.set_box_aspect((1.25, 1, 0.5), zoom=0.98)
fig.savefig(os.path.join(ROOT, "ui", "accueil.png"), dpi=DPI, facecolor=FOND)
print("écrit ui/accueil.png")
