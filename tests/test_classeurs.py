"""Classeurs .xlsx, son WAV, clearvars : aller-retour, lecture d'un classeur écrit par un autre programme, protections."""
import os, sys, tempfile, zipfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter

bad = []
dossier = tempfile.mkdtemp()
def run(code, reponse="o"):
    out = []
    it = Interpreter(write=out.append, read=lambda p: reponse)
    it.cwd = dossier
    try:
        it.run(code)
    except Exception as e:
        out.append("ERREUR " + str(getattr(e, "message", e)))
    return "".join(out)

def check(code, *expected, **kw):
    text = run(code, **kw)
    for e in expected:
        if e not in text:
            bad.append(f"{code} : « {e} » absent de {text!r}")

check("Nom = {'Ana';'Luc & <Eva>'}; Age = [20;31]; Jour = datetime(2026,1,[1;2]); T = table(Nom, Age, Jour); writetable(T, 'a.xlsx'); R = readtable('a.xlsx'); R", "Luc & <Eva>", "01-Jan-2026", "02-Jan-2026")
check("R = readtable('a.xlsx'); disp(class(R.Jour)); disp(sum(R.Age))", "datetime", "51")
check("writematrix([1 2; 3 4], 'm.xlsx'); disp(readmatrix('m.xlsx'))", "1     2", "3     4")
check("writecell({'x', 'y'; 1, 'deux'}, 'c.xlsx'); C = readcell('c.xlsx')", "deux")
check("[n, t, r] = xlsread('c.xlsx'); disp(n); disp(t{1,2}); disp(size(r))", "1", "y", "2     2")
check("xlswrite('d.xlsx', magic(3)); disp(sum(readmatrix('d.xlsx')))", "15    15    15")
check("writematrix([9], 'm.xlsx')", "annulé", reponse="n")
check("disp(readmatrix('m.xlsx'))", "3     4")
check("writetable(table([1;2]), 'b.csv'); disp(readmatrix('b.csv'))", "2")
with open(os.path.join(dossier, "j.csv"), "w") as f:
    f.write("jour,v\n2026-01-05,1\n2026-02-01,2\n")
check("T = readtable('j.csv'); disp(class(T.jour)); disp(T.jour(2))", "datetime", "01-Feb-2026")
check("readtable('absent.xlsx')", "introuvable")
open(os.path.join(dossier, "faux.xlsx"), "w").write("pas un classeur")
check("readtable('faux.xlsx')", "ERREUR", "lisible")
with zipfile.ZipFile(os.path.join(dossier, "piege.xlsx"), "w") as z:
    z.writestr("xl/workbook.xml", '<?xml version="1.0"?><!DOCTYPE a [<!ENTITY b "bbbb">]><a>&b;</a>')
check("readtable('piege.xlsx')", "refusé")

# son
check("Fs = 8000; y = sin(2*pi*440*(0:799)'/Fs); audiowrite('s.wav', y, Fs); [z, f] = audioread('s.wav'); disp(f); disp(size(z)); disp(max(abs(z - y)) < 1e-4)", "8000", "800     1", "1")
for bits in (8, 24, 32):
    check(f"y = [0; 0.5; -0.5]; audiowrite('b{bits}.wav', [y y], 1000, 'BitsPerSample', {bits}); z = audioread('b{bits}.wav'); disp(size(z)); disp(max(max(abs(z - [y y]))) < 0.01)", "3     2", "1")
# clearvars
check("a=1; ab=2; c=3; clearvars a*; disp(exist('a')+exist('ab')); disp(exist('c'))", "0", "1")
check("a=1; b=2; c=3; clearvars -except b; disp(exist('a')+exist('c')); disp(b)", "0", "2")
check("plot(1:3); exportgraphics(gcf, 'f.png'); disp(isfile('f.png'))", "1")

# relecture par un autre programme, s'il est installé
try:
    import openpyxl
except ImportError:
    openpyxl = None
if openpyxl:
    ws = openpyxl.load_workbook(os.path.join(dossier, "a.xlsx")).active
    if [c.value for c in ws[1]] != ["Nom", "Age", "Jour"] or ws["C2"].value.year != 2026:
        bad.append("openpyxl relit mal le classeur écrit par MiniLab")
    wb = openpyxl.Workbook()
    wb.active.title = "Un"
    notes = wb.create_sheet("Notes")
    notes.append(["Eleve", "Note"]); notes.append(["Ana", 14.5]); notes.append(["Luc", 9])
    wb.save(os.path.join(dossier, "o.xlsx"))
    check("T = readtable('o.xlsx', 'Sheet', 'Notes'); disp(mean(T.Note)); disp(T.Eleve{2})", "11.7500", "Luc")

print("\n".join(bad) or "classeurs, son et clearvars : tout est bon" + ("" if openpyxl else " (relecture par openpyxl non faite)"))
sys.exit(1 if bad else 0)
