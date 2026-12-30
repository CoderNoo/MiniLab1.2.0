"""Fonctions de dates et de durées (1.3.5), et prise en charge des dates par les fonctions déjà présentes."""
import datetime as dt

import numpy as np

from .analyse import MError
from .valeurs import Char, Cell, num, numeric
from .fonctions import BUILTINS, builtin
from .fonctions_dates import number_of, parse_text
from .fonctions_extra import as_text
from .temps import (Temporal, DateTime, Duration, CalDur, CAL, DATENUM_1970, MOIS, JOURS, UNITES, FIELDS, moment, seconds_of,
                    parse_date, from_parts, as_datetime, as_value, cal, add_calendar, part, operate)


def options(a, names):
    """Sépare les paires 'Nom', valeur placées à la fin."""
    values, opts = list(a), {}
    while len(values) >= 2 and isinstance(values[-2], Char) and values[-2].text().lower() in names:
        opts[values[-2].text().lower()] = values[-1]
        values = values[:-2]
    return values, opts


def numbers(v):
    return np.real(numeric(v)).astype(float)


def as_size(a):
    if not a:
        return 1, 1
    dims = [int(numbers(v).flat[0]) for v in a] if len(a) > 1 else [int(x) for x in numbers(a[0]).flatten()]
    if len(dims) == 1:
        dims *= 2
    r, c = max(dims[0], 0), max(dims[1], 0)
    if r * c > 1_000_000:
        raise MError("Tableau demandé trop grand.")
    return r, c


@builtin("datetime", "t = datetime // t = datetime(2026, 12, 28) // t = datetime('28/12/2026', 'InputFormat', 'dd/MM/yyyy')",
         "Date et heure")
def _datetime(it, a, n):
    values, opts = options(a, ("format", "inputformat", "convertfrom", "timezone"))
    if "timezone" in opts and as_text(opts["timezone"]):
        raise MError("datetime : les fuseaux horaires ne sont pas pris en charge ; les heures sont celles de votre ordinateur.")
    fmt = as_text(opts["format"]) if "format" in opts else None
    if fmt == "default":
        fmt = None
    pattern = as_text(opts["inputformat"]) if "inputformat" in opts else None
    if "convertfrom" in opts:
        kind = as_text(opts["convertfrom"]).lower()
        x = numbers(values[0])
        if kind == "datenum":
            return DateTime((x - DATENUM_1970) * 86400.0, fmt)
        if kind == "posixtime":
            return DateTime(x, fmt)
        if kind == "excel":
            return DateTime((x - 25569.0) * 86400.0, fmt)
        if kind == "yyyymmdd":
            v = np.round(x)
            return from_parts([v // 10000, v // 100 % 100, v % 100], fmt)
        raise MError("ConvertFrom : 'datenum', 'posixtime', 'excel' ou 'yyyymmdd'.")
    if not values:
        now = dt.datetime.now().replace(microsecond=0)
        return DateTime(seconds_of(now), fmt)
    first = values[0]
    if len(values) == 1:
        if isinstance(first, DateTime):
            return DateTime(first.a, fmt or first.fmt)
        if isinstance(first, Char):
            word = first.text().strip().lower()
            today = dt.datetime.combine(dt.date.today(), dt.time())
            days = {"today": 0, "tomorrow": 1, "yesterday": -1}
            if not pattern and word in days:
                return DateTime(seconds_of(today) + days[word] * 86400.0, fmt)
            if not pattern and word == "now":
                return DateTime(seconds_of(dt.datetime.now().replace(microsecond=0)), fmt)
            return DateTime(parse_date(first.text(), pattern), fmt)
        if isinstance(first, Cell):
            out = np.zeros(first.a.shape)
            for i in np.ndindex(first.a.shape):
                out[i] = parse_date(as_text(first.a[i]), pattern)
            return DateTime(out, fmt)
        M = numbers(first)
        if M.ndim == 2 and M.shape[1] in (3, 6):
            return from_parts([M[:, k:k + 1] for k in range(M.shape[1])], fmt)
        raise MError("datetime : un nombre seul n'est pas une date. Écrivez datetime(x, 'ConvertFrom', 'datenum').")
    if len(values) in (3, 6, 7):
        return from_parts([numbers(v) for v in values], fmt)
    raise MError("datetime attend (année, mois, jour), (année, mois, jour, h, min, s) ou (…, ms), ou un texte.")


@builtin("NaT", "t = NaT // t = NaT(1, 3)", "Date manquante")
def _nat(it, a, n):
    values, opts = options(a, ("format",))
    return DateTime(np.full(as_size(values), np.nan), as_text(opts["format"]) if "format" in opts else None)


@builtin("duration", "d = duration(h, min, s) // d = duration('01:30:00')", "Durée")
def _duration(it, a, n):
    values, opts = options(a, ("format", "inputformat"))
    fmt = as_text(opts["format"]) if "format" in opts else "hh:mm:ss"
    if len(values) == 1 and isinstance(values[0], (Char, Cell)):
        texts = [values[0]] if isinstance(values[0], Char) else list(values[0].a.flatten(order="F"))
        out = []
        for t in texts:
            pieces = as_text(t).strip().split(":")
            try:
                if len(pieces) not in (3, 4):
                    raise ValueError
                h, m, s = (float(x) for x in pieces[-3:])
                out.append((float(pieces[0]) * 86400 if len(pieces) == 4 else 0) + h * 3600 + m * 60 + s)
            except ValueError:
                raise MError(f"duration : texte illisible « {as_text(t)} » (attendu 'hh:mm:ss').")
        shape = (1, 1) if isinstance(values[0], Char) else values[0].a.shape
        return Duration(np.array(out).reshape(shape, order="F"), fmt)
    if len(values) == 1:
        M = numbers(values[0])
        if M.ndim != 2 or M.shape[1] != 3:
            raise MError("duration attend (h, min, s), une matrice à 3 colonnes ou un texte 'hh:mm:ss'.")
        values = [M[:, k:k + 1] for k in range(3)]
    if len(values) not in (3, 4):
        raise MError("duration attend (h, min, s) ou (h, min, s, ms).")
    v = [numbers(x) for x in values] + [0.0]
    return Duration(v[0] * 3600 + v[1] * 60 + v[2] + v[3] / 1000.0, fmt)


def unit_function(name, key, usage):
    size = UNITES[key][0]

    def f(it, a, n):
        x = a[0]
        if isinstance(x, Duration):
            return num(x.a / size)
        if isinstance(x, Char):
            return Duration(_duration(it, [x], 1).a, key)
        return Duration(numbers(x) * size, key)
    builtin(name, usage, "Durée ↔ nombre")(f)


for _name, _key in (("years", "y"), ("days", "d"), ("hours", "h"), ("minutes", "m"), ("seconds", "s"), ("milliseconds", "ms")):
    unit_function(_name, _key, f"d = {_name}(x) // x = {_name}(d)")


def calendar_function(name, field, factor):
    def f(it, a, n):
        x = a[0]
        if isinstance(x, CalDur):
            return num(np.trunc(x.a[field] / factor))
        v = numbers(x)
        if np.any(v[np.isfinite(v)] != np.round(v[np.isfinite(v)])):
            raise MError(f"{name} attend des nombres entiers.")
        return cal(v * factor) if field == "m" else cal(0, v * factor)
    builtin(name, f"c = {name}(n)", "Durée calendaire")(f)


for _name, _field, _factor in (("calyears", "m", 12), ("calquarters", "m", 3), ("calmonths", "m", 1), ("calweeks", "d", 7), ("caldays", "d", 1)):
    calendar_function(_name, _field, _factor)


@builtin("calendarDuration", "c = calendarDuration(annees, mois, jours)", "Durée calendaire")
def _calendar(it, a, n):
    if len(a) != 3 and len(a) != 6:
        raise MError("calendarDuration attend (années, mois, jours) ou (…, h, min, s).")
    v = [numbers(x) for x in a] + [0.0] * 3
    return cal(v[0] * 12 + v[1], v[2], v[3] * 3600 + v[4] * 60 + v[5])


# ------------------------------------------------------------------ composantes
def date_of(v):
    """year(), month()… acceptent un datetime, un numéro de jour (datenum) ou un texte."""
    if isinstance(v, DateTime):
        return v
    if isinstance(v, Char):
        return DateTime((number_of(parse_text(v.text())) - DATENUM_1970) * 86400.0)
    return DateTime((numbers(v) - DATENUM_1970) * 86400.0)


def names_cell(t, pick):
    out = np.empty(t.a.shape, dtype=object)
    for i in np.ndindex(t.a.shape):
        out[i] = Char.of(pick(moment(t.a[i])) if np.isfinite(t.a[i]) else "")
    return Cell(out)


def component(name, plain, modes):
    def f(it, a, n):
        t = date_of(a[0])
        if len(a) == 1:
            return num(part(t, plain))
        mode = as_text(a[1]).lower()
        if mode not in modes:
            raise MError(f"{name} : précision possible : {', '.join(modes)}.")
        kind, get = modes[mode]
        return names_cell(t, get) if kind == "name" else num(part(t, get))
    builtin(name, f"v = {name}(t)", "Composante d'une date")(f)


_dow = lambda d: (d.weekday() + 1) % 7
component("year", lambda d: d.year, {})
component("quarter", lambda d: (d.month + 2) // 3, {})
component("month", lambda d: d.month, {"monthofyear": ("num", lambda d: d.month), "name": ("name", lambda d: MOIS[d.month - 1]),
                                       "shortname": ("name", lambda d: MOIS[d.month - 1][:3])})
component("week", lambda d: (d.timetuple().tm_yday - 1 + _dow(d.replace(month=1, day=1))) // 7 + 1, {})
component("day", lambda d: d.day, {"dayofmonth": ("num", lambda d: d.day), "dayofweek": ("num", lambda d: _dow(d) + 1),
                                   "dayofyear": ("num", lambda d: d.timetuple().tm_yday), "name": ("name", lambda d: JOURS[_dow(d)]),
                                   "shortname": ("name", lambda d: JOURS[_dow(d)][:3])})
component("hour", FIELDS["Hour"], {})
component("minute", FIELDS["Minute"], {})
component("second", FIELDS["Second"], {})


@builtin("ymd", "[a, m, j] = ymd(t)")
def _ymd(it, a, n):
    t = date_of(a[0])
    return [num(part(t, FIELDS[k])) for k in ("Year", "Month", "Day")]


@builtin("hms", "[h, m, s] = hms(t)")
def _hms(it, a, n):
    if isinstance(a[0], Duration):
        s = a[0].a
        return [num(np.fix(s / 3600)), num(np.fix(np.fmod(s, 3600) / 60)), num(np.fmod(s, 60))]
    t = date_of(a[0])
    return [num(part(t, FIELDS[k])) for k in ("Hour", "Minute", "Second")]


@builtin("yyyymmdd", "v = yyyymmdd(t)")
def _yyyymmdd(it, a, n):
    return num(part(date_of(a[0]), lambda d: d.year * 10000 + d.month * 100 + d.day))


@builtin("timeofday", "d = timeofday(t)")
def _timeofday(it, a, n):
    t = as_datetime(a[0])
    return Duration(t.a - np.floor(t.a / 86400.0) * 86400.0)


@builtin("posixtime", "s = posixtime(t)")
def _posixtime(it, a, n):
    return num(as_datetime(a[0]).a)


@builtin("exceltime", "x = exceltime(t)")
def _exceltime(it, a, n):
    return num(as_datetime(a[0]).a / 86400.0 + 25569.0)


@builtin("isdatetime", "isdatetime(x)")
def _isdatetime(it, a, n):
    return np.array([[isinstance(a[0], DateTime)]])


@builtin("isduration", "isduration(x)")
def _isduration(it, a, n):
    return np.array([[isinstance(a[0], Duration)]])


@builtin("iscalendarduration", "iscalendarduration(x)")
def _iscal(it, a, n):
    return np.array([[isinstance(a[0], CalDur)]])


@builtin("isnat", "isnat(t)")
def _isnat(it, a, n):
    if not isinstance(a[0], DateTime):
        raise MError("isnat attend un datetime.")
    return np.isnan(a[0].a)


@builtin("isweekend", "isweekend(t)")
def _isweekend(it, a, n):
    return np.isin(part(date_of(a[0]), lambda d: d.weekday()), (5, 6))


@builtin("isbetween", "tf = isbetween(t, debut, fin)")
def _isbetween(it, a, n):
    if len(a) < 3:
        raise MError("isbetween attend (valeurs, borne inférieure, borne supérieure).")
    x, lo, hi = a[:3]
    if isinstance(x, DateTime):
        return operate(">=", x, lo) & operate("<=", x, hi)
    if isinstance(x, Duration):
        return operate(">=", x, lo) & operate("<=", x, hi)
    return (numbers(x) >= numbers(lo)) & (numbers(x) <= numbers(hi))


@builtin("dateshift", "t2 = dateshift(t, 'start' | 'end', 'month') // dateshift(t, 'dayofweek', 'Monday')")
def _dateshift(it, a, n):
    t = as_datetime(a[0])
    mode = as_text(a[1]).lower()
    if mode == "dayofweek":
        target = a[2]
        if isinstance(target, Char):
            names = [x.lower() for x in JOURS]
            word = target.text().lower()
            if word not in names and word not in ("weekday", "weekend"):
                raise MError("dateshift : jour inconnu (Sunday … Saturday, weekday, weekend).")
            days = {1, 2, 3, 4, 5} if word == "weekday" else {0, 6} if word == "weekend" else {names.index(word)}
        else:
            days = {int(numbers(target).flat[0]) - 1}
        rule = as_text(a[3]).lower() if len(a) > 3 and isinstance(a[3], Char) else "next"
        out = np.full(t.a.shape, np.nan)
        for i in np.ndindex(t.a.shape):
            if not np.isfinite(t.a[i]):
                continue
            d = moment(t.a[i]).replace(hour=0, minute=0, second=0, microsecond=0)
            back = next(k for k in range(7) if _dow(d - dt.timedelta(days=k)) in days)
            forward = next(k for k in range(7) if _dow(d + dt.timedelta(days=k)) in days)
            shift = -back if rule == "previous" else forward if rule == "next" else (-back if back <= forward else forward)
            out[i] = seconds_of(d + dt.timedelta(days=shift))
        return DateTime(out, t.fmt)
    unit = as_text(a[2]).lower()
    if mode not in ("start", "end") or unit not in ("year", "quarter", "month", "week", "day", "hour", "minute", "second"):
        raise MError("dateshift(t, 'start' ou 'end', 'year' | 'quarter' | 'month' | 'week' | 'day' | 'hour' | 'minute' | 'second').")
    out = np.full(t.a.shape, np.nan)
    for i in np.ndindex(t.a.shape):
        if not np.isfinite(t.a[i]):
            continue
        d = moment(t.a[i])
        day = d.replace(hour=0, minute=0, second=0, microsecond=0)
        if unit in ("day", "hour", "minute", "second"):
            size = {"day": 86400.0, "hour": 3600.0, "minute": 60.0, "second": 1.0}[unit]
            low = np.floor(t.a[i] / size + 1e-9) * size
            out[i] = low if mode == "start" or abs(t.a[i] - low) < 5e-7 else low + size
            continue
        if unit == "week":
            start = day - dt.timedelta(days=_dow(d))
            out[i] = seconds_of(start + dt.timedelta(days=0 if mode == "start" else 6))
            continue
        months = {"year": 12, "quarter": 3, "month": 1}[unit]
        first = day.replace(day=1, month=(d.month - 1) // months * months + 1)
        if mode == "start":
            out[i] = seconds_of(first)
        else:
            following = add_calendar(DateTime(seconds_of(first)), cal(months)).a[0, 0]
            out[i] = following - 86400.0
    return DateTime(out, t.fmt)


@builtin("between", "c = between(t1, t2)", "Écart calendaire entre deux dates")
def _between(it, a, n):
    start, stop = np.broadcast_arrays(as_datetime(a[0]).a, as_datetime(a[1]).a)
    out = np.zeros(start.shape, CAL)
    for i in np.ndindex(start.shape):
        if not np.isfinite(start[i] + stop[i]):
            out[i] = (np.nan, np.nan, np.nan)
            continue
        x, y = moment(start[i]), moment(stop[i])
        sign = 1 if y >= x else -1
        months = (y.year - x.year) * 12 + y.month - x.month
        reach = lambda m: add_calendar(DateTime(start[i]), cal(m)).a[0, 0]
        while months and (reach(months) - stop[i]) * sign > 0:
            months -= sign
        rest = stop[i] - reach(months)
        days = np.trunc(rest / 86400.0)
        out[i] = (months, days, rest - days * 86400.0)
    return CalDur(out)


# ------------------------------------------------------------------ fonctions existantes
def wrap(names, make):
    """Ajoute les dates à des fonctions qui existent déjà : make(nom, ancienne) rend la nouvelle."""
    for name in names:
        old = BUILTINS.get(name)
        if old is not None:
            BUILTINS[name] = make(name, old)


def temporal(a):
    return any(isinstance(v, Temporal) for v in a)


def only(handler):
    def make(name, old):
        def f(it, a, n):
            return handler(name, old, it, a, n) if temporal(a) else old(it, a, n)
        return f
    return make


def first_of(result):
    if isinstance(result, (list, tuple)):
        return list(result)
    return [result]


def same_type(name, old, it, a, n):
    """min, max, sort, reshape… : calcul sur les nombres, puis retour au même type."""
    model = next(v for v in a if isinstance(v, Temporal))
    if isinstance(model, CalDur):
        if name in ("reshape", "repmat", "fliplr", "flipud", "circshift", "transpose"):
            index = num(np.arange(model.a.size, dtype=float).reshape(model.a.shape, order="F") + 1)
            moved = first_of(old(it, [index] + list(a[1:]), 1))[0]
            return model.new(model.a.flatten(order="F")[moved.astype(int) - 1])
        raise MError(f"{name} n'est pas défini pour une durée calendaire.")
    if name in ("sum", "cumsum") and isinstance(model, DateTime):
        raise MError(f"{name} n'a pas de sens sur des dates (additionner des dates).")
    raw = []
    for v in a:
        if isinstance(v, Temporal):
            if type(v) is not type(model):
                raise MError(f"{name} : ne mélangez pas des dates et des durées.")
            raw.append(v.a)
        else:
            raw.append(v)
    out = first_of(old(it, raw, n))
    out[0] = model.new(out[0])
    return out


wrap(("min", "max", "mean", "median", "mode", "sort", "unique", "reshape", "repmat", "fliplr", "flipud", "circshift",
      "transpose", "sum", "cumsum"), only(same_type))


def differences(name, old, it, a, n):
    t = a[0]
    if isinstance(t, CalDur):
        raise MError(f"{name} n'est pas défini pour une durée calendaire.")
    return Duration(first_of(old(it, [t.a] + list(a[1:]), 1))[0], None if isinstance(t, DateTime) else t.fmt)


wrap(("diff", "std"), only(differences))


def whole_units(name, old, it, a, n):
    d = a[0]
    if not isinstance(d, Duration):
        raise MError(f"{name} : utilisez dateshift pour arrondir des dates.")
    size = UNITES[d.fmt][0] if d.fmt in UNITES else 1.0
    return d.new(first_of(old(it, [d.a / size] + list(a[1:]), 1))[0] * size)


wrap(("abs", "round", "floor", "ceil", "fix"), only(whole_units))


def count(name, old, it, a, n):
    v = a[0]
    if not isinstance(v, Temporal):
        return old(it, a, n)
    if name == "isempty":
        return np.array([[v.a.size == 0]])
    if name == "numel":
        return num(float(v.a.size))
    if name == "length":
        return num(float(max(v.a.shape) if v.a.size else 0))
    values = np.isnan(v.a["m"]) if isinstance(v, CalDur) else np.isnan(v.a)
    return values


wrap(("isempty", "numel", "length", "isnan"), only(count))


def equal(name, old, it, a, n):
    first = a[0]
    same = all(type(v) is type(first) and v.a.shape == first.a.shape and bool(np.all(v.a == first.a)) for v in a[1:])
    return np.array([[same]])


wrap(("isequal",), only(equal))


def texts(name, old, it, a, n):
    v = a[0]
    if not isinstance(v, Temporal):
        return old(it, a, n)
    if len(a) > 1:
        v = DateTime(v.a, as_text(a[1])) if isinstance(v, DateTime) else v
    value = as_value(v)
    if name == "cellstr" and isinstance(value, Char):
        box = np.empty((1, 1), dtype=object)
        box[0, 0] = value
        return Cell(box)
    if name == "char" and isinstance(value, Cell):
        items = [x.text() for x in value.a.flatten(order="F")]
        width = max(map(len, items))
        return Char([[ord(c) for c in s.ljust(width)] for s in items])
    return value


wrap(("char", "string", "cellstr", "num2str"), only(texts))


def printing(name, old, it, a, n):
    out = []
    for v in a:
        if isinstance(v, Temporal):
            value = as_value(v)
            out += [value] if isinstance(value, Char) else list(value.a.flatten(order="F"))
        else:
            out.append(v)
    return old(it, out, n)


wrap(("sprintf", "fprintf", "strcat", "error", "warning"), only(printing))


def day_numbers(name, old, it, a, n):
    """datestr, datenum, datevec, weekday, eomday, addtodate reçoivent le numéro de jour équivalent."""
    out = []
    for v in a:
        if isinstance(v, DateTime):
            out.append(num(v.a / 86400.0 + DATENUM_1970))
        elif isinstance(v, Duration):
            out.append(num(v.a / 86400.0))
        else:
            out.append(v)
    return old(it, out, n)


wrap(("datestr", "datenum", "datevec", "weekday"), only(day_numbers))


def spaced(name, old, it, a, n):
    if not (temporal(a[:2])):
        return old(it, a, n)
    lo, hi = a[0], a[1]
    if isinstance(lo, DateTime) or isinstance(hi, DateTime):
        model = lo if isinstance(lo, DateTime) else hi
        lo, hi = as_datetime(lo, model), as_datetime(hi, model)
    else:
        model = lo if isinstance(lo, Duration) else hi
        lo = lo if isinstance(lo, Duration) else Duration(numbers(lo) * 86400.0)
        hi = hi if isinstance(hi, Duration) else Duration(numbers(hi) * 86400.0)
    count_ = int(numbers(a[2]).flat[0]) if len(a) > 2 else 100
    return model.new(np.linspace(lo.a.flat[0], hi.a.flat[0], count_).reshape((1, -1)))


wrap(("linspace",), only(spaced))


def drawing(name, old, it, a, n):
    """Tracés : les dates deviennent des positions, l'axe est ensuite gradué en dates."""
    import matplotlib.dates as mdates
    out, dated = [], {}
    position = 0
    for v in a:
        if isinstance(v, Char):
            out.append(v)
            continue
        if isinstance(v, DateTime):
            out.append(num(v.a / 86400.0))
        elif isinstance(v, Duration):
            unit = v.fmt if v.fmt in UNITES else "h" if v.fmt.startswith("hh") else "m" if v.fmt.startswith("mm") else "d"
            out.append(num(v.a / UNITES[unit][0]))
        else:
            out.append(v)
        if isinstance(v, Temporal):
            dated[position] = v
        position += 1
    result = old(it, out, n)
    ax = it.figures.axes()
    data_args = position
    for where, v in dated.items():
        horizontal = where % 2 == 0 and data_args > 1
        axis = ax.xaxis if horizontal else ax.yaxis
        if isinstance(v, DateTime):
            locator = mdates.AutoDateLocator()
            axis.set_major_locator(locator)
            axis.set_major_formatter(mdates.ConciseDateFormatter(locator))
    return result


wrap(("plot", "scatter", "stem", "stairs", "area", "bar", "semilogy"), only(drawing))


def limits(name, old, it, a, n):
    return old(it, [num(v.a / 86400.0) if isinstance(v, DateTime) else v for v in a], n)


wrap(("xlim", "ylim", "xticks", "yticks", "xline"), only(limits))
