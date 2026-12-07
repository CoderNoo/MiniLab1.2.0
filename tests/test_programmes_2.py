"""Deuxième banque : programmes de débutant à intermédiaire, avec la sortie qu'a Matlab."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter
P = [
("switch-chaine", """cmd='stop'; switch cmd
 case {'go','run'}, disp('marche')
 case 'stop', disp('arret')
 otherwise, disp('?')
end""", "arret"),
("switch-nombre", """for k=1:3, switch k, case 1, fprintf('un\\n'); case {2,3}, fprintf('deux-trois\\n'); end, end""", "un\ndeux-trois\ndeux-trois"),
("try-catch", """try, error('Mon:id','valeur %d invalide',5); catch e, disp(e.message); disp(e.identifier); end""", "valeur 5 invalide\nMon:id"),
("try-indice", """try, x=[1 2 3]; y=x(5); catch err, disp('erreur attrapee'); end""", "erreur attrapee"),
("varargin", """function s=somme(varargin)
  s=0; for k=1:nargin, s=s+varargin{k}; end
end
disp(somme(1,2,3,4))""", "10"),
("varargout", """function varargout=deux()
  for k=1:nargout, varargout{k}=k*10; end
end
[a,b]=deux(); disp([a b])""", "10 20"),
("nargin-defaut", """function r=puiss(x,n)
  if nargin<2, n=2; end
  r=x^n;
end
disp(puiss(3)); disp(puiss(2,5))""", "9\n32"),
("handle-capture", """k=3; f=@(x) x*k; k=100; disp(f(2))""", "6"),
("cellfun-uniform", """c={'a','bcd','ef'}; disp(cellfun(@length,c)); r=cellfun(@(s) [s '!'],c,'UniformOutput',false); disp(r{2})""", "1 3 2\nbcd!"),
("cellfun-isempty", """c={1,[],'x',{}}; disp(cellfun('isempty',c)); disp(cellfun(@isempty,c))""", "0 1 0 1\n0 1 0 1"),
("arrayfun", """disp(arrayfun(@(x) x^2,1:4)); r=arrayfun(@(x) 1:x,1:3,'UniformOutput',false); disp(numel(r{3}))""", "1 4 9 16\n3"),
("struct-dynamique", """s=struct(); n='alpha'; s.(n)=5; s.beta=7; f=fieldnames(s); for k=1:numel(f), fprintf('%s=%d\\n',f{k},s.(f{k})); end""", "alpha=5\nbeta=7"),
("isfield-rmfield", """s.a=1; s.b=2; disp(isfield(s,'a')); s=rmfield(s,'a'); disp(isfield(s,'a')); disp(isfield(s,{'a','b'}))""", "1\n0\n0 1"),
("map", """m=containers.Map(); m('x')=1; m('y')=2; disp(m.Count); disp(m.isKey('x')); k=keys(m); disp(k{2}); disp(m('y'))""", "2\n1\ny\n2"),
("global", """global G; G=5; function addg(), global G; G=G+1; end
addg(); addg(); disp(G)""", "7"),
("persistent", """function c=compte()
  persistent n; if isempty(n), n=0; end; n=n+1; c=n;
end
compte(); compte(); disp(compte())""", "3"),
("suppression-colonne", """A=magic(3); A(:,2)=[]; disp(size(A)); A(1,:)=[]; disp(A)""", "3 2\n3 7\n4 2"),
("agrandissement", """v=[]; for k=1:4, v(end+1)=k^2; end; disp(v); c={}; c{end+1}='a'; c{end+1}='b'; disp(numel(c))""", "1 4 9 16\n2"),
("min-max-dim", """A=[3 9 1;4 2 8]; [m,i]=max(A,[],2); disp(m'); disp(i'); disp(min(A(:))); disp(max(A,5))""", "9 8\n2 3\n1\n5 9 5\n5 5 8"),
("nan-ops", """x=[1 NaN 3]; disp(sum(x)); disp(sum(x(~isnan(x)))); disp(isnan(x)); disp(max(x)); disp(mean(x,'omitnan'))""", "NaN\n4\n0 1 0\n3\n2"),
("sortrows-col", """A=[1 5;3 2;2 9]; disp(sortrows(A,2)); disp(sortrows(A,-1)')""", "3 2\n1 5\n2 9\n3 2 1\n2 9 5\n"),
("unique-filas", """A=[1 2;1 2;3 4]; disp(unique(A,'rows')); [tf,loc]=ismember([3 4],A,'rows'); disp(tf); disp(loc)""", "1 2\n3 4\n1\n3"),
("enteros", """a=int8(100); b=a*2; disp(b); disp(class(5+int8(3))); disp(intmax('int8')); disp(uint8(3.7)); disp(int32(10)/int32(4))""", "127\nint8\n127\n4\n3"),
("logicos", """a=[1 0 2]; disp(a&1); disp(a|0); disp(~a); disp(any(a)); disp(all(a)); disp(class(a>0))""", "1 0 1\n1 0 1\n0 1 0\n1\n0\nlogical"),
("complejos", """z=3+4i; disp(abs(z)); disp(real(z)); disp(imag(conj(z))); disp(round(angle(1i)*100)/100)""", "5\n3\n-4\n1.5700"),
("cadenas", """s='  Hola Mundo  '; t=strtrim(s); disp(t); disp(length(t)); disp(strrep(t,'o','0')); disp(lower(t)); p=strsplit('a,b,c',','); disp(numel(p)); disp(strjoin(p,'-'))""", "Hola Mundo\n10\nH0la Mund0\nhola mundo\n3\na-b-c"),
("strfind-contains", """s='abracadabra'; disp(strfind(s,'bra')); disp(contains(s,'cad')); disp(startsWith(s,'abra')); disp(endsWith(s,'x'))""", "2 9\n1\n1\n0"),
("num2str-matriz", """disp(num2str([1 2;3 4])); disp(num2str(3.14159)); disp(num2str(1e6)); disp(num2str(true)); disp(['v=' num2str(0.5)])""", "1  2\n3  4\n3.1416\n1000000\n1\nv=0.5"),
("str2num-double", """disp(str2double('3.5')+1); disp(str2num('[1 2 3]')*2); disp(isnan(str2double('abc')))""", "4.5000\n2 4 6\n1"),
("disp-vacio", """x=[]; disp(isempty(x)); disp(size(x)); y=zeros(0,3); disp(size(y)); disp(numel(y))""", "1\n0 0\n0 3\n0"),
("while-break-continue", """s=0; for k=1:10, if mod(k,2)==0, continue, end; if k>7, break, end; s=s+k; end; disp(s)""", "16"),
("fib", """f=zeros(1,10); f(1:2)=1; for k=3:10, f(k)=f(k-1)+f(k-2); end; disp(f)""", "1 1 2 3 5 8 13 21 34 55"),
("primos", """disp(primes(30)); disp(isprime(97)); disp(factor(84)); disp(gcd(12,18)); disp(lcm(4,6))""", "2 3 5 7 11 13 17 19 23 29\n1\n2 2 3 7\n6\n12"),
("estadistica", """x=[2 4 4 4 5 5 7 9]; disp(mean(x)); disp(median(x)); disp(mode(x)); disp(std(x,1)); disp(var(x,1)); disp(range(x))""", "5\n4.5000\n4\n2\n4\n7"),
("polinomios", """p=[1 -3 2]; disp(roots(p)'); disp(polyval(p,3)); disp(round(polyfit([1 2 3],[2 4 6],1)*1e6)/1e6); disp(conv([1 1],[1 -1]))""", "2 1\n2\n2 0\n1 0 -1"),
("interp", """disp(interp1([1 2 3],[10 20 30],2.5)); disp(interp1([1 2 3],[10 20 30],[1.5 2.5]))""", "25\n15 25"),
("meshgrid", """[X,Y]=meshgrid(1:3,1:2); disp(X); disp(Y); disp(size(X.*Y))""", "1 2 3\n1 2 3\n1 1 1\n2 2 2\n2 3"),
("reshape-perm", """A=reshape(1:6,2,3); disp(A'); disp(A(:)'); disp(sum(A,2)'); disp(cumsum(A,2))""", "1 2\n3 4\n5 6\n1 2 3 4 5 6\n9 12\n1 4 9\n2 6 12"),
("repmat-cat", """disp(repmat([1 2],2,2)); disp([1 2;3 4](2,:)); disp(cat(1,[1 2],[3 4])); disp(horzcat([1],[2 3]))""", "1 2 1 2\n1 2 1 2\n3 4\n1 2\n3 4\n1 2 3"),
("find-n", """x=[0 1 0 1 1]; disp(find(x,2)); disp(find(x,1,'last')); [r,c]=find([0 1;1 0]); disp([r c])""", "2 4\n5\n2 1\n1 2"),
("fprintf-celda", """c={'uno','dos'}; for k=1:2, fprintf('%d: %s\\n',k,c{k}); end; fprintf('%s\\n','fin'); fprintf('%5.1f\\n',[1.26 2.5])""", "1: uno\n2: dos\nfin\n  1.3\n  2.5"),
("fprintf-sin-nl", """fprintf('a'); fprintf('b'); fprintf('\\n'); fprintf('%d\\n',3); fprintf('%e\\n',12345.678); fprintf('%g %g\\n',0.0001,100000)""", "ab\n3\n1.234568e+04\n0.0001 100000"),
("formato-largo", """format long; disp(pi); x=1/3; disp(x); format short; disp(pi)""", "3.141592653589793\n0.333333333333333\n3.1416"),
("ceros-ones-eye", """disp(zeros(2,3)); disp(eye(2)); disp(ones(1,3)*2); disp(diag([1 2])); disp(trace(magic(3))); disp(rank(magic(4)))""", "0 0 0\n0 0 0\n1 0\n0 1\n2 2 2\n1 0\n0 2\n15\n3"),
("rand-forma", """rng(1); x=rand(3,2); disp(size(x)); disp(all(x(:)>=0&x(:)<=1)); y=randi(10,1,5); disp(all(y>=1&y<=10)); disp(size(randn(2)))""", "3 2\n1\n1\n2 2"),
("ternario-op", """x=5; y=(x>3)*10+(x<=3)*20; disp(y); disp(ifelse_test(4)); 
function r=ifelse_test(v), if v>3, r='grande'; else, r='pequeno'; end, end""", "10\ngrande"),
("ode-simple", """[t,y]=ode45(@(t,y) -y,[0 1],1); disp(abs(y(end)-exp(-1))<1e-3)""", "1"),
("fzero-fmin", """disp(round(fzero(@(x) x^2-2,[0 2])*1e4)/1e4); x=fminsearch(@(x) (x-3)^2,0); disp(round(x*100)/100); disp(round(integral(@(x) x.^2,0,3)))""", "1.4142\n3\n9"),
("fft", """x=[1 0 0 0]; disp(abs(fft(x))); y=ifft(fft([1 2 3])); disp(real(y))""", "1 1 1 1\n1 2 3"),
("conv-filter", """disp(conv([1 2 3],[1 1])); disp(filter(1,[1 -0.5],[1 0 0]))""", "1 3 5 3\n1.0000 0.5000 0.2500"),
("det-inv", """A=[4 7;2 6]; disp(det(A)); disp(inv(A)); disp(round(A*inv(A))); disp(norm([3 4])); disp(A')""", "10\n0.6000 -0.7000\n-0.2000 0.4000\n1 0\n0 1\n5\n4 2\n7 6"),
("lu-qr", """[L,U,P]=lu([4 3;6 3]); disp(round(L*U-P*[4 3;6 3])); [Q,R]=qr([1 0;0 1]); disp(abs(round(Q)))""", "0 0\n0 0\n1 0\n0 1"),
("celdas-anidadas", """c={1,{2,'x'}}; disp(c{2}{2}); disp(class(c{2})); c{2}{1}=9; disp(c{2}{1}); disp(size(c))""", "x\ncell\n9\n1 2"),
("estructura-anid", """s.a.b=3; s.a.c='z'; disp(s.a.b); disp(numel(fieldnames(s.a))); t=struct('n',{1,2,3}); disp(size(t)); disp(t(2).n)""", "3\n2\n1 3\n2"),
("fecha-tiempo", """disp(ischar(date)); c=clock; disp(numel(c)); disp(floor(now)>700000)""", "1\n6\n1"),
("isa-class", """disp(class(1)); disp(class('a')); disp(class(@sin)); disp(class({})); disp(class(true)); disp(class(int8(1))); disp(isa(1,'numeric')); disp(isa(int8(1),'integer'))""", "double\nchar\nfunction_handle\ncell\nlogical\nint8\n1\n1"),
("evaluar", """eval('x=3;'); disp(x); eval('bad(', 'disp(''fallo'')'); disp(feval(@plus,1,2)); f=str2func('@(x) x+1'); disp(f(1)); disp(func2str(f))""", "3\nfallo\n3\n2\n@(x) x+1"),
("accumarray", """disp(accumarray([1;2;1],[10;20;30])'); disp(histc([1 2 2 3],1:3)); disp(cumprod([1 2 3]))""", "40 20\n1 2 1\n1 2 6"),
("bits", """disp(bitand(12,10)); disp(bitor(12,10)); disp(bitxor(12,10)); disp(bitshift(1,3)); disp(dec2bin(5)); disp(bin2dec('101')); disp(dec2hex(255))""", "8\n14\n6\n8\n101\n5\nFF"),
("logica-corto", """a=0; if a~=0 && 1/a>1, disp('si'); else, disp('no'); end; b=[]; if isempty(b) || b(1)>0, disp('ok'); end""", "no\nok"),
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
