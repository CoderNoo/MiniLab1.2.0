% Démonstration des bases
clc; clear;

notes = [12 15 9 18 11];
fprintf('Moyenne : %.2f\n', mean(notes));
fprintf('Meilleure note : %d\n', max(notes));

A = [4 1; 2 3];
b = [1; 2];
x = A \ b          % résolution du système A*x = b

for k = 1:length(notes)
    if notes(k) >= 10
        fprintf('Élève %d : réussi\n', k);
    else
        fprintf('Élève %d : échec\n', k);
    end
end

fprintf('5! = %d\n', factorielle(5));

function r = factorielle(n)
    if n <= 1
        r = 1;
    else
        r = n * factorielle(n - 1);
    end
end
