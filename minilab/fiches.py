"""Fiches d'aide : « help », « doc » et la documentation intégrée.
Une ligne par fonction : noms§syntaxes§à quoi elle sert§what it is for§exemple.
Plusieurs noms sont séparés par une virgule ({n} désigne alors le nom), les syntaxes par « // »."""

DATA = r"""
# elementaire§Mathématiques de base§Basic mathematics
abs§y = abs(x)§Valeur absolue ; pour un nombre complexe, son module.§Absolute value; for a complex number, its magnitude.§abs([-3 4])
sqrt§y = sqrt(x)§Racine carrée de chaque élément (complexe si x est négatif).§Square root of each element (complex if x is negative).§sqrt([4 9 -1])
exp§y = exp(x)§Exponentielle e^x de chaque élément.§Exponential e^x of each element.§exp([0 1])
log§y = log(x)§Logarithme népérien (base e).§Natural logarithm (base e).§log(exp(2))
log10§y = log10(x)§Logarithme en base 10, utile pour les ordres de grandeur et les décibels.§Base-10 logarithm, useful for orders of magnitude and decibels.§log10(1000)
log2§y = log2(x)§Logarithme en base 2.§Base-2 logarithm.§log2(8)
log1p§y = log1p(x)§Calcule log(1+x) avec précision quand x est très petit.§Computes log(1+x) accurately when x is tiny.§log1p(1e-10)
expm1§y = expm1(x)§Calcule exp(x)-1 avec précision quand x est très petit.§Computes exp(x)-1 accurately when x is tiny.§expm1(1e-10)
nthroot§y = nthroot(x, n)§Racine n-ième réelle, y compris la racine impaire d'un négatif.§Real n-th root, including odd roots of negative numbers.§nthroot(-8, 3)
power§y = power(a, b)§Puissance élément par élément, identique à a.^b.§Element-wise power, same as a.^b.§power([1 2 3], 2)
hypot§c = hypot(a, b)§Hypoténuse sqrt(a²+b²) sans dépassement.§Hypotenuse sqrt(a²+b²) without overflow.§hypot(3, 4)
sign§s = sign(x)§Vaut 1, 0 ou -1 selon le signe.§Gives 1, 0 or -1 according to the sign.§sign([-2 0 5])
gamma§y = gamma(x)§Fonction gamma ; gamma(n+1) vaut n! pour un entier.§Gamma function; gamma(n+1) equals n! for an integer.§gamma(5)
erf§y = erf(x)§Fonction d'erreur, utilisée en probabilités (loi normale).§Error function, used in probability (normal law).§erf(1)

# arrondi§Arrondis et divisions§Rounding and division
round§y = round(x) // y = round(x, n)§Arrondit à l'entier le plus proche, ou à n décimales.§Rounds to the nearest integer, or to n decimals.§round(3.14159, 2)
floor§y = floor(x)§Arrondit vers le bas.§Rounds down.§floor([2.7 -2.5])
ceil§y = ceil(x)§Arrondit vers le haut.§Rounds up.§ceil([2.1 -2.5])
fix§y = fix(x)§Arrondit vers zéro (supprime la partie décimale).§Rounds toward zero (drops the decimals).§fix([2.7 -2.7])
mod§r = mod(a, b)§Reste du même signe que b ; pratique pour tester la parité.§Remainder with the sign of b; handy to test parity.§mod(7, 2)
rem§r = rem(a, b)§Reste de la division, du même signe que a.§Division remainder, with the sign of a.§rem(-7, 2)
idivide§q = idivide(a, b) // q = idivide(a, b, 'floor')§Division entière entre entiers (au moins un int32, uint8…).§Integer division (at least one int32, uint8…).§idivide(int32(7), int32(2))
gcd§g = gcd(a, b)§Plus grand commun diviseur.§Greatest common divisor.§gcd(12, 18)
lcm§m = lcm(a, b)§Plus petit commun multiple.§Least common multiple.§lcm(4, 6)
factorial§f = factorial(n)§Factorielle n! = 1×2×…×n.§Factorial n! = 1×2×…×n.§factorial(5)
nchoosek§c = nchoosek(n, k)§Nombre de façons de choisir k objets parmi n.§Number of ways to choose k items out of n.§nchoosek(5, 2)
perms§P = perms(v)§Toutes les permutations des éléments de v (8 au plus).§All permutations of the elements of v (at most 8).§perms([1 2 3])
primes§p = primes(n)§Liste des nombres premiers jusqu'à n.§List of primes up to n.§primes(30)
isprime§tf = isprime(x)§Indique quels éléments sont premiers.§Tells which elements are prime.§isprime([2 4 7])
factor§f = factor(n)§Décomposition en facteurs premiers.§Prime factorisation.§factor(360)

# trigonometrie§Trigonométrie§Trigonometry
sin,cos,tan§y = {n}(x)§Calcule {n} d'un angle exprimé en radians.§Computes {n} of an angle given in radians.§{n}(pi/4)
sec,csc,cot§y = {n}(x)§Fonction trigonométrique réciproque au sens 1/f (radians) : {n}.§Reciprocal trigonometric function {n} (radians).§{n}(1)
sind,cosd,tand§y = {n}(x)§Même calcul que sans le « d », mais l'angle est en degrés.§Same as without the “d”, but the angle is in degrees.§{n}(30)
asin,acos,atan§a = {n}(x)§Fonction inverse : retrouve l'angle, en radians.§Inverse function: gives back the angle, in radians.§{n}(0.5)
asind,acosd,atand§a = {n}(x)§Fonction inverse qui retourne l'angle en degrés.§Inverse function returning the angle in degrees.§{n}(0.5)
atan2§a = atan2(y, x)§Angle du point (x,y) entre -pi et pi, en tenant compte du quadrant.§Angle of point (x,y) between -pi and pi, quadrant aware.§atan2(1, -1)
sinh,cosh,tanh§y = {n}(x)§Fonction hyperbolique {n}.§Hyperbolic function {n}.§{n}(1)
asinh,acosh,atanh§y = {n}(x)§Fonction hyperbolique inverse {n}.§Inverse hyperbolic function {n}.§{n}(0.5)
deg2rad§r = deg2rad(d)§Convertit des degrés en radians.§Converts degrees to radians.§deg2rad(180)
rad2deg§d = rad2deg(r)§Convertit des radians en degrés.§Converts radians to degrees.§rad2deg(pi)

# complexes§Nombres complexes§Complex numbers
real§a = real(z)§Partie réelle.§Real part.§real(3+4i)
imag§b = imag(z)§Partie imaginaire.§Imaginary part.§imag(3+4i)
conj§w = conj(z)§Conjugué.§Complex conjugate.§conj(3+4i)
angle§t = angle(z)§Argument (angle en radians).§Phase angle in radians.§angle(1+1i)
isreal§tf = isreal(x)§Vrai si aucune partie imaginaire.§True when there is no imaginary part.§isreal([1 2])
i,j§z = a + b*{n}§Unité imaginaire, racine de -1.§Imaginary unit, square root of -1.§(2 + 3*{n})^2

# constantes§Constantes§Constants
pi§pi§Rapport de la circonférence au diamètre.§Ratio of a circle's circumference to its diameter.§2*pi
e§e§Nombre d'Euler 2,718… (ajout de MiniLab ; dans MATLAB écrivez exp(1)).§Euler's number 2.718… (MiniLab addition; in MATLAB write exp(1)).§e
Inf,inf§{n}§Infini, résultat par exemple de 1/0.§Infinity, the result of 1/0 for instance.§1/0
NaN,nan§{n}§« Not a Number » : résultat indéfini comme 0/0.§Not a Number: undefined result such as 0/0.§0/0
eps§eps§Écart entre 1 et le réel suivant : précision de calcul.§Gap between 1 and the next number: machine precision.§eps
realmax,realmin§{n}§Plus grand ou plus petit réel positif représentable.§Largest or smallest positive real number.§{n}
flintmax§flintmax§Plus grand entier exact en double (2^53).§Largest exact integer in double (2^53).§flintmax
true,false§{n} // {n}(m, n)§Valeur logique {n}, seule ou en matrice.§Logical value {n}, alone or as a matrix.§{n}(1, 3)

# creation§Créer des matrices§Creating matrices
zeros§A = zeros(n) // A = zeros(m, n)§Matrice remplie de zéros, pour réserver la place avant une boucle.§Matrix of zeros, to preallocate before a loop.§zeros(2, 3)
ones§A = ones(m, n)§Matrice remplie de uns.§Matrix of ones.§ones(2)
eye§I = eye(n)§Matrice identité.§Identity matrix.§eye(3)
magic§M = magic(n)§Carré magique : lignes, colonnes et diagonales de même somme.§Magic square: rows, columns and diagonals have the same sum.§magic(3)
rand§r = rand(m, n)§Nombres aléatoires uniformes entre 0 et 1.§Uniform random numbers between 0 and 1.§rand(1, 3)
randn§r = randn(m, n)§Nombres aléatoires selon la loi normale centrée réduite.§Standard normal random numbers.§randn(1, 3)
randi§r = randi(max, m, n) // r = randi([a b], m, n)§Entiers aléatoires.§Random integers.§randi([1 6], 1, 5)
randperm§p = randperm(n)§Les entiers 1 à n dans un ordre aléatoire.§Integers 1 to n in random order.§randperm(5)
linspace§v = linspace(a, b, n)§n points régulièrement espacés de a à b ; idéal pour tracer.§n evenly spaced points from a to b; ideal for plotting.§linspace(0, 1, 5)
colon§v = colon(a, b) // a:b // a:pas:b§Suite de nombres.§Sequence of numbers.§1:2:9
meshgrid§[X, Y] = meshgrid(x, y)§Grille de points 2D pour les surfaces et contours.§2-D grid of points for surfaces and contours.§[X, Y] = meshgrid(1:3, 1:2)
repmat§B = repmat(A, m, n)§Répète un tableau en m lignes et n colonnes de blocs.§Repeats an array in m by n blocks.§repmat([1 2], 2, 2)
diag§D = diag(v) // v = diag(A)§Construit une matrice diagonale ou extrait la diagonale.§Builds a diagonal matrix or extracts the diagonal.§diag([1 2 3])
blanks§s = blanks(n)§Chaîne de n espaces.§String of n spaces.§['a' blanks(3) 'b']

# tableaux§Taille et manipulation§Size and manipulation
size§s = size(A) // [m, n] = size(A) // m = size(A, 1)§Dimensions d'un tableau.§Dimensions of an array.§[m, n] = size(magic(4))
length§n = length(A)§Plus grande dimension.§Largest dimension.§length([1 2 3])
numel§n = numel(A)§Nombre total d'éléments.§Total number of elements.§numel(magic(3))
ndims§d = ndims(A)§Nombre de dimensions (2 dans MiniLab).§Number of dimensions (2 in MiniLab).§ndims(1)
reshape§B = reshape(A, m, n)§Change la forme sans changer les éléments (ordre par colonnes).§Changes the shape, keeping the elements (column order).§reshape(1:6, 2, 3)
cat§C = cat(dim, A, B)§Assemble selon la dimension 1 (lignes) ou 2 (colonnes).§Joins along dimension 1 (rows) or 2 (columns).§cat(1, [1 2], [3 4])
horzcat,vertcat§C = {n}(A, B)§Assemble côte à côte (horzcat) ou l'un sous l'autre (vertcat).§Joins side by side (horzcat) or stacked (vertcat).§{n}([1 2], [3 4])
fliplr,flipud§B = {n}(A)§Retourne de gauche à droite (fliplr) ou de haut en bas (flipud).§Flips left-right (fliplr) or up-down (flipud).§{n}(magic(3))
flip§B = flip(A) // B = flip(A, dim)§Inverse l'ordre des éléments.§Reverses the order of the elements.§flip([1 2 3])
rot90§B = rot90(A) // B = rot90(A, k)§Tourne la matrice de k quarts de tour.§Rotates the matrix by k quarter turns.§rot90(magic(3))
circshift§B = circshift(A, k)§Décale circulairement les éléments.§Shifts elements circularly.§circshift([1 2 3 4], 1)
triu,tril§B = {n}(A)§Garde la partie triangulaire supérieure (triu) ou inférieure (tril).§Keeps the upper (triu) or lower (tril) triangle.§{n}(magic(3))
sub2ind§i = sub2ind(size(A), ligne, colonne)§Convertit (ligne, colonne) en indice unique.§Converts (row, column) into a linear index.§sub2ind([3 3], 2, 3)
ind2sub§[r, c] = ind2sub(size(A), i)§Convertit un indice unique en ligne et colonne.§Converts a linear index into row and column.§[r, c] = ind2sub([3 3], 8)

# recherche§Trier, chercher, comparer§Sorting and searching
sort§B = sort(A) // [B, i] = sort(A, 'descend')§Trie par ordre croissant ou décroissant ; i donne les positions d'origine.§Sorts ascending or descending; i gives the original positions.§[B, i] = sort([3 1 2])
sortrows§B = sortrows(A) // B = sortrows(A, colonne) // T2 = sortrows(T, 'Age', 'descend')§Trie les lignes d'une matrice ou d'une table ; colonne négative pour l'ordre décroissant.§Sorts the rows of a matrix or table; negative column for descending order.§sortrows([3 1; 1 2])
unique§u = unique(A) // [u, i, j] = unique(A) // u = unique(A, 'stable') // u = unique(A, 'rows')§Valeurs distinctes, triées ; i et j disent d'où elles viennent (u = A(i), A = u(j)). 'stable' garde l'ordre d'apparition, 'rows' compare des lignes entières.§Distinct values, sorted; i and j tell where they come from (u = A(i), A = u(j)). 'stable' keeps the order of appearance, 'rows' compares whole rows.§unique([3 1 3 2])
find§i = find(x) // i = find(x, n)§Indices des éléments non nuls ou vrais ; s'emploie avec une condition.§Indices of non-zero or true elements; used with a condition.§find([5 0 7] > 1)
ismember§tf = ismember(x, ensemble)§Indique si chaque élément appartient à un ensemble.§Tells whether each element belongs to a set.§ismember(2, [1 2 3])
union,intersect,setdiff,setxor§c = {n}(a, b)§Opération sur les ensembles : {n}.§Set operation: {n}.§{n}([1 2 3], [2 3 4])
any,all§tf = {n}(x)§any : au moins un vrai ; all : tous vrais.§any: at least one true; all: every one true.§{n}([1 0 1])
nnz§n = nnz(x)§Compte les éléments non nuls ou les conditions vraies.§Counts non-zero elements or true conditions.§nnz([1 5 8] > 3)
isequal,isequaln§tf = {n}(a, b)§Vrai si deux valeurs sont identiques (isequaln accepte NaN = NaN).§True if two values are identical (isequaln treats NaN = NaN).§{n}([1 2], [1 2])
issorted§tf = issorted(x)§Vrai si les éléments sont en ordre croissant.§True when elements are in ascending order.§issorted([1 2 5])

# statistiques§Sommes et statistiques§Sums and statistics
sum,prod§s = {n}(x) // s = {n}(x, dim)§Somme (sum) ou produit (prod), par colonne pour une matrice.§Sum or product, column by column for a matrix.§{n}([1 2 3 4])
cumsum,cumprod§s = {n}(x)§Somme ou produit cumulé, terme après terme.§Running sum or product.§{n}([1 2 3 4])
cummax,cummin§m = {n}(x)§Maximum ou minimum rencontré jusqu'à chaque position.§Largest or smallest value met so far.§{n}([3 1 4 2])
max,min§m = {n}(x) // [m, i] = {n}(x) // m = {n}(a, b)§Plus grande ou plus petite valeur, avec sa position.§Largest or smallest value, with its position.§[m, i] = {n}([3 9 2])
mean§m = mean(x)§Moyenne arithmétique.§Arithmetic mean.§mean([10 14 18])
median§m = median(x)§Valeur centrale, peu sensible aux valeurs extrêmes.§Middle value, not very sensitive to outliers.§median([1 2 100])
mode§m = mode(x)§Valeur la plus fréquente.§Most frequent value.§mode([1 2 2 3])
std,var§s = {n}(x)§Écart type (std) ou variance (var) d'un échantillon (division par n-1).§Sample standard deviation (std) or variance (var), divided by n-1.§{n}([2 4 4 4 5 5 7 9])
rms§r = rms(x)§Valeur efficace (racine de la moyenne des carrés).§Root mean square.§rms([3 4])
geomean,harmmean§m = {n}(x)§Moyenne géométrique ou harmonique.§Geometric or harmonic mean.§{n}([1 2 4])
prctile,quantile§p = {n}(x, p)§Centiles (p de 0 à 100) ou quantiles (p de 0 à 1).§Percentiles (p from 0 to 100) or quantiles (p from 0 to 1).§median(1:10)
histc§n = histc(x, bords)§Compte les valeurs dans les intervalles définis par bords.§Counts values in the intervals given by the edges.§histc([1 2 2 5], 1:5)
histcounts§[n, bords] = histcounts(x, k)§Effectifs d'un histogramme sans le tracer.§Histogram counts without drawing.§[n, b] = histcounts([1 2 2 5], 4)
accumarray§A = accumarray(indices, valeurs)§Additionne les valeurs qui partagent le même indice.§Adds up the values sharing the same index.§accumarray([1; 2; 1], [10; 20; 30])
diff§d = diff(x) // d = diff(x, n)§Différences entre éléments successifs ; approche une dérivée.§Differences between successive elements; approximates a derivative.§diff([1 4 9 16])

# algebre§Algèbre linéaire§Linear algebra
det§d = det(A)§Déterminant ; nul si la matrice n'est pas inversible.§Determinant; zero when the matrix is singular.§det([4 1; 2 3])
inv§B = inv(A)§Inverse. Pour résoudre un système, préférez x = A\b.§Inverse. To solve a system prefer x = A\b.§inv([4 1; 2 3])
rank§r = rank(A)§Nombre de lignes indépendantes.§Number of independent rows.§rank(magic(4))
trace§t = trace(A)§Somme de la diagonale.§Sum of the diagonal.§trace(magic(3))
norm,vecnorm§n = {n}(v)§Longueur (norme) d'un vecteur.§Length (norm) of a vector.§{n}([3 4])
dot§s = dot(a, b)§Produit scalaire.§Dot product.§dot([1 2 3], [4 5 6])
cross§c = cross(a, b)§Produit vectoriel de deux vecteurs à 3 composantes.§Cross product of two 3-element vectors.§cross([1 0 0], [0 1 0])
kron§K = kron(A, B)§Produit de Kronecker.§Kronecker product.§kron([1 2], [1; 1])
eig§v = eig(A) // [V, D] = eig(A)§Valeurs propres et vecteurs propres.§Eigenvalues and eigenvectors.§[V, D] = eig([2 0; 0 3])
rref§R = rref(A)§Réduction de Gauss-Jordan, pour résoudre un système à la main.§Gauss-Jordan reduced form, to solve a system step by step.§rref([1 2 5; 3 4 11])
lu§[L, U, P] = lu(A)§Factorisation LU (élimination de Gauss).§LU factorisation (Gaussian elimination).§[L, U] = lu([4 3; 6 3])
qr§[Q, R] = qr(A)§Factorisation QR : Q orthogonale, R triangulaire.§QR factorisation: orthogonal Q, triangular R.§[Q, R] = qr([1 2; 3 4])
chol§R = chol(A)§Factorisation de Cholesky d'une matrice définie positive.§Cholesky factorisation of a positive definite matrix.§chol([4 2; 2 3])
expm§E = expm(A)§Exponentielle de matrice (différente de exp élément par élément).§Matrix exponential (not the element-wise exp).§expm([0 1; 0 0])
pinv§P = pinv(A)§Pseudo-inverse, pour les systèmes rectangulaires.§Pseudo-inverse, for rectangular systems.§pinv([1; 2])
cond§c = cond(A)§Conditionnement : grand = résultats sensibles aux erreurs.§Condition number: large means sensitive results.§cond([1 1; 1 1.001])
null,orth§N = {n}(A)§Base orthonormée du noyau (null) ou de l'image (orth).§Orthonormal basis of the null space (null) or range (orth).§{n}([1 1; 1 1])
issymmetric,isdiag,istriu,istril§tf = {n}(A)§Teste une propriété de la matrice.§Tests a property of the matrix.§{n}(eye(2))

# polynomes§Polynômes et interpolation§Polynomials and interpolation
polyval§y = polyval(p, x)§Évalue le polynôme p (coefficients du plus haut degré au plus bas).§Evaluates polynomial p (coefficients from highest degree).§polyval([1 0 -1], 3)
roots§r = roots(p)§Racines d'un polynôme.§Roots of a polynomial.§roots([1 -3 2])
poly§p = poly(r)§Polynôme ayant les racines données.§Polynomial with the given roots.§poly([1 2])
polyfit§p = polyfit(x, y, n)§Meilleur polynôme de degré n passant près des points (régression).§Best degree-n polynomial through the points (regression).§polyfit([1 2 3], [2 4 6], 1)
polyder§d = polyder(p)§Dérivée d'un polynôme.§Derivative of a polynomial.§polyder([3 2 1])
polyint§q = polyint(p) // q = polyint(p, k)§Primitive d'un polynôme, k étant la constante.§Antiderivative of a polynomial, k being the constant.§polyint([3 2 1])
conv§c = conv(a, b)§Produit de polynômes ou convolution.§Polynomial product or convolution.§conv([1 1], [1 -1])
deconv§[q, r] = deconv(u, v)§Division de polynômes : quotient et reste.§Polynomial division: quotient and remainder.§[q, r] = deconv([1 3 2], [1 1])
filter§y = filter(b, a, x)§Filtre numérique ; exemple : cumul avec a = [1 -1].§Digital filter; for instance a running sum with a = [1 -1].§filter(1, [1 -1], [1 1 1])
interp1§yi = interp1(x, y, xi)§Estime des valeurs entre des points connus (linéaire).§Estimates values between known points (linear).§interp1([1 2 3], [10 20 30], 2.5)

# analyse§Intégrer, optimiser, résoudre§Integration, optimisation, solving
integral§q = integral(f, a, b)§Intégrale d'une fonction entre a et b.§Integral of a function from a to b.§integral(@(x) x.^2, 0, 1)
integral2§q = integral2(f, xa, xb, ya, yb)§Intégrale double sur un rectangle.§Double integral over a rectangle.§integral2(@(x,y) x.*y, 0, 1, 0, 1)
trapz§q = trapz(x, y)§Intégrale de données mesurées (méthode des trapèzes).§Integral of measured data (trapezoidal rule).§trapz([0 1 2], [0 1 4])
cumtrapz§q = cumtrapz(x, y)§Intégrale cumulée des trapèzes.§Running trapezoidal integral.§cumtrapz([0 1 2], [0 1 4])
fzero§x = fzero(f, x0) // x = fzero(f, [a b])§Trouve une valeur où la fonction s'annule.§Finds where a function equals zero.§fzero(@(x) x.^2 - 2, 1)
fminbnd§[x, fx] = fminbnd(f, a, b)§Minimum d'une fonction d'une variable sur un intervalle.§Minimum of a one-variable function on an interval.§x = fminbnd(@(x) (x-2).^2, 0, 5)
fminsearch§[x, fx] = fminsearch(f, x0)§Minimum d'une fonction de plusieurs variables à partir de x0.§Minimum of a multivariable function starting at x0.§x = fminsearch(@(v) sum((v-[1 2]).^2), [0 0])
ode45,ode23§[t, y] = {n}(f, [t0 tf], y0)§Résout une équation différentielle y' = f(t,y).§Solves a differential equation y' = f(t,y).§[t, y] = {n}(@(t,y) -y, [0 1], 1); y(end)

# logique§Tests de type et de valeur§Type and value tests
isempty§tf = isempty(x)§Vrai si le tableau est vide.§True if the array is empty.§isempty([])
isnan,isinf,isfinite§tf = {n}(x)§Teste élément par élément (NaN, infini ou fini).§Element-wise test (NaN, infinite or finite).§{n}([1 NaN Inf])
isnumeric,ischar,islogical,iscell,isstruct§tf = {n}(x)§Teste le type d'une valeur.§Tests the type of a value.§{n}('abc')
isinteger,isfloat,iscellstr,isobject§tf = {n}(x)§Teste le type d'une valeur.§Tests the type of a value.§{n}(int8(1))
isscalar,isvector,isrow,iscolumn,ismatrix§tf = {n}(x)§Teste la forme d'un tableau.§Tests the shape of an array.§{n}([1 2 3])
isa§tf = isa(x, 'classe')§Vrai si x est de la classe donnée ('numeric', 'float', 'integer'…).§True if x belongs to the class ('numeric', 'float', 'integer'…).§isa(1, 'numeric')
class§c = class(x)§Nom du type d'une valeur.§Name of the type of a value.§class(1 == 1)
xor§tf = xor(a, b)§OU exclusif : vrai si un seul des deux est vrai.§Exclusive or: true if exactly one is true.§xor(true, false)

# conversion§Types numériques et conversions§Numeric types and conversions
double,single§y = {n}(x)§Convertit en nombre réel (single est calculé en double dans MiniLab).§Converts to a real number (single is computed as double in MiniLab).§{n}('A')
logical§tf = logical(x)§Convertit en vrai/faux (0 = faux).§Converts to true/false (0 = false).§logical([1 0 2])
int8,int16,int32,int64§y = {n}(x)§Entier signé : arrondit et bloque aux limites du type.§Signed integer: rounds and saturates at the type limits.§{n}(127.6)
uint8,uint16,uint32,uint64§y = {n}(x)§Entier positif : arrondit et bloque à 0 et au maximum.§Unsigned integer: rounds and saturates at 0 and the maximum.§{n}(-5)
intmax,intmin§m = {n}('int32')§Plus grande ou plus petite valeur d'un type entier.§Largest or smallest value of an integer type.§{n}('int8')
dec2bin,dec2hex§s = {n}(n)§Écrit un entier en binaire (dec2bin) ou hexadécimal (dec2hex).§Writes an integer in binary or hexadecimal.§{n}(10)
bin2dec,hex2dec§n = {n}(s)§Lit un nombre écrit en binaire ou en hexadécimal.§Reads a binary or hexadecimal number.§{n}('101')
dec2base,base2dec§r = {n}(x, base)§Conversion avec une base quelconque (2 à 36).§Conversion with any base (2 to 36).§dec2base(10, 3)
num2str§s = num2str(x) // s = num2str(x, precision)§Transforme un nombre en texte, pour l'afficher avec un message.§Turns a number into text, to display it with a message.§['pi = ' num2str(pi, 4)]
int2str§s = int2str(x)§Arrondit puis transforme en texte.§Rounds then turns into text.§int2str(2.7)
mat2str§s = mat2str(A)§Écrit une matrice sous forme de code.§Writes a matrix as code.§mat2str([1 2; 3 4])
str2num,str2double§x = {n}(s)§Lit un nombre contenu dans un texte (str2double est plus sûr).§Reads a number from text (str2double is safer).§{n}('3.5')
char§s = char(codes) // c = char('a', 'bb')§Caractères à partir de codes, ou lignes de texte alignées.§Characters from codes, or padded text lines.§char([72 105])
string§s = string(x)§Convertit en texte (chaîne de caractères dans MiniLab).§Converts to text (a character array in MiniLab).§string(12)

# texte§Texte§Text
sprintf§s = sprintf(format, valeurs)§Construit un texte mis en forme : %d entier, %.2f décimales, %s texte.§Builds formatted text: %d integer, %.2f decimals, %s text.§sprintf('%d points (%.1f %%)', 18, 90)
strcat§s = strcat(a, b)§Colle des textes.§Concatenates texts.§strcat('Mini', 'Lab')
strjoin§s = strjoin(c, separateur)§Assemble les textes d'une cellule.§Joins the texts of a cell array.§strjoin({'a', 'b'}, ', ')
strsplit§c = strsplit(s, separateur)§Découpe un texte.§Splits a text.§strsplit('a,b,c', ',')
strrep§r = strrep(s, ancien, nouveau)§Remplace un morceau de texte.§Replaces part of a text.§strrep('bonjour', 'jour', 'soir')
strfind§i = strfind(s, motif)§Positions d'un motif.§Positions of a pattern.§strfind('banana', 'an')
strtrim,deblank§r = {n}(s)§Supprime les espaces (aux deux bouts, ou à la fin pour deblank).§Removes spaces (both ends, or trailing only for deblank).§['[' {n}('  a  ') ']']
upper,lower§r = {n}(s)§Majuscules ou minuscules.§Upper or lower case.§{n}('MiniLab')
strcmp,strcmpi§tf = {n}(a, b)§Compare deux textes (strcmpi ignore la casse) ; avec une cellule, donne un résultat par élément. N'utilisez pas == pour du texte.§Compares two texts (strcmpi ignores case); with a cell array, gives one result per element. Do not use == for text.§{n}('oui', 'Oui')
strncmp,strncmpi§tf = {n}(a, b, n)§Compare les n premiers caractères.§Compares the first n characters.§{n}('matrice', 'Matlab', 3)
startsWith,endsWith,contains§tf = {n}(s, motif)§Teste le début, la fin ou la présence d'un motif.§Tests the start, the end or the presence of a pattern.§{n}('rapport.m', 'r')
reverse§r = reverse(s)§Renverse un texte.§Reverses a text.§reverse('abc')
erase,count§r = {n}(s, motif)§Supprime (erase) ou compte (count) un motif.§Removes or counts a pattern.§{n}('banana', 'a')
extractBefore,extractAfter§r = {n}(s, motif)§Texte situé avant ou après un motif.§Text before or after a pattern.§{n}('nom=valeur', '=')
isspace,isletter,isdigit§tf = {n}(s)§Teste chaque caractère.§Tests each character.§{n}('a1 b')
isstrprop§tf = isstrprop(s, 'upper')§Teste une propriété de chaque caractère.§Tests a property of each character.§isstrprop('aBc', 'upper')
regexp,regexpi§r = {n}(s, motif, 'match')§Recherche avec une expression régulière (match, tokens, split, start, names).§Regular expression search (match, tokens, split, start, names).§{n}('ab12cd', '\d+', 'match')
regexprep§r = regexprep(s, motif, remplacement)§Remplace avec une expression régulière.§Replaces using a regular expression.§regexprep('a1b2', '\d', '#')
cellstr§c = cellstr(s)§Transforme des lignes de texte en cellule.§Turns text lines into a cell array.§cellstr(char('a', 'bb'))

# cellules§Cellules, structures, fonctions§Cells, structures, functions
cell§c = cell(m, n)§Tableau de cellules vide, pour des valeurs de types différents.§Empty cell array, for values of different types.§c = cell(1, 2)
num2cell,cell2mat§r = {n}(x)§Convertit une matrice en cellules ou inversement.§Converts a matrix to cells or back.§cell2mat(num2cell([1 2]))
struct§s = struct('champ', valeur, ...)§Regroupe des données nommées ; une cellule crée un tableau de structures.§Groups named data; a cell value creates a struct array.§s = struct('nom', 'Ana', 'note', 18)
fieldnames,numfields§r = {n}(s)§Noms des champs, ou leur nombre.§Field names, or how many there are.§{n}(struct('a', 1, 'b', 2))
isfield§tf = isfield(s, 'champ')§Vrai si le champ existe.§True if the field exists.§isfield(struct('a', 1), 'a')
setfield,getfield§r = {n}(s, 'champ', ...)§Écrit ou lit un champ dont le nom est dans un texte.§Writes or reads a field whose name is in a string.§getfield(struct('a', 5), 'a')
rmfield,orderfields§s = {n}(s, ...)§Supprime un champ ou classe les champs par nom.§Removes a field or sorts fields by name.§orderfields(struct('b', 1, 'a', 2))
struct2cell,cell2struct§r = {n}(...)§Passe d'une structure à une cellule et inversement.§Converts between a structure and a cell array.§struct2cell(struct('a', 1))
cellfun,arrayfun§r = {n}(f, x)§Applique une fonction à chaque cellule (cellfun) ou élément (arrayfun).§Applies a function to every cell (cellfun) or element (arrayfun).§arrayfun(@(k) k^2, 1:4)
bsxfun§C = bsxfun(f, A, B)§Applique f en étendant les dimensions égales à 1.§Applies f, expanding singleton dimensions.§bsxfun(@plus, [1; 2], [10 20])
feval§r = feval(f, args)§Appelle une fonction donnée par son nom ou sa référence.§Calls a function given by name or handle.§feval(@max, [1 5 2])
func2str,str2func§r = {n}(x)§Convertit une fonction en texte et inversement.§Converts a function to text and back.§func2str(@(x) x.^2)
deal§[a, b] = deal(x, y)§Distribue plusieurs valeurs en une ligne.§Assigns several values in one line.§[a, b] = deal(1, 2)

# programmation§Programmation§Programming
nargin,nargout§{n}§Dans une fonction : nombre d'entrées reçues ou de sorties demandées.§Inside a function: number of inputs received or outputs requested.§
error§error('message') // error('id:cas', 'valeur %d', v)§Arrête le programme avec un message ; se récupère avec try ... catch.§Stops with a message; can be caught with try ... catch.§try, error('Valeur %d refusee', 3), catch err, disp(err.message), end
warning§warning('message')§Affiche un avertissement sans arrêter.§Shows a warning without stopping.§warning('Valeur limite atteinte')
exist§r = exist('nom')§Indique si un nom est une variable (1), un fichier (2) ou une fonction (5).§Tells whether a name is a variable (1), a file (2) or a function (5).§exist('sin')
isvarname,iskeyword§tf = {n}('nom')§Teste si un texte est un nom de variable valide ou un mot réservé.§Tests for a valid variable name or a reserved word.§{n}('for')
tic,toc§tic; ... toc§Chronomètre un morceau de code.§Times a piece of code.§tic; s = sum(1:1000); toc
pause§pause(secondes)§Attend un moment.§Waits for a moment.§pause(0.5)
input§x = input('message') // s = input('message', 's')§Demande une valeur (ou un texte avec 's').§Asks for a value (or text with 's').§n = input('n = ')
disp§disp(x)§Affiche une valeur sans son nom.§Displays a value without its name.§disp([1 2 3])
display§display(x)§Affiche une valeur avec son nom.§Displays a value with its name.§x = 3; display(x)
fprintf§fprintf(format, valeurs)§Affiche un texte mis en forme ; \n passe à la ligne.§Prints formatted text; \n starts a new line.§fprintf('Total : %.2f\n', 12.5)
format§format long // format short§Choisit le nombre de décimales affichées.§Chooses how many decimals are shown.§format long; pi
more,ver,version,computer§{n}§Informations ou réglages d'environnement (compatibilité).§Environment information or settings (compatibility).§{n}

# opfun§Opérateurs sous forme de fonctions§Operators as functions
plus,minus,times,rdivide,ldivide§c = {n}(a, b)§Forme fonction d'un opérateur élément par élément (+, -, .*, ./, .\) ; utile avec bsxfun ou cellfun.§Function form of an element-wise operator; handy with bsxfun or cellfun.§{n}([2 4], 2)
mtimes§C = mtimes(A, B)§Forme fonction du produit matriciel A*B.§Function form of the matrix product A*B.§mtimes([1 2; 3 4], [1; 1])
mrdivide,mldivide§x = {n}(A, B)§Forme fonction de A/B (mrdivide) et A\B (mldivide).§Function form of A/B and A\B.§{n}([2 1; 0 2], eye(2))
mpower§C = mpower(A, n)§Forme fonction de la puissance matricielle A^n.§Function form of the matrix power A^n.§mpower([2 1; 0 2], 2)
eq,ne,lt,gt,le,ge§tf = {n}(a, b)§Forme fonction d'une comparaison (==, ~=, <, >, <=, >=).§Function form of a comparison.§{n}([1 2 3], 2)
and,or§tf = {n}(a, b)§Forme fonction de & et |.§Function form of & and |.§{n}([1 0], [1 1])
not,uminus§r = {n}(a)§Forme fonction de ~ et du signe moins.§Function form of ~ and unary minus.§{n}([1 0])

# session§Commandes et session§Commands and session
clc§clc§Efface la fenêtre de commande.§Clears the command window.§clc
clear§clear // clear x y§Supprime des variables.§Deletes variables.§x = 1; clear x
who,whos§{n}§Liste les variables (whos détaille taille et type).§Lists variables (whos adds size and type).§x = 1; {n}
help§help nom§Aide rapide dans la fenêtre de commande ; « help » seul liste les catégories.§Quick help in the command window; “help” alone lists categories.§help linspace
doc§doc nom§Ouvre la documentation détaillée.§Opens the detailed documentation.§doc plot
lookfor§lookfor mot§Cherche les fonctions dont la fiche contient un mot.§Searches the help pages for a word.§lookfor racine
edit§edit fichier§Ouvre ou crée un fichier .m dans l'éditeur.§Opens or creates a .m file in the editor.§edit essai
run§run('chemin/script.m')§Exécute un script à partir de son chemin.§Runs a script from its path.§
save,load§{n} fichier // {n} fichier x y§Enregistre ou recharge des variables (.mat).§Saves or reloads variables (.mat).§x = 1; save essai; load essai
cd,pwd§cd dossier // pwd§Change de dossier courant ou l'affiche.§Changes or shows the current folder.§pwd
ls,dir§{n}§Liste le contenu du dossier.§Lists the folder contents.§{n}

# fichiers§Fichiers et dates§Files and dates
readmatrix,csvread§A = {n}('donnees.csv')§Lit un tableau de nombres depuis un fichier CSV.§Reads a numeric table from a CSV file.§
writematrix§writematrix(A, 'donnees.csv')§Écrit une matrice dans un fichier CSV (confirmation avant de remplacer).§Writes a matrix to a CSV file (asks before overwriting).§writematrix(magic(3), 'carre.csv')
csvwrite§csvwrite('donnees.csv', A)§Écrit une matrice dans un fichier CSV.§Writes a matrix to a CSV file.§csvwrite('table.csv', [1 2; 3 4])
isfile,isfolder,isdir§tf = {n}('nom')§Vrai si le fichier ou le dossier existe.§True if the file or folder exists.§{n}('essai')
fullfile§p = fullfile(dossier, nom)§Construit un chemin valable sur tout système.§Builds a path valid on any system.§fullfile('tp1', 'notes.csv')
mkdir§mkdir nom§Crée un dossier.§Creates a folder.§mkdir resultats
now,clock,date,weekday§r = {n}(...)§Date et heure actuelles ; weekday donne le jour (1 = dimanche).§Current date and time; weekday gives the day (1 = Sunday).§date

# graphiques§Graphiques 2D§2-D plots
plot§plot(y) // plot(x, y) // plot(x, y, 'r--o')§Courbe ; le style indique couleur, trait et marqueur.§Line plot; the style gives colour, line and marker.§x = 0:0.1:6; plot(x, sin(x), 'r')
fplot§fplot(f, [a b])§Trace directement une fonction sur un intervalle.§Plots a function over an interval.§fplot(@(x) x.^2, [-2 2])
scatter§scatter(x, y)§Nuage de points.§Scatter plot.§scatter(1:5, [2 4 3 6 5])
bar,barh§{n}(y) // {n}(x, y)§Diagramme en barres verticales (bar) ou horizontales (barh).§Vertical (bar) or horizontal (barh) bar chart.§{n}([3 7 5])
hist,histogram§{n}(x) // {n}(x, nclasses)§Histogramme de la répartition des valeurs.§Histogram of the distribution of values.§{n}(randn(1, 200), 15)
pie§pie(valeurs) // pie(valeurs, noms)§Diagramme circulaire.§Pie chart.§pie([30 70], {'A', 'B'})
area§area(x, y)§Surface colorée sous une courbe.§Shaded area under a curve.§area([1 2 3], [1 3 2])
fill§fill(x, y, 'couleur')§Polygone rempli d'une couleur.§Polygon filled with a colour.§fill([0 1 0.5], [0 0 1], 'r')
stem,stairs§{n}(x, y)§Tracé en bâtons ou en escalier, pour des signaux discrets.§Stem or staircase plot, for discrete signals.§{n}(1:6, [1 3 2 4 3 5])
errorbar§errorbar(x, y, erreur)§Points avec barres d'incertitude.§Points with error bars.§errorbar(1:4, [2 3 5 4], [0.2 0.3 0.2 0.4])
semilogx,semilogy,loglog§{n}(x, y)§Tracé avec un ou deux axes logarithmiques.§Plot with one or two logarithmic axes.§{n}(1:10, (1:10).^3)
imagesc§imagesc(A)§Affiche une matrice sous forme d'image colorée.§Shows a matrix as a coloured image.§imagesc(magic(6)); colorbar

# graphiques3d§Surfaces et 3D§Surfaces and 3-D
surf,mesh§{n}(X, Y, Z)§Surface pleine (surf) ou grillagée (mesh) ; utilisez meshgrid.§Solid (surf) or wireframe (mesh) surface; use meshgrid.§[X, Y] = meshgrid(-2:0.2:2); {n}(X, Y, X.^2 + Y.^2)
contour,contourf§{n}(X, Y, Z, n)§Courbes de niveau, remplies avec contourf.§Contour lines, filled with contourf.§[X, Y] = meshgrid(-2:0.2:2); {n}(X, Y, X.^2 + Y.^2)
plot3,scatter3§{n}(x, y, z)§Courbe ou nuage de points dans l'espace.§Curve or points in space.§t = 0:0.1:10; {n}(cos(t), sin(t), t)
view§view(azimut, elevation) // view(3)§Choisit l'angle de vue d'un graphique 3D.§Chooses the viewing angle of a 3-D plot.§surf(magic(4)); view(45, 30)
colorbar§colorbar§Ajoute l'échelle des couleurs.§Adds the colour scale.§surf(magic(4)); colorbar

# decoration§Habiller un graphique§Decorating a plot
figure§figure // figure(n)§Ouvre ou sélectionne une fenêtre graphique.§Opens or selects a figure.§figure(2); plot(1:3)
close,clf§close all // clf§Ferme les figures, ou efface la figure courante.§Closes figures, or clears the current one.§plot(1:3); {n}
hold§hold on // hold off§Superpose les nouveaux tracés aux anciens.§Keeps old plots when adding new ones.§plot(1:5); hold on; plot(5:-1:1)
subplot§subplot(m, n, p)§Découpe la figure en m×n cases et choisit la case p.§Splits the figure into m×n panels and picks panel p.§subplot(1,2,1); plot(1:3); subplot(1,2,2); bar(1:3)
title,sgtitle§{n}('texte')§Titre du graphique (title) ou de la figure entière (sgtitle).§Title of the plot (title) or the whole figure (sgtitle).§plot(1:3); {n}('Essai')
xlabel,ylabel,zlabel§{n}('texte')§Nom d'un axe.§Axis label.§plot(1:3); {n}('temps (s)')
legend§legend('a', 'b')§Nomme les courbes.§Names the curves.§plot(1:3); hold on; plot(3:-1:1); legend('a', 'b')
grid§grid on // grid off§Affiche le quadrillage.§Shows the grid.§plot(1:3); grid on
axis,xlim,ylim§axis([x1 x2 y1 y2]) // xlim([a b])§Fixe les limites des axes (axis equal pour la même échelle).§Sets axis limits (axis equal for equal scales).§plot(1:10); xlim([0 5])
xticks,yticks§{n}(valeurs)§Choisit les graduations.§Chooses the tick marks.§plot(1:10); {n}([1 5 10])
xline,yline§{n}(valeur)§Ajoute une ligne de repère.§Adds a reference line.§plot(1:5); {n}(3)
text§text(x, y, 'texte')§Écrit une annotation sur le graphique.§Writes a note on the plot.§plot(1:5); text(2, 4, 'ici')
"""

# Mots-clés et opérateurs : « help for », « help + »
LANGUAGE = r"""
if,elseif,else§if condition ... elseif ... else ... end§Exécute des instructions seulement si une condition est vraie.§Runs statements only when a condition is true.§x = 3; if x > 2, disp('grand'), else, disp('petit'), end
for,parfor§for k = 1:n ... end§Répète pour chaque valeur d'une suite (parfor est exécuté comme for).§Repeats for each value of a sequence (parfor runs like for).§for k = 1:3, disp(k), end
while§while condition ... end§Répète tant que la condition est vraie.§Repeats while the condition is true.§n = 1; while n < 10, n = n*2; end; n
switch,case,otherwise§switch x, case v ... otherwise ... end§Choisit un bloc selon la valeur.§Picks a block according to a value.§switch 2, case 1, disp('un'), case {2,3}, disp('deux ou trois'), end
break,continue,return§break // continue // return§Quitte la boucle, passe au tour suivant, ou sort de la fonction.§Leaves the loop, skips to the next pass, or leaves the function.§for k = 1:5, if k == 3, break, end, disp(k), end
function§function [s1, s2] = nom(e1, e2) ... end§Définit une fonction, dans un fichier nom.m.§Defines a function, in a file name.m.§
try,catch§try ... catch err ... end§Récupère une erreur sans arrêter le programme.§Handles an error without stopping the program.§try, x = [1 2]; x(5), catch err, disp(err.message), end
global,persistent§global x y // persistent n§global partage une variable entre la session et des fonctions ; persistent garde une valeur entre deux appels d'une fonction.§global shares a variable between the session and functions; persistent keeps a value between calls of a function.§global G; G = 9.81
end§end§Termine un bloc ; dans un indice, désigne le dernier élément.§Closes a block; inside an index, means the last element.§x = 1:5; x(end)
+,-§a + b // a - b§Addition et soustraction.§Addition and subtraction.§[1 2] + 10
*,.*§A * B // a .* b§* produit matriciel ; .* produit élément par élément.§* is the matrix product; .* is element-wise.§[1 2; 3 4] .* [2 2; 2 2]
/,./,\,.\§a ./ b // x = A\b§Division élément par élément ; A\b résout le système A x = b.§Element-wise division; A\b solves the system A x = b.§[4 1; 2 3] \ [1; 2]
^,.^§A ^ n // a .^ n§Puissance matricielle ou élément par élément.§Matrix or element-wise power.§[1 2 3] .^ 2
==,~=,<,>,<=,>=§a == b // a ~= b§Comparaisons : résultat vrai (1) ou faux (0).§Comparisons: the result is true (1) or false (0).§[1 2 3] >= 2
&,|,~,&&,||§a & b // a | b // ~a§ET, OU, NON ; && et || pour une condition unique.§AND, OR, NOT; && and || for a single condition.§~[1 0]
:§a:b // a:p:b // A(:,1)§Crée une suite, ou prend toute une dimension.§Builds a sequence, or takes a whole dimension.§A = magic(3); A(:,2)
',.'§A' // A.'§Transposée (conjuguée avec ').§Transpose (conjugate with ').§[1 2 3]'
%,%%§% commentaire // %% section§Commentaire ; %% délimite une section exécutable.§Comment; %% starts a runnable section.§x = 1 % note
;§x = 3;§Le point-virgule cache l'affichage du résultat.§A semicolon hides the result.§x = 3;
@§f = @(x) x.^2 // @sin§Référence de fonction ou fonction anonyme.§Function handle or anonymous function.§f = @(x) x.^2; f(3)
varargin,varargout§function r = f(varargin) // function varargout = f(...)§Entrées et sorties en nombre variable dans une fonction.§Variable number of inputs and outputs in a function.§function r = n(varargin), r = numel(varargin); end; n(1, 2, 3)
"""


def _parse():
    functions, categories, language = {}, [], {}
    category = None
    from .fiches_plus import EXTRA
    from .fiches_compat import EXTRA as COMPAT
    from .fiches_temps import EXTRA as TEMPS
    from .fiches_donnees import EXTRA as DONNEES
    for line in (DATA + EXTRA + COMPAT + TEMPS + DONNEES).split("\n"):
        if line.startswith("# "):
            if "§" in line:
                category, fr, en = line[2:].split("§")
                if category not in [c[0] for c in categories]:
                    categories.append((category, fr, en))
            else:
                category = line[2:].strip()
        elif line.strip():
            names, syntax, fr, en, example = line.split("§")
            for name in names.split(","):
                functions[name] = {"cat": category, "syntax": [s.replace("{n}", name) for s in syntax.split(" // ")],
                                   "fr": fr.replace("{n}", name), "en": en.replace("{n}", name),
                                   "example": example.replace("{n}", name),
                                   "see": [other for other in names.split(",") if other != name]}
    for line in LANGUAGE.split("\n"):
        if line.strip():
            names, syntax, fr, en, example = line.split("§")
            entry = {"syntax": syntax.split(" // "), "fr": fr, "en": en, "example": example}
            for name in (names.split(",") if names != "," else [names]):
                language[name] = entry
    from .fiches_plus import DETAILS
    for line in DETAILS.split("\n"):
        if not line.strip():
            continue
        names, i_fr, i_en, o_fr, o_en, e_fr, e_en, more = line.split("§")
        for name in names.split(","):
            if name in functions:
                functions[name].update({"inputs": [i_fr, i_en], "outputs": [o_fr, o_en], "pitfalls": [e_fr, e_en],
                                        "examples": [functions[name]["example"]] * bool(functions[name]["example"]) +
                                                    [x.replace("{n}", name) for x in more.split("@@") if x and x.replace("{n}", name) != functions[name]["example"]]})
    from .guides import GUIDES
    for name, guide in GUIDES.items():
        for target in (name.split(",") if "," in name else [name]):
            if target in functions:
                functions[target]["guide"] = guide
                extra = [c for c, _, _ in guide.get("pas", []) if c not in functions[target].get("examples", [])]
                functions[target]["guide_codes"] = extra
    # explications détaillées des fonctions courantes qui n'avaient qu'une phrase
    from .explications import EXPLICATIONS
    for name, more in EXPLICATIONS.items():
        fiche = functions.get(name)
        if fiche is None:
            continue
        fiche["see"] = list(dict.fromkeys(more["see"] + fiche["see"]))
        if more["but"] and not fiche.get("guide"):
            fiche["guide"] = {k: more[k] for k in ("but", "formes", "pas", "erreurs")}
            fiche["guide_codes"] = [c for c, _, _ in more["pas"] if c not in fiche.get("examples", [])]
    # à défaut : les fonctions rangées juste à côté dans le même thème
    by_category = {}
    for name, fiche in functions.items():
        by_category.setdefault(fiche["cat"], []).append(name)
    for names in by_category.values():
        for i, name in enumerate(names):
            if not functions[name]["see"]:
                functions[name]["see"] = [o for o in names[max(0, i - 3):i + 4] if o != name]
    from .guides_langage import GUIDES_LANGAGE
    for name, guide in GUIDES_LANGAGE.items():
        for target in name.split(","):
            if target in language:
                language[target]["guide"] = guide
                language[target]["guide_codes"] = [c for c, _, _ in guide["pas"]]
    return functions, categories, language


FUNCTIONS, CATEGORIES, LANGUAGE_HELP = _parse()
