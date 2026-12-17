"""Programmes de types variés écrits comme pour Matlab : le résultat doit être celui de Matlab."""
import os, sys
import tempfile; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter
CASES=[
("fprintf('a\\n'); fprintf('b\\n')","a\nb\n"),
("fprintf('Valeur : %d', 5); fprintf(' fin\\n')","Valeur : 5 fin\n"),
("fprintf('%d %d\\n',[1 2;3 4])","1 3\n2 4\n"),
("fprintf('%s\\n','deux\\n')","deux\\n\n"),
("fprintf('%d, ',[1 2 3]); fprintf('\\n')","1, 2, 3, \n"),
("fprintf('100%%\\n')","100%\n"),
("fprintf('\\t|\\n')","\t|\n"),
("[s,i]=sort([4 NaN 2],'descend'); disp(s); disp(i)","   NaN     4     2\n     2     1     3\n"),
("c=sort({'pomme','Abricot','banane'}); disp(c{1}); disp(c{3})","Abricot\npomme\n"),
("[s,i]=sort([3 1 3 2],'descend'); disp(i)","     1     3     4     2\n"),
("disp([0.417 0.7203 1.1437e-4])","    0.4170    0.7203    0.0001\n"),
("function varargout=f(varargin)\nfor k=1:nargout,varargout{k}=k*numel(varargin);end\nend\n[a,b,c]=f(1,2); disp([a b c])","     2     4     6\n"),
("g=@(varargin) numel(varargin); disp(g(1,2,3))","3\n"),
("h=@(a,varargin) a+numel(varargin); disp(h(10,1,1))","12\n"),
("function r=cnt()\npersistent n\nif isempty(n), n=0; end\nn=n+1; r=n;\nend\ncnt(); cnt(); disp(cnt())","3\n"),
("s=struct(); k='abc'; s.(k)=5; disp(s.abc); disp(s.('abc'))","5\n5\n"),
("disp(0xFF+0b101)","   260\n"),
("eval('q=3;'); disp(q)","3\n"),
("eval('bad bad','z=7;'); disp(z)","7\n"),
("t=evalc('disp(5)'); disp(strtrim(t))","5\n"),
("try, error('mod:x','Oups %d',3); catch ME, disp(ME.identifier); disp(ME.message); disp(class(ME.stack)); end","mod:x\nOups 3\nstruct\n"),
("try, try, error('a:b','in'); catch e1, rethrow(e1); end; catch e2, disp(e2.message); end","in\n"),
("ME=MException('a:b','val %d',4); try, throw(ME); catch q, disp(q.message); end","val 4\n"),
("m=containers.Map(); m('a')=1; m('b')=[1 2]; disp(m.Count); disp(isKey(m,'a')); disp(m('b')); k=keys(m); disp(k{2})","2\n     1\n     1     2\nb\n"),
("m=containers.Map({'x','y'},{10,20}); v=values(m); disp(v{2}); m2=m; m2('x')=99; disp(m('x'))","20\n    99\n"),
("m=containers.Map('KeyType','double','ValueType','any'); m(3)='tri'; disp(m(3)); disp(m.isKey(3)); remove(m,3); disp(m.Count)","tri\n     1\n     0\n"),
("m=containers.Map(); try, m('z'); catch e, disp('manque'); end","manque\n"),
("fid=fopen('t.txt','w'); fprintf(fid,'%d %d\\n',1,2); fprintf(fid,'ligne\\n'); fclose(fid); fid=fopen('t.txt','r'); a=fgetl(fid); b=fgetl(fid); disp(a); disp(b); disp(feof(fid)); fclose(fid); disp(numel(fileread('t.txt')))","1 2\nligne\n     1\n    10\n"),
("fid=fopen('t2.txt','w'); fprintf(fid,'3 4 5'); fclose(fid); fid=fopen('t2.txt'); x=fscanf(fid,'%d'); fclose(fid); disp(x')","     3     4     5\n"),
("x=sscanf('3.5 2.5','%f'); disp(x')","    3.5000    2.5000\n"),
("[t,r]=strtok('un deux trois'); disp(t); disp(strtrim(r))","un\ndeux trois\n"),
("disp(logspace(0,2,3))","     1    10   100\n"),
("disp(linsolve([2 0;0 4],[2;4])')","     1     1\n"),
("[m,i]=maxk([3 9 1 7],2); disp(m); disp(i)","     9     7\n     2     4\n"),
("disp(bitand(12,10)); disp(bitor(12,10)); disp(bitxor(12,10)); disp(bitshift(1,3))","     8\n    14\n     6\n     8\n"),
("disp(datestr(datenum(2020,3,15,10,30,0),'yyyy-mm-dd HH:MM:SS')); disp(datenum(2020,1,1))","2020-03-15 10:30:00\n      737791\n"),
("h=plot(1:3); set(h,'LineWidth',3,'Color','r'); disp(get(h,'LineWidth')); ax=gca; set(ax,'XLim',[0 5]); disp(get(ax,'XLim')); disp(ishandle(h))","     3\n     0     5\n     1\n"),
("figure('Name','Essai'); disp(gcf); line([0 1],[0 1]); patch([0 1 0],[0 0 1],'g')","1\n"),
("c={1,'a',{2}}; disp(class(c{3})); disp(c{3}{1})","cell\n     2\n"),
("x=int8(100)+int8(100); disp(x); disp(class(x))","   127\nint8\n"),
("disp(class(1:3)); disp(rms([3 4]))","double\n    3.5355\n"),
("function r=two(a,b,varargin)\nr=1;\nend\ndisp(nargin('two'))","    -3\n"),
("function varargout=vv()\nvarargout{1}=1;\nend\ndisp(nargout('vv'))","    -1\n"),
("format long\nx=1/3\nformat short\ny=1/3","\nx =\n\n   0.333333333333333\n\n\ny =\n\n    0.3333\n\n"),
("x=-0.5; fprintf('%d\\n',round(x))","-1\n"),
("a.b=1; a.c='t'; disp(isfield(a,'c')); disp(numfields(a))","     1\n     2\n"),
("disp(corrcoef([1 2 3],[2 4 7]))","    1.0000    0.9934\n    0.9934    1.0000\n"),
("disp(cov([1 2 3 4]))","    1.6667\n"),
("x=spline([0 1 2 3],[0 1 8 27],1.5); disp(round(x*1000)/1000)","3.3750\n"),
]
bad=0
for code,want in CASES:
    out=[]; it=Interpreter(write=out.append,read=lambda p:"o"); it.cwd=tempfile.mkdtemp(); it.on_clc=lambda:None
    try: it.run(code)
    except Exception as e: out.append("ERREUR "+getattr(e,"message",repr(e)))
    got="".join(out)
    norm=lambda t:'\n'.join(' '.join(l.split()) for l in t.splitlines())
    if norm(got)!=norm(want): bad+=1; print("✗",code.replace("\n"," ⏎ ")[:110],"\n   obtenu",repr(got),"\n   attendu",repr(want))
print(len(CASES),"cas,",bad,"écarts")
sys.exit(1 if bad else 0)
