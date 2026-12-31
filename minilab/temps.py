"""datetime, duration et calendarDuration (1.3.5), comme dans MATLAB (sans les fuseaux horaires).

Un datetime garde des secondes depuis le 1er janvier 1970 (NaN = NaT), une durée des secondes, une durée
calendaire des mois, des jours et des secondes (un mois n'a pas de longueur fixe).  Toujours un tableau 2D
« a », pour que l'indexation, la concaténation et les tailles marchent comme ailleurs."""
import calendar
import datetime as dt
import re

import numpy as np

from .analyse import MError
from .valeurs import Char, Cell, num, numeric

EPOCH = dt.datetime(1970, 1, 1)
DATENUM_1970 = 719529.0
MOIS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
JOURS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
UNITES = {"y": (31556952.0, "yr"), "d": (86400.0, "day"), "h": (3600.0, "hr"), "m": (60.0, "min"), "s": (1.0, "sec"),
          "ms": (0.001, "msec")}
CAL = np.dtype([("m", "f8"), ("d", "f8"), ("s", "f8")])


# ------------------------------------------------------------------ types
class Temporal:
    fmt = None

    def __init__(self, a, fmt=None):
        a = np.asarray(a, dtype=self.dtype)
        self.a = a.reshape((1, -1)) if a.ndim == 1 else a.reshape((1, 1)) if a.ndim == 0 else a
        if fmt is not None:
            self.fmt = fmt

    def new(self, a):
        return type(self)(a, self.fmt)

    def texts(self):
        """Tableau (même forme) des valeurs écrites."""
        out = np.empty(self.a.shape, dtype=object)
        one = self.writer()
        for i in np.ndindex(self.a.shape):
            out[i] = one(self.a[i])
        return out


class DateTime(Temporal):
    kind = "datetime"
    dtype = float

    def pattern(self):
        if self.fmt:
            return self.fmt
        values = self.a[np.isfinite(self.a)]
        midnight = np.all(np.abs(values - np.round(values / 86400.0) * 86400.0) < 5e-4)
        return "dd-MMM-yyyy" if midnight else "dd-MMM-yyyy HH:mm:ss"

    def writer(self):
        pattern = self.pattern()
        return lambda s: "NaT" if not np.isfinite(s) else format_date(moment(s), pattern)


class Duration(Temporal):
    kind = "duration"
    dtype = float
    fmt = "hh:mm:ss"

    def writer(self):
        return lambda s: format_duration(float(s), self.fmt)


class CalDur(Temporal):
    kind = "calendarDuration"
    dtype = CAL

    def writer(self):
        return format_calendar


def moment(seconds):
    try:
        return EPOCH + dt.timedelta(microseconds=round(float(seconds) * 1e6))
    except (OverflowError, ValueError):
        raise MError("Date hors limites : les années vont de 1 à 9999.")


def seconds_of(d):
    return (d - EPOCH).total_seconds()


# ------------------------------------------------------------------ écriture et lecture
TOKEN = re.compile(r"'(?:[^']|'')*'|y+|M+|d+|e+|H+|h+|m+|s+|S+|a|D+|Q+|.", re.S)


def format_date(d, pattern):
    out = []
    for tok in TOKEN.findall(pattern):
        c, n = tok[0], len(tok)
        if c == "'":
            out.append(tok[1:-1].replace("''", "'") or "'")
        elif c == "y":
            out.append(f"{d.year % 100:02d}" if n == 2 else f"{d.year:04d}" if n >= 4 else str(d.year))
        elif c == "M":
            out.append(MOIS[d.month - 1] if n >= 4 else MOIS[d.month - 1][:3] if n == 3 else str(d.month).zfill(n))
        elif c == "d":
            out.append(str(d.day).zfill(n))
        elif c == "e":
            name = JOURS[(d.weekday() + 1) % 7]
            out.append(name if n >= 4 else name[:3])
        elif c == "H":
            out.append(str(d.hour).zfill(n))
        elif c == "h":
            out.append(str(d.hour % 12 or 12).zfill(n))
        elif c == "m":
            out.append(str(d.minute).zfill(n))
        elif c == "s":
            out.append(str(d.second).zfill(n))
        elif c == "S":
            out.append(f"{d.microsecond:06d}".ljust(n, "0")[:n])
        elif c == "a":
            out.append("AM" if d.hour < 12 else "PM")
        elif c == "D":
            out.append(str(d.timetuple().tm_yday).zfill(n))
        elif c == "Q":
            out.append(("Q" if n >= 3 else "") + str((d.month + 2) // 3))
        else:
            out.append(tok)
    return "".join(out)


def input_regex(pattern):
    groups = {"y": "y", "M": "M", "d": "d", "H": "H", "h": "H", "m": "m", "s": "s", "S": "S", "a": "a"}
    out, used = "", set()
    for tok in TOKEN.findall(pattern):
        c, n = tok[0], len(tok)
        if c == "'":
            out += re.escape(tok[1:-1])
        elif c == "e":
            out += r"[A-Za-z]+"
        elif c in groups and groups[c] not in used:
            used.add(groups[c])
            rx = (r"[A-Za-z]{3,}" if c == "M" and n >= 3 else r"\d{4}" if c == "y" and n >= 3 else r"\d{2}" if c == "y" and n == 2
                  else r"\d+" if c in "yS" else r"[AaPp][Mm]" if c == "a" else r"\d{1,2}")
            out += f"(?P<{groups[c]}>{rx})"
        else:
            out += re.escape(tok)
    return re.compile(r"^\s*" + out + r"\s*$")


AUTO = [p + t for p in ("yyyy-MM-dd", "dd-MMM-yyyy", "yyyy/MM/dd", "MM/dd/yyyy", "dd/MM/yyyy", "MMMM d, yyyy")
        for t in ("", " HH:mm:ss", " HH:mm")] + ["yyyy-MM-dd'T'HH:mm:ss", "yyyy-MM-dd HH:mm:ss.SSS"]


def parse_date(text, pattern=None):
    for p in ([pattern] if pattern else AUTO):
        m = input_regex(p).match(text)
        if not m:
            continue
        g = m.groupdict()
        year = int(g["y"]) if g.get("y") else dt.date.today().year
        if g.get("y") and len(g["y"]) == 2:
            year += 2000 if year < 50 else 1900
        month = g.get("M") or "1"
        if month.isdigit():
            month = int(month)
        else:
            names = [x[:3].lower() for x in MOIS]
            if month[:3].lower() not in names:
                continue
            month = names.index(month[:3].lower()) + 1
        hour = int(g.get("H") or 0)
        if g.get("a"):
            hour = hour % 12 + (12 if g["a"].lower() == "pm" else 0)
        try:
            return seconds_of(dt.datetime(year, month, int(g.get("d") or 1), hour, int(g.get("m") or 0), int(g.get("s") or 0),
                                          int((g.get("S") or "0").ljust(6, "0")[:6])))
        except ValueError:
            continue
    hint = f" au format « {pattern} »" if pattern else ""
    raise MError(f"Date illisible{hint} : « {text} ». Exemple : datetime('12/10/2026', 'InputFormat', 'dd/MM/yyyy').")


def format_duration(s, fmt):
    if np.isnan(s):
        return "NaN"
    if np.isinf(s):
        return "Inf" if s > 0 else "-Inf"
    if fmt in UNITES:
        size, name = UNITES[fmt]
        value = s / size
        text = str(int(value)) if value == int(value) and abs(value) < 1e15 else f"{value:.5g}"
        return f"{text} {name}" + ("s" if name == "day" and value != 1 else "")
    sign, s = ("-" if s < 0 else ""), abs(s)
    digits = len(fmt.split(".")[1]) if "." in fmt else 0
    total = round(s * 10 ** digits)
    whole, frac = divmod(total, 10 ** digits)
    base = fmt.split(".")[0]
    h, rest = divmod(whole, 3600)
    m, sec = divmod(rest, 60)
    if base == "mm:ss":
        out = f"{whole // 60:02d}:{sec:02d}"
    elif base == "hh:mm":
        out = f"{h:02d}:{m:02d}"
    elif base.startswith("dd"):
        d, h = divmod(h, 24)
        out = f"{d}:{h:02d}:{m:02d}:{sec:02d}"
    else:
        out = f"{h:02d}:{m:02d}:{sec:02d}"
    return sign + out + (f".{frac:0{digits}d}" if digits else "")


def format_calendar(v):
    months, days, secs = float(v["m"]), float(v["d"]), float(v["s"])
    if np.isnan(months + days + secs):
        return "NaN"
    parts = []
    sign = -1 if months < 0 else 1
    y, mo = divmod(int(abs(months)), 12)
    parts += [f"{sign * y}y"] if y else []
    parts += [f"{sign * mo}mo"] if mo else []
    parts += [f"{int(days)}d"] if days else []
    if secs:
        sg = -1 if secs < 0 else 1
        h, rest = divmod(abs(secs), 3600)
        m, s = divmod(rest, 60)
        parts += [f"{sg * int(h)}h"] if h else []
        parts += [f"{sg * int(m)}m"] if m else []
        parts += [f"{sg * s:g}s"] if s else []
    return " ".join(parts) or "0d"


def display_body(v):
    """(en-tête, corps) pour l'affichage d'une variable."""
    r, c = v.a.shape
    if not v.a.size:
        return f"  {r}×{c} empty {v.kind} array", ""
    texts = v.texts()
    widths = [max(len(texts[i, j]) for i in range(r)) for j in range(c)]
    per = max(1, 80 // (max(widths) + 3))
    lines = []
    for start in range(0, c, per):
        if c > per:
            lines.append(f"  Colonnes {start + 1} à {min(start + per, c)}")
        lines += ["   " + "   ".join(texts[i, j].rjust(widths[j]) for j in range(start, min(start + per, c))) for i in range(min(r, 200))]
    if r > 200:
        lines.append(f"  … (affichage tronqué, taille {r}x{c})")
    return (f"  {v.kind}" if v.a.size == 1 else f"  {r}×{c} {v.kind} array"), "\n".join(lines)


def as_value(v):
    """Texte(s) d'une valeur temporelle : char si une seule, sinon cellules (char(), string(), cellstr())."""
    texts = v.texts()
    if v.a.size == 1:
        return Char.of(texts.flat[0])
    out = np.empty(v.a.shape, dtype=object)
    for i in np.ndindex(v.a.shape):
        out[i] = Char.of(texts[i])
    return Cell(out)


# ------------------------------------------------------------------ conversions
def days_of(v, what="La durée"):
    """Valeur en secondes pour un calcul avec une durée : un nombre vaut des jours."""
    if isinstance(v, Duration):
        return v.a
    if isinstance(v, (np.ndarray,)):
        return np.real(v).astype(float) * 86400.0
    raise MError(f"{what} doit être une durée (hours, minutes, seconds, days) ou un nombre de jours.")


def as_datetime(v, like=None):
    """Un datetime à partir d'un datetime ou d'un texte (comparaisons, bornes)."""
    if isinstance(v, DateTime):
        return v
    pattern = like.fmt if like is not None else None
    if isinstance(v, Char):
        try:
            return DateTime(parse_date(v.text(), pattern))
        except MError:
            return DateTime(parse_date(v.text()))
    if isinstance(v, Cell):
        out = np.zeros(v.a.shape)
        for i in np.ndindex(v.a.shape):
            out[i] = as_datetime(v.a[i], like).a[0, 0]
        return DateTime(out)
    raise MError("Il faut une date (datetime) : un nombre seul n'est pas une date. Utilisez datetime(x, 'ConvertFrom', 'datenum').")


def cal(months=0.0, days=0.0, secs=0.0):
    m, d, s = np.broadcast_arrays(np.asarray(months, float), np.asarray(days, float), np.asarray(secs, float))
    out = np.zeros(m.shape, CAL)
    out["m"], out["d"], out["s"] = m, d, s
    return CalDur(out)


def add_calendar(t, c, sign=1):
    s, v = np.broadcast_arrays(t.a, c.a)
    out = np.full(s.shape, np.nan)
    for i in np.ndindex(s.shape):
        months, days, secs = v[i]["m"] * sign, v[i]["d"] * sign, v[i]["s"] * sign
        if not np.isfinite(s[i] + months + days + secs):
            continue
        d = moment(s[i])
        if months:
            total = d.year * 12 + d.month - 1 + int(months)
            year, month = total // 12, total % 12 + 1
            if not 1 <= year <= 9999:
                raise MError("Date hors limites : les années vont de 1 à 9999.")
            d = d.replace(year=year, month=month, day=min(d.day, calendar.monthrange(year, month)[1]))
        out[i] = seconds_of(d) + days * 86400.0 + secs
    return DateTime(out, t.fmt)


# ------------------------------------------------------------------ opérateurs
COMPARE = {"==": np.equal, "~=": np.not_equal, "<": np.less, "<=": np.less_equal, ">": np.greater, ">=": np.greater_equal}


def operate(op, x, y):
    if "categorical" in (getattr(x, "kind", None), getattr(y, "kind", None)):
        from . import categoriel
        return categoriel.operate(op, x, y)
    try:
        out = _operate(op, x, y)
    except ValueError:
        raise MError(f"Opération « {op} » : les tailles ne sont pas compatibles.")
    if out is None:
        def kind(v):
            return v.kind if isinstance(v, Temporal) else "texte" if isinstance(v, Char) else "nombre"
        raise MError(f"Opération « {op} » impossible entre {kind(x)} et {kind(y)}.")
    return out


def _operate(op, x, y):
    X, Y = isinstance(x, DateTime), isinstance(y, DateTime)
    if op in COMPARE:
        if X or Y:
            return COMPARE[op](as_datetime(x, y if Y else None).a, as_datetime(y, x if X else None).a)
        if isinstance(x, CalDur) or isinstance(y, CalDur):
            if op in ("==", "~=") and isinstance(x, CalDur) and isinstance(y, CalDur):
                return COMPARE[op](x.a, y.a)
            return None
        return COMPARE[op](days_of(x), days_of(y))
    if op in ("&", "|"):
        return None
    cx, cy = isinstance(x, CalDur), isinstance(y, CalDur)
    if cx or cy:
        if op in ("+", "-"):
            sign = 1 if op == "+" else -1
            if X:
                return add_calendar(x, y, sign)
            if Y and op == "+":
                return add_calendar(y, x)
            if X or Y:
                return None
            a = x if cx else cal(0, numeric(x))
            b = y if cy else cal(0, numeric(y))
            if isinstance(x, Duration):
                a = cal(0, 0, x.a)
            if isinstance(y, Duration):
                b = cal(0, 0, y.a)
            return cal(a.a["m"] + sign * b.a["m"], a.a["d"] + sign * b.a["d"], a.a["s"] + sign * b.a["s"])
        if op in ("*", ".*"):
            c, k = (x, numeric(y)) if cx else (y, numeric(x))
            if np.any(k != np.round(k)):
                raise MError("Une durée calendaire se multiplie par un entier.")
            return cal(c.a["m"] * k, c.a["d"] * k, c.a["s"] * k)
        return None
    if X or Y:
        if op == "+" and not (X and Y):
            t, d = (x, y) if X else (y, x)
            return DateTime(t.a + days_of(d), t.fmt)
        if op == "-" and X:
            if Y:
                return Duration(x.a - y.a)
            if isinstance(y, Char):
                return Duration(x.a - as_datetime(y, x).a)
            return DateTime(x.a - days_of(y), x.fmt)
        if op == "-" and isinstance(x, Char):
            return Duration(as_datetime(x, y).a - y.a)
        return None
    # durées
    dx, dy = isinstance(x, Duration), isinstance(y, Duration)
    fmt = x.fmt if dx else y.fmt
    if op == "+":
        return Duration(days_of(x) + days_of(y), fmt)
    if op == "-":
        return Duration(days_of(x) - days_of(y), fmt)
    with np.errstate(all="ignore"):
        if op in ("*", ".*") and not (dx and dy):
            d, k = (x, numeric(y)) if dx else (y, numeric(x))
            return Duration(d.a @ k if op == "*" and d.a.size > 1 and k.size > 1 else d.a * k, fmt)
        if op in ("/", "./"):
            if dx and dy:
                return np.asarray(x.a / y.a, dtype=float)
            if dx:
                return Duration(x.a / numeric(y), fmt)
    return None


def unary(op, v):
    if op in ("'", ".'"):
        return v.new(v.a.T)
    if op == "+":
        return v
    if op == "-" and isinstance(v, Duration):
        return v.new(-v.a)
    if op == "-" and isinstance(v, CalDur):
        return operate("*", v, num(-1.0))
    raise MError(f"Opération « {op} » impossible sur une valeur {v.kind}.")


def concat(items, axis):
    if any(getattr(v, "kind", None) == "categorical" for v in items):
        from . import categoriel
        return categoriel.concat(items, axis)
    kinds = {type(v) for v in items if isinstance(v, Temporal)}
    first = next(v for v in items if isinstance(v, Temporal))
    converted = []
    for v in items:
        if not isinstance(v, Temporal):
            if isinstance(v, np.ndarray) and v.size == 0:
                continue
            if DateTime in kinds and isinstance(v, (Char, Cell)):
                v = as_datetime(v, first)
            elif kinds == {Duration} and isinstance(v, np.ndarray):
                v = Duration(days_of(v), first.fmt)
            else:
                raise MError(f"Impossible de concaténer une valeur {first.kind} avec une autre sorte de valeur.")
        converted.append(v)
    if len({type(v) for v in converted}) > 1:
        raise MError("Impossible de concaténer des dates et des durées.")
    other = 1 - axis
    if len({v.a.shape[other] for v in converted}) > 1:
        raise MError("Concaténation impossible : les dimensions ne concordent pas.")
    return converted[0].new(np.concatenate([v.a for v in converted], axis=axis))


def colon(start, step, stop):
    """t1:t2, t1:pas:t2 avec des dates ou des durées."""
    limit = 1_000_000
    if isinstance(start, Duration) or isinstance(stop, Duration):
        a, b = float(days_of(start).flat[0]), float(days_of(stop).flat[0])
        h = 86400.0 if step is None else float(days_of(step).flat[0])
        n = 0 if h == 0 or (b - a) / h < 0 else int(np.floor((b - a) / h + 1e-9)) + 1
        if n > limit:
            raise MError("Intervalle trop long (un million de valeurs au maximum).")
        fmt = start.fmt if isinstance(start, Duration) else stop.fmt
        return Duration((a + h * np.arange(n)).reshape((1, -1)), fmt)
    first, last = as_datetime(start), as_datetime(stop, start if isinstance(start, DateTime) else None)
    a, b = float(first.a.flat[0]), float(last.a.flat[0])
    if isinstance(step, CalDur):
        m, d, s = (float(step.a.flat[0][k]) for k in ("m", "d", "s"))
        approx = m * 2629746 + d * 86400 + s
        out = []
        if approx and (b - a) / approx >= 0:
            while True:
                k = len(out)
                v = float(add_calendar(first, cal(m * k, d * k, s * k)).a.flat[0])
                if (approx > 0 and v > b) or (approx < 0 and v < b):
                    break
                out.append(v)
                if k > limit:
                    raise MError("Intervalle trop long (un million de valeurs au maximum).")
        return DateTime(np.array(out).reshape((1, -1)), first.fmt)
    h = 86400.0 if step is None else float(days_of(step, "Le pas").flat[0])
    n = 0 if h == 0 or (b - a) / h < 0 else int(np.floor((b - a) / h + 1e-9)) + 1
    if n > limit:
        raise MError("Intervalle trop long (un million de valeurs au maximum).")
    return DateTime((a + h * np.arange(n)).reshape((1, -1)), first.fmt)


# ------------------------------------------------------------------ propriétés t.Year, d.Format…
FIELDS = {"Year": lambda d: d.year, "Month": lambda d: d.month, "Day": lambda d: d.day, "Hour": lambda d: d.hour,
          "Minute": lambda d: d.minute, "Second": lambda d: d.second + d.microsecond / 1e6}


def part(t, get):
    out = np.full(t.a.shape, np.nan)
    for i in np.ndindex(t.a.shape):
        if np.isfinite(t.a[i]):
            out[i] = get(moment(t.a[i]))
    return out


def member(v, name):
    if name == "Format" and not isinstance(v, CalDur):
        return Char.of(v.pattern() if isinstance(v, DateTime) else v.fmt)
    if isinstance(v, DateTime):
        if name in FIELDS:
            return part(v, FIELDS[name])
        if name == "TimeZone":
            return Char.of("")
    raise MError(f"Une valeur {v.kind} n'a pas de propriété « {name} » "
                 + ("(Year, Month, Day, Hour, Minute, Second, Format)." if isinstance(v, DateTime) else "(Format)."))


def set_member(v, name, value):
    if name == "Format" and not isinstance(v, CalDur):
        if not isinstance(value, Char):
            raise MError("Format attend un texte, par exemple 'dd/MM/yyyy'.")
        text = value.text()
        if isinstance(v, Duration) and not (text in UNITES or re.fullmatch(r"(dd:)?hh:mm(:ss)?(\.S+)?|mm:ss(\.S+)?", text)):
            raise MError("Format d'une durée : 'y', 'd', 'h', 'm', 's', 'hh:mm:ss', 'mm:ss', 'hh:mm' ou 'dd:hh:mm:ss'.")
        return type(v)(v.a, text)
    if isinstance(v, DateTime) and name in FIELDS:
        names = list(FIELDS)
        values = numeric(value)
        parts = [part(v, FIELDS[n]) for n in names]
        parts[names.index(name)] = np.broadcast_to(values.astype(float), v.a.shape)
        return from_parts(parts, v.fmt)
    raise MError(f"Une valeur {v.kind} n'a pas de propriété modifiable « {name} ».")


def from_parts(parts, fmt=None):
    """[année, mois, jour, heure, minute, seconde(, ms)] ; les débordements sont reportés (13e mois, 32e jour…)."""
    parts = [np.asarray(p, dtype=float) for p in parts]
    try:
        parts = np.broadcast_arrays(*parts)
    except ValueError:
        raise MError("datetime : les composantes doivent avoir la même taille (ou être des scalaires).")
    y, mo, d = parts[0], parts[1], parts[2]
    out = np.full(y.shape, np.nan)
    for i in np.ndindex(y.shape):
        values = [float(p[i]) for p in parts]
        if not all(np.isfinite(values)):
            continue
        if any(x != int(x) for x in values[:3]):
            raise MError("datetime : l'année, le mois et le jour doivent être des entiers.")
        total = int(y[i]) * 12 + int(mo[i]) - 1
        year, month = total // 12, total % 12 + 1
        if not 1 <= year <= 9999:
            raise MError("Date hors limites : les années vont de 1 à 9999.")
        h, mi, s, ms = (values[3:] + [0.0] * 4)[:4]
        out[i] = seconds_of(dt.datetime(year, month, 1)) + (int(d[i]) - 1) * 86400.0 + h * 3600 + mi * 60 + s + ms / 1000.0
    return DateTime(out, fmt)
