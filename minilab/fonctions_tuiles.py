"""tiledlayout, nexttile et bar3 (1.3.7)."""
import numpy as np

from .analyse import MError
from .valeurs import Char, numeric
from .fonctions import builtin, integer
from .fonctions_plus import axes3d


def current(it):
    figures = it.figures
    return figures.figs[figures.current] if figures.current in figures.figs else figures.figure(1)


@builtin("tiledlayout", "tiledlayout(m, n) // tiledlayout('flow')")
def _tiledlayout(it, a, n):
    if n:
        raise MError("tiledlayout : la poignée n'est pas prise en charge ; écrivez tiledlayout(m, n) sans « t = » "
                     "et utilisez sgtitle pour un titre commun.")
    a = list(a)
    while len(a) >= 2 and isinstance(a[-2], Char) and a[-2].text().lower() in ("tilespacing", "padding"):
        del a[-2:]                                  # réglages d'espacement : acceptés, la mise en page est automatique
    if len(a) == 1 and isinstance(a[0], Char) and a[0].text().lower() in ("flow", "vertical", "horizontal"):
        grid = a[0].text().lower()
    elif len(a) == 2:
        grid = (integer(a[0]), integer(a[1]))
        if min(grid) < 1 or grid[0] * grid[1] > 100:
            raise MError("tiledlayout : de 1 à 100 cases.")
    else:
        raise MError("tiledlayout(m, n) ou tiledlayout('flow').")
    fig = current(it)
    fig.clear()
    fig.tiles = {"grid": grid, "next": 1, "axes": {}}
    it.figures.dirty.add(it.figures.current)


def flow_grid(count, mode):
    if mode == "vertical":
        return count, 1
    if mode == "horizontal":
        return 1, count
    columns = int(np.ceil(np.sqrt(count)))
    return int(np.ceil(count / columns)), columns


@builtin("nexttile", "nexttile // nexttile(k) // nexttile([lignes colonnes])")
def _nexttile(it, a, n):
    fig = current(it)
    if not getattr(fig, "tiles", None) or (fig.tiles["axes"] and not fig.axes):     # pas de grille, ou figure effacée depuis
        fig.tiles = {"grid": "flow", "next": 1, "axes": {}}
    tiles = fig.tiles
    span, number = (1, 1), None
    for v in a:
        values = numeric(v).flatten()
        if values.size == 2:
            span = (int(values[0]), int(values[1]))
        else:
            number = integer(v)
    flowing = isinstance(tiles["grid"], str)
    number = number or tiles["next"]
    if flowing:
        if span != (1, 1):
            raise MError("nexttile([l c]) demande une grille fixe : tiledlayout(m, n).")
        rows, columns = flow_grid(max([number, *tiles["axes"]]), tiles["grid"])
    else:
        rows, columns = tiles["grid"]
    row, column = divmod(number - 1, columns)
    if number < 1 or row + span[0] > rows or column + span[1] > columns or min(span) < 1:
        raise MError(f"nexttile : la case demandée sort de la grille {rows}x{columns}.")
    if number in tiles["axes"] and tiles["axes"][number] in fig.axes:
        fig.sca(tiles["axes"][number])
    else:
        spec = fig.add_gridspec(rows, columns)
        ax = fig.add_subplot(spec[row:row + span[0], column:column + span[1]])
        tiles["axes"][number] = ax
        if flowing:                                  # la grille grandit : replacer les cases déjà tracées
            for k, old in tiles["axes"].items():
                if old is not ax:
                    r, c = divmod(k - 1, columns)
                    old.set_subplotspec(spec[r, c])
        fig.sca(ax)
    last = (row + span[0] - 1) * columns + column + span[1]
    tiles["next"] = max(tiles["next"], (number + span[1]) if span == (1, 1) or span[0] == 1 else last + 1)
    it.figures.dirty.add(it.figures.current)


@builtin("bar3", "bar3(Z) // bar3(y, Z)")
def _bar3(it, a, n):
    if not 1 <= len(a) <= 2:
        raise MError("bar3(Z) ou bar3(y, Z).")
    z = np.asarray(numeric(a[-1]), dtype=float)
    z = z.reshape(-1, 1) if 1 in z.shape else z
    y = np.asarray(numeric(a[0]), dtype=float).ravel() if len(a) == 2 else np.arange(1, z.shape[0] + 1, dtype=float)
    if y.size != z.shape[0] or z.size > 2000 or not z.size:
        raise MError("bar3 : autant de positions y que de lignes de Z, et 2000 barres au maximum.")
    ax = axes3d(it)                                  # garde la case courante d'une grille tiledlayout ou subplot
    if it.figures.current not in it.figures.holding:
        ax.clear()
    for k in range(z.shape[1]):
        ax.bar3d(k + 0.6, y - 0.4, 0, 0.8, 0.8, z[:, k], shade=True)
    ax.set_xticks(np.arange(1, z.shape[1] + 1))
    ax.set_yticks(y)
    it.figures.dirty.add(it.figures.current)
