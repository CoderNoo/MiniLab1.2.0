"""categorical (1.3.7) : valeurs vérifiées à la main, comportement de MATLAB."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter

bad, total = [], 0


def run(code):
    out = []
    it = Interpreter(write=out.append, read=lambda p: "o")
    it.cwd = tempfile.mkdtemp()
    try:
        it.run(code)
    except Exception as e:
        out.append("ERREUR " + str(getattr(e, "message", e)))
    return "".join(out)


def check(code, *expected):
    global total
    total += 1
    text = run(code)
    for e in expected:
        if e not in text:
            bad.append(f"{code} : « {e} » absent de {text!r}")


C = "c = categorical({'b';'a';'b';''});\n"
check(C + "c", "4×1 categorical", "<undefined>")
check(C + "disp(class(c))", "categorical")
check(C + "disp(categories(c)')", "'a'", "'b'") if False else check(C + "k = categories(c)", "{'a'}", "{'b'}")
check(C + "fprintf('%d;', countcats(c))", "1;2;")
check(C + "fprintf('%d;', isundefined(c))", "0;0;0;1;")
check(C + "fprintf('%d;', c == 'b')", "1;0;1;0;")
check(C + "fprintf('%d;', double(c(1:3)))", "2;1;2;")
check(C + "c(2) = 'z'; k = categories(c)", "{'z'}")
check(C + "d = [c; categorical({'q'})]; fprintf('%d|', numel(d), numel(categories(d)))", "5|3|")
check(C + "[u, i, j] = unique(c); u, fprintf('%d;', j(1:3))", "a", "b", "2;1;2;")
check(C + "x = string(c(1)); disp(x)", "b")
check(C + "c = removecats(c, 'a'); fprintf('%d;', isundefined(c))", "0;1;0;1;")
check(C + "c = renamecats(c, 'a', 'alpha'); c(2)", "alpha")
check(C + "c = mergecats(c, {'a', 'b'}, 'ab'); fprintf('%d;', countcats(c))", "3;")
check(C + "c = addcats(c, 'z'); fprintf('%d;', countcats(c))", "1;2;0;")
check(C + "c = reordercats(c, {'b', 'a'}); fprintf('%d;', countcats(c))", "2;1;")
check("c = categorical([3 1 3]); k = categories(c)", "{'1'}", "{'3'}")
check("c = categorical([1 2 1], [1 2], {'non', 'oui'})", "non", "oui")
S = "s = categorical({'M','S','L'}, {'S','M','L'}, 'Ordinal', true);\n"
check(S + "fprintf('%d;', s < 'L')", "1;1;0;")
check(S + "max(s)", "L")
check(S + "sort(s)", "S   M   L")
check(S + "fprintf('%d', isordinal(s))", "1")
check(S + "s(1) = 'XL'", "ERREUR", "addcats")
check(C + "c < 'b'", "ERREUR", "Ordinal")
check(C + "c + 1", "ERREUR")
check(C + "mean(c)", "ERREUR", "catégories")
check(C + "T = table(c, (1:4)', 'VariableNames', {'g', 'v'})", "4×2 table", "<undefined>")
check(C + "T = table(c, (1:4)', 'VariableNames', {'g', 'v'}); T2 = T(T.g == 'b', :); disp(T2.v')", "1     3")
check(C + "T = table(c); T = sortrows(T, 'c'); T.c(1)", "a")
check(C + "T = table(c); summary(T)", "categorical", "b  2")
check("g = categorical({'x','y','x'}); [n, id] = findgroups(g); disp(n); id", "1     2     1", "x   y")
check("g = categorical({'x','y','x'}); histogram(g); disp(1)", "1")
check("g = categorical({'x','y'}); bar(g, [3 4]); pie(g); disp(1)", "1")
check("a = categorical({'x'}); b = categorical({'x'}); fprintf('%d', isequal(a, b))", "1")

print(f"{total - len(bad)} / {total} vérifications de categorical")
for b in bad:
    print(" ECHEC", b[:400])
sys.exit(1 if bad else 0)
