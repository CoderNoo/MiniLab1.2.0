"""Un programme .m ne peut pas écrire, copier, déplacer ni supprimer dans le code de MiniLab, ses données ou le système."""
import os, sys, tempfile
os.environ["MINILAB_DATA"] = tempfile.mkdtemp()
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter
from minilab import donnees
code = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = donnees.folder(); work = tempfile.mkdtemp(); open(os.path.join(work, "a.txt"), "w").write("x")
def run(src):
    out = []; it = Interpreter(write=out.append, read=lambda p: "o"); it.cwd = work; it.on_clc = lambda: None
    try: it.run(src)
    except Exception as e: out.append("ERREUR " + getattr(e, "message", repr(e)))
    return "".join(out)
bad = []
def check(n, ok):
    print(("OK    " if ok else "ECHEC ") + n)
    if not ok: bad.append(n)
refus = lambda s: "protégé" in run(s)
check("écriture dans le code de MiniLab refusée", refus(f"fid=fopen('{code}/minilab/maj.py','w');"))
check("écriture dans les données de MiniLab refusée", refus(f"fid=fopen('{data}/reglages.json','w');"))
check("suppression dans le code refusée", refus(f"delete('{code}/version.json')") and os.path.exists(code + "/version.json"))
check("copie vers le code refusée", refus(f"copyfile('{work}/a.txt','{code}/minilab/x.py')") and not os.path.exists(code + "/minilab/x.py"))
check("déplacement depuis le code refusé", refus(f"movefile('{code}/version.json','{work}/v.json')") and os.path.exists(code + "/version.json"))
check("rmdir du code refusé", refus(f"rmdir('{code}/minilab','s')") and os.path.isdir(code + "/minilab"))
check("mkdir dans les données refusé", refus(f"mkdir('{data}/piege')"))
check("save dans le code refusé", refus(f"x=1; save('{code}/x.mat','x')"))
check("writematrix dans le code refusé", refus(f"writematrix([1 2],'{code}/x.csv')"))
if os.name != "nt": check("écriture dans /etc refusée", refus("fid=fopen('/etc/minilab_test','w');"))
check("écriture normale dans le dossier de travail", "ERREUR" not in run("fid=fopen('b.txt','w'); fprintf(fid,'ok'); fclose(fid); x=3; save('c.mat','x'); writematrix([1 2],'d.csv'); delete('a.txt')") and os.path.exists(work + "/b.txt") and not os.path.exists(work + "/a.txt"))
check("lecture d'un fichier du code toujours possible", "ERREUR" not in run(f"fid=fopen('{code}/version.json','r'); fclose(fid);"))
home = os.path.expanduser("~")
for cible in (".bashrc", ".config/autostart/x.conf", ".ssh/authorized_keys"):
    check(f"fichier de démarrage protégé : {cible}", refus(f"fid=fopen('{home}/{cible}','w');"))
for nom in ("piege.bat", "piege.sh", "piege.EXE", "piege.bat.", "x.desktop"):
    check(f"création d'un fichier exécutable refusée : {nom}", "exécuter" in run(f"fid=fopen('{nom}','w');") and not os.path.exists(os.path.join(work, nom)))
run("fid=fopen('n.txt','w'); fclose(fid);")
check("renommer en exécutable refusé", "exécuter" in run("movefile('n.txt','n.bat')") and not os.path.exists(work + "/n.bat"))
sys.exit(1 if bad else 0)
