"""Guides détaillés de la documentation : à quoi ça sert, chaque forme d'appel, exemples commentés, erreurs.
Chaque entrée : "but" (fr, en), "formes" [(syntaxe, fr, en)], "pas" [(code, fr, en)] (le résultat est calculé),
"erreurs" [(situation fr, situation en, solution fr, solution en)]."""

GUIDES = {
    "sort": {
        "but": ("Mettre des valeurs dans l'ordre : notes du plus petit au plus grand, scores du meilleur au moins bon, mots par ordre alphabétique. "
                "sort ne modifie jamais la variable d'origine : il renvoie une copie triée, à ranger dans une variable (B = sort(A)).",
                "Put values in order: marks from lowest to highest, scores from best to worst, words alphabetically. "
                "sort never changes the original variable: it returns a sorted copy, to be stored in a variable (B = sort(A))."),
        "formes": [
            ("B = sort(A)", "Ordre croissant (du plus petit au plus grand). Sur un vecteur, tout est trié ; sur une matrice, chaque colonne est triée séparément.",
             "Ascending order (smallest to largest). On a vector everything is sorted; on a matrix each column is sorted separately."),
            ("B = sort(A, 'descend')", "Ordre décroissant. 'ascend' (croissant) est la valeur par défaut. Les guillemets sont obligatoires.",
             "Descending order. 'ascend' is the default. The quotes are required."),
            ("[B, i] = sort(A)", "Deux sorties : B contient les valeurs triées, i la position d'origine de chacune (B = A(i)). Indispensable pour trier un tableau selon un autre.",
             "Two outputs: B holds the sorted values, i the original position of each (B = A(i)). Essential to sort one array according to another."),
            ("B = sort(A, dim)", "Choisit le sens du tri : sort(A, 1) trie chaque colonne (par défaut), sort(A, 2) trie chaque ligne.",
             "Chooses the direction: sort(A, 1) sorts each column (default), sort(A, 2) sorts each row."),
            ("B = sort(A, dim, 'descend')", "Combine la dimension et l'ordre décroissant.", "Combines the dimension and descending order."),
            ("B = sort({'pomme','abricot'})", "Sur une cellule de textes : tri alphabétique (les majuscules passent avant les minuscules).",
             "On a cell of texts: alphabetical sort (capitals come before lowercase)."),
        ],
        "pas": [
            ("A = [30 10 20 40];\nB = sort(A)\nA",
             "B est trié ; A n'a pas changé. Pour trier A lui-même, écrivez A = sort(A).",
             "B is sorted; A is unchanged. To sort A itself, write A = sort(A)."),
            ("notes = [12 18 9 15];\nsort(notes, 'descend')",
             "Les notes du meilleur au moins bon. Notez les guillemets autour de descend.",
             "The marks from best to worst. Note the quotes around descend."),
            ("notes = [12 18 9 15];\n[~, rang] = sort(notes, 'descend')",
             "Le tilde ~ ignore la première sortie. rang vaut 2 4 1 3 : la meilleure note (18) est en position 2, la suivante (15) en position 4, puis 12 en position 1 et 9 en position 3.",
             "The tilde ~ ignores the first output. rang is 2 4 1 3: the best mark (18) is at position 2, the next (15) at position 4, then 12 at position 1 and 9 at position 3."),
            ("noms = {'Léa','Paul','Zoé'};\nnotes = [12 18 9];\n[~, i] = sort(notes, 'descend');\nnoms(i)",
             "Trier des noms selon leurs notes : on trie les notes, on récupère i, puis on réordonne les noms avec noms(i).",
             "Sorting names by their marks: sort the marks, take i, then reorder the names with names(i)."),
            ("M = [3 1; 2 9; 5 4]\nsort(M)",
             "Sur une matrice, chaque colonne est triée seule : les lignes d'origine sont mélangées. Pour garder les lignes ensemble, utilisez sortrows.",
             "On a matrix each column is sorted alone: the original rows get mixed up. To keep rows together, use sortrows."),
            ("M = [3 1; 2 9; 5 4];\nsort(M, 2, 'descend')",
             "Avec la dimension 2, chaque ligne est triée de gauche à droite, ici dans l'ordre décroissant.",
             "With dimension 2, each row is sorted left to right, here in descending order."),
            ("mots = {'pomme','Abricot','banane'};\nsort(mots)",
             "Les mots sont triés lettre par lettre ; la majuscule de Abricot le place avant les autres.",
             "Words are sorted letter by letter; the capital of Abricot puts it first."),
            ("x = [4 NaN 2 8];\nsort(x)",
             "Les NaN (valeurs manquantes) sont placés à la fin en ordre croissant, au début en ordre décroissant.",
             "NaNs (missing values) go last in ascending order, first in descending order."),
        ],
        "erreurs": [
            ("Le tri a l'air « sans effet » : la variable reste dans le même ordre.", "The sort seems to have no effect: the variable keeps the same order.",
             "sort renvoie un résultat sans modifier la variable. Écrivez A = sort(A).", "sort returns a result without changing the variable. Write A = sort(A)."),
            ("Erreur avec sort(A, descend).", "Error with sort(A, descend).",
             "Le mot doit être un texte : sort(A, 'descend').", "The word must be text: sort(A, 'descend')."),
            ("Sur une matrice, les lignes sont mélangées.", "On a matrix, the rows get mixed up.",
             "Chaque colonne est triée séparément. Pour trier des lignes entières selon une colonne : sortrows(M, colonne).",
             "Each column is sorted separately. To sort whole rows by one column: sortrows(M, column)."),
            ("Je veux les valeurs sans doublons, triées.", "I want the values without duplicates, sorted.",
             "unique(A) trie et supprime les doublons en une seule étape.", "unique(A) sorts and removes duplicates in one step."),
        ],
    },

    "fprintf": {
        "but": ("Afficher un texte mélangé à des valeurs, avec un contrôle total de la mise en forme. fprintf n'ajoute JAMAIS de retour à la ligne tout seul : c'est \\n, à écrire dans le texte, qui passe à la ligne.",
                "Display text mixed with values, with full control of the layout. fprintf NEVER adds a line break by itself: it is \\n, written inside the text, that starts a new line."),
        "formes": [
            ("fprintf('Bonjour\\n')", "Texte seul. Le \\n final passe à la ligne ; sans lui, la sortie suivante s'écrit à la suite.", "Plain text. The final \\n starts a new line; without it the next output continues on the same line."),
            ("fprintf('x = %d\\n', x)", "%d affiche un entier. Chaque % du texte est remplacé par la valeur suivante de la liste.", "%d displays an integer. Each % in the text is replaced by the next value of the list."),
            ("fprintf('pi = %.2f\\n', pi)", "%f affiche un réel ; %.2f impose 2 décimales ; %8.3f impose une largeur de 8 et 3 décimales.", "%f displays a real number; %.2f forces 2 decimals; %8.3f forces a width of 8 and 3 decimals."),
            ("fprintf('%s a %d ans\\n', nom, age)", "%s insère un texte. Les valeurs sont données dans l'ordre des %.", "%s inserts a text. The values are given in the order of the % signs."),
            ("fprintf('%d ', v); fprintf('\\n')", "Avec un vecteur, le format est répété pour chaque élément : pratique pour afficher une liste sur une ligne.", "With a vector, the format repeats for each element: handy to show a list on one line."),
            ("fprintf('100%%\\n')", "%% affiche le signe pourcent lui-même.", "%% displays the percent sign itself."),
            ("fprintf(fid, '...')", "Avec un identifiant de fichier (fopen), écrit dans le fichier au lieu de la console.", "With a file id (fopen), writes into the file instead of the console."),
        ],
        "pas": [
            ("fprintf('Bonjour\\n');\nfprintf('Au revoir\\n');", "Deux lignes distinctes grâce aux \\n. Le point-virgule final est facultatif pour fprintf : il n'affiche rien de plus.", "Two separate lines thanks to the \\n. The final semicolon is optional for fprintf: it shows nothing more."),
            ("fprintf('Bonjour');\nfprintf('Au revoir\\n');", "Sans \\n après Bonjour, les deux textes se collent : BonjourAu revoir.", "Without \\n after Bonjour, the two texts stick together: BonjourAu revoir."),
            ("age = 20; nom = 'Léa';\nfprintf('%s a %d ans\\n', nom, age)", "%s reçoit nom, %d reçoit age : l'ordre compte.", "%s receives nom, %d receives age: the order matters."),
            ("fprintf('Total : %.2f euros\\n', 12.5)", "%.2f écrit toujours 2 décimales, même pour 12.5.", "%.2f always writes 2 decimals, even for 12.5."),
            ("v = [4 8 15];\nfprintf('%d ', v);\nfprintf('\\n');", "Le format '%d ' est répété pour chacun des 3 éléments ; le dernier fprintf termine la ligne.", "The format '%d ' repeats for each of the 3 elements; the last fprintf ends the line."),
            ("for k = 1:3\n  fprintf('Ligne %d\\n', k);\nend", "Dans une boucle, un fprintf par tour : un message par ligne.", "In a loop, one fprintf per turn: one message per line."),
            ("A = [1 2; 3 4];\nfprintf('%d %d\\n', A)", "Une matrice est lue colonne par colonne (1 3 2 4) : la première ligne affichée est donc « 1 3 ».", "A matrix is read column by column (1 3 2 4): the first printed line is therefore '1 3'."),
            ("fprintf('Remise : 15%%\\n')", "Pour écrire un vrai signe %, on le double.", "To write a real % sign, double it."),
            ("fprintf('Nom\\tNote\\nLéa\\t15\\n')", "\\t insère une tabulation : utile pour aligner de petits tableaux.", "\\t inserts a tab: useful to align small tables."),
        ],
        "erreurs": [
            ("Tout s'affiche sur la même ligne.", "Everything is shown on the same line.", "Il manque \\n à la fin du texte : fprintf('...\\n').", "The \\n is missing at the end of the text: fprintf('...\\n')."),
            ("Le \\n s'affiche tel quel au lieu de passer à la ligne.", "The \\n is shown as is instead of starting a new line.",
             "Le \\n n'est interprété que dans le FORMAT (premier argument). Dans fprintf('%s', texte) ou disp(\"a\\nb\"), il reste littéral, comme dans MATLAB. Pour un vrai retour à la ligne dans un texte : sprintf('a\\nb') ou newline.",
             "The \\n is only interpreted in the FORMAT (first argument). In fprintf('%s', text) or disp(\"a\\nb\") it stays literal, as in MATLAB. For a real line break inside a text: sprintf('a\\nb') or newline."),
            ("fprintf(x) affiche un résultat bizarre.", "fprintf(x) shows a strange result.", "Le premier argument doit être un texte (le format). Écrivez fprintf('%d\\n', x).", "The first argument must be text (the format). Write fprintf('%d\\n', x)."),
            ("Un nombre décimal est affiché avec %d.", "A decimal number is displayed with %d.", "%d est fait pour les entiers ; pour 2.5 utilisez %f, %.2f ou %g.", "%d is for integers; for 2.5 use %f, %.2f or %g."),
        ],
    },
    "disp": {
        "but": ("Afficher une valeur ou un message sans son nom de variable, avec un retour à la ligne automatique. C'est la façon la plus simple de parler à l'utilisateur.",
                "Display a value or a message without its variable name, with an automatic line break. It is the simplest way to talk to the user."),
        "formes": [
            ("disp('Bonjour')", "Affiche le texte et passe à la ligne.", "Shows the text and starts a new line."),
            ("disp(x)", "Affiche la valeur de x, sans « x = ». Fonctionne pour un nombre, un vecteur, une matrice.", "Shows the value of x, without 'x ='. Works for a number, a vector, a matrix."),
            ("disp(['n = ' num2str(n)])", "Pour mêler texte et nombre : num2str convertit le nombre, les crochets collent les textes.", "To mix text and number: num2str converts the number, the brackets join the texts."),
        ],
        "pas": [
            ("disp('Calcul terminé')", "Un message simple.", "A simple message."),
            ("x = 3.14159;\ndisp(x)", "Pas de « x = » : seulement la valeur.", "No 'x =': only the value."),
            ("n = 7;\ndisp(['Il y a ' num2str(n) ' éléments'])", "Trois morceaux collés entre crochets : texte, nombre converti, texte.", "Three pieces joined in brackets: text, converted number, text."),
            ("disp([1 2 3; 4 5 6])", "Une matrice s'affiche en lignes alignées.", "A matrix is shown as aligned rows."),
        ],
        "erreurs": [
            ("disp('Total : ', t) donne une erreur.", "disp('Total: ', t) gives an error.", "disp n'accepte qu'un seul argument. Écrivez disp(['Total : ' num2str(t)]) ou fprintf('Total : %g\\n', t).", "disp accepts only one argument. Write disp(['Total: ' num2str(t)]) or fprintf('Total: %g\\n', t)."),
            ("disp(['n = ' n]) affiche un caractère bizarre.", "disp(['n = ' n]) shows a strange character.", "Un nombre collé à un texte devient un caractère. Convertissez-le avec num2str(n).", "A number joined to text becomes a character. Convert it with num2str(n)."),
        ],
    },
    "find": {
        "but": ("Trouver OÙ se trouvent les éléments qui vérifient une condition : les positions, pas les valeurs.",
                "Find WHERE the elements that satisfy a condition are: the positions, not the values."),
        "formes": [
            ("k = find(x > 3)", "Les positions des éléments de x supérieurs à 3.", "The positions of the elements of x greater than 3."),
            ("k = find(x > 3, 1)", "Seulement la première position trouvée (le 2e argument limite le nombre de résultats).", "Only the first position found (the 2nd argument limits the number of results)."),
            ("[ligne, col] = find(A > 3)", "Sur une matrice : la ligne et la colonne de chaque élément trouvé.", "On a matrix: the row and column of each element found."),
        ],
        "pas": [
            ("x = [5 2 9 1 7];\nfind(x > 4)", "Les éléments 1, 3 et 5 (5, 9 et 7) dépassent 4 : find donne leurs positions.", "Elements 1, 3 and 5 (5, 9 and 7) exceed 4: find gives their positions."),
            ("x = [5 2 9 1 7];\nx(x > 4)", "Pour les VALEURS, on met la condition entre parenthèses : x(condition).", "For the VALUES, put the condition in parentheses: x(condition)."),
            ("x = [5 2 9 1 7];\nfind(x > 4, 1)", "Seulement le premier : la position 1.", "Only the first: position 1."),
            ("A = [1 8; 9 2];\n[r, c] = find(A > 5)", "r et c donnent la ligne et la colonne de 9 puis de 8 (lecture par colonnes).", "r and c give the row and column of 9 then of 8 (read by columns)."),
            ("x = [5 2 9];\nisempty(find(x > 100))", "Si rien ne correspond, find renvoie un tableau vide : isempty le détecte.", "If nothing matches, find returns an empty array: isempty detects it."),
        ],
        "erreurs": [
            ("find(x > 3) donne des numéros et non les valeurs.", "find(x > 3) gives numbers, not the values.", "find renvoie des positions. Pour les valeurs : x(x > 3).", "find returns positions. For the values: x(x > 3)."),
            ("Erreur en utilisant le résultat vide.", "Error when using the empty result.", "Testez d'abord isempty(k) avant d'écrire x(k(1)).", "Test isempty(k) first before writing x(k(1))."),
        ],
    },
    "max,min": {
        "but": ("Trouver la plus grande (max) ou la plus petite (min) valeur, et savoir à quelle position elle se trouve.",
                "Find the largest (max) or smallest (min) value, and know at which position it is."),
        "formes": [
            ("m = max(x)", "La plus grande valeur d'un vecteur. Pour une matrice : une valeur par colonne.", "The largest value of a vector. For a matrix: one value per column."),
            ("[m, k] = max(x)", "Deux sorties : la valeur ET sa position (la première si plusieurs sont égales).", "Two outputs: the value AND its position (the first if several are equal)."),
            ("max(a, b)", "Compare deux nombres ou deux tableaux de même taille, élément par élément.", "Compares two numbers or two arrays of the same size, element by element."),
            ("max(A, [], 2)", "Le maximum de chaque ligne (dimension 2). Le [] vide est obligatoire.", "The maximum of each row (dimension 2). The empty [] is required."),
            ("max(A(:))", "Le maximum de toute la matrice : A(:) la met en une seule colonne.", "The maximum of the whole matrix: A(:) turns it into one column."),
        ],
        "pas": [
            ("x = [4 9 2 9];\nmax(x)", "La plus grande valeur est 9.", "The largest value is 9."),
            ("x = [4 9 2 9];\n[m, k] = max(x)", "m = 9 et k = 2 : la première position où 9 apparaît.", "m = 9 and k = 2: the first position where 9 appears."),
            ("A = [1 5 3; 7 2 8];\nmax(A)", "Un maximum par colonne.", "One maximum per column."),
            ("A = [1 5 3; 7 2 8];\nmax(A, [], 2)", "Un maximum par ligne.", "One maximum per row."),
            ("A = [1 5 3; 7 2 8];\nmax(A(:))", "Le maximum global : 8.", "The overall maximum: 8."),
            ("max([1 5 3], 4)", "Chaque élément est comparé à 4 : le résultat est 4 5 4.", "Each element is compared with 4: the result is 4 5 4."),
        ],
        "erreurs": [
            ("max(A, 2) ne donne pas le maximum des lignes.", "max(A, 2) does not give the row maxima.", "Avec deux arguments, max compare. Pour la dimension : max(A, [], 2).", "With two arguments, max compares. For the dimension: max(A, [], 2)."),
            ("Le résultat est NaN ou ignoré.", "The result is NaN or ignored.", "max ignore les NaN ; si tout est NaN, le résultat est NaN.", "max ignores NaNs; if everything is NaN, the result is NaN."),
        ],
    },
    "sum,prod": {
        "but": ("Additionner (sum) ou multiplier (prod) des valeurs : totaux, moyennes à la main, produits.", "Add up (sum) or multiply (prod) values: totals, hand-made averages, products."),
        "formes": [
            ("sum(x)", "Le total d'un vecteur. Pour une matrice : un total par colonne.", "The total of a vector. For a matrix: one total per column."),
            ("sum(A, 2)", "Un total par ligne (dimension 2).", "One total per row (dimension 2)."),
            ("sum(A(:))", "Le total de toute la matrice.", "The total of the whole matrix."),
            ("prod(x)", "Le produit de tous les éléments (factorielle : prod(1:n)).", "The product of all elements (factorial: prod(1:n))."),
        ],
        "pas": [
            ("sum([1 2 3 4])", "1+2+3+4 = 10.", "1+2+3+4 = 10."),
            ("A = [1 2 3; 4 5 6];\nsum(A)", "Un total par colonne : 5 7 9.", "One total per column: 5 7 9."),
            ("A = [1 2 3; 4 5 6];\nsum(A, 2)", "Un total par ligne : 6 puis 15.", "One total per row: 6 then 15."),
            ("A = [1 2 3; 4 5 6];\nsum(A(:))", "Le total général : 21.", "The grand total: 21."),
            ("prod(1:5)", "5 factorielle = 120.", "5 factorial = 120."),
            ("x = [2 4 6];\nsum(x) / numel(x)", "La moyenne à la main : total divisé par le nombre d'éléments (mean(x) fait la même chose).", "The mean by hand: total divided by the number of elements (mean(x) does the same)."),
        ],
        "erreurs": [
            ("sum d'une matrice donne plusieurs nombres.", "sum of a matrix gives several numbers.", "C'est un total par colonne. Pour un seul total : sum(A(:)) ou sum(sum(A)).", "That is one total per column. For a single total: sum(A(:)) or sum(sum(A))."),
        ],
    },
    "mean,median": {
        "but": ("Résumer des données par une valeur centrale : la moyenne (mean) ou la médiane (median, la valeur du milieu, moins sensible aux valeurs extrêmes).",
                "Summarize data by a central value: the mean (mean) or the median (median, the middle value, less sensitive to extremes)."),
        "formes": [
            ("mean(x)", "La moyenne d'un vecteur ; pour une matrice, une moyenne par colonne.", "The mean of a vector; for a matrix, one mean per column."),
            ("mean(A, 2)", "Une moyenne par ligne.", "One mean per row."),
            ("median(x)", "La valeur du milieu une fois trié ; si le nombre d'éléments est pair, la moyenne des deux du milieu.", "The middle value once sorted; if the count is even, the mean of the two middle ones."),
        ],
        "pas": [
            ("notes = [12 15 9 18 16];\nmean(notes)", "(12+15+9+18+16)/5 = 14.", "(12+15+9+18+16)/5 = 14."),
            ("notes = [12 15 9 18 16];\nmedian(notes)", "Triées : 9 12 15 16 18 ; la valeur du milieu est 15.", "Sorted: 9 12 15 16 18; the middle value is 15."),
            ("x = [1 2 3 100];\n[mean(x) median(x)]", "Une valeur extrême tire la moyenne (26.5) mais pas la médiane (2.5).", "An extreme value pulls the mean (26.5) but not the median (2.5)."),
            ("A = [1 2; 3 4];\nmean(A, 2)", "La moyenne de chaque ligne : 1.5 puis 3.5.", "The mean of each row: 1.5 then 3.5."),
        ],
        "erreurs": [
            ("Le résultat est NaN.", "The result is NaN.", "Une seule valeur NaN rend la moyenne NaN. Retirez-la : mean(x(~isnan(x))).", "A single NaN makes the mean NaN. Remove it: mean(x(~isnan(x)))."),
        ],
    },
    "zeros,ones": {
        "but": ("Créer d'un coup un tableau rempli de 0 (zeros) ou de 1 (ones), de la taille voulue : point de départ habituel avant de remplir dans une boucle.",
                "Create in one go an array filled with 0 (zeros) or 1 (ones) of the wanted size: the usual starting point before filling in a loop."),
        "formes": [
            ("zeros(n)", "Une matrice carrée n par n.", "A square n by n matrix."),
            ("zeros(m, n)", "m lignes et n colonnes.", "m rows and n columns."),
            ("zeros(1, n)", "Un vecteur ligne de n éléments.", "A row vector of n elements."),
            ("zeros(size(A))", "Un tableau de même taille que A.", "An array of the same size as A."),
        ],
        "pas": [
            ("zeros(2, 3)", "2 lignes, 3 colonnes de zéros.", "2 rows, 3 columns of zeros."),
            ("ones(1, 4)", "Un vecteur ligne de quatre 1.", "A row vector of four 1s."),
            ("r = zeros(1, 5);\nfor k = 1:5\n  r(k) = k^2;\nend\nr", "On réserve la place d'abord (plus rapide), puis on remplit case par case.", "Space is reserved first (faster), then filled cell by cell."),
            ("3 * ones(2)", "Une matrice 2×2 remplie de 3.", "A 2×2 matrix filled with 3."),
        ],
        "erreurs": [
            ("zeros(3) donne une matrice et non un vecteur.", "zeros(3) gives a matrix, not a vector.", "Un seul nombre donne un carré. Pour un vecteur : zeros(1, 3).", "A single number gives a square. For a vector: zeros(1, 3)."),
        ],
    },
    "linspace": {
        "but": ("Fabriquer des points régulièrement répartis entre deux bornes, typiquement pour tracer une courbe.", "Build evenly spread points between two bounds, typically to plot a curve."),
        "formes": [
            ("x = linspace(a, b)", "100 points de a à b, bornes comprises.", "100 points from a to b, bounds included."),
            ("x = linspace(a, b, n)", "n points de a à b. Le 3e argument est le NOMBRE de points, pas le pas.", "n points from a to b. The 3rd argument is the NUMBER of points, not the step."),
        ],
        "pas": [
            ("linspace(0, 1, 5)", "5 points : 0, 0.25, 0.5, 0.75, 1.", "5 points: 0, 0.25, 0.5, 0.75, 1."),
            ("x = linspace(0, 2*pi, 200);\ny = sin(x);\nplot(x, y)", "200 points suffisent pour une courbe lisse.", "200 points are enough for a smooth curve."),
            ("0:0.25:1", "Même résultat avec l'opérateur deux-points, mais ici on fixe le PAS (0.25).", "Same result with the colon operator, but here the STEP (0.25) is fixed."),
        ],
        "erreurs": [
            ("linspace(0, 10, 0.5) ne donne pas un pas de 0.5.", "linspace(0, 10, 0.5) does not give a step of 0.5.", "Pour fixer le pas, utilisez 0:0.5:10.", "To fix the step, use 0:0.5:10."),
        ],
    },
    "size": {
        "but": ("Connaître les dimensions d'un tableau : combien de lignes et de colonnes.", "Know the dimensions of an array: how many rows and columns."),
        "formes": [
            ("size(A)", "Un vecteur [lignes colonnes].", "A vector [rows columns]."),
            ("[m, n] = size(A)", "Deux variables : m lignes, n colonnes.", "Two variables: m rows, n columns."),
            ("size(A, 1)", "Seulement le nombre de lignes ; size(A, 2) donne les colonnes.", "Only the number of rows; size(A, 2) gives the columns."),
        ],
        "pas": [
            ("A = [1 2 3; 4 5 6];\nsize(A)", "2 lignes et 3 colonnes.", "2 rows and 3 columns."),
            ("A = [1 2 3; 4 5 6];\n[m, n] = size(A)", "m vaut 2, n vaut 3.", "m is 2, n is 3."),
            ("A = [1 2 3; 4 5 6];\nsize(A, 2)", "Le nombre de colonnes seulement : 3.", "Only the number of columns: 3."),
            ("v = 1:5;\nsize(v)", "Un vecteur ligne : 1 ligne, 5 colonnes.", "A row vector: 1 row, 5 columns."),
        ],
        "erreurs": [
            ("Mélange entre length et size.", "Mixing up length and size.", "length donne la plus grande dimension, numel le nombre total d'éléments, size les deux dimensions.", "length gives the largest dimension, numel the total number of elements, size both dimensions."),
        ],
    },
    "length,numel": {
        "but": ("Compter les éléments : combien de valeurs dans un vecteur, combien de lettres dans un texte.", "Count the elements: how many values in a vector, how many letters in a text."),
        "formes": [
            ("length(x)", "La plus grande dimension : pour un vecteur, le nombre d'éléments.", "The largest dimension: for a vector, the number of elements."),
            ("numel(x)", "Le nombre total d'éléments, quelle que soit la forme.", "The total number of elements, whatever the shape."),
        ],
        "pas": [
            ("length([5 7 9 11])", "Quatre éléments.", "Four elements."),
            ("length('Bonjour')", "Un texte est une suite de lettres : 7.", "A text is a series of letters: 7."),
            ("A = ones(3, 4);\n[length(A) numel(A)]", "length vaut 4 (la plus grande dimension), numel vaut 12.", "length is 4 (the largest dimension), numel is 12."),
            ("x = [3 8 1];\nfor k = 1:length(x)\n  fprintf('x(%d) = %d\\n', k, x(k));\nend", "length(x) donne le nombre de tours de la boucle.", "length(x) gives the number of loop turns."),
        ],
        "erreurs": [
            ("length d'une matrice surprend.", "length of a matrix is surprising.", "Sur une matrice 3×4 c'est 4, pas 12. Utilisez numel pour le total.", "On a 3×4 matrix it is 4, not 12. Use numel for the total."),
        ],
    },
    "num2str": {
        "but": ("Transformer un nombre en texte pour l'insérer dans un message ou un titre de graphique.", "Turn a number into text to put it in a message or a plot title."),
        "formes": [
            ("num2str(x)", "Conversion avec un nombre raisonnable de chiffres.", "Conversion with a sensible number of digits."),
            ("num2str(x, 4)", "Au plus 4 chiffres significatifs.", "At most 4 significant digits."),
            ("num2str(x, '%.2f')", "Avec un format précis, comme fprintf.", "With an exact format, like fprintf."),
        ],
        "pas": [
            ("num2str(42)", "Le texte 42 (ce n'est plus un nombre).", "The text 42 (no longer a number)."),
            ("num2str(pi, 4)", "4 chiffres significatifs : 3.142.", "4 significant digits: 3.142."),
            ("num2str(3.14159, '%.2f')", "Deux décimales : 3.14.", "Two decimals: 3.14."),
            ("disp(['Résultat : ' num2str(2/3)])", "Le plus courant : insérer un nombre dans un message.", "The most common use: putting a number in a message."),
        ],
        "erreurs": [
            ("['x = ' 5] donne un caractère étrange.", "['x = ' 5] gives a strange character.", "Il faut convertir : ['x = ' num2str(5)].", "It must be converted: ['x = ' num2str(5)]."),
        ],
    },
    "round,floor,ceil,fix": {
        "but": ("Arrondir un nombre à un entier : au plus proche (round), vers le bas (floor), vers le haut (ceil) ou vers zéro (fix).", "Round a number to an integer: to the nearest (round), down (floor), up (ceil) or toward zero (fix)."),
        "formes": [
            ("round(x)", "L'entier le plus proche ; 2.5 devient 3.", "The nearest integer; 2.5 becomes 3."),
            ("floor(x)", "L'entier inférieur ou égal.", "The integer below or equal."),
            ("ceil(x)", "L'entier supérieur ou égal.", "The integer above or equal."),
            ("fix(x)", "On supprime la partie décimale (vers zéro).", "The decimal part is dropped (toward zero)."),
            ("round(x, 2)", "Arrondit à 2 décimales.", "Rounds to 2 decimals."),
        ],
        "pas": [
            ("round(2.5)", "Le milieu est arrondi vers le haut : 3.", "The midpoint rounds up: 3."),
            ("[floor(2.7) ceil(2.1) round(2.5)]", "2, 3 et 3.", "2, 3 and 3."),
            ("[floor(-2.5) ceil(-2.5) fix(-2.5) round(-2.5)]", "Pour les négatifs : -3, -2, -2 et -3. fix va vers zéro, floor vers le bas.", "For negatives: -3, -2, -2 and -3. fix goes toward zero, floor goes down."),
            ("round(3.14159, 2)", "Deux décimales : 3.14.", "Two decimals: 3.14."),
        ],
        "erreurs": [
            ("floor et fix donnent des résultats différents.", "floor and fix give different results.", "Ils ne diffèrent que pour les négatifs : floor(-2.5) = -3, fix(-2.5) = -2.", "They only differ for negatives: floor(-2.5) = -3, fix(-2.5) = -2."),
        ],
    },
    "mod,rem": {
        "but": ("Obtenir le reste d'une division : savoir si un nombre est pair, revenir au début d'un cycle (jours de la semaine, heures).", "Get the remainder of a division: know if a number is even, wrap around a cycle (weekdays, hours)."),
        "formes": [
            ("mod(a, b)", "Le reste de a divisé par b, du signe de b.", "The remainder of a divided by b, with the sign of b."),
            ("rem(a, b)", "Pareil, mais du signe de a (différent pour les négatifs).", "Same, but with the sign of a (different for negatives)."),
        ],
        "pas": [
            ("mod(17, 5)", "17 = 3×5 + 2 : le reste est 2.", "17 = 3×5 + 2: the remainder is 2."),
            ("mod(10, 2) == 0", "Vrai (1) : 10 est pair.", "True (1): 10 is even."),
            ("mod(1:7, 3)", "Le cycle 1 2 0 1 2 0 1.", "The cycle 1 2 0 1 2 0 1."),
            ("[mod(-1, 3) rem(-1, 3)]", "mod donne 2, rem donne -1 : c'est la seule différence.", "mod gives 2, rem gives -1: that is the only difference."),
        ],
        "erreurs": [
            ("Un reste négatif inattendu.", "An unexpected negative remainder.", "Avec des négatifs, utilisez mod (le reste est toujours entre 0 et b).", "With negatives, use mod (the remainder is always between 0 and b)."),
        ],
    },
    "strcat": {
        "but": ("Coller des textes bout à bout.", "Join texts end to end."),
        "formes": [
            ("strcat(a, b, ...)", "Colle les textes ; les espaces à la FIN de chaque texte sont supprimés.", "Joins the texts; spaces at the END of each text are removed."),
            ("[a b]", "Les crochets collent aussi, en gardant tous les espaces.", "Brackets also join, keeping all spaces."),
        ],
        "pas": [
            ("strcat('Bon', 'jour')", "Bonjour.", "Bonjour."),
            ("strcat('Bonjour ', 'Léa')", "Attention : l'espace final de 'Bonjour ' disparaît : BonjourLéa.", "Careful: the trailing space of 'Bonjour ' disappears: BonjourLéa."),
            ("['Bonjour ', 'Léa']", "Avec les crochets, l'espace est conservé.", "With brackets, the space is kept."),
            ("nom = 'Léa';\ndisp(['Bonjour ' nom ' !'])", "Le plus courant pour composer un message.", "The most common way to build a message."),
        ],
        "erreurs": [
            ("Les espaces disparaissent avec strcat.", "Spaces vanish with strcat.", "Utilisez les crochets [a b] ou ajoutez l'espace à l'intérieur d'un autre texte.", "Use brackets [a b] or add the space inside another text."),
        ],
    },
    "any,all": {
        "but": ("Répondre à une question sur tout un tableau : « y en a-t-il au moins un ? » (any) ou « tous ? » (all).", "Answer a question about a whole array: 'is there at least one?' (any) or 'all of them?' (all)."),
        "formes": [
            ("any(x > 3)", "Vrai si au moins un élément dépasse 3.", "True if at least one element exceeds 3."),
            ("all(x > 0)", "Vrai si tous les éléments sont positifs.", "True if all elements are positive."),
        ],
        "pas": [
            ("x = [2 5 1];\nany(x > 4)", "Oui (1) : 5 dépasse 4.", "Yes (1): 5 exceeds 4."),
            ("x = [2 5 1];\nall(x > 0)", "Oui (1) : tous sont positifs.", "Yes (1): all are positive."),
            ("x = [2 5 1];\nall(x > 1)", "Non (0) : 1 n'est pas supérieur à 1.", "No (0): 1 is not greater than 1."),
            ("x = [2 -5 1];\nif any(x < 0)\n  disp('Il y a une valeur négative');\nend", "Typique dans un if : tester tout un tableau d'un coup.", "Typical inside an if: test a whole array at once."),
        ],
        "erreurs": [
            ("Sur une matrice, le résultat est un vecteur.", "On a matrix, the result is a vector.", "any et all travaillent par colonne. Pour toute la matrice : any(A(:)).", "any and all work by column. For the whole matrix: any(A(:))."),
        ],
    },
    "cumsum,cumprod": {
        "but": ("Cumuler : garder le total en cours à chaque étape (évolution d'un compte, distance parcourue).", "Accumulate: keep the running total at each step (account balance, distance travelled)."),
        "formes": [
            ("cumsum(x)", "Somme cumulée : chaque élément est le total jusqu'à lui.", "Running sum: each element is the total up to it."),
            ("cumprod(x)", "Produit cumulé.", "Running product."),
        ],
        "pas": [
            ("cumsum([1 2 3 4])", "1, 3, 6, 10.", "1, 3, 6, 10."),
            ("cumprod(1:5)", "Les factorielles : 1, 2, 6, 24, 120.", "The factorials: 1, 2, 6, 24, 120."),
            ("gains = [100 -30 50];\ncumsum(gains)", "Solde après chaque opération : 100, 70, 120.", "Balance after each operation: 100, 70, 120."),
        ],
        "erreurs": [
            ("cumsum d'une matrice cumule par colonne.", "cumsum of a matrix accumulates by column.", "Pour cumuler par ligne : cumsum(A, 2).", "To accumulate by row: cumsum(A, 2)."),
        ],
    },
    "reshape": {
        "but": ("Ranger les mêmes éléments dans une autre forme, par exemple un vecteur de 12 valeurs en matrice 3×4.", "Arrange the same elements in another shape, for example a vector of 12 values into a 3×4 matrix."),
        "formes": [
            ("reshape(x, m, n)", "m lignes et n colonnes ; m×n doit égaler le nombre d'éléments.", "m rows and n columns; m×n must equal the number of elements."),
            ("reshape(x, [], n)", "Le [] est calculé automatiquement.", "The [] is computed automatically."),
        ],
        "pas": [
            ("reshape(1:6, 2, 3)", "Remplissage colonne par colonne : 1 3 5 / 2 4 6.", "Filled column by column: 1 3 5 / 2 4 6."),
            ("reshape(1:6, [], 2)", "Le nombre de lignes est déduit : 3.", "The number of rows is deduced: 3."),
            ("A = [1 2; 3 4];\nreshape(A, 1, 4)", "Une matrice devient un vecteur ligne (lecture par colonnes : 1 3 2 4).", "A matrix becomes a row vector (read by columns: 1 3 2 4)."),
        ],
        "erreurs": [
            ("Erreur « le produit doit rester le même ».", "Error 'the product must stay the same'.", "6 éléments ne rentrent pas dans 4×2. Vérifiez numel(x) = m×n.", "6 elements do not fit in 4×2. Check numel(x) = m×n."),
        ],
    },
    "rand,randi": {
        "but": ("Tirer des nombres au hasard : simulations, jeux, tests.", "Draw random numbers: simulations, games, tests."),
        "formes": [
            ("rand", "Un réel au hasard entre 0 et 1.", "A random real between 0 and 1."),
            ("rand(m, n)", "Une matrice m×n de réels aléatoires.", "An m×n matrix of random reals."),
            ("randi(max)", "Un entier entre 1 et max.", "An integer between 1 and max."),
            ("randi([a b], m, n)", "Des entiers entre a et b.", "Integers between a and b."),
        ],
        "pas": [
            ("rng(1);\nrand(1, 3)", "rng(1) fixe la graine : on obtient toujours les mêmes nombres, pratique pour tester.", "rng(1) fixes the seed: you always get the same numbers, handy for testing."),
            ("rng(1);\nrandi(6, 1, 5)", "Cinq lancers de dé.", "Five dice rolls."),
            ("rng(2);\nx = randi([10 20], 1, 4)", "Quatre entiers entre 10 et 20.", "Four integers between 10 and 20."),
        ],
        "erreurs": [
            ("Les résultats changent à chaque exécution.", "The results change at each run.", "C'est normal. Pour les figer pendant la mise au point : rng(1) au début.", "That is normal. To freeze them while debugging: rng(1) at the start."),
        ],
    },
    "isempty": {
        "but": ("Savoir si un tableau, un texte ou une liste est vide, avant de s'en servir.", "Know whether an array, a text or a list is empty before using it."),
        "formes": [("isempty(x)", "Vrai (1) si x n'a aucun élément.", "True (1) if x has no element.")],
        "pas": [
            ("isempty([])", "Vrai : [] est vide.", "True: [] is empty."),
            ("isempty('')", "Vrai : un texte sans lettre.", "True: a text with no letter."),
            ("isempty(find([1 2 3] > 10))", "find ne trouve rien : le résultat est vide.", "find finds nothing: the result is empty."),
            ("x = [];\nif isempty(x)\n  disp('rien à traiter');\nend", "Garde-fou classique avant un calcul.", "Classic safeguard before a calculation."),
        ],
        "erreurs": [
            ("if x ne marche pas pour tester le vide.", "if x does not work to test emptiness.", "Écrivez if isempty(x) : un tableau vide dans un if compte comme faux.", "Write if isempty(x): an empty array inside an if counts as false."),
        ],
    },
    "abs": {
        "but": ("La valeur absolue : la distance à zéro, sans le signe. Sert aux écarts et aux erreurs.", "The absolute value: the distance to zero, without the sign. Used for gaps and errors."),
        "formes": [("abs(x)", "Valeur absolue de chaque élément (module pour un complexe).", "Absolute value of each element (modulus for a complex number).")],
        "pas": [
            ("abs(-7)", "7.", "7."),
            ("abs([-2 3 -4])", "2 3 4 : chaque élément traité séparément.", "2 3 4: each element handled separately."),
            ("abs(10 - 12.5)", "L'écart entre deux valeurs : 2.5.", "The gap between two values: 2.5."),
            ("abs(3 + 4i)", "Le module d'un complexe : 5.", "The modulus of a complex number: 5."),
        ],
        "erreurs": [("Le signe a disparu du résultat.", "The sign vanished from the result.", "C'est le rôle de abs. Pour garder le signe : sign(x).", "That is what abs does. To keep the sign: sign(x).")],
    },
    "plot": {
        "but": ("Tracer une courbe : y en fonction de x. C'est la première commande pour visualiser des données.", "Draw a curve: y as a function of x. It is the first command to visualize data."),
        "formes": [
            ("plot(y)", "Trace y selon ses positions 1, 2, 3…", "Plots y against its positions 1, 2, 3…"),
            ("plot(x, y)", "Trace y en fonction de x (même nombre d'éléments).", "Plots y against x (same number of elements)."),
            ("plot(x, y, 'r--')", "Style : couleur (r rouge, b bleu, g vert, k noir), motif (-, --, :, o, *).", "Style: color (r red, b blue, g green, k black), pattern (-, --, :, o, *)."),
            ("plot(x1, y1, x2, y2)", "Plusieurs courbes dans le même graphique.", "Several curves in the same plot."),
            ("hold on", "Ajoute les prochaines courbes à la figure au lieu de la remplacer.", "Adds the next curves to the figure instead of replacing it."),
        ],
        "pas": [
            ("x = 0:0.1:2*pi;\nplot(x, sin(x))", "Une sinusoïde : x va de 0 à 2π par pas de 0.1.", "A sine wave: x goes from 0 to 2π in steps of 0.1."),
            ("x = linspace(0, 1, 50);\nplot(x, x.^2, 'r--')", "Attention au point : x.^2 élève chaque élément au carré.", "Mind the dot: x.^2 squares each element."),
            ("x = 0:0.1:2*pi;\nplot(x, sin(x)); hold on;\nplot(x, cos(x));\nlegend('sin', 'cos')", "hold on garde la première courbe ; legend les nomme.", "hold on keeps the first curve; legend names them."),
            ("x = 1:5;\nplot(x, x*2, 'o-');\ntitle('Essai'); xlabel('x'); ylabel('2x'); grid on", "Titre, étiquettes d'axes et grille.", "Title, axis labels and grid."),
        ],
        "erreurs": [
            ("Erreur « dimensions incompatibles ».", "Error 'incompatible dimensions'.", "x et y n'ont pas le même nombre d'éléments : comparez length(x) et length(y).", "x and y do not have the same number of elements: compare length(x) and length(y)."),
            ("La courbe de x^2 est fausse ou une erreur apparaît.", "The x^2 curve is wrong or an error appears.", "Pour un tableau, utilisez les opérateurs avec point : x.^2, x.*y, x./y.", "For an array, use the dot operators: x.^2, x.*y, x./y."),
        ],
    },
}
