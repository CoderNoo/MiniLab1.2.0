"""Troisième banque : programmes complets de type cours/TP (algorithmes, texte, données), sortie attendue connue."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter
P = [
("tri-bulles", """v=[5 2 9 1 7]; n=numel(v);
for i=1:n-1, for j=1:n-i, if v(j)>v(j+1), t=v(j); v(j)=v(j+1); v(j+1)=t; end, end, end
disp(v)""", "1 2 5 7 9"),
("pgcd-euclide", """function g=pgcd(a,b)
  while b~=0, t=mod(a,b); a=b; b=t; end
  g=a;
end
disp(pgcd(48,18)); disp(pgcd(17,5))""", "6\n1"),
("fibonacci-iteratif", """f=zeros(1,10); f(1)=1; f(2)=1; for k=3:10, f(k)=f(k-1)+f(k-2); end; disp(f)""", "1 1 2 3 5 8 13 21 34 55"),
("crible-eratosthene", """N=30; p=true(1,N); p(1)=false;
for i=2:floor(sqrt(N)), if p(i), p(i*i:i:N)=false; end, end
disp(find(p))""", "2 3 5 7 11 13 17 19 23 29"),
("factorielle-recursive", """function r=fact(n)
  if n<=1, r=1; else, r=n*fact(n-1); end
end
disp(fact(5)); disp(fact(10))""", "120\n3628800"),
("collatz", """n=6; c=0; while n~=1, if mod(n,2)==0, n=n/2; else, n=3*n+1; end; c=c+1; end; disp(c)""", "8"),
("recherche-dichotomique", """v=[1 3 5 7 9 11]; x=7; lo=1; hi=numel(v); pos=-1;
while lo<=hi, mid=floor((lo+hi)/2); if v(mid)==x, pos=mid; break; elseif v(mid)<x, lo=mid+1; else hi=mid-1; end, end
disp(pos)""", "4"),
("palindrome", """s='kayak'; disp(strcmp(s,fliplr(s))); t='hello'; disp(strcmp(t,fliplr(t)))""", "1\n0"),
("compter-voyelles", """s='programmation'; disp(sum(ismember(s,'aeiou')))""", "5"),
("cesar", """s='abc'; disp(char(mod(s-'a'+3,26)+'a'))""", "def"),
("mots-map", """t='a b a c b a'; w=strsplit(t,' '); m=containers.Map();
for k=1:numel(w), if isKey(m,w{k}), m(w{k})=m(w{k})+1; else, m(w{k})=1; end, end
ks=keys(m); for k=1:numel(ks), fprintf('%s=%d\\n',ks{k},m(ks{k})); end""", "a=3\nb=2\nc=1"),
("bissection", """f=@(x) x^2-2; a=1; b=2; for k=1:40, c=(a+b)/2; if f(a)*f(c)<=0, b=c; else, a=c; end, end; fprintf('%.6f\\n',c)""", "1.414214"),
("newton", """x=1; for k=1:6, x=x-(x^2-2)/(2*x); end; fprintf('%.8f\\n',x)""", "1.41421356"),
("trapeze", """x=linspace(0,1,101); disp(round(trapz(x,x.^2)*1e3)/1e3)""", "0.3330"),
("regression-lineaire", """x=[1 2 3 4]; y=[3 5 7 9]; p=polyfit(x,y,1); fprintf('%.4f %.4f\\n',p(1),p(2))""", "2.0000 1.0000"),
("statistiques", """d=[2 4 4 4 5 5 7 9]; fprintf('%g %g %g %g\\n',mean(d),median(d),mode(d),std(d,1))""", "5 4.5 4 2"),
("moyenne-ponderee", """n=[12 15 9]; c=[2 3 1]; fprintf('%.2f\\n',sum(n.*c)/sum(c))""", "13.00"),
("systeme-lineaire", """A=[2 1;1 3]; b=[3;5]; x=A\\b; fprintf('%.4f %.4f\\n',x)""", "0.8000 1.4000"),
("matrices-bases", """A=[1 2;3 4]; disp(A*A); disp(A.*A); disp(A'); disp(trace(A)); disp(rank(A))""", "7 10\n15 22\n1 4\n9 16\n1 3\n2 4\n5\n2"),
("masque-logique", """v=[3 -1 4 -1 5]; v(v<0)=0; disp(v); disp(sum(v>2)); disp(any(v==0)); disp(all(v>=0))""", "3 0 4 0 5\n3\n1\n1"),
("find-indices", """v=[10 20 30 20]; disp(find(v==20)); [m,i]=max(v); disp([m i]); disp(find(v>15,1))""", "2 4\n30 3\n2"),
("sommes-cumulees", """disp(cumsum(1:5)); disp(prod(1:5)); disp(diff([1 4 9 16]))""", "1 3 6 10 15\n120\n3 5 7"),
("tri-decroissant", """[s,i]=sort([3 1 2],'descend'); disp(s); disp(i)""", "3 2 1\n1 3 2"),
("unique-ismember", """v=[3 1 3 2 1]; u=unique(v); disp(u); disp(ismember(2,v)); disp(setdiff(v,[1 2]))""", "1 2 3\n1\n3"),
("sortrows", """A=[3 1;1 2;2 0]; disp(sortrows(A)); disp(sortrows(A,-2))""", "1 2\n2 0\n3 1\n1 2\n3 1\n2 0"),
("compte-while", """s=0; k=0; while s<100, k=k+1; s=s+k; end; disp(k); disp(s)""", "14\n105"),
("continue-break", """t=0; for k=1:10, if mod(k,2)==0, continue; end; if k>7, break; end; t=t+k; end; disp(t)""", "16"),
("struct-eleves", """e(1).nom='Ana'; e(1).note=14; e(2).nom='Luc'; e(2).note=9;
for k=1:numel(e), if e(k).note>=10, r='admis'; else, r='refuse'; end; fprintf('%s: %s\\n',e(k).nom,r); end""", "Ana: admis\nLuc: refuse"),
("compte-bancaire", """s=100; for m=1:3, s=s*1.05; end; fprintf('%.2f\\n',s)""", "115.76"),
("conversion-temperature", """c=[0 25 100]; f=c*9/5+32; disp(f)""", "32 77 212"),
("table-multiplication", """for i=1:3, for j=1:3, fprintf('%d ',i*j); end; fprintf('\\n'); end""", "1 2 3\n2 4 6\n3 6 9"),
("triangle-etoiles", """for i=1:3, disp(repmat('*',1,i)); end""", "*\n**\n***"),
("nombres-pairs", """v=1:10; disp(v(mod(v,2)==0)); disp(sum(v(mod(v,2)==1)))""", "2 4 6 8 10\n25"),
("num2str-sprintf", """disp(num2str(3.14159,4)); disp(sprintf('%5.2f|%-4d|%s',2.5,7,'ok')); disp(mat2str([1 2;3 4]))""", "3.142\n 2.50|7   |ok\n[1 2;3 4]"),
("chaines", """s='  Bonjour Monde  '; t=strtrim(s); disp(upper(t)); disp(strrep(t,'Monde','tous')); disp(length(t)); disp(strfind(t,'o'))""", "BONJOUR MONDE\nBonjour tous\n13\n2 5 10"),
("regexp-nombres", """s='a12b345c6'; t=regexp(s,'\\d+','match'); disp(numel(t)); disp(t{2}); disp(regexprep(s,'\\d','#'))""", "3\n345\na##b###c#"),
("entiers-saturation", """a=uint8(250)+10; b=int8(-100)-100; disp(a); disp(b); disp(class(a)); disp(idivide(int32(7),int32(2)))""", "255\n-128\nuint8\n3"),
("arrondis", """disp([round(2.5) round(-2.5) fix(-2.7) floor(-2.1) ceil(2.1)])""", "3 -3 -2 -3 3"),
("matrice-identite-puissance", """A=[1 1;1 0]; disp(A^5)""", "8 5\n5 3"),
("min-max-matrice", """A=[4 9 2;3 5 7;8 1 6]; disp(max(A)); disp(min(A,[],2)'); disp(max(A(:))); disp(sum(diag(A)))""", "8 9 7\n2 3 1\n9\n15"),
("reshape-colon", """A=reshape(1:6,2,3); disp(A); disp(A(:,2)'); disp(A(end,:)); disp(numel(A))""", "1 3 5\n2 4 6\n3 4\n2 4 6\n6"),
("cellules-tri", """c={'pomme','banane','cerise'}; s=sort(c); disp(s{1}); disp(numel(c)); disp(any(strcmp(c,'banane')))""", "banane\n3\n1"),
("fonction-handle-liste", """f={@sin,@cos}; disp(round(f{2}(0))); g=@(x,y) x+y; disp(g(2,3))""", "1\n5"),
("globale", """global G; G=5; function f(), global G; G=G+1; end
f(); f(); disp(G)""", "7"),
("sous-fonction-retour-multiple", """function [s,p]=sp(a,b), s=a+b; p=a*b; end
[x,y]=sp(3,4); disp([x y])""", "7 12"),
("erreur-personnalisee", """try, error('Test:id','Valeur %d trop grande',12); catch e, fprintf('%s | %s\\n',e.identifier,e.message); end""", "Test:id | Valeur 12 trop grande"),
("verifier-entrees", """function r=racine(x), if x<0, error('negatif'); end, r=sqrt(x); end
try, racine(-4); catch e, disp(e.message); end; disp(racine(9))""", "negatif\n3"),
("isrow-size", """v=1:4; disp(size(v)); disp(isrow(v)); disp(size(v')); disp(length(zeros(3,7)))""", "1 4\n1\n4 1\n7"),
("linspace-meshgrid", """[X,Y]=meshgrid(1:2,1:3); disp(X); disp(Y); disp(linspace(0,1,5))""", "1 2\n1 2\n1 2\n1 1\n2 2\n3 3\n0 0.2500 0.5000 0.7500 1.0000"),
("polynomes", """p=[1 -3 2]; disp(roots(p)'); disp(polyval(p,3)); disp(conv([1 1],[1 -1]))""", "2 1\n2\n1 0 -1"),
("interpolation", """disp(interp1([1 2 3],[10 20 30],2.5)); disp(interp1([0 10],[0 100],[2 5]))""", "25\n20 50"),
("integrale-handle", """disp(round(integral(@(x) x.^2,0,3)*1000)/1000); disp(round(quad(@(x) sin(x),0,pi)*1e4)/1e4)""", "9\n2"),
("ode-decroissance", """[t,y]=ode45(@(t,y) -2*y,[0 1],1); fprintf('%.3f\\n',y(end))""", "0.135"),
("fzero-fminsearch", """r=fzero(@(x) cos(x)-x,[0 1]); fprintf('%.4f\\n',r); m=fminsearch(@(x) (x-3)^2,0); fprintf('%.3f\\n',m)""", "0.7391\n3.000"),
("texte-cellule-strcmp", """c={'pomme','banane','cerise'}; disp(strcmp(c,'banane')); disp(find(strcmp(c,'cerise'))); disp(strcmp(c,{'pomme','x','cerise'})); disp(strcmpi(c,'POMME'))""", "0 1 0\n3\n1 0 1\n1 0 0"),
("texte-cellule-contains", """c={'rapport.m','notes.txt','calcul.m'}; disp(endsWith(c,'.m')); disp(contains(c,{'note','calc'})); disp(startsWith(c,'r'))""", "1 0 1\n0 1 1\n1 0 0"),
("texte-cellule-transformations", """c={'ab','cb'}; r=strrep(c,'b','X'); disp(r{2}); t=strcat(c,'!'); disp(t{1}); disp(str2double({'1','2.5','x'}))""", "cX\nab!\n1.0000 2.5000 NaN"),
("texte-cellule-pas-modifiee", """c={'b','a'}; s=sort(c); disp(c{1}); disp(s{1})""", "b\na"),
]
norm = lambda t: "\n".join(" ".join(l.split()) for l in t.strip().splitlines())
bad = 0
for n, code, want in P:
    out = []; it = Interpreter(write=out.append, read=lambda p: "o"); it.cwd = tempfile.mkdtemp(); it.on_clc = lambda: None
    try: it.run(code)
    except Exception as e: out.append("ERREUR " + getattr(e, "message", repr(e)))
    if norm("".join(out)) != norm(want):
        bad += 1; print("✗", n, "\n  obtenu ", repr(norm("".join(out))), "\n  attendu", repr(norm(want)))
print(len(P), "programmes,", bad, "écarts")
sys.exit(1 if bad else 0)
