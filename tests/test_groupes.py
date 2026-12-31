"""groupsummary, innerjoin, outerjoin, struct2table, tiledlayout, bar3 (1.3.7) : valeurs calculées à la main."""
exec(open(__file__.replace("test_groupes", "test_categories"), encoding="utf-8").read().split("C = \"c =")[0])

T = "T = table({'b';'a';'b';'a';'b'}, [10;20;30;40;NaN], 'VariableNames', {'g','v'});\n"
check(T + "G = groupsummary(T, 'g')", "2×2 table", "GroupCount")
check(T + "G = groupsummary(T, 'g', 'mean', 'v'); fprintf('%g;', G.mean_v)", "30;20;")
check(T + "G = groupsummary(T, 'g', {'sum','max'}); fprintf('%g;', G.GroupCount, G.sum_v, G.max_v)", "2;3;60;40;40;30;")
check(T + "G = groupsummary(T, 'g', @(x) x(1), 'v'); fprintf('%g;', G.fun1_v)", "20;10;")
check(T + "G = groupsummary(T, 'g', 'moyenne')", "ERREUR", "Méthodes")
check("c = categorical({'S';'L';'S'}, {'S','L'}); T = table(c, [1;2;3]); G = groupsummary(T, 'c', 'sum'); G", "S", "L")
J = "A = table([1;2;3], {'x';'y';'z'}, 'VariableNames', {'id','nom'}); B = table([3;1;4], [30;10;40], 'VariableNames', {'id','note'});\n"
check(J + "C = innerjoin(A, B); fprintf('%g;', C.id, C.note)", "1;3;10;30;")
check(J + "[C, ia, ib] = innerjoin(A, B); fprintf('%g;', ia, ib)", "1;3;2;1;")
check(J + "C = outerjoin(A, B); size(C), C.Properties.VariableNames", "4     4", "id_L", "id_R")
check(J + "C = outerjoin(A, B, 'MergeKeys', true); fprintf('%g;', C.id); fprintf('%g;', C.note)", "1;2;3;4;10;NaN;30;40;")
check(J + "C = outerjoin(A, B, 'Type', 'left', 'MergeKeys', true); fprintf('%g;', C.id, C.note)", "1;2;3;10;NaN;30;")
check(J + "C = innerjoin(A, B, 'Keys', 'absent')", "ERREUR", "absent")
check("s(1).a = 1; s(1).n = 'u'; s(2).a = 2; s(2).n = 'w'; T = struct2table(s)", "2×2 table")
check("s.a = [1;2]; s.b = {'u';'w'}; T = struct2table(s)", "2×2 table")
check("tiledlayout(2,2); nexttile; plot(1:3); nexttile; plot(3:-1:1); nexttile([1 2]); bar([1 2]); disp(1)", "1")
check("tiledlayout('flow'); for k = 1:5, nexttile; plot(1:k+1); end; disp(1)", "1")
check("tiledlayout(1,2); nexttile(3)", "ERREUR", "grille")
check("bar3(magic(3)); bar3([1 2 3]); disp(1)", "1")

print(f"{total - len(bad)} / {total} vérifications de groupes, jointures et cases")
for b in bad:
    print(" ECHEC", b[:500])
sys.exit(1 if bad else 0)
