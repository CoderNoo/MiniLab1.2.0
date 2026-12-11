"""Tables et dates : création, indexation, modification, tri, fichiers CSV, erreurs claires, copies indépendantes."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter

bad = []
def run(code):
    out = []
    it = Interpreter(write=out.append, read=lambda p: "o")
    it.cwd = tempfile.mkdtemp()
    try:
        it.run(code)
    except Exception as e:
        out.append("ERREUR " + str(getattr(e, "message", e)))
    return "".join(out)

def check(name, code, *expected):
    text = run(code)
    for e in expected:
        if e not in text:
            bad.append(f"{name} : « {e} » absent de {text!r}")

BASE = "Nom = {'Ana';'Luc';'Eva'}; Age = [20;31;25]; T = table(Nom, Age, 'VariableNames', {'Nom','Age'});\n"
check("création", BASE + "disp(size(T)); disp(class(T))", "3     2", "table")
check("colonne", BASE + "disp(mean(T.Age))", "25.3333")
check("filtre", BASE + "R = T(T.Age > 24, :); disp(height(R))", "2")
check("nouvelle colonne", BASE + "T.Note = [1;2;3]; disp(width(T))", "3")
check("modifier une case", BASE + "T.Age(2) = 99; disp(T.Age')", "20    99    25")
check("copie indépendante", BASE + "U = T; U.Age(1) = 0; disp(T.Age(1))", "20")
check("tri", BASE + "S = sortrows(T, 'Age', 'descend'); disp(S.Age')", "31    25    20")
check("supprimer des lignes", BASE + "T(1,:) = []; disp(height(T))", "2")
check("accolades", BASE + "disp(T{2,'Age'})", "31")
check("fin", BASE + "disp(T.Age(end))", "25")
check("affichage", BASE + "T", "3×2 table", "'Ana'")
check("csv aller-retour", BASE + "writetable(T, 'a.csv'); R = readtable('a.csv'); disp(isequal(R.Age, T.Age)); disp(R.Nom{3})", "1", "Eva")
check("colonne inconnue", BASE + "T.Zzz", "n'a pas de colonne")
check("longueur différente", BASE + "T.X = [1;2]", "a 2 ligne(s)")
check("matrice", "A = array2table(magic(3)); disp(table2array(A)(2,:))", "3     5     7")
check("dates texte", "disp(datenum('2026-12-10') - datenum('2026-01-01'))", "343")
check("format", "disp(datenum('10/12/2026', 'dd/mm/yyyy') == datenum(2026,12,10))", "1")
check("mois", "disp(datestr(addtodate(datenum(2026,1,31),1,'month'),'yyyy-mm-dd'))", "2026-02-28")
check("bissextile", "disp(eomday(2028,2))", "29")
check("datevec", "v = datevec('2026-12-10 18:30:00'); disp(v(4:5))", "18    30")
check("liste de dates", "disp(size(datestr([1 2 3]+739000)))", "3")
if bad:
    print("\n".join(bad)); sys.exit(1)
print("tables et dates : tout est bon")
