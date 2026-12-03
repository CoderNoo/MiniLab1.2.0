"""Programmes de types variés écrits comme pour Matlab : le résultat doit être celui de Matlab."""
import os, sys
import tempfile; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter
P=[
("crible","""n=30; p=true(1,n); p(1)=false;
for k=2:floor(sqrt(n))
  if p(k), p(k*k:k:n)=false; end
end
disp(find(p))""","     2     3     5     7    11    13    17    19    23    29"),
("recursion","""function r=fact(n)
  if n<=1, r=1; else, r=n*fact(n-1); end
end
disp(fact(10))""","3628800"),
("structarray","""s(1).nom='Ana'; s(1).note=12; s(2).nom='Bob'; s(2).note=15;
notes=[s.note]; disp(mean(notes)); names={s.nom}; disp(strjoin(names,','))""","13.5000\nAna,Bob"),
("sortrows","""A=[3 1;1 2;2 0]; B=sortrows(A,1); disp(B(:,1)'); [~,i]=sort(A(:,2),'descend'); disp(i')""","1 2 3\n2 1 3"),
("cellule-boucle","""c={'a','bb','ccc'}; t=0; for k=1:numel(c), t=t+length(c{k}); end; disp(t)
for x=[1 2;3 4], disp(x'), end""","6\n1 3\n2 4"),
("do-while-like","""k=0; while true, k=k+1; if k>=3, break, end, end; disp(k)""","3"),
("ismember-unique","""[u,i,j]=unique([3 1 3 2]); disp(u); disp(j'); disp(i'); disp(ismember(2,[1 2 3])); disp(unique([3 1 3 2],'stable')); disp(unique({'b','a','b'}))""","1 2 3\n3 1 3 2\n2 4 1\n1\n3 1 2\n{'a'} {'b'}"),
("matrices","""A=[2 1;1 3]; [V,D]=eig(A); disp(round(diag(D)'*1000)/1000); disp(det(A)); disp((A\\[3;5])')""","1.3820 3.6180\n5\n0.8000 1.4000"),
("texte","""s='Hello World'; disp(fliplr(s)); disp(regexprep(s,'o','0')); disp(upper(s(1:5))); disp(num2str(pi,8)); disp(strcmpi('A','a'))""","dlroW olleH\nHell0 W0rld\nHELLO\n3.1415927\n1"),
("fprintf-matriz","""fprintf('%d %d\\n',[1 2;3 4]); fprintf('%6.2f|%-5s|\\n',3.14159,'ab')""","1 3\n2 4\n  3.14|ab   |"),
("logical-idx","""x=1:10; x(mod(x,2)==0)=[]; disp(x); disp(any(x>8)); disp(cumsum(x)(end))""","1 3 5 7 9\n1\n25"),
("anon-cell","""fs={@sin,@cos,@(t)t.^2}; for k=1:3, disp(round(fs{k}(0)*10)/10), end""","0\n1\n0"),
("bitshift-int","""a=uint8(200); b=a+100; disp(b); disp(class(b)); disp(idivide(int32(7),int32(2)))""","255\nuint8\n3"),
("isrow-validar","""x=[1 2 3]; disp(isrow(x)); disp(iscolumn(x')); disp(isvector(x)); disp(isscalar(5)); disp(ismatrix(x))""","1\n1\n1\n1\n1"),
("inputParser-less","""function out=ff(a,b)
  if nargin<2, b=10; end
  out=a+b;
end
disp(ff(1)); disp(ff(1,2))""","11\n3"),
("global","""global G; G=5; function r=usaG(), global G; r=G*2; end; disp(usaG())""","10"),
("tic-toc","""tic; x=toc; disp(x>=0)""","1"),
("trapz-cum","""x=0:0.5:2; disp(trapz(x,x.^2)); disp(diff([1 4 9])); disp(prod([1 2 3 4]))""","2.7500\n3 5\n24"),
("circshift","""disp(circshift(1:5,2)); disp(fliplr(1:3)); disp(kron([1 2],[1 1])); disp(cross([1 0 0],[0 1 0])); disp(dot([1 2 3],[4 5 6]))""","4 5 1 2 3\n3 2 1\n1 1 2 2\n0 0 1\n32"),
("bool-ops","""disp(xor(true,false)); disp(~isempty([1])); a=5; a(3)=1; disp(a)""","1\n1\n5 0 1"),
("end-in-fn","""v=1:5; disp(v(end:-1:end-1)); disp(v([1 end])); m=magic(4); disp(m(end,1))""","5 4\n1 5\n4"),
("num2cell-struct","""c=num2cell([1 2]); disp(class(c)); s=cell2struct({1;'x'},{'a';'b'},1); disp(s.b); disp(isstruct(s))""","cell\nx\n1"),
("regexp","""[tok,mat]=regexp('ab12cd345','\\d+','tokens','match'); disp(mat{2}); disp(numel(mat))""","345\n2"),
("while-input-less","""x=10; while x>1, x=x/2; end; disp(x)""","0.6250"),
("sprintf-vec","""disp(sprintf('%d,',1:3)); disp(mat2str([1 2;3 4])); disp(int2str(3.7)); disp(isnumeric('a'))""","1,2,3,\n[1 2;3 4]\n4\n0"),
]
norm=lambda t:"\n".join(" ".join(l.split()) for l in t.strip().splitlines())
bad=0
for n,code,want in P:
    out=[]; it=Interpreter(write=out.append,read=lambda p:"o"); it.cwd=tempfile.mkdtemp(); it.on_clc=lambda:None
    open(os.path.join(it.cwd,"x"),"w").close()
    try: it.run(code)
    except Exception as e: out.append("ERREUR "+getattr(e,"message",repr(e)))
    if norm("".join(out))!=norm(want): bad+=1; print("✗",n,"\n  obtenu ",repr(norm("".join(out))),"\n  attendu",repr(norm(want)))
print(len(P),"programmes,",bad,"écarts")
sys.exit(1 if bad else 0)
