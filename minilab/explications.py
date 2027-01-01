"""Explications détaillées des fonctions courantes (affichées dans la Documentation).
Une ligne par élément, champs séparés par § :
@nom · B à quoi ça sert · F forme d'appel · E exemple commenté · X erreur fréquente, puis le remède · V fonctions voisines."""
import importlib

TEXTE = r"""
@linspace
V colon zeros numel
@trapz
B Calcule l'aire sous une courbe connue seulement par des points, par exemple des mesures. Les points voisins sont reliés par des segments.§Computes the area under a curve known only through points, such as measurements. Neighbouring points are joined by straight lines.
F q = trapz(y)§Les points sont espacés de 1.§Points are 1 apart.
F q = trapz(x, y)§x donne la position de chaque mesure.§x gives the position of each measurement.
E x = linspace(0, pi, 100); q = trapz(x, sin(x))§L'aire sous une arche du sinus vaut 2 : avec 100 points on en est très près.§The area under one arch of sine is 2: with 100 points we are very close.
E t = 0:4; v = [0 5 10 10 8]; distance = trapz(t, v)§Des vitesses mesurées chaque seconde donnent la distance parcourue.§Speeds measured every second give the distance travelled.
X Le résultat est beaucoup trop grand ou trop petit.§The result is far too large or too small.§Sans x, l'espacement vaut 1 : écrivez trapz(x, y).§Without x the spacing is 1: write trapz(x, y).
V integral cumtrapz polyint
@integral
B Calcule l'intégrale d'une fonction entre deux bornes, avec une grande précision.§Computes the integral of a function between two bounds, with high accuracy.
F q = integral(f, a, b)§f est une fonction @(x), a et b sont les bornes (Inf est accepté).§f is an @(x) function, a and b are the bounds (Inf is allowed).
E q = integral(@(x) x.^2, 0, 3)§La valeur exacte est 9.§The exact value is 9.
E q = integral(@(x) exp(-x.^2), -Inf, Inf)§Une borne infinie : on retrouve la racine de pi.§Infinite bounds: we get the square root of pi.
X Erreur de dimensions dans la fonction.§Dimension error inside the function.§x est un tableau : utilisez .*, ./ et .^ dans f.§x is an array: use .*, ./ and .^ inside f.
V trapz fzero ode45
@fzero
B Cherche la valeur de x pour laquelle une fonction vaut zéro : c'est la façon de résoudre une équation f(x) = 0.§Finds the x for which a function is zero: this is how to solve an equation f(x) = 0.
F x = fzero(f, x0)§Cherche près du point de départ x0.§Searches near the starting point x0.
F x = fzero(f, [a b])§Cherche entre a et b ; f(a) et f(b) doivent être de signes opposés.§Searches between a and b; f(a) and f(b) must have opposite signs.
E x = fzero(@(x) x^2 - 2, 1)§La solution positive de x² = 2.§The positive solution of x² = 2.
E x = fzero(@(x) cos(x) - x, [0 1])§L'équation cos(x) = x s'écrit cos(x) - x = 0.§The equation cos(x) = x is written cos(x) - x = 0.
X Une seule racine est trouvée.§Only one root is found.§Relancez avec un autre point de départ ; pour un polynôme, utilisez roots.§Run again from another start; for a polynomial use roots.
V roots fminsearch fsolve
@fminsearch
B Cherche le point où une fonction est la plus petite, à partir d'une première estimation.§Finds where a function is smallest, starting from a first guess.
F x = fminsearch(f, x0)§x0 peut être un nombre ou un vecteur.§x0 may be a number or a vector.
F [x, valeur] = fminsearch(f, x0)§Donne aussi la valeur atteinte.§Also returns the value reached.
E x = fminsearch(@(x) (x - 3)^2, 0)§Le minimum est en x = 3.§The minimum is at x = 3.
E p = fminsearch(@(p) (p(1) - 1)^2 + (p(2) + 2)^2, [0 0])§Deux inconnues à la fois, rangées dans un vecteur.§Two unknowns at once, stored in a vector.
X Le minimum trouvé n'est pas le plus bas.§The minimum found is not the lowest.§La recherche est locale : essayez plusieurs points de départ. Pour un maximum, minimisez -f.§The search is local: try several starts. For a maximum, minimise -f.
V fminbnd fzero
@ode45
B Résout une équation différentielle y' = f(t, y) : on donne la pente, la condition de départ, et on obtient l'évolution de y.§Solves a differential equation y' = f(t, y): give the slope and the starting value, get how y evolves.
F [t, y] = ode45(f, [t0 tf], y0)§De l'instant t0 à tf, en partant de y0.§From time t0 to tf, starting at y0.
E [t, y] = ode45(@(t, y) -2*y, [0 2], 1); plot(t, y)§Une décroissance exponentielle.§An exponential decay.
E f = @(t, y) [y(2); -y(1)]; [t, y] = ode45(f, [0 10], [1; 0]); plot(t, y)§Un oscillateur : une équation d'ordre 2 s'écrit en deux équations d'ordre 1.§An oscillator: a second-order equation is written as two first-order ones.
X Erreur sur la taille renvoyée par f.§Error about the size returned by f.§f doit renvoyer une colonne de la même taille que y0.§f must return a column the same size as y0.
V integral fzero
@polyfit
B Trouve le polynôme qui passe au plus près d'un nuage de points (ajustement aux moindres carrés).§Finds the polynomial closest to a set of points (least-squares fit).
F p = polyfit(x, y, n)§n est le degré : 1 pour une droite, 2 pour une parabole.§n is the degree: 1 for a line, 2 for a parabola.
E p = polyfit([1 2 3 4], [2.1 3.9 6.2 7.8], 1)§La droite ajustée : p(1) est la pente, p(2) l'ordonnée à l'origine.§The fitted line: p(1) is the slope, p(2) the intercept.
E x = 1:4; y = [2.1 3.9 6.2 7.8]; p = polyfit(x, y, 1); plot(x, y, 'o', x, polyval(p, x))§On superpose les mesures et la droite.§Measurements and fitted line together.
X La courbe oscille fortement entre les points.§The curve swings wildly between points.§Le degré est trop élevé : un petit degré suffit presque toujours.§The degree is too high: a low degree is almost always enough.
V polyval roots interp1
@polyval
B Calcule la valeur d'un polynôme en un ou plusieurs points.§Evaluates a polynomial at one or several points.
F y = polyval(p, x)§p liste les coefficients, du plus haut degré au terme constant.§p lists the coefficients, from the highest degree down to the constant.
E y = polyval([1 0 -1], 3)§x² - 1 en x = 3.§x² - 1 at x = 3.
E y = polyval([2 1], [0 1 2])§Plusieurs points d'un coup.§Several points at once.
X Le résultat ne correspond pas au polynôme voulu.§The result does not match the intended polynomial.§N'oubliez pas les zéros : x³ + 1 s'écrit [1 0 0 1].§Do not forget zeros: x³ + 1 is written [1 0 0 1].
V polyfit roots conv
@roots
B Donne toutes les racines d'un polynôme, réelles ou complexes.§Gives all the roots of a polynomial, real or complex.
F r = roots(p)§p liste les coefficients du plus haut degré au terme constant.§p lists the coefficients from the highest degree down.
E r = roots([1 -5 6])§x² - 5x + 6 = 0 a pour solutions 3 et 2.§x² - 5x + 6 = 0 has solutions 3 and 2.
E r = roots([1 0 4])§Des racines complexes : ±2i.§Complex roots: ±2i.
V poly polyval fzero
@interp1
B Estime des valeurs entre des points connus.§Estimates values between known points.
F yi = interp1(x, y, xi)§Relie les points par des segments.§Joins the points with straight lines.
F yi = interp1(x, y, xi, 'spline')§Courbe lisse passant par les points.§Smooth curve through the points.
E yi = interp1([0 10 20], [15 25 21], 5)§La température estimée à 5 h entre deux relevés.§The temperature estimated at 5 h between two readings.
E yi = interp1([1 2 3], [1 4 9], [1.5 2.5], 'spline')§Avec une courbe lisse, on suit mieux une parabole.§A smooth curve follows a parabola better.
X Des NaN apparaissent.§NaN values appear.§xi sort de l'intervalle mesuré : on n'extrapole pas sans le demander.§xi lies outside the measured range: nothing is extrapolated unless asked.
V polyfit spline
@std
B Mesure la dispersion des valeurs autour de leur moyenne (écart-type).§Measures how spread out values are around their mean (standard deviation).
F s = std(x)§Divise par n - 1 (échantillon).§Divides by n - 1 (sample).
F s = std(x, 1)§Divise par n (population entière).§Divides by n (whole population).
E s = std([10 12 14 16 18])§Des notes assez regroupées.§Fairly close values.
E A = [1 2; 3 6]; s = std(A)§Une matrice : un écart-type par colonne.§A matrix: one value per column.
V var mean median
@var
B La variance : le carré de l'écart-type.§The variance: the square of the standard deviation.
F v = var(x)§Divise par n - 1.§Divides by n - 1.
E v = var([2 4 4 4 5 5 7 9])§La moyenne des carrés des écarts, corrigée.§The corrected mean of squared deviations.
V std mean
@mode
B Donne la valeur la plus fréquente.§Gives the most frequent value.
F m = mode(x)§En cas d'égalité, la plus petite.§On a tie, the smallest one.
E m = mode([3 1 3 2 3 1])§3 apparaît trois fois.§3 appears three times.
V mean median unique
@diff
B Calcule les écarts entre éléments voisins : utile pour les variations et les dérivées approchées.§Computes differences between neighbours: useful for changes and approximate derivatives.
F d = diff(x)§x(2)-x(1), x(3)-x(2), …
F d = diff(x, n)§Répète l'opération n fois.§Repeats the operation n times.
E d = diff([1 4 9 16])§Un élément de moins que x.§One element fewer than x.
E x = 0:0.1:1; y = x.^2; pente = diff(y) ./ diff(x)§La dérivée approchée de x².§The approximate derivative of x².
X Erreur de dimensions au tracé.§Size error when plotting.§diff raccourcit d'un élément : tracez contre x(1:end-1).§diff is one element shorter: plot against x(1:end-1).
V cumsum gradient
@unique
B Retire les doublons et trie les valeurs.§Removes duplicates and sorts the values.
F u = unique(x)§Les valeurs distinctes, triées.§The distinct values, sorted.
F [u, i, j] = unique(x)§Donne aussi où les retrouver : u = x(i) et x = u(j).§Also says where they are: u = x(i) and x = u(j).
F u = unique(x, 'stable')§Garde l'ordre d'apparition.§Keeps the order of first appearance.
E u = unique([3 1 3 2 1])
E u = unique({'b', 'a', 'b'})§Fonctionne aussi avec des textes.§Works with text too.
V ismember sort histcounts
@ismember
B Indique quelles valeurs se trouvent dans un ensemble.§Tells which values belong to a set.
F tf = ismember(a, ensemble)§Vrai ou faux pour chaque élément de a.§True or false for each element of a.
F [tf, position] = ismember(a, ensemble)§Donne aussi la position dans l'ensemble.§Also gives the position in the set.
E tf = ismember([1 5 3], [3 4 5])
E tf = ismember('pomme', {'kiwi', 'pomme'})§Chercher un mot dans une liste.§Looking up a word in a list.
V unique find any
@isnan
B Repère les valeurs manquantes (NaN). NaN n'est égal à rien, même pas à lui-même : == ne peut pas le trouver.§Finds missing values (NaN). NaN equals nothing, not even itself: == cannot find it.
F tf = isnan(x)§Vrai aux positions des NaN.§True where there are NaNs.
E tf = isnan([1 NaN 3])
E x = [4 NaN 6]; moyenne = mean(x(~isnan(x)))§La moyenne en ignorant les valeurs manquantes.§The mean, ignoring missing values.
V isinf isempty rmmissing
@nnz
B Compte les éléments non nuls, donc aussi le nombre de fois où une condition est vraie.§Counts non-zero elements, hence also how many times a condition is true.
F n = nnz(x)
E n = nnz([12 8 15 9] >= 10)§Combien de notes au-dessus de 10.§How many marks are at least 10.
V find sum any
@fliplr
B Retourne les éléments de gauche à droite.§Flips elements left to right.
F y = fliplr(x)
E y = fliplr([1 2 3])
V flipud rot90 sort
@flipud
B Retourne les éléments de haut en bas.§Flips elements top to bottom.
F y = flipud(x)
E B = flipud([1 2; 3 4])
V fliplr rot90
@horzcat
B Colle des tableaux côte à côte ; c'est ce que fait [A, B].§Joins arrays side by side; this is what [A, B] does.
F C = horzcat(A, B)§A et B doivent avoir le même nombre de lignes.§A and B need the same number of rows.
E C = horzcat([1; 2], [3; 4])
V vertcat cat
@vertcat
B Empile des tableaux ; c'est ce que fait [A; B].§Stacks arrays; this is what [A; B] does.
F C = vertcat(A, B)§A et B doivent avoir le même nombre de colonnes.§A and B need the same number of columns.
E C = vertcat([1 2], [3 4])
V horzcat cat
@repmat
B Répète un tableau en mosaïque.§Repeats an array like tiles.
F B = repmat(A, m, n)§m fois vers le bas, n fois vers la droite.§m times down, n times across.
E B = repmat([1 2], 2, 3)
E ligne = repmat('-', 1, 20)§Dessiner une ligne de séparation dans la console.§Drawing a separator line in the console.
V zeros ones reshape
@eye
B Crée la matrice identité : des 1 sur la diagonale, des 0 ailleurs.§Creates the identity matrix: ones on the diagonal, zeros elsewhere.
F I = eye(n)§Carrée n x n.§Square n x n.
F I = eye(m, n)§Rectangulaire.§Rectangular.
E I = eye(3)
E A = [2 0; 0 4]; B = A + 10*eye(2)§Ajouter 10 sur la diagonale seulement.§Adding 10 on the diagonal only.
V zeros ones diag
@magic
B Crée un carré magique, pratique pour s'exercer sur une matrice.§Creates a magic square, handy for practising with matrices.
F M = magic(n)§n x n, avec les entiers de 1 à n².§n x n, with the integers from 1 to n².
E M = magic(3)
E s = sum(magic(4))§Chaque colonne a la même somme.§Every column has the same sum.
V eye zeros sum
@inv
B Calcule l'inverse d'une matrice carrée.§Computes the inverse of a square matrix.
F B = inv(A)§A*B donne l'identité.§A*B gives the identity.
E B = inv([4 7; 2 6])
X Avertissement de matrice singulière.§Singular matrix warning.§La matrice n'a pas d'inverse (det nul). Pour résoudre A x = b, écrivez A\b, plus précis que inv(A)*b.§The matrix has no inverse (zero det). To solve A x = b write A\b, more accurate than inv(A)*b.
V det rank linsolve pinv
@det
B Le déterminant d'une matrice carrée : nul si la matrice n'est pas inversible.§The determinant of a square matrix: zero when the matrix cannot be inverted.
F d = det(A)
E d = det([4 7; 2 6])
E d = det([1 2; 2 4])§Deux lignes proportionnelles : déterminant nul.§Two proportional rows: zero determinant.
X Un déterminant très petit au lieu de 0.§A tiny determinant instead of 0.§C'est l'arrondi des nombres : testez rank(A) plutôt que det(A) == 0.§This is rounding: test rank(A) rather than det(A) == 0.
V rank inv trace
@rank
B Le rang : le nombre de lignes (ou colonnes) réellement indépendantes.§The rank: how many rows (or columns) are truly independent.
F r = rank(A)
E r = rank([1 2; 2 4])§La deuxième ligne répète la première.§The second row repeats the first.
V det null inv
@eig
B Calcule les valeurs propres et vecteurs propres d'une matrice.§Computes the eigenvalues and eigenvectors of a matrix.
F v = eig(A)§Les valeurs propres en colonne.§Eigenvalues as a column.
F [V, D] = eig(A)§Vecteurs propres dans V, valeurs sur la diagonale de D : A*V = V*D.§Eigenvectors in V, values on the diagonal of D: A*V = V*D.
E v = eig([2 1; 1 2])
E [V, D] = eig([2 0; 0 5])
V det svd poly
@norm
B Mesure la « longueur » d'un vecteur ou la taille d'une matrice.§Measures the “length” of a vector or the size of a matrix.
F n = norm(v)§Longueur euclidienne.§Euclidean length.
F n = norm(v, 1)§Somme des valeurs absolues.§Sum of absolute values.
E n = norm([3 4])
E ecart = norm([1.0 2.1] - [1 2])§Distance entre un résultat et la valeur attendue.§Distance between a result and the expected value.
V abs dot
@dot
B Produit scalaire de deux vecteurs.§Dot product of two vectors.
F s = dot(a, b)§a et b de même longueur.§a and b of equal length.
E s = dot([1 2 3], [4 5 6])
E s = dot([1 0], [0 1])§Zéro : les vecteurs sont perpendiculaires.§Zero: the vectors are perpendicular.
V cross norm
@cross
B Produit vectoriel de deux vecteurs à trois éléments.§Cross product of two three-element vectors.
F c = cross(a, b)§c est perpendiculaire à a et à b.§c is perpendicular to both a and b.
E c = cross([1 0 0], [0 1 0])
X Erreur de taille.§Size error.§Les deux vecteurs doivent avoir 3 éléments.§Both vectors need 3 elements.
V dot norm
@sqrt
B Racine carrée, élément par élément.§Square root, element by element.
F y = sqrt(x)
E y = sqrt([4 9 16])
E y = sqrt(-9)§Un nombre négatif donne un résultat complexe, sans erreur.§A negative number gives a complex result, not an error.
V nthroot power realsqrt
@exp
B L'exponentielle e^x, élément par élément.§The exponential e^x, element by element.
F y = exp(x)
E y = exp(1)§Le nombre e.§The number e.
E t = 0:0.1:5; plot(t, exp(-t))§Une décroissance exponentielle.§An exponential decay.
X e^x écrit « e^x » ne marche pas.§Writing “e^x” does not work.§e n'est pas une variable : écrivez exp(x). La notation 1e3 veut dire 1000.§e is not a variable: write exp(x). The notation 1e3 means 1000.
V log expm1
@log
B Le logarithme népérien (base e), l'inverse de exp.§The natural logarithm (base e), the inverse of exp.
F y = log(x)§Base e. Pour la base 10 : log10 ; base 2 : log2.§Base e. For base 10: log10; base 2: log2.
E y = log([1 exp(1) 100])
X Le résultat ne correspond pas au log de la calculatrice.§The result differs from the calculator's log.§La touche « log » d'une calculatrice est souvent log10.§A calculator's “log” key is often log10.
V log10 log2 exp
@sin
B Sinus d'un angle en radians.§Sine of an angle in radians.
F y = sin(x)§x en radians ; en degrés, utilisez sind.§x in radians; for degrees use sind.
E y = sin(pi/2)
E x = 0:0.1:2*pi; plot(x, sin(x))§Une période complète.§A full period.
X sin(90) ne vaut pas 1.§sin(90) is not 1.§90 est pris en radians : écrivez sind(90).§90 is read as radians: write sind(90).
V cos sind asin
@cos
B Cosinus d'un angle en radians.§Cosine of an angle in radians.
F y = cos(x)§En degrés, utilisez cosd.§For degrees use cosd.
E y = cos([0 pi])
V sin cosd acos
@meshgrid
B Fabrique la grille de points nécessaire pour tracer une surface z = f(x, y).§Builds the grid of points needed to plot a surface z = f(x, y).
F [X, Y] = meshgrid(x, y)§X répète x en lignes, Y répète y en colonnes.§X repeats x along rows, Y repeats y down columns.
E [X, Y] = meshgrid(-2:0.2:2); surf(X, Y, X.^2 + Y.^2)§Un bol : z = x² + y².§A bowl: z = x² + y².
X Erreur de dimensions dans la formule.§Size error in the formula.§X et Y sont des matrices : utilisez .*, ./ et .^.§X and Y are matrices: use .*, ./ and .^.
V surf mesh contour
@surf
B Trace une surface en trois dimensions, colorée selon la hauteur.§Plots a 3-D surface, coloured by height.
F surf(X, Y, Z)§X et Y viennent de meshgrid.§X and Y come from meshgrid.
F surf(Z)§La hauteur seule, aux positions 1, 2, 3…§Heights only, at positions 1, 2, 3…
E [X, Y] = meshgrid(-3:0.25:3); Z = sin(X).*cos(Y); surf(X, Y, Z)
V meshgrid mesh contour
@subplot
B Place plusieurs graphiques côte à côte dans une même figure.§Puts several plots side by side in one figure.
F subplot(m, n, k)§Découpe la figure en m lignes et n colonnes, et dessine dans la case k (comptée ligne par ligne).§Splits the figure into m rows and n columns and draws in cell k (counted row by row).
E x = 0:0.1:6; subplot(2, 1, 1); plot(x, sin(x)); subplot(2, 1, 2); plot(x, cos(x))§Deux graphiques l'un au-dessus de l'autre.§Two plots, one above the other.
X Le titre commun manque.§A common title is missing.§title nomme une case ; sgtitle nomme toute la figure.§title names one cell; sgtitle names the whole figure.
V tiledlayout figure sgtitle
@title
B Donne un titre au graphique courant.§Gives the current plot a title.
F title('texte')
E plot(1:5); title('Mesures')
E n = 3; plot(1:5); title(sprintf('Essai n°%d', n))§Un titre qui contient une valeur.§A title containing a value.
V xlabel ylabel legend sgtitle
@xlabel
B Nomme l'axe horizontal, de préférence avec l'unité.§Names the horizontal axis, ideally with the unit.
F xlabel('texte')
E plot(0:5, [0 3 6 9 12 15]); xlabel('temps (s)'); ylabel('distance (m)')
V ylabel title legend
@ylabel
B Nomme l'axe vertical, de préférence avec l'unité.§Names the vertical axis, ideally with the unit.
F ylabel('texte')
E plot([20 22 21]); ylabel('température (°C)')
V xlabel title
@legend
B Affiche la liste des courbes avec leur nom.§Shows the list of curves with their names.
F legend('nom 1', 'nom 2')§Un nom par courbe, dans l'ordre du tracé.§One name per curve, in plotting order.
F legend('…', 'Location', 'northwest')§Choisit le coin.§Chooses the corner.
E x = 0:0.1:6; plot(x, sin(x), x, cos(x)); legend('sin', 'cos')
X Les noms ne correspondent pas aux courbes.§Names do not match the curves.§L'ordre des noms suit l'ordre des appels à plot.§The order of names follows the order of the plot calls.
V title hold
@hold
B Décide si le prochain tracé remplace le graphique ou s'ajoute à lui.§Chooses whether the next plot replaces the chart or is added to it.
F hold on§Les tracés suivants s'ajoutent.§Following plots are added.
F hold off§Le tracé suivant remplace (réglage normal).§The next plot replaces (default).
E plot([1 2 3]); hold on; plot([3 2 1]); hold off
V plot legend figure
@figure
B Ouvre une nouvelle fenêtre de graphique, ou revient sur une figure existante.§Opens a new figure window, or returns to an existing one.
F figure§Nouvelle figure.§New figure.
F figure(n)§Affiche la figure n (créée si besoin).§Shows figure n (created if needed).
E figure(1); plot(1:3); figure(2); bar([2 5])
V close clf subplot
@bar
B Trace un diagramme en barres : comparer des quantités entre catégories.§Draws a bar chart: compare amounts across categories.
F bar(y)§Une barre par valeur.§One bar per value.
F bar(x, y)§x donne les positions ou les catégories.§x gives the positions or categories.
E bar([12 18 9])
E bar(categorical({'Ana', 'Ben'}), [15 12])§Des noms sous les barres.§Names under the bars.
V barh histogram pie
@histogram
B Montre la répartition des valeurs : combien tombent dans chaque intervalle.§Shows how values are distributed: how many fall in each interval.
F histogram(x)§Intervalles choisis automatiquement.§Intervals chosen automatically.
F histogram(x, n)§n intervalles.§n intervals.
E histogram([8 12 13 9 15 11 12 14 10 12], 4)
X Confusion avec bar.§Confusion with bar.§bar dessine les valeurs données ; histogram les compte.§bar draws the values given; histogram counts them.
V histcounts bar
@scatter
B Trace un nuage de points, sans les relier.§Plots a cloud of points, without joining them.
F scatter(x, y)
F scatter(x, y, taille, couleur)§Règle la taille et la couleur des points.§Sets point size and colour.
E scatter([1 2 3 4 5], [2.2 3.8 6.1 8.0 9.9], 60, 'r')
V plot polyfit
@pie
B Trace un camembert : la part de chaque valeur dans le total.§Draws a pie chart: each value's share of the total.
F pie(x)
F pie(x, noms)§noms est une cellule de textes.§noms is a cell of text.
E pie([40 35 25], {'A', 'B', 'C'})
V bar
@semilogy
B Trace avec un axe vertical logarithmique, pour des grandeurs qui varient sur plusieurs ordres.§Plots with a logarithmic vertical axis, for quantities spanning several orders of magnitude.
F semilogy(x, y)
E x = 0:10; semilogy(x, 2.^x)§Une croissance exponentielle devient une droite.§Exponential growth becomes a straight line.
V loglog semilogx plot
@grid
B Affiche ou masque le quadrillage.§Shows or hides the grid.
F grid on
F grid off
E plot(1:5); grid on
V axis xlim
@xlim
B Règle les limites de l'axe horizontal.§Sets the limits of the horizontal axis.
F xlim([min max])
E x = 0:0.1:20; plot(x, sin(x)); xlim([0 2*pi])
V ylim axis
@ylim
B Règle les limites de l'axe vertical.§Sets the limits of the vertical axis.
F ylim([min max])
E plot([1 4 9]); ylim([0 10])
V xlim axis
@axis
B Règle d'un coup les limites et l'aspect des axes.§Sets axis limits and aspect at once.
F axis([xmin xmax ymin ymax])
F axis equal§Même échelle sur les deux axes : un cercle reste rond.§Same scale on both axes: a circle stays round.
F axis off§Masque les axes.§Hides the axes.
E t = linspace(0, 2*pi, 100); plot(cos(t), sin(t)); axis equal
V xlim ylim grid
@close
B Ferme des fenêtres de graphique.§Closes figure windows.
F close§La figure courante.§The current figure.
F close all§Toutes les figures.§All figures.
E figure; plot(1:3); close all
V figure clf
@clear
B Supprime des variables de l'espace de travail.§Deletes variables from the workspace.
F clear§Toutes les variables.§All variables.
F clear x y§Seulement x et y.§Only x and y.
E a = 1; b = 2; clear a; who
V clc clearvars who
@clc
B Vide la fenêtre de commande sans toucher aux variables.§Empties the Command Window without touching variables.
F clc
V clear close
@disp
V fprintf sprintf
@sprintf
B Fabrique un texte mis en forme, à garder dans une variable ou à mettre dans un titre.§Builds formatted text, to store in a variable or put in a title.
F s = sprintf(format, valeurs)§Mêmes codes que fprintf : %d entier, %.2f deux décimales, %s texte.§Same codes as fprintf: %d integer, %.2f two decimals, %s text.
E s = sprintf('Moyenne : %.2f', 12.3456)
E s = sprintf('%d; ', [1 2 3])§Le format se répète pour chaque valeur.§The format repeats for each value.
V fprintf num2str disp
@input
B Demande une valeur à l'utilisateur pendant l'exécution du programme.§Asks the user for a value while the program runs.
F x = input('question ')§La réponse est calculée comme une expression.§The answer is evaluated as an expression.
F s = input('question ', 's')§La réponse est gardée telle quelle, comme texte.§The answer is kept as typed, as text.
X Erreur quand l'utilisateur tape un mot.§Error when the user types a word.§Ajoutez 's' pour recevoir du texte.§Add 's' to receive text.
V disp fprintf str2double
@num2str
V sprintf str2double mat2str
@str2double
B Transforme un texte en nombre.§Turns text into a number.
F x = str2double(texte)§NaN si le texte n'est pas un nombre.§NaN if the text is not a number.
E x = str2double('3.14') + 1
E x = str2double('abc')§Un texte non numérique donne NaN : testez avec isnan.§Non-numeric text gives NaN: test with isnan.
X La virgule décimale n'est pas comprise.§The decimal comma is not understood.§Écrivez 3.14, ou remplacez la virgule avec strrep.§Write 3.14, or replace the comma with strrep.
V num2str str2num
@strsplit
B Découpe un texte en morceaux à chaque séparateur.§Cuts text into pieces at each separator.
F c = strsplit(texte, separateur)§Le résultat est une cellule ; sans séparateur, les espaces.§The result is a cell; without a separator, spaces.
E c = strsplit('a,b,c', ',')
E mots = strsplit('le petit chat'); n = numel(mots)§Compter les mots d'une phrase.§Counting the words of a sentence.
V strjoin strtrim regexp
@strjoin
B Rassemble les textes d'une cellule en un seul.§Glues the texts of a cell into one.
F s = strjoin(c, separateur)
E s = strjoin({'a', 'b', 'c'}, ' - ')
V strsplit strcat
@upper
B Met un texte en majuscules.§Converts text to upper case.
F s = upper(texte)
E s = upper('minilab')
V lower strcmpi
@lower
B Met un texte en minuscules, utile avant une comparaison.§Converts text to lower case, useful before comparing.
F s = lower(texte)
E s = lower('OUI')
V upper strcmpi
@strcmp
B Compare deux textes. C'est la bonne façon de le faire : == compare lettre par lettre.§Compares two texts. This is the right way: == compares letter by letter.
F tf = strcmp(a, b)§Vrai si les textes sont identiques.§True if the texts are identical.
F tf = strcmpi(a, b)§Sans tenir compte des majuscules.§Ignoring case.
E tf = strcmp('oui', 'Oui')
E tf = strcmp({'a', 'b'}, 'b')§Comparer chaque élément d'une liste.§Comparing each element of a list.
X Erreur de dimensions avec ==.§Size error with ==.§Des textes de longueurs différentes se comparent avec strcmp.§Texts of different lengths are compared with strcmp.
V strcmpi contains ismember
@contains
B Cherche si un texte en contient un autre.§Checks whether a text contains another.
F tf = contains(texte, motif)
F tf = contains(texte, motif, 'IgnoreCase', true)
E tf = contains('rapport_2026.csv', '.csv')
E tf = contains({'chat', 'chien'}, 'ie')
V strfind startsWith endsWith
@strrep
B Remplace toutes les occurrences d'un morceau de texte.§Replaces every occurrence of a piece of text.
F s = strrep(texte, ancien, nouveau)
E s = strrep('3,14', ',', '.')
V regexprep strtrim
@strtrim
B Retire les espaces au début et à la fin.§Removes leading and trailing spaces.
F s = strtrim(texte)
E s = ['[' strtrim('   ok   ') ']']
V strsplit strrep
@struct
B Regroupe des données de natures différentes sous des noms de champs.§Groups data of different kinds under field names.
F s = struct('champ', valeur, …)
E s = struct('nom', 'Ana', 'note', 15)
E s.nom = 'Ben'; s.note = 12; disp(s.note)§On peut aussi créer les champs avec un point.§Fields can also be created with a dot.
V fieldnames isfield cell struct2table
@fieldnames
B Donne la liste des champs d'une structure.§Gives the list of fields of a struct.
F noms = fieldnames(s)
E s = struct('a', 1, 'b', 2); noms = fieldnames(s)
V isfield struct
@isfield
B Indique si une structure possède un champ.§Tells whether a struct has a field.
F tf = isfield(s, 'nom')
E s = struct('a', 1); tf = isfield(s, 'b')
V fieldnames struct
@cell
B Crée un tableau de cellules : chaque case peut contenir un contenu différent.§Creates a cell array: each cell can hold something different.
F C = cell(m, n)§Cases vides à remplir avec C{i, j}.§Empty cells to fill with C{i, j}.
E C = cell(1, 2); C{1} = 'texte'; C{2} = [1 2 3]; C
X Erreur en calculant avec C(1).§Error when computing with C(1).§C(1) est une cellule ; C{1} est son contenu.§C(1) is a cell; C{1} is its content.
V struct cellfun num2cell
@cellfun
B Applique une fonction à chaque case d'une cellule.§Applies a function to each cell.
F r = cellfun(f, C)§f renvoie un nombre par case.§f returns one number per cell.
F r = cellfun(f, C, 'UniformOutput', false)§Le résultat est une cellule (textes, tableaux).§The result is a cell (text, arrays).
E n = cellfun(@length, {'un', 'deux', 'trois'})
E M = cellfun(@upper, {'a', 'b'}, 'UniformOutput', false)
X Erreur « UniformOutput ».§“UniformOutput” error.§Ajoutez 'UniformOutput', false quand f ne renvoie pas un seul nombre.§Add 'UniformOutput', false when f does not return a single number.
V arrayfun cell
@arrayfun
B Applique une fonction à chaque élément d'un tableau, quand elle n'accepte qu'une valeur à la fois.§Applies a function to each element of an array, when it takes only one value at a time.
F r = arrayfun(f, x)
E r = arrayfun(@(n) sum(1:n), [1 2 3 4])
V cellfun
@feval
B Appelle une fonction dont le nom ou la poignée est dans une variable.§Calls a function whose name or handle is in a variable.
F r = feval(f, x)
E f = 'sqrt'; r = feval(f, 16)
V func2str str2func
@isempty
V numel length any
@zeros
V ones eye
@table
B Range des données en colonnes nommées, comme une feuille de calcul.§Stores data in named columns, like a spreadsheet.
F T = table(col1, col2, 'VariableNames', {'a', 'b'})
E T = table({'Ana'; 'Ben'}, [15; 12], 'VariableNames', {'nom', 'note'})
E T = table([3; 1; 2]); T.Var1
X Erreur de nombre de lignes.§Row count error.§Toutes les colonnes doivent avoir la même hauteur : écrivez-les en colonne avec ;.§All columns need the same height: write them as columns with ;.
V readtable sortrows groupsummary
@readtable
B Lit un fichier CSV ou un classeur .xlsx dans un tableau à colonnes nommées.§Reads a CSV file or .xlsx workbook into a table with named columns.
F T = readtable('fichier.csv')§La première ligne donne les noms des colonnes.§The first row gives the column names.
E writetable(table([1; 2], 'VariableNames', {'x'}), 'd.csv'); T = readtable('d.csv')
X Fichier introuvable.§File not found.§Placez le fichier dans le dossier courant (bouton Dossier de travail).§Put the file in the current folder (Working folder button).
V writetable readmatrix readcell
@writetable
B Enregistre un tableau dans un fichier CSV ou .xlsx.§Saves a table to a CSV or .xlsx file.
F writetable(T, 'fichier.csv')
E writetable(table([1; 2], {'a'; 'b'}), 'd.csv'); type d.csv
V readtable writematrix
@readmatrix
B Lit les nombres d'un fichier dans une matrice.§Reads the numbers of a file into a matrix.
F A = readmatrix('fichier.csv')
E writematrix(magic(3), 'm.csv'); A = readmatrix('m.csv')
V writematrix readtable
@writematrix
B Enregistre une matrice dans un fichier.§Saves a matrix to a file.
F writematrix(A, 'fichier.csv')
E writematrix([1 2; 3 4], 'm.csv'); type m.csv
V readmatrix
@fopen
B Ouvre un fichier texte pour le lire ou l'écrire ligne à ligne.§Opens a text file to read or write it line by line.
F fid = fopen(nom, 'w')§'w' écrit, 'r' lit, 'a' ajoute. fid vaut -1 en cas d'échec.§'w' writes, 'r' reads, 'a' appends. fid is -1 on failure.
E fid = fopen('n.txt', 'w'); fprintf(fid, 'bonjour\n'); fclose(fid); type n.txt
X Le fichier paraît vide.§The file looks empty.§Fermez-le avec fclose pour enregistrer ce qui a été écrit.§Close it with fclose to save what was written.
V fclose fgetl fprintf
@fclose
B Ferme un fichier ouvert par fopen.§Closes a file opened with fopen.
F fclose(fid)
F fclose('all')
V fopen
@error
B Arrête le programme avec un message clair.§Stops the program with a clear message.
F error('message')
F error('nom:cas', 'x = %g est négatif', x)§Un identifiant, puis un message avec des valeurs.§An identifier, then a message with values.
E try; error('maths:neg', 'x = %g', -2); catch e; disp(e.message); end§try … catch récupère l'erreur au lieu d'arrêter.§try … catch recovers instead of stopping.
V warning MException
@tic
B Démarre un chronomètre.§Starts a stopwatch.
F tic§Puis toc affiche le temps écoulé.§Then toc shows the elapsed time.
E tic; s = sum(1:100000); t = toc; t >= 0
V toc
@toc
B Lit le chronomètre démarré par tic.§Reads the stopwatch started by tic.
F t = toc§Le temps en secondes.§Time in seconds.
E tic; x = magic(100); t = toc; t >= 0
V tic
"""


def lire(texte):
    result, names = {}, []
    for line in texte.split("\n"):
        if line.startswith("@"):                       # « @a,b,c » : une même explication, {n} devenant chaque nom
            names = [x.strip() for x in line[1:].split(",") if x.strip()]
            for name in names:
                result[name] = {"but": None, "formes": [], "pas": [], "erreurs": [], "see": []}
        elif line[:2] in ("B ", "F ", "E ", "X ", "V "):
            kind = line[0]
            for name in names:
                parts, entry = line[2:].replace("{n}", name).split("§"), result[name]
                if kind == "V":
                    entry["see"] = [o for o in parts[0].split() if o != name]
                elif kind == "B":
                    entry["but"] = tuple((parts + parts)[:2])
                elif kind == "X":
                    entry["erreurs"].append(tuple((parts + ["", "", ""])[:4]))
                else:
                    head, fr, en = (parts + ["", ""])[:3]
                    entry["formes" if kind == "F" else "pas"].append((head, fr, en))
    return result


EXPLICATIONS = lire(TEXTE)
for _lot in range(1, 5):                               # explications_1.py à explications_4.py : les autres familles
    try:
        EXPLICATIONS.update(lire(importlib.import_module(f".explications_{_lot}", __package__).TEXTE))
    except ModuleNotFoundError:
        pass
