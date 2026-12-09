"""Solveurs, options et fichiers de 1.3.0 : résultats numériques et protections."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from minilab.interpreteur import Interpreter
bad = []
def run(code, answer="o"):
    out = []; it = Interpreter(write=out.append, read=lambda p: answer); it.cwd = tempfile.mkdtemp()
    try: it.run(code)
    except Exception as e: return "ERR " + str(getattr(e, "message", e))
    return "".join(out)
def check(name, ok):
    print(("OK    " if ok else "ECHEC ") + name)
    if not ok: bad.append(name)
check("optimget insensible à la casse", "1.0000e-09" in run("o=optimset('TolX',1e-9); disp(optimget(o,'tolx'))"))
check("optimget valeur par défaut", run("disp(optimget(optimset(),'X',7))").strip() == "7")
check("optimset refuse un nombre impair d'arguments", run("optimset('TolX')").startswith("ERR"))
check("fminunc", run("x=fminunc(@(v)(v(1)-1)^2+(v(2)+2)^2,[0 0]); disp(norm(x-[1 -2])<1e-3)").strip() == "1")
check("fsolve", run("x=fsolve(@(v)[v(1)^2+v(2)^2-1; v(1)-v(2)],[1 0]); disp(norm(x-[0.7071;0.7071])<1e-3)").strip() == "1")
check("lsqcurvefit", run("x=0:5;y=2*exp(0.3*x);p=lsqcurvefit(@(p,x)p(1)*exp(p(2)*x),[1 0.1],x,y);disp(norm(p-[2 0.3])<1e-3)").strip() == "1")
check("linprog", run("[x,f]=linprog([-1;-1],[1 2;3 1],[4;6],[],[],[0;0],[]); disp(abs(f+2.8)<1e-6)").strip() == "1")
check("linprog infaisable : exitflag négatif", run("[x,f,fl]=linprog(1,1,-1,[],[],0,[]); disp(fl<0)").strip() == "1")
check("sqrtm / logm", run("disp(norm(sqrtm([4 0;0 9])-[2 0;0 3])<1e-9); disp(norm(logm(expm([1 0;0 2]))-[1 0;0 2])<1e-9)").split() == ["1", "1"])
check("sqrtm refuse une matrice non carrée", run("sqrtm([1 2 3])").startswith("ERR"))
check("odeset/ode45", run("[t,y]=ode45(@(t,y)-y,[0 1],1,odeset('RelTol',1e-9)); disp(abs(y(end)-exp(-1))<1e-6)").strip() == "1")
class Fresh:
    def __add__(self, other):
        d = tempfile.mkdtemp()
        return f"cd('{d}'); fid=fopen('a.txt','w'); fprintf(fid,'1'); fclose(fid); " + other
code = Fresh()
check("copyfile", run(code + "copyfile('a.txt','b.txt'); disp(isfile('a.txt')&&isfile('b.txt'))").strip() == "1")
check("copyfile : remplacement refusé", "annulée" in run(code + "copyfile('a.txt','a2.txt'); copyfile('a.txt','a2.txt')", "n"))
check("movefile", run(code + "movefile('a.txt','m.txt'); disp(isfile('a.txt')); disp(isfile('m.txt'))").split() == ["0", "1"])
check("movefile : source absente", run(code + "movefile('nope','x')").startswith("ERR"))
check("rmdir vide", run(code + "mkdir('z'); rmdir('z'); disp(isfolder('z'))").strip() == "0")
check("rmdir non vide sans 's' : refusé, dossier intact", run(code + "mkdir('z'); fid=fopen('z/q.txt','w'); fclose(fid); try, rmdir('z'); catch, disp('refus'); end; disp(isfile('z/q.txt'))").split() == ["refus", "1"])
check("rmdir 's' annulé : rien n'est supprimé", run(code + "mkdir('z'); fid=fopen('z/q.txt','w'); fclose(fid); rmdir('z','s'); disp(isfile('z/q.txt'))", "n").split()[-1] == "1")
check("rmdir 's' confirmé", run(code + "mkdir('z'); fid=fopen('z/q.txt','w'); fclose(fid); rmdir('z','s'); disp(isfolder('z'))").split()[-1] == "0")
check("typecast uint8 -> uint32", run("y=typecast(uint8([1 0 0 0 2 0 0 0]),'uint32'); disp(class(y)); disp(y)").split() == ["uint32", "1", "2"])
check("typecast aller-retour double", run("disp(typecast(typecast(3.5,'uint8'),'double'))").strip() == "3.5000")
check("typecast : octets incompatibles refusés", run("typecast(uint8([1 2 3]),'uint32')").startswith("ERR"))
check("nargchk", run("disp(isempty(nargchk(1,2,2))); disp(nargchk(1,2,3))").split("\n")[0].strip() == "1")
check("textscan avec délimiteur", run("C=textscan(sprintf('a,1\\nb,2'),'%s %f','Delimiter',','); disp(C{2}'); disp(C{1}{2})").split() == ["1", "2", "b"])
check("textscan colonne ignorée", run("C=textscan('x 1 y 2','%*s %f'); disp(C{1}')").split() == ["1", "2"])
check("textscan format inconnu refusé", run("textscan('1','%z')").startswith("ERR"))
PARSER = "function r = f(varargin)\n p = inputParser; p.FunctionName='f'; addRequired(p,'x',@isnumeric); p.addOptional('y',5); addParameter(p,'mode','fast',@ischar); parse(p,varargin{:}); r = p.Results;\nend\n"
check("inputParser : défauts", run(PARSER + "r=f(1); disp(r.y); disp(r.mode)").split() == ["5", "fast"])
check("inputParser : valeurs données", run(PARSER + "r=f(1,2,'mode','slow'); disp(r.y); disp(r.mode)").split() == ["2", "slow"])
check("inputParser : validateur refuse", "invalide" in run(PARSER + "try, f('a'); catch e, disp(e.message); end"))
check("inputParser : paramètre inconnu refusé", "inconnu" in run(PARSER + "try, f(1,2,'zzz',3); catch e, disp(e.message); end"))
check("inputParser : KeepUnmatched", run("p=inputParser; p.KeepUnmatched=true; addParameter(p,'a',1); parse(p,'b',2); disp(p.Unmatched.b)").strip() == "2")
check("inputParser : doublon refusé", run("p=inputParser; addRequired(p,'x'); addRequired(p,'x')").startswith("ERR"))
print(f"{len(bad)} échec(s)" if bad else "optimisation et fichiers : tout est bon"); sys.exit(1 if bad else 0)
