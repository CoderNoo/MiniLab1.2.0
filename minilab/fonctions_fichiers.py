"""Classeurs Excel (.xlsx), son WAV, clearvars et exportgraphics (1.3.5). Uniquement la bibliothèque standard :
les installations déjà en place reçoivent ces fonctions par une simple mise à jour."""
import os
import re
import struct
import zipfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

import numpy as np

from .analyse import MError
from .protection import check_write
from .valeurs import Char, Cell, TableObj, num, numeric, size_of, temporel
from .fonctions import BUILTINS, builtin
from .fonctions_extra import as_text, save_figure
from .fonctions_plus import path_of
from .fonctions_tables import build, cell_column, valid_name, need_table
from .temps import DateTime, parse_date

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
EXCEL_1970 = 25569.0
MAX_CELLS = 2_000_000
ISO_DATE = re.compile(r"^(\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2})?)?|\d{2}-[A-Za-z]{3}-\d{4}( \d{2}:\d{2}:\d{2})?)$")


class Day(float):
    """Nombre d'un classeur affiché comme une date."""


# ------------------------------------------------------------------ lecture
def part_xml(z, name):
    info = z.getinfo(name)
    if info.file_size > 60_000_000:
        raise MError("Classeur trop gros.")
    data = z.read(name)
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise MError("Classeur refusé : il contient des définitions XML qu'un tableur n'écrit pas.")
    return ET.fromstring(data)


def column_index(ref):
    n = 0
    for c in ref:
        if not c.isalpha():
            break
        n = n * 26 + ord(c.upper()) - 64
    return n - 1


def date_styles(z):
    if "xl/styles.xml" not in z.namelist():
        return set()
    root = part_xml(z, "xl/styles.xml")
    custom = {int(f.get("numFmtId")): f.get("formatCode", "") for f in root.iterfind("m:numFmts/m:numFmt", NS)}
    out = set()
    for k, xf in enumerate(root.iterfind("m:cellXfs/m:xf", NS)):
        fmt = int(xf.get("numFmtId", 0))
        code = re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', "", custom.get(fmt, "")).lower()
        if 14 <= fmt <= 22 or 45 <= fmt <= 47 or re.search(r"[dy]", code):
            out.add(k)
    return out


def read_xlsx(path, sheet=None):
    """Les lignes d'une feuille : nombres, textes, booléens, dates (Day) ou None."""
    try:
        with zipfile.ZipFile(path) as z:
            book = part_xml(z, "xl/workbook.xml")
            sheets = [(s.get("name"), s.get(f"{{{NS['r']}}}id")) for s in book.iterfind("m:sheets/m:sheet", NS)]
            if sheet is None:
                rid = sheets[0][1]
            elif isinstance(sheet, int) and 1 <= sheet <= len(sheets):
                rid = sheets[sheet - 1][1]
            else:
                found = [r for name, r in sheets if name == sheet]
                if not found:
                    raise MError(f"Feuille introuvable. Feuilles du classeur : {', '.join(n for n, _ in sheets)}.")
                rid = found[0]
            rels = part_xml(z, "xl/_rels/workbook.xml.rels")
            target = next(r.get("Target") for r in rels if r.get("Id") == rid).lstrip("/")
            target = target if target.startswith("xl/") else "xl/" + target
            shared = []
            if "xl/sharedStrings.xml" in z.namelist():
                for si in part_xml(z, "xl/sharedStrings.xml").iterfind("m:si", NS):
                    shared.append("".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t")))
            dates = date_styles(z)
            rows, total = {}, 0
            for row_number, row in enumerate(part_xml(z, target).iterfind("m:sheetData/m:row", NS), 1):
                r = int(row.get("r", row_number)) - 1
                cells = {}
                for position, c in enumerate(row.iterfind("m:c", NS)):
                    col = column_index(c.get("r")) if c.get("r") else position
                    kind, v = c.get("t", "n"), c.find("m:v", NS)
                    if kind == "inlineStr":
                        value = "".join(t.text or "" for t in c.iter(f"{{{NS['m']}}}t"))
                    elif v is None or v.text is None:
                        continue
                    elif kind == "s":
                        value = shared[int(v.text)]
                    elif kind == "b":
                        value = v.text == "1"
                    elif kind == "str":
                        value = v.text
                    elif kind == "e":
                        value = float("nan")
                    else:
                        value = float(v.text)
                        if int(c.get("s", 0)) in dates:
                            value = Day(value)
                    cells[col] = value
                if cells:
                    rows[r] = cells
                    total = max(total, (max(rows) + 1) * (max(cells) + 1))
                    if total > MAX_CELLS:
                        raise MError("Classeur trop grand (2 millions de cases au maximum).")
    except MError:
        raise
    except (zipfile.BadZipFile, KeyError, IndexError, ValueError, StopIteration, ET.ParseError):
        raise MError(f"« {os.path.basename(path)} » n'est pas un classeur .xlsx lisible (les anciens .xls ne sont pas pris en charge).")
    if not rows:
        return []
    top = min(rows)
    left = min(min(c) for c in rows.values())
    width = max(max(c) for c in rows.values()) - left + 1
    return [[rows.get(r, {}).get(left + k) for k in range(width)] for r in range(top, max(rows) + 1)]


def existing(it, v, who):
    path = path_of(it, v)
    if not os.path.isfile(path):
        raise MError(f"{who} : le fichier « {as_text(v)} » est introuvable dans le dossier de travail.")
    if os.path.getsize(path) > 50_000_000:
        raise MError(f"{who} : fichier trop gros (plus de 50 Mo).")
    return path


def sheet_option(a):
    values, sheet = list(a), None
    while len(values) >= 3 and isinstance(values[-2], Char):
        name = values[-2].text().lower()
        if name == "sheet":
            v = values[-1]
            sheet = v.text() if isinstance(v, Char) else int(numeric(v).flat[0])
        elif name not in ("filetype", "writemode", "range"):
            break
        else:
            raise MError(f"L'option « {values[-2].text()} » n'est pas prise en charge.")
        values = values[:-2]
    return values, sheet


def is_number(v):
    return isinstance(v, (int, float, bool))


def date_column(values):
    return DateTime(np.array([np.nan if v is None else round((float(v) - EXCEL_1970) * 86400.0, 3) for v in values]).reshape(-1, 1))


def table_from_rows(rows):
    if not rows:
        return TableObj()
    width = len(rows[0])
    header = any(isinstance(v, str) and v.strip() for v in rows[0])
    names = [valid_name(str(v)) if v not in (None, "") else f"Var{k + 1}" for k, v in enumerate(rows[0])] if header \
        else [f"Var{k + 1}" for k in range(width)]
    seen = {}
    for k, name in enumerate(names):
        seen[name] = seen.get(name, 0) + 1
        if seen[name] > 1:
            names[k] = f"{name}_{seen[name]}"
    cols = []
    for k in range(width):
        values = [r[k] for r in (rows[1:] if header else rows)]
        filled = [v for v in values if v is not None]
        if filled and all(isinstance(v, Day) for v in filled):
            cols.append(date_column(values))
        elif filled and all(isinstance(v, bool) for v in filled) and len(filled) == len(values):
            cols.append(np.array(values, dtype=bool).reshape(-1, 1))
        elif all(is_number(v) for v in filled):
            cols.append(np.array([np.nan if v is None else float(v) for v in values], dtype=float).reshape(-1, 1))
        else:
            cols.append(cell_column([Char.of("" if v is None else v if isinstance(v, str) else f"{v:.15g}") for v in values]))
    return build(names, cols)


def numeric_block(rows):
    """Le rectangle numérique d'une feuille : les lignes et colonnes de titres en tête sont retirées."""
    keep = [i for i, r in enumerate(rows) if any(is_number(v) for v in r)]
    if not keep:
        return np.zeros((0, 0)), 0, 0
    top, bottom = keep[0], keep[-1]
    cols = [k for k in range(len(rows[0])) if any(is_number(rows[i][k]) for i in keep)]
    left, right = cols[0], cols[-1]
    out = np.array([[float(rows[i][k]) if is_number(rows[i][k]) else np.nan for k in range(left, right + 1)]
                    for i in range(top, bottom + 1)], dtype=float)
    return out, top, left


def cells_of(rows):
    if not rows:
        return Cell.empty()
    out = np.empty((len(rows), len(rows[0])), dtype=object)
    for i, r in enumerate(rows):
        for k, v in enumerate(r):
            if v is None:
                out[i, k] = Char.of("")
            elif isinstance(v, str):
                out[i, k] = Char.of(v)
            elif isinstance(v, bool):
                out[i, k] = np.array([[v]])
            elif isinstance(v, Day):
                out[i, k] = date_column([v])
            else:
                out[i, k] = num(float(v))
    return Cell(out)


def is_xlsx(v):
    return isinstance(v, Char) and v.text().lower().rstrip().endswith((".xlsx", ".xlsm"))


_readtable_csv = BUILTINS["readtable"]
_readmatrix_csv = BUILTINS["readmatrix"]


@builtin("readtable", "T = readtable('fichier.csv') // readtable('classeur.xlsx', 'Sheet', 'Notes')")
def _readtable(it, a, n):
    if a and is_xlsx(a[0]):
        values, sheet = sheet_option(a)
        return table_from_rows(read_xlsx(existing(it, values[0], "readtable"), sheet))
    t = _readtable_csv(it, a, n)
    for name in t.names:                      # une colonne de dates écrites sans ambiguïté devient des datetime
        col = t.cols[name]
        if not isinstance(col, Cell):
            continue
        texts = [c.text().strip() for c in col.a[:, 0]]
        if any(texts) and all(ISO_DATE.match(x) for x in texts if x):
            try:
                t.cols[name] = DateTime(np.array([parse_date(x) if x else np.nan for x in texts]).reshape(-1, 1))
            except MError:
                pass
    return t


@builtin("readmatrix", "A = readmatrix('donnees.csv') // readmatrix('classeur.xlsx', 'Sheet', 2)")
def _readmatrix(it, a, n):
    if a and is_xlsx(a[0]):
        values, sheet = sheet_option(a)
        return numeric_block(read_xlsx(existing(it, values[0], "readmatrix"), sheet))[0]
    return _readmatrix_csv(it, a, n)


@builtin("readcell", "C = readcell('classeur.xlsx')")
def _readcell(it, a, n):
    values, sheet = sheet_option(a)
    path = existing(it, values[0], "readcell")
    if is_xlsx(values[0]):
        return cells_of(read_xlsx(path, sheet))
    import csv
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        text = f.read()
    delimiter = max([",", ";", "\t"], key=text.split("\n", 1)[0].count)
    rows = [r for r in csv.reader(text.splitlines(), delimiter=delimiter) if r]
    width = max(map(len, rows), default=0)

    def value(x):
        try:
            return float(x)
        except ValueError:
            return x
    return cells_of([[value(x) for x in r] + [None] * (width - len(r)) for r in rows])


@builtin("xlsread", "[nombres, textes, brut] = xlsread('classeur.xlsx', feuille)")
def _xlsread(it, a, n):
    sheet = None
    if len(a) > 1:
        sheet = a[1].text() if isinstance(a[1], Char) else int(numeric(a[1]).flat[0])
    rows = read_xlsx(existing(it, a[0], "xlsread"), sheet)
    numbers, top, left = numeric_block(rows)
    texts = [[v if isinstance(v, str) else None for v in r] for r in rows]
    while texts and all(v is None for v in texts[-1]):
        texts.pop()
    return [numbers, cells_of(texts), cells_of(rows)][:max(n, 1)]


# ------------------------------------------------------------------ écriture
def letters(k):
    out = ""
    k += 1
    while k:
        k, rest = divmod(k - 1, 26)
        out = chr(65 + rest) + out
    return out


def xml_cell(ref, v):
    if v is None:
        return ""
    if isinstance(v, Day):
        return f'<c r="{ref}" s="1"><v>{float(v):.15g}</v></c>'
    if isinstance(v, bool):
        return f'<c r="{ref}" t="b"><v>{int(v)}</v></c>'
    if isinstance(v, str):
        v = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", v)
        return f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{escape(v)}</t></is></c>'
    return f'<c r="{ref}"><v>{float(v):.15g}</v></c>' if np.isfinite(v) else ""


def write_xlsx(path, rows, sheet="Sheet1"):
    if sum(len(r) for r in rows) > MAX_CELLS:
        raise MError("Trop de cases pour un classeur (2 millions au maximum).")
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    pkg, rel = "http://schemas.openxmlformats.org/package/2006", NS["r"]
    office = "application/vnd.openxmlformats-officedocument.spreadsheetml"
    data = "".join(f'<row r="{i + 1}">' + "".join(xml_cell(f"{letters(k)}{i + 1}", v) for k, v in enumerate(r)) + "</row>"
                   for i, r in enumerate(rows))
    parts = {
        "[Content_Types].xml": f'<Types xmlns="{pkg}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                               f'<Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{office}.sheet.main+xml"/>'
                               f'<Override PartName="/xl/worksheets/sheet1.xml" ContentType="{office}.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="{office}.styles+xml"/></Types>',
        "_rels/.rels": f'<Relationships xmlns="{pkg}/relationships"><Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": f'<workbook xmlns="{NS["m"]}" xmlns:r="{rel}"><sheets><sheet name="{escape(sheet[:31])}" sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": f'<Relationships xmlns="{pkg}/relationships"><Relationship Id="rId1" Type="{rel}/worksheet" Target="worksheets/sheet1.xml"/>'
                                      f'<Relationship Id="rId2" Type="{rel}/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml": f'<styleSheet xmlns="{NS["m"]}"><fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
                         '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
                         '<borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs>'
                         '<cellXfs count="2"><xf xfId="0"/><xf numFmtId="22" xfId="0" applyNumberFormat="1"/></cellXfs>'
                         '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>',
        "xl/worksheets/sheet1.xml": f'<worksheet xmlns="{NS["m"]}"><sheetData>{data}</sheetData></worksheet>',
    }
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in parts.items():
            z.writestr(name, head + text)


def target(it, v, who):
    """Chemin d'écriture autorisé ; None si l'utilisateur garde le fichier existant."""
    path = path_of(it, v)
    check_write(path)
    if os.path.exists(path):
        answer = str(it.read(f"Le fichier « {os.path.basename(path)} » existe : le remplacer ? (o/n) ")).strip().lower()
        if answer not in ("o", "oui", "y", "yes"):
            it.write("Enregistrement annulé : le fichier existant est conservé.\n")
            return None
    return path


def plain(v):
    """Une valeur MATLAB devient une case de classeur."""
    if isinstance(v, Char):
        return v.text()
    if temporel(v):
        if v.kind == "datetime":
            x = float(v.a.flat[0])
            return Day(x / 86400.0 + EXCEL_1970) if np.isfinite(x) else None
        return str(v.texts().flat[0])
    a = numeric(v)
    if a.size == 0:
        return None
    if a.size > 1:
        raise MError("Chaque case doit contenir une seule valeur.")
    return bool(a.flat[0]) if a.dtype == bool else float(np.real(a.flat[0]))


def grid(value):
    """Lignes d'un tableau de nombres, de cellules, de dates ou d'un texte."""
    if isinstance(value, Cell):
        return [[plain(x) for x in row] for row in value.a]
    if isinstance(value, Char):
        return [[line] for line in value.lines()]
    if temporel(value):
        return [[plain(value.new(value.a[i:i + 1, k:k + 1])) for k in range(value.a.shape[1])] for i in range(value.a.shape[0])]
    a = numeric(value)
    return [[bool(x) if a.dtype == bool else float(np.real(x)) for x in row] for row in a]


def table_rows(t):
    columns = []
    for name in t.names:
        col = t.cols[name]
        columns.append([plain(col.a[i, 0]) for i in range(t.nrows)] if isinstance(col, Cell)
                       else [r[0] for r in grid(col)])
    return [list(t.names)] + [list(r) for r in zip(*columns)]


def save_book(it, a, rows_of, who):
    values, sheet = sheet_option(a)
    path = target(it, values[1], who)
    if path:
        write_xlsx(path, rows_of(values[0]), str(sheet) if isinstance(sheet, str) else "Sheet1")


def to_book(name, rows_of):
    old = BUILTINS.get(name)

    def f(it, a, n):
        if len(a) > 1 and is_xlsx(a[1]):
            save_book(it, a, rows_of, name)
            return []
        if old is None:
            raise MError(f"{name} écrit des classeurs .xlsx : donnez un nom de fichier qui finit par .xlsx.")
        return old(it, a, n)
    builtin(name, f"{name}(valeurs, 'fichier.xlsx')")(f)


to_book("writetable", lambda t: table_rows(need_table(t, "writetable")))
to_book("writematrix", grid)
to_book("writecell", grid)


@builtin("xlswrite", "xlswrite('classeur.xlsx', A)")
def _xlswrite(it, a, n):
    if not is_xlsx(a[0]):
        raise MError("xlswrite : le nom du fichier doit finir par .xlsx.")
    path = target(it, a[0], "xlswrite")
    if path:
        sheet = a[2].text() if len(a) > 2 and isinstance(a[2], Char) else "Sheet1"
        write_xlsx(path, grid(a[1]), sheet)
    return np.array([[path is not None]])


# ------------------------------------------------------------------ son WAV
def wav_path(it, v, who):
    path = existing(it, v, who)
    if not path.lower().endswith(".wav"):
        raise MError(f"{who} lit les fichiers .wav seulement.")
    return path


def read_wav(path):
    """Lecture d'un WAV PCM sans le module « wave » : l'installation Windows 1.2.1 ne l'embarque pas."""
    bad = MError("Fichier WAV illisible : MiniLab lit le format PCM (8, 16, 24 ou 32 bits).")
    with open(path, "rb") as f:
        raw = f.read()
    if raw[:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise bad
    fmt, data, pos = None, None, 12
    while pos + 8 <= len(raw):
        name, size = raw[pos:pos + 4], struct.unpack_from("<I", raw, pos + 4)[0]
        body = raw[pos + 8:pos + 8 + size]
        if name == b"fmt " and len(body) >= 16:
            fmt = body
        elif name == b"data":
            data = body
        pos += 8 + size + (size & 1)
    if fmt is None or data is None:
        raise bad
    kind, channels, rate = struct.unpack_from("<HHI", fmt)
    bits = struct.unpack_from("<H", fmt, 14)[0]
    if kind == 0xFFFE and len(fmt) >= 26:
        kind = struct.unpack_from("<H", fmt, 24)[0]
    if kind != 1 or bits not in (8, 16, 24, 32) or not 1 <= channels <= 64 or rate < 1:
        raise bad
    width = bits // 8
    return channels, width, rate, data[:len(data) - len(data) % (width * channels)]


def write_wav(path, channels, width, rate, data):
    header = struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(data) + (len(data) & 1), b"WAVE", b"fmt ", 16, 1,
                         channels, rate, rate * channels * width, channels * width, 8 * width, b"data", len(data))
    with open(path, "wb") as f:
        f.write(header + data + b"\0" * (len(data) & 1))


@builtin("audioread", "[y, Fs] = audioread('son.wav')")
def _audioread(it, a, n):
    channels, width, rate, data = read_wav(wav_path(it, a[0], "audioread"))
    if len(data) // width > 10_000_000:
        raise MError("audioread : son trop long (10 millions d'échantillons au maximum).")
    raw = np.frombuffer(data, dtype=np.uint8)
    if width == 1:
        y = (raw.astype(float) - 128) / 128
    elif width == 3:
        b = raw.reshape(-1, 3).astype(np.int32)
        v = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        y = np.where(v >= 1 << 23, v - (1 << 24), v) / float(1 << 23)
    else:
        y = np.frombuffer(data, dtype=f"<i{width}").astype(float) / float(1 << (8 * width - 1))
    y = y.reshape(-1, channels)
    return [y, num(float(rate))][:max(n, 1)]


@builtin("audiowrite", "audiowrite('son.wav', y, Fs)")
def _audiowrite(it, a, n):
    if len(a) not in (3, 5):
        raise MError("audiowrite attend (nom, y, Fs) ou (nom, y, Fs, 'BitsPerSample', bits).")
    if not as_text(a[0]).lower().endswith(".wav"):
        raise MError("audiowrite écrit des fichiers .wav seulement.")
    y = np.real(numeric(a[1])).astype(float)
    if y.shape[0] == 1:
        y = y.T
    rate = int(numeric(a[2]).flat[0])
    bits = 16
    if len(a) == 5:
        if as_text(a[3]).lower() != "bitspersample":
            raise MError("audiowrite : seule l'option 'BitsPerSample' est prise en charge.")
        bits = int(numeric(a[4]).flat[0])
    if bits not in (8, 16, 24, 32) or not 1 <= rate <= 768000 or not 1 <= y.shape[1] <= 8 or y.size == 0:
        raise MError("audiowrite : 8, 16, 24 ou 32 bits, une fréquence valide et 1 à 8 voies (une par colonne).")
    path = target(it, a[0], "audiowrite")
    if not path:
        return []
    y = np.clip(np.nan_to_num(y), -1, 1)
    if bits == 8:
        data = np.clip(np.round(y * 128 + 128), 0, 255).astype(np.uint8).tobytes()
    else:
        top = 1 << (bits - 1)
        v = np.clip(np.round(y * top), -top, top - 1).astype("<i4")
        data = v.tobytes() if bits == 32 else v.astype("<i2").tobytes() if bits == 16 \
            else v.reshape(-1, 1).view(np.uint8)[:, :3].tobytes()
    write_wav(path, y.shape[1], bits // 8, rate, data)
    return []


# ------------------------------------------------------------------ divers
@builtin("clearvars", "clearvars x y // clearvars temp* // clearvars -except resultat", "Supprime des variables")
def _clearvars(it, a, n):
    words = [as_text(v) for v in a]
    keep_mode = "-except" in words
    split = words.index("-except") if keep_mode else len(words)
    chosen, kept = words[:split], words[split + 1:]

    def matches(name, patterns):
        return any(re.fullmatch(re.escape(p).replace(r"\*", ".*"), name) for p in patterns)
    for name in list(it.scope.vars):
        if (not chosen or matches(name, chosen)) and not matches(name, kept):
            it.scope.vars.pop(name, None)


@builtin("exportgraphics", "exportgraphics(gcf, 'figure.pdf')", "Enregistre la figure")
def _exportgraphics(it, a, n):
    if len(a) < 2:
        raise MError("exportgraphics attend la figure (gcf ou gca) puis le nom du fichier.")
    save_figure(it, as_text(a[1]))
