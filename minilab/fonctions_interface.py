"""Boîtes de dialogue et graphiques supplémentaires (1.3.4).
Dans MiniLab, les boîtes s'affichent dans la fenêtre ; sans fenêtre (tests, console), la question est posée en texte."""
import fnmatch
import json
import os

import numpy as np

from .analyse import MError
from .valeurs import Char, Cell, num, numeric, scalar, integer, text_of
from .fonctions import BUILTINS, builtin, limit
from .fonctions_plus import bool_, cell_of, evaluator, axes3d, surface_data
from .fonctions_compat import need, mat, real


# ------------------------------------------------------------------ boîtes de dialogue
def texts(v):
    if isinstance(v, Cell):
        return [text_of(x) for x in v.a.flatten(order="F")]
    return [text_of(v)]


def show(it, spec, fallback):
    """Affiche une boîte et renvoie la réponse (objet JSON), ou None si l'utilisateur annule."""
    hook = getattr(it, "dialog_hook", None)
    if hook is None:
        return fallback()
    answer = hook(spec)
    try:
        return json.loads(answer)
    except (TypeError, ValueError):
        return None


def choose_in_console(it, title, items):
    it.write(title + "\n" + "".join(f"  {k}) {t}\n" for k, t in enumerate(items, 1)))
    reply = it.read("Votre choix (numéro, vide pour annuler) : ").strip()
    return int(reply) if reply.isdigit() and 1 <= int(reply) <= len(items) else None


@builtin("inputdlg", "rep = inputdlg(questions, titre, lignes, valeurs)")
def _inputdlg(it, a, n):
    prompts = texts(a[0]) if a else ["Valeur :"]
    title = text_of(a[1]) if len(a) > 1 else "Saisie"
    defaults = texts(a[3]) if len(a) > 3 else []
    defaults += [""] * (len(prompts) - len(defaults))

    def console():
        out = []
        for p, d in zip(prompts, defaults):
            reply = it.read(f"{p} " + (f"[{d}] " if d else ""))
            out.append(reply or d)
        return out
    values = show(it, {"box": "input", "title": title, "prompts": prompts, "defaults": defaults[:len(prompts)]}, console)
    if values is None:
        return Cell.empty(0, 0)
    return cell_of([Char.of(str(v)) for v in values], (len(values), 1))


@builtin("questdlg", "choix = questdlg(question, titre, bouton1, bouton2, defaut)")
def _questdlg(it, a, n):
    need("questdlg", a, 1)
    question = "\n".join(texts(a[0]))
    title = text_of(a[1]) if len(a) > 1 else "Question"
    buttons = [text_of(v) for v in a[2:]]
    buttons = buttons[:-1] if len(buttons) in (3, 4) else buttons     # le dernier est le bouton par défaut
    buttons = buttons or ["Yes", "No", "Cancel"]

    def console():
        k = choose_in_console(it, question, buttons)
        return buttons[k - 1] if k else None
    reply = show(it, {"box": "buttons", "title": title, "text": question, "buttons": buttons}, console)
    return Char.of(reply or "")


@builtin("menu", "k = menu(titre, choix1, choix2, ...)")
def _menu(it, a, n):
    need("menu", a, 2)
    title = text_of(a[0])
    items = texts(a[1]) if len(a) == 2 else [text_of(v) for v in a[1:]]

    def console():
        k = choose_in_console(it, title, items)
        return items[k - 1] if k else None
    reply = show(it, {"box": "buttons", "title": "Menu", "text": title, "buttons": items}, console)
    return num(float(items.index(reply) + 1) if reply in items else 0.0)


@builtin("listdlg", "[choix, ok] = listdlg('ListString', liste)")
def _listdlg(it, a, n):
    options = {text_of(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2)}
    if "liststring" not in options:
        raise MError("listdlg : donnez la liste avec listdlg('ListString', {'a', 'b'}).")
    items = texts(options["liststring"])
    multiple = text_of(options["selectionmode"]).lower() != "single" if "selectionmode" in options else True
    title = text_of(options["name"]) if "name" in options else "Choix"
    prompt = " ".join(texts(options["promptstring"])) if "promptstring" in options else ""

    def console():
        k = choose_in_console(it, prompt or title, items)
        return [k] if k else None
    reply = show(it, {"box": "list", "title": title, "text": prompt, "items": items, "multiple": multiple}, console)
    chosen = [float(k) for k in reply or [] if 1 <= k <= len(items)]
    value = mat(np.array(chosen).reshape((1, -1))) if chosen else mat(np.zeros((0, 0)))
    return value if n < 2 else (value, num(1.0 if chosen else 0.0))


def message(name, label):
    @builtin(name, f"{name}(message, titre)")
    def f(it, a, n):
        text = "\n".join(texts(a[0])) if a else ""
        title = text_of(a[1]) if len(a) > 1 else label
        it.write(f"[{title}] {text}\n")
        hook = getattr(it, "notify_hook", None)
        if hook:
            hook({"box": "message", "title": title, "text": text})


for _name, _label in (("msgbox", "Message"), ("errordlg", "Erreur"), ("warndlg", "Attention"), ("helpdlg", "Aide")):
    message(_name, _label)


def files_matching(it, pattern):
    patterns = [p.strip() for p in pattern.split(";") if p.strip()] or ["*"]
    try:
        names = sorted(os.listdir(it.cwd), key=str.lower)
    except OSError:
        names = []
    return [f for f in names if os.path.isfile(os.path.join(it.cwd, f)) and any(fnmatch.fnmatch(f.lower(), p.lower()) for p in patterns)]


def file_dialog(name, save):
    @builtin(name, f"[fichier, dossier] = {name}(filtre, titre)")
    def f(it, a, n):
        pattern = text_of(a[0].a.flatten()[0] if isinstance(a[0], Cell) else a[0]) if a else "*"
        title = text_of(a[1]) if len(a) > 1 else ("Enregistrer sous" if save else "Ouvrir un fichier")
        default = text_of(a[2]) if len(a) > 2 else ""

        def console():
            reply = it.read(f"{title} (nom du fichier, vide pour annuler) : ").strip()
            return reply or None
        chosen = show(it, {"box": "file", "title": title, "files": files_matching(it, pattern)[:500], "save": save,
                           "default": default, "folder": it.cwd}, console)
        if not chosen:
            return (num(0.0), num(0.0))[:max(n, 1)] if n > 1 else num(0.0)
        full = os.path.abspath(os.path.join(it.cwd, str(chosen)))
        out = (Char.of(os.path.basename(full)), Char.of(os.path.dirname(full) + os.sep))
        return out if n > 1 else out[0]


file_dialog("uigetfile", False)
file_dialog("uiputfile", True)


@builtin("uigetdir", "dossier = uigetdir(depart, titre)")
def _uigetdir(it, a, n):
    start = os.path.abspath(os.path.join(it.cwd, text_of(a[0]))) if a else it.cwd
    title = text_of(a[1]) if len(a) > 1 else "Choisir un dossier"

    def console():
        reply = it.read(f"{title} [{start}] : ").strip()
        return reply or start
    try:
        folders = sorted((d for d in os.listdir(start) if os.path.isdir(os.path.join(start, d)) and not d.startswith(".")), key=str.lower)
    except OSError:
        folders = []
    chosen = show(it, {"box": "file", "title": title, "files": ["."] + folders[:500], "save": False, "default": ".", "folder": start}, console)
    if not chosen:
        return num(0.0)
    return Char.of(os.path.abspath(os.path.join(start, str(chosen))))


# ------------------------------------------------------------------ graphiques 3D
def stat(it):
    return it.figures.axes(fresh=True)


@builtin("waterfall", "waterfall(X, Y, Z)")
def _waterfall(it, a, n):
    x, y, z = surface_data(a, "waterfall")
    axes3d(it).plot_wireframe(x, y, z, rstride=1, cstride=0, linewidth=0.9)


@builtin("ribbon", "ribbon(Y)")
def _ribbon(it, a, n):
    Y = real(a[-1])
    Y = Y.reshape((-1, 1)) if 1 in Y.shape else Y
    base = real(a[0]).flatten() if len(a) > 1 else np.arange(1.0, Y.shape[0] + 1)
    ax = axes3d(it)
    for k in range(Y.shape[1]):
        x = np.array([k + 0.625, k + 1.375])
        X, T = np.meshgrid(x, base)
        ax.plot_surface(X, T, np.repeat(Y[:, k:k + 1], 2, axis=1), linewidth=0, color=f"C{k % 10}")


@builtin("stem3", "stem3(x, y, z)")
def _stem3(it, a, n):
    need("stem3", a, 3)
    x, y, z = (real(v).flatten() for v in a[:3])
    axes3d(it).stem(x, y, z)


@builtin("contour3", "contour3(X, Y, Z, n)")
def _contour3(it, a, n):
    count = integer(a[3]) if len(a) > 3 else (integer(a[1]) if len(a) == 2 else 10)
    x, y, z = surface_data(a[:3] if len(a) >= 3 else a[:1], "contour3")
    axes3d(it).contour(x, y, z, count, cmap="parula")


@builtin("meshz", "meshz(X, Y, Z)  // maillage avec rideau")
def _meshz(it, a, n):
    x, y, z = surface_data(a, "meshz")
    low = z.min()
    wrap = lambda m: np.pad(m, 1, mode="edge")
    zz = wrap(z)
    zz[0, :] = zz[-1, :] = zz[:, 0] = zz[:, -1] = low
    axes3d(it).plot_wireframe(wrap(x), wrap(y), zz, rstride=1, cstride=1, linewidth=0.7)


@builtin("surfl", "surfl(X, Y, Z)  // surface éclairée")
def _surfl(it, a, n):
    axes3d(it).plot_surface(*surface_data(a, "surfl"), color="#b8c4d6", linewidth=0, shade=True)


@builtin("quiver3", "quiver3(x, y, z, u, v, w)")
def _quiver3(it, a, n):
    need("quiver3", a, 6)
    x, y, z, u, v, w = (real(t).flatten() for t in a[:6])
    size = max(np.ptp(x), np.ptp(y), np.ptp(z), 1.0)
    longest = np.max(np.sqrt(u ** 2 + v ** 2 + w ** 2)) or 1.0
    scale = 0.12 * size / longest
    axes3d(it).quiver(x, y, z, u * scale, v * scale, w * scale)


@builtin("fill3", "fill3(x, y, z, couleur)")
def _fill3(it, a, n):
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    need("fill3", a, 3)
    points = np.column_stack([real(t).flatten() for t in a[:3]])
    ax = axes3d(it, fresh=False)
    ax.add_collection3d(Poly3DCollection([points], facecolor=text_of(a[3]) if len(a) > 3 else "C0", edgecolor="#3a4458"))
    ax.auto_scale_xyz(points[:, 0], points[:, 1], points[:, 2])


def triangles(a, name):
    need(name, a, 3)
    tri = real(a[0]).astype(int) - 1
    return np.atleast_2d(tri), [real(t).flatten() for t in a[1:]]


@builtin("triplot", "triplot(T, x, y)")
def _triplot(it, a, n):
    tri, (x, y) = triangles(a[:3], "triplot")
    stat(it).triplot(x, y, tri, linewidth=1)


@builtin("trisurf", "trisurf(T, x, y, z)")
def _trisurf(it, a, n):
    need("trisurf", a, 4)
    tri, (x, y, z) = triangles(a[:4], "trisurf")
    axes3d(it).plot_trisurf(x, y, z, triangles=tri, cmap="parula", linewidth=0.3, edgecolor="#3a4458")


@builtin("trimesh", "trimesh(T, x, y, z)")
def _trimesh(it, a, n):
    need("trimesh", a, 3)
    if len(a) == 3:
        return _triplot(it, a, n)
    tri, (x, y, z) = triangles(a[:4], "trimesh")
    axes3d(it).plot_trisurf(x, y, z, triangles=tri, color=(0, 0, 0, 0), linewidth=0.8, edgecolor="C0")


# ------------------------------------------------------------------ tracés de fonctions
def interval(a, k, default):
    v = real(a[k]).flatten() if len(a) > k else np.array(default, dtype=float)
    return v if v.size >= 4 else np.tile(v[:2], 2)


def grid(it, f, box, count):
    """Évalue f(x, y) sur une grille ; point par point si la fonction n'est pas vectorisée."""
    X, Y = np.meshgrid(np.linspace(box[0], box[1], count), np.linspace(box[2], box[3], count))
    g = evaluator(it, f)
    try:
        Z = np.broadcast_to(np.asarray(g(X, Y)).real, X.shape).astype(float)
    except (MError, ValueError):
        Z = np.array([[float(np.asarray(g(x, y)).real.flat[0]) for x, y in zip(r, s)] for r, s in zip(X, Y)])
    return X, Y, Z


@builtin("fsurf", "fsurf(@(x, y) x.^2 + y.^2, [xmin xmax ymin ymax])")
def _fsurf(it, a, n):
    need("fsurf", a, 1)
    axes3d(it).plot_surface(*grid(it, a[0], interval(a, 1, [-5, 5]), 40), cmap="parula", edgecolor="#3a4458", linewidth=0.2)


@builtin("fcontour", "fcontour(@(x, y) x.^2 - y.^2, [xmin xmax ymin ymax])")
def _fcontour(it, a, n):
    need("fcontour", a, 1)
    stat(it).contour(*grid(it, a[0], interval(a, 1, [-5, 5]), 100), 10, cmap="parula")


@builtin("fimplicit", "fimplicit(@(x, y) x.^2 + y.^2 - 1, [xmin xmax ymin ymax])")
def _fimplicit(it, a, n):
    need("fimplicit", a, 1)
    stat(it).contour(*grid(it, a[0], interval(a, 1, [-5, 5]), 300), [0.0], colors="C0")


@builtin("ezplot", "ezplot(@(x) sin(x), [a b])")
def _ezplot(it, a, n):
    need("ezplot", a, 1)
    BUILTINS["fplot"](it, a[:2], 0)


alias_surf = builtin("ezsurf", "ezsurf(@(x, y) x.*y, [a b])")(lambda it, a, n: _fsurf(it, a, n))


# ------------------------------------------------------------------ axes et annotations
def values_of(v):
    return real(v).flatten()


def labels(name, axis):
    @builtin(name, f"{name}(textes)")
    def f(it, a, n):
        ax = it.figures.axes()
        if not hasattr(ax, axis + "axis"):
            raise MError(f"{name} : ce graphique n'a pas d'axe {axis} (tracez d'abord en 3D).")
        target = getattr(ax, axis + "axis")
        items = texts(a[0]) if isinstance(a[0], (Cell, Char)) else [f"{v:g}" for v in values_of(a[0])]
        ticks = target.get_majorticklocs()
        low, high = sorted(target.get_view_interval())
        ticks = [t for t in ticks if low <= t <= high]
        if len(ticks) != len(items):
            ticks = np.linspace(low, high, len(items)) if len(ticks) < len(items) else ticks[:len(items)]
        target.set_ticks(ticks, labels=items)


labels("xticklabels", "x")
labels("yticklabels", "y")
labels("zticklabels", "z")


def angle(name, axis):
    @builtin(name, f"{name}(angle)")
    def f(it, a, n):
        it.figures.axes().tick_params(axis=axis, labelrotation=float(scalar(a[0])))


angle("xtickangle", "x")
angle("ytickangle", "y")


@builtin("subtitle", "subtitle('texte')")
def _subtitle(it, a, n):
    ax = it.figures.axes()
    current = ax.get_title()
    ax.set_title((current + "\n" if current else "") + text_of(a[0]), fontsize="medium")


@builtin("caxis", "caxis([min max])  // limites de l'échelle de couleurs")
def _caxis(it, a, n):
    lo, hi = values_of(a[0])[:2]
    ax = it.figures.axes()
    for item in list(ax.collections) + list(ax.images):
        if item.get_array() is not None:
            item.set_clim(lo, hi)


builtin("clim", "clim([min max])")(_caxis)


@builtin("daspect", "daspect([x y z])")
def _daspect(it, a, n):
    v = values_of(a[0])
    ax = it.figures.axes()
    if getattr(ax, "name", "") != "3d":
        ax.set_aspect(v[0] / v[1], adjustable="datalim")


@builtin("pbaspect", "pbaspect([x y z])")
def _pbaspect(it, a, n):
    v = values_of(a[0])
    ax = it.figures.axes()
    if getattr(ax, "name", "") == "3d":
        ax.set_box_aspect(tuple(v[:3]))
    else:
        ax.set_box_aspect(v[1] / v[0])


@builtin("rectangle", "rectangle('Position', [x y l h], 'Curvature', c)")
def _rectangle(it, a, n):
    from matplotlib.patches import FancyBboxPatch, Rectangle
    options = {text_of(a[i]).lower(): a[i + 1] for i in range(0, len(a) - 1, 2)}
    x, y, w, h = values_of(options["position"]) if "position" in options else (0, 0, 1, 1)
    face = text_of(options["facecolor"]) if "facecolor" in options and isinstance(options["facecolor"], Char) else "none"
    edge = text_of(options["edgecolor"]) if "edgecolor" in options and isinstance(options["edgecolor"], Char) else "black"
    curve = float(np.max(values_of(options["curvature"]))) if "curvature" in options else 0.0
    ax = it.figures.axes()
    if curve > 0:
        r = min(w, h) * min(curve, 1) / 2
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", facecolor=face, edgecolor=edge))
    else:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=face, edgecolor=edge))
    ax.autoscale_view()


if "cla" not in BUILTINS:
    builtin("cla", "cla")(lambda it, a, n: it.figures.axes().cla())


# ------------------------------------------------------------------ diagrammes
def columns(v):
    x = real(v)
    return [x.flatten()] if 1 in x.shape else [x[:, k] for k in range(x.shape[1])]


@builtin("swarmchart", "swarmchart(x, y)")
def _swarmchart(it, a, n):
    need("swarmchart", a, 2)
    x, y = values_of(a[0]), values_of(a[1])
    offset = np.zeros(x.size)
    for v in np.unique(x):
        same = np.flatnonzero(x == v)
        order = same[np.argsort(y[same])]
        offset[order] = [((k % 7) - 3) * 0.06 for k in range(order.size)]
    stat(it).scatter(x + offset, y, s=18)


@builtin("boxchart", "boxchart(y)")
def _boxchart(it, a, n):
    stat(it).boxplot([c[~np.isnan(c)] for c in columns(a[-1])])


@builtin("heatmap", "heatmap(M) // heatmap(nomsColonnes, nomsLignes, M)")
def _heatmap(it, a, n):
    M = real(a[-1]) if len(a) != 3 else real(a[2])
    limit(*M.shape)
    ax = stat(it)
    image = ax.imshow(M, cmap="parula", aspect="auto")
    ax.figure.colorbar(image, ax=ax)
    if len(a) == 3:
        ax.set_xticks(range(M.shape[1]), texts(a[0]))
        ax.set_yticks(range(M.shape[0]), texts(a[1]))
    else:
        ax.set_xticks(range(M.shape[1]), range(1, M.shape[1] + 1))
        ax.set_yticks(range(M.shape[0]), range(1, M.shape[0] + 1))
    if M.size <= 400:
        middle = (np.nanmin(M) + np.nanmax(M)) / 2
        for (i, j), v in np.ndenumerate(M):
            ax.text(j, i, f"{v:.4g}", ha="center", va="center", fontsize=8, color="black" if v > middle else "white")


@builtin("donutchart", "donutchart(valeurs, noms)")
def _donut(it, a, n):
    v = values_of(a[0])
    ax = stat(it)
    ax.pie(v, labels=texts(a[1]) if len(a) > 1 else None, autopct="%.0f%%", pctdistance=0.8,
           wedgeprops={"width": 0.4, "edgecolor": "white"})
    ax.set_aspect("equal")


@builtin("pareto", "pareto(valeurs, noms)")
def _pareto(it, a, n):
    v = values_of(a[0])
    order = np.argsort(-v, kind="stable")
    names = texts(a[1]) if len(a) > 1 else [str(k + 1) for k in range(v.size)]
    ax = stat(it)
    x = np.arange(v.size)
    ax.bar(x, v[order])
    ax.plot(x, np.cumsum(v[order]), marker="o", color="C1")
    ax.set_xticks(x, [names[k] for k in order])
    ax.set_ylim(0, v.sum() * 1.05 or 1)


@builtin("compass", "compass(u, v)")
def _compass(it, a, n):
    u = numeric(a[0]).flatten()
    z = u if len(a) == 1 else u.real + 1j * values_of(a[1])
    ax = polar(it)
    for value in z:
        ax.annotate("", xy=(np.angle(value), abs(value)), xytext=(0, 0), arrowprops={"arrowstyle": "->", "color": "C0"})
    ax.set_rmax(float(np.max(np.abs(z))) * 1.05 or 1)


def polar(it):
    ax = it.figures.axes(fresh=True)
    if getattr(ax, "name", "") == "polar":
        return ax
    figure, spec = ax.figure, ax.get_subplotspec()
    ax.remove()
    new = figure.add_subplot(spec, projection="polar")
    figure.sca(new)
    return new


@builtin("feather", "feather(u, v)")
def _feather(it, a, n):
    u, v = values_of(a[0]), values_of(a[1])
    x = np.arange(1.0, u.size + 1)
    ax = stat(it)
    ax.quiver(x, np.zeros(u.size), u, v, angles="xy", scale_units="xy", scale=1, color="C0")
    ax.set_xlim(min(0, (x + u).min()), max(u.size + 1, (x + u).max()))
    ax.set_ylim(min(0, v.min()) * 1.1 - 0.1, max(0, v.max()) * 1.1 + 0.1)


@builtin("plotmatrix", "plotmatrix(X)")
def _plotmatrix(it, a, n):
    X = real(a[0])
    k = X.shape[1]
    if k > 8:
        raise MError("plotmatrix : 8 colonnes au plus.")
    figure = it.figures.axes(fresh=True).figure
    figure.clear()
    for i in range(k):
        for j in range(k):
            ax = figure.add_subplot(k, k, i * k + j + 1)
            if i == j:
                ax.hist(X[:, i])
            else:
                ax.scatter(X[:, j], X[:, i], s=6)


@builtin("plotyy", "plotyy(x1, y1, x2, y2)")
def _plotyy(it, a, n):
    need("plotyy", a, 4)
    x1, y1, x2, y2 = (values_of(v) for v in a[:4])
    ax = stat(it)
    ax.plot(x1, y1, color="C0")
    ax.tick_params(axis="y", colors="C0")
    right = ax.twinx()
    right.plot(x2, y2, color="C1")
    right.tick_params(axis="y", colors="C1")


# ------------------------------------------------------------------ couleurs
def rgb(v, name):
    x = numeric(v)
    scale = 255.0 if x.dtype == np.uint8 else 1.0
    x = np.asarray(x, dtype=float) / scale
    if x.shape[-1] != 3:
        raise MError(f"{name} : donnez des couleurs RGB (3 colonnes, ou une image H×L×3).")
    return x


@builtin("rgb2gray", "G = rgb2gray(RGB)")
def _rgb2gray(it, a, n):
    g = rgb(a[0], "rgb2gray") @ np.array([0.298936021293776, 0.587043074451121, 0.114020904255103])
    if numeric(a[0]).ndim == 2:                                  # palette n×3 : le résultat reste une palette
        return mat(np.repeat(g.reshape((-1, 1)), 3, axis=1))
    return mat(g)


@builtin("rgb2hsv", "HSV = rgb2hsv(RGB)")
def _rgb2hsv(it, a, n):
    from matplotlib.colors import rgb_to_hsv
    return mat(rgb_to_hsv(np.clip(rgb(a[0], "rgb2hsv"), 0, 1)))


@builtin("hsv2rgb", "RGB = hsv2rgb(HSV)")
def _hsv2rgb(it, a, n):
    from matplotlib.colors import hsv_to_rgb
    return mat(hsv_to_rgb(np.clip(rgb(a[0], "hsv2rgb"), 0, 1)))


@builtin("im2double", "D = im2double(I)")
def _im2double(it, a, n):
    x = numeric(a[0])
    top = np.iinfo(x.dtype).max if x.dtype.kind in "ui" else 1
    return mat(np.asarray(x, dtype=float) / top)
