"""Fiches des catégories, des résumés par groupe et des grilles de graphiques (1.3.7), même format que fiches.py."""

EXTRA = r"""
# categories§Catégories§Categories
categorical§c = categorical(x) // c = categorical(x, valeurs, noms) // categorical(x, valeurs, 'Ordinal', true)§Transforme des textes ou des nombres en catégories. Avec 'Ordinal', elles se comparent avec < et >, dans l'ordre donné.§Turns text or numbers into categories. With 'Ordinal' they compare with < and >, in the given order.§c = categorical({'rouge', 'bleu', 'rouge'})
categories§noms = categories(c)§La liste des catégories, même celles qui ne sont pas utilisées.§The list of categories, including unused ones.§categories(categorical({'b', 'a', 'b'}))
countcats§n = countcats(c)§Le nombre d'éléments de chaque catégorie.§The number of elements in each category.§countcats(categorical({'b', 'a', 'b'}))
iscategorical,isordinal§tf = {n}(c)§Vrai si la valeur est catégorielle (isordinal : et ordonnée).§True if the value is categorical (isordinal: and ordered).§{n}(categorical({'a'}))
isundefined§tf = isundefined(c)§Repère les éléments sans catégorie (<undefined>).§Finds elements with no category (<undefined>).§isundefined(categorical({'a', ''}))
iscategory§tf = iscategory(c, noms)§Indique si les noms font partie des catégories.§Tells whether the names are among the categories.§iscategory(categorical({'a', 'b'}), 'b')
addcats§c = addcats(c, noms)§Ajoute des catégories, pour l'instant inutilisées.§Adds categories, unused for now.§c = addcats(categorical({'a'}), 'b'); categories(c)
removecats§c = removecats(c) // c = removecats(c, noms)§Retire des catégories (sans nom : celles qui sont inutilisées). Un élément dont on retire la catégorie devient <undefined>.§Removes categories (no name: the unused ones). An element whose category is removed becomes <undefined>.§c = removecats(categorical({'a', 'b'}), 'b')
renamecats§c = renamecats(c, anciens, nouveaux) // c = renamecats(c, nouveaux)§Renomme des catégories sans changer les données.§Renames categories without changing the data.§c = renamecats(categorical({'a', 'b'}), 'a', 'alpha')
reordercats§c = reordercats(c) // c = reordercats(c, noms)§Change l'ordre des catégories, qui est aussi celui des tris et des graphiques.§Changes the order of the categories, also used for sorting and charts.§c = reordercats(categorical({'bas', 'haut'}), {'haut', 'bas'})
mergecats§c = mergecats(c, anciens, nouveau)§Réunit plusieurs catégories en une seule.§Merges several categories into one.§c = mergecats(categorical({'a', 'b', 'c'}), {'a', 'b'}, 'ab')

# groupes§Groupes et jointures de tables§Groups and table joins
groupsummary§G = groupsummary(T, groupes) // G = groupsummary(T, groupes, methode, variables)§Résume une table par groupe : effectif, puis 'mean', 'sum', 'min', 'max', 'median', 'std'… ou 'all', ou une fonction.§Summarises a table by group: count, then 'mean', 'sum', 'min', 'max', 'median', 'std'… or 'all', or a function.§T = table({'a'; 'b'; 'a'}, [1; 2; 3], 'VariableNames', {'g', 'v'}); G = groupsummary(T, 'g', 'mean')
innerjoin§C = innerjoin(A, B) // C = innerjoin(A, B, 'Keys', nom)§Réunit deux tables en gardant les lignes dont la clé existe dans les deux.§Joins two tables, keeping rows whose key appears in both.§A = table([1; 2], [10; 20], 'VariableNames', {'id', 'x'}); B = table([2; 3], [5; 6], 'VariableNames', {'id', 'y'}); C = innerjoin(A, B)
outerjoin§C = outerjoin(A, B) // C = outerjoin(A, B, 'Type', 'left', 'MergeKeys', true)§Réunit deux tables en gardant aussi les lignes sans correspondance ; les cases vides valent NaN ou ''.§Joins two tables, also keeping unmatched rows; empty cells hold NaN or ''.§A = table([1; 2], [10; 20], 'VariableNames', {'id', 'x'}); B = table([2; 3], [5; 6], 'VariableNames', {'id', 'y'}); C = outerjoin(A, B, 'MergeKeys', true)
struct2table§T = struct2table(s)§Transforme un tableau de structures en table : un champ par colonne.§Turns a struct array into a table: one column per field.§s = struct('nom', {'Ana', 'Ben'}, 'note', {15, 12}); T = struct2table(s)

# grilles§Grilles de graphiques§Chart layouts
tiledlayout§tiledlayout(m, n) // tiledlayout('flow')§Prépare une grille de graphiques ; 'flow' l'agrandit au fur et à mesure.§Prepares a grid of charts; 'flow' grows it as you go.§tiledlayout(1, 2); nexttile; plot(1:3); nexttile; bar([2 4])
nexttile§nexttile // nexttile(k) // nexttile([lignes colonnes])§Passe à la case suivante de la grille, ou à la case k. Une case peut en couvrir plusieurs.§Moves to the next tile of the grid, or to tile k. A tile may span several cells.§tiledlayout(2, 2); nexttile([1 2]); plot(1:5); nexttile; bar([1 3])
bar3§bar3(Z) // bar3(y, Z)§Barres en 3D : une rangée par ligne de Z, une couleur par colonne.§3-D bars: one row per row of Z, one colour per column.§bar3([1 2; 3 4])
"""
