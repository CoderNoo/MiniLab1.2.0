"""Dates (1.3.0) : datenum avec texte et formats, datestr sur une liste, datevec, addtodate, eomday.
Une date est un nombre (jours depuis l'an 0, comme dans MATLAB) : on peut donc la trier, soustraire et tracer."""
import calendar
import datetime
import re

import numpy as np

from .analyse import MError
from .valeurs import Char, Cell, num, numeric
from .fonctions import BUILTINS, builtin
from .fonctions_extra import _datenum as _old_datenum, _datestr as _old_datestr, to_datetime, EN_MONTHS, as_text

TOKENS = [("yyyy", r"(?P<y>\d{4})"), ("yy", r"(?P<y2>\d{2})"), ("mmmm", r"(?P<mon>[A-Za-z]+)"), ("mmm", r"(?P<mon>[A-Za-z]{3})"),
          ("mm", r"(?P<m>\d{1,2})"), ("dd", r"(?P<d>\d{1,2})"), ("HH", r"(?P<H>\d{1,2})"), ("MM", r"(?P<M>\d{1,2})"), ("SS", r"(?P<S>\d{1,2}(?:\.\d+)?)")]
DEFAULTS = ["yyyy-mm-dd HH:MM:SS", "yyyy-mm-dd", "yyyy/mm/dd", "dd-mmm-yyyy HH:MM:SS", "dd-mmm-yyyy", "dd/mm/yyyy", "mm/dd/yyyy", "yyyy-mm-dd HH:MM", "HH:MM:SS"]


def regex_of(fmt):
    out, i = "", 0
    while i < len(fmt):
        for token, rx in TOKENS:
            if fmt.startswith(token, i):
                out += rx
                i += len(token)
                break
        else:
            out += re.escape(fmt[i])
            i += 1
    return re.compile("^\\s*" + out + "\\s*$")


def parse_text(text, fmt=None):
    for f in ([fmt] if fmt else DEFAULTS):
        m = regex_of(f).match(text)
        if not m:
            continue
        g = m.groupdict()
        year = int(g["y"]) if g.get("y") else (2000 + int(g["y2"]) if g.get("y2") else datetime.date.today().year)
        if g.get("mon"):
            names = [x[:3].lower() for x in EN_MONTHS]
            if g["mon"][:3].lower() not in names:
                continue
            month = names.index(g["mon"][:3].lower()) + 1
        else:
            month = int(g.get("m") or 1)
        day = int(g.get("d") or 1)
        try:
            datetime.date(year, month, day)
        except ValueError:
            continue
        return [year, month, day, int(g.get("H") or 0), int(g.get("M") or 0), float(g.get("S") or 0)]
    raise MError(f"Date illisible : « {text} ». Précisez le format, par exemple datenum('10/12/2026', 'dd/mm/yyyy').")


def number_of(parts):
    parts = [float(x) for x in parts] + [0.0] * (6 - len(parts))
    y, m, d, h, mi, s = parts[:6]
    year, month = int(y) + (int(m) - 1) // 12, (int(m) - 1) % 12 + 1
    base = datetime.date(year, month, 1).toordinal() + 366
    return base + d - 1 + (h + (mi + s / 60.0) / 60.0) / 24.0


def column_of(values):
    return num(np.array(values, dtype=float).reshape(-1, 1)) if len(values) != 1 else num(values[0])


_datenum_old = BUILTINS["datenum"]


@builtin("datenum", "n = datenum(annee, mois, jour, h, min, s) // n = datenum([a m j]) // n = datenum('2026-12-10') // n = datenum('10/12/2026', 'dd/mm/yyyy')")
def _datenum(it, a, n):
    if a and isinstance(a[0], Char):
        fmt = as_text(a[1]) if len(a) > 1 else None
        return num(number_of(parse_text(a[0].text(), fmt)))
    if a and isinstance(a[0], Cell):
        fmt = as_text(a[1]) if len(a) > 1 else None
        return column_of([number_of(parse_text(c.text(), fmt)) for c in a[0].a.flatten(order="F")])
    if len(a) == 1 and isinstance(a[0], np.ndarray) and a[0].ndim == 2 and a[0].shape[0] > 1 and a[0].shape[1] in (3, 6):
        return column_of([number_of(row) for row in a[0]])
    if len(a) == 1 and isinstance(a[0], np.ndarray) and a[0].shape[1:] and a[0].shape[1] in (3, 6):
        return num(number_of(a[0].flatten()))
    if len(a) == 1:                                    # datenum(n) : déjà un numéro de jour
        return a[0]
    return _datenum_old(it, a, n)


_datestr_old = BUILTINS["datestr"]


@builtin("datestr", "s = datestr(n) // s = datestr(n, 'yyyy-mm-dd HH:MM:SS') // s = datestr(liste_de_dates)")
def _datestr(it, a, n):
    first = numeric(a[0]) if not isinstance(a[0], Char) else None
    if isinstance(a[0], Char):
        a = [num(number_of(parse_text(a[0].text())))] + list(a[1:])
        first = a[0]
    if first.size == 1:
        return _datestr_old(it, a, n)
    lines = [_datestr_old(it, [num(float(x))] + list(a[1:]), 1).text() for x in first.flatten(order="F")]
    width = max(len(s) for s in lines)
    return Char([[ord(c) for c in s.ljust(width)] for s in lines])


@builtin("datevec", "v = datevec(n) // v = datevec('2026-12-10')")
def _datevec(it, a, n):
    values = []
    if isinstance(a[0], Char):
        values = [number_of(parse_text(a[0].text(), as_text(a[1]) if len(a) > 1 else None))]
    elif isinstance(a[0], Cell):
        values = [number_of(parse_text(c.text())) for c in a[0].a.flatten(order="F")]
    else:
        values = [float(x) for x in numeric(a[0]).flatten(order="F")]
    rows = []
    for v in values:
        d = to_datetime(v)
        rows.append([d.year, d.month, d.day, d.hour, d.minute, d.second + d.microsecond / 1e6])
    out = np.array(rows, dtype=float)
    if n >= 2:
        return [num(out[:, k].reshape(-1, 1) if len(rows) > 1 else out[0, k]) for k in range(min(n, 6))]
    return num(out)


UNITS = {"year": "year", "years": "year", "month": "month", "months": "month", "day": "day", "days": "day", "hour": "hour", "hours": "hour",
         "minute": "minute", "minutes": "minute", "second": "second", "seconds": "second", "millisecond": "ms", "milliseconds": "ms"}


@builtin("addtodate", "d2 = addtodate(d, quantite, 'year' | 'month' | 'day' | 'hour' | 'minute' | 'second')")
def _addtodate(it, a, n):
    unit = UNITS.get(as_text(a[2]).lower())
    if unit is None:
        raise MError("addtodate : unité inconnue (year, month, day, hour, minute, second, millisecond).")
    d, q = numeric(a[0]), numeric(a[1])
    d, q = np.broadcast_arrays(d.astype(float), q.astype(float))
    out = np.zeros(d.shape)
    for idx in np.ndindex(d.shape):
        value, amount = float(d[idx]), float(q[idx])
        if unit in ("year", "month"):
            moment = to_datetime(value)
            months = moment.year * 12 + moment.month - 1 + int(amount) * (12 if unit == "year" else 1)
            year, month = months // 12, months % 12 + 1
            day = min(moment.day, calendar.monthrange(year, month)[1])      # 31 janvier + 1 mois = 28/29 février
            value = number_of([year, month, day, moment.hour, moment.minute, moment.second + moment.microsecond / 1e6])
        else:
            value += amount / {"day": 1, "hour": 24, "minute": 1440, "second": 86400, "ms": 86400000}[unit]
        out[idx] = value
    return num(out)


@builtin("eomday", "j = eomday(annee, mois)")
def _eomday(it, a, n):
    y, m = np.broadcast_arrays(numeric(a[0]).astype(float), numeric(a[1]).astype(float))
    out = np.zeros(y.shape)
    for idx in np.ndindex(y.shape):
        if not 1 <= m[idx] <= 12:
            raise MError("eomday : le mois doit être compris entre 1 et 12.")
        out[idx] = calendar.monthrange(int(y[idx]), int(m[idx]))[1]
    return num(out)
