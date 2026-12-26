"""Fiches des fonctions de compatibilité (1.3.4), même format que fiches.py. Textes originaux."""

EXTRA = r"""
# trigonometrie
sec§y = sec(x)§Sécante : 1/cos(x), x en radians.§Secant: 1/cos(x), x in radians.§sec(0)
csc§y = csc(x)§Cosécante : 1/sin(x).§Cosecant: 1/sin(x).§csc(pi/2)
cot§y = cot(x)§Cotangente : 1/tan(x).§Cotangent: 1/tan(x).§cot(pi/4)
asec§y = asec(x)§Angle dont la sécante vaut x.§Angle whose secant is x.§asec(2)
acsc§y = acsc(x)§Angle dont la cosécante vaut x.§Angle whose cosecant is x.§acsc(2)
acot§y = acot(x)§Angle dont la cotangente vaut x.§Angle whose cotangent is x.§acot(1)
sech§y = sech(x)§Sécante hyperbolique.§Hyperbolic secant.§sech(0)
csch§y = csch(x)§Cosécante hyperbolique.§Hyperbolic cosecant.§csch(1)
coth§y = coth(x)§Cotangente hyperbolique.§Hyperbolic cotangent.§coth(1)
asech§y = asech(x)§Inverse de sech.§Inverse of sech.§asech(0.5)
acsch§y = acsch(x)§Inverse de csch.§Inverse of csch.§acsch(1)
acoth§y = acoth(x)§Inverse de coth.§Inverse of coth.§acoth(2)
secd§y = secd(x)§Sécante d'un angle en degrés.§Secant of an angle in degrees.§secd(60)
cscd§y = cscd(x)§Cosécante d'un angle en degrés.§Cosecant of an angle in degrees.§cscd(30)
cotd§y = cotd(x)§Cotangente d'un angle en degrés.§Cotangent of an angle in degrees.§cotd(45)
atan2d§a = atan2d(y, x)§Angle en degrés du point (x, y), entre -180 et 180.§Angle in degrees of the point (x, y), from -180 to 180.§atan2d(1, 1)
sinpi,cospi§y = {n}(x)§Calcule la fonction de pi*x, exacte aux multiples entiers et demi-entiers.§Computes the function of pi*x, exact at integer and half-integer multiples.§{n}([0 0.5 1])
cart2sph§[azimut, elevation, r] = cart2sph(x, y, z)§Coordonnées cartésiennes vers sphériques (angles en radians).§Cartesian to spherical coordinates (angles in radians).§[a, e, r] = cart2sph(1, 1, 0)
sph2cart§[x, y, z] = sph2cart(azimut, elevation, r)§Coordonnées sphériques vers cartésiennes.§Spherical to Cartesian coordinates.§[x, y, z] = sph2cart(0, 0, 2)
wrapToPi,wrapTo2Pi§b = {n}(angle)§Ramène un angle en radians dans un seul tour.§Brings an angle in radians back into a single turn.§{n}(4)
wrapTo180,wrapTo360§b = {n}(angle)§Ramène un angle en degrés dans un seul tour.§Brings an angle in degrees back into a single turn.§{n}(-190)

# elementaire
pow2§y = pow2(x)§Deux à la puissance x.§Two to the power x.§pow2([1 2 3])
gammaln§y = gammaln(x)§Logarithme de la fonction gamma, sans dépassement pour les grands x.§Logarithm of the gamma function, without overflow for large x.§gammaln(100)
gammainc§y = gammainc(x, a)§Fonction gamma incomplète régularisée.§Regularized incomplete gamma function.§gammainc(1, 2)
beta,betaln§y = {n}(z, w)§Fonction bêta (ou son logarithme).§Beta function (or its logarithm).§{n}(2, 3)
betainc§y = betainc(x, a, b)§Fonction bêta incomplète régularisée.§Regularized incomplete beta function.§betainc(0.5, 2, 3)
erfinv,erfcinv§x = {n}(y)§Fonction inverse de erf ou erfc.§Inverse of erf or erfc.§{n}(0.5)
besselj,bessely,besseli,besselk§y = {n}(nu, x)§Fonction de Bessel d'ordre nu.§Bessel function of order nu.§{n}(0, 1)
psi§y = psi(x)§Fonction digamma.§Digamma function.§psi(1)
expint§y = expint(x)§Intégrale exponentielle, pour x réel positif.§Exponential integral, for real positive x.§expint(1)
ellipke§[K, E] = ellipke(m)§Intégrales elliptiques complètes de paramètre m entre 0 et 1.§Complete elliptic integrals with parameter m between 0 and 1.§[K, E] = ellipke(0.5)

# tableaux
columns§n = columns(A)§Nombre de colonnes.§Number of columns.§columns([1 2 3; 4 5 6])
bandwidth§[bas, haut] = bandwidth(A)§Largeur de bande sous et au-dessus de la diagonale.§Bandwidth below and above the diagonal.§[b, h] = bandwidth([1 2; 0 3])
isbanded§tf = isbanded(A, bas, haut)§Vrai si les valeurs non nulles restent dans la bande donnée.§True if nonzeros stay within the given band.§isbanded(eye(3), 0, 0)
ishermitian§tf = ishermitian(A)§Vrai si A égale sa transposée conjuguée.§True if A equals its conjugate transpose.§ishermitian([1 2; 2 1])
issortedrows§tf = issortedrows(A)§Vrai si les lignes sont triées.§True if the rows are sorted.§issortedrows([1 2; 1 3])
mat2cell§C = mat2cell(A, lignes, colonnes)§Découpe une matrice en blocs rangés dans des cellules.§Splits a matrix into blocks stored in cells.§C = mat2cell(magic(4), [2 2], 4)

# creation
blkdiag§M = blkdiag(A, B, ...)§Matrice diagonale par blocs.§Block diagonal matrix.§blkdiag([1 2], 5)
circulant§C = circulant(v)§Matrice circulante construite à partir d'un vecteur.§Circulant matrix built from a vector.§circulant([1 2 3])
pascal§P = pascal(n)§Matrice de Pascal d'ordre n.§Pascal matrix of order n.§pascal(4)
hankel§H = hankel(c) // hankel(c, r)§Matrice de Hankel : constante sur les antidiagonales.§Hankel matrix: constant along anti-diagonals.§hankel([1 2 3])
compan§A = compan(p)§Matrice compagnon : ses valeurs propres sont les racines de p.§Companion matrix: its eigenvalues are the roots of p.§compan([1 -3 2])
hadamard§H = hadamard(n)§Matrice de Hadamard ; n doit être une puissance de 2.§Hadamard matrix; n must be a power of 2.§hadamard(4)
invhilb§H = invhilb(n)§Inverse exacte de la matrice de Hilbert.§Exact inverse of the Hilbert matrix.§invhilb(3)

# algebre
normest§n = normest(A)§Norme 2 d'une matrice.§2-norm of a matrix.§normest([1 0; 0 3])
condest§c = condest(A)§Conditionnement en norme 1 d'une matrice carrée.§1-norm condition number of a square matrix.§condest([1 0; 0 2])
lsqminnorm§x = lsqminnorm(A, b)§Solution de norme minimale au sens des moindres carrés.§Minimum-norm least-squares solution.§lsqminnorm([1 1], 2)
lsqnonneg§[x, r] = lsqnonneg(C, d)§Moindres carrés avec solution positive ou nulle.§Least squares with a nonnegative solution.§x = lsqnonneg([1 0; 0 1], [3; -1])
ldl§[L, D] = ldl(A)§Factorisation L*D*L' d'une matrice symétrique.§L*D*L' factorization of a symmetric matrix.§[L, D] = ldl([4 2; 2 3])
schur§T = schur(A) // [U, T] = schur(A)§Décomposition de Schur.§Schur decomposition.§T = schur([2 1; 1 2])
hess§H = hess(A) // [P, H] = hess(A)§Forme de Hessenberg.§Hessenberg form.§H = hess([4 1 2; 1 3 0; 2 0 5])

polyarea§aire = polyarea(x, y)§Aire d'un polygone donné par les coordonnées de ses sommets.§Area of a polygon given the coordinates of its vertices.§polyarea([0 4 4 0], [0 0 3 3])
peaks§Z = peaks(n)§Surface d'essai à plusieurs sommets ; sans sortie, elle est dessinée.§Test surface with several peaks; without outputs, it is drawn.§Z = peaks(5);
sphere§[X, Y, Z] = sphere(n)§Points d'une sphère de rayon 1 ; sans sortie, elle est dessinée.§Points of a unit sphere; without outputs, it is drawn.§[X, Y, Z] = sphere(8); size(X)
cylinder§[X, Y, Z] = cylinder(r, n)§Surface de révolution de profil r ; sans sortie, elle est dessinée.§Surface of revolution with profile r; without outputs, it is drawn.§[X, Y, Z] = cylinder([1 2], 8); size(Z)
ellipsoid§[X, Y, Z] = ellipsoid(xc, yc, zc, rx, ry, rz, n)§Points d'un ellipsoïde de centre et de rayons donnés.§Points of an ellipsoid with given centre and radii.§[X, Y, Z] = ellipsoid(0, 0, 0, 1, 2, 3, 8); max(Z(:))

# polynomes
polyvalm§Y = polyvalm(p, A)§Évalue un polynôme avec une matrice carrée.§Evaluates a polynomial with a square matrix.§polyvalm([1 0 1], [1 1; 0 1])

# analyse
conv2§C = conv2(A, B) // conv2(A, B, 'same')§Convolution à deux dimensions.§Two-dimensional convolution.§conv2([1 2; 3 4], [1 1], 'same')
filter2§Y = filter2(H, X)§Filtrage à deux dimensions (corrélation).§Two-dimensional filtering (correlation).§filter2([1 1], [1 2 3])
fft2,ifft2§Y = {n}(X)§Transformée de Fourier à deux dimensions, ou son inverse.§Two-dimensional Fourier transform, or its inverse.§{n}([1 1; 1 1])
fftshift,ifftshift§Y = {n}(X)§Recentre la fréquence nulle d'un spectre, ou annule ce recentrage.§Centres the zero frequency of a spectrum, or undoes it.§{n}(1:5)

# statistiques
movmedian,movsum,movmax,movmin,movprod,movstd,movvar,movmad§y = {n}(x, fenetre)§Calcul glissant sur une fenêtre de valeurs voisines ; [avant après] est aussi accepté.§Moving computation over a window of neighbours; [before after] also works.§{n}([1 5 2 8 3], 3)
meansq§m = meansq(x)§Moyenne des carrés.§Mean of the squares.§meansq([1 2 3])
mad§m = mad(x) // mad(x, 1)§Écart absolu moyen (ou médian avec 1).§Mean absolute deviation (median with 1).§mad([1 2 3 10])
trimmean§m = trimmean(x, pourcent)§Moyenne après retrait des valeurs extrêmes des deux côtés.§Mean after removing extreme values on both sides.§trimmean([1 2 3 100], 50)
detrend§y = detrend(x) // detrend(x, 'constant')§Retire la tendance (droite, ou moyenne avec 'constant').§Removes the trend (line, or mean with 'constant').§detrend([1 2 3 10])
fillmissing§y = fillmissing(x, methode)§Remplace les NaN : 'linear', 'previous', 'next', 'nearest' ou 'constant', v.§Replaces NaN: 'linear', 'previous', 'next', 'nearest' or 'constant', v.§fillmissing([1 NaN 3], 'linear')
isoutlier§tf = isoutlier(x) // isoutlier(x, 'quartiles')§Repère les valeurs aberrantes (méthodes median, mean, quartiles).§Flags outliers (median, mean or quartiles).§isoutlier([1 2 3 100])
rmoutliers§y = rmoutliers(x)§Retire les valeurs aberrantes.§Removes outliers.§rmoutliers([1 2 3 100])
filloutliers§y = filloutliers(x, methode)§Remplace les valeurs aberrantes ('linear', 'previous', 'center', 'clip' ou un nombre).§Replaces outliers ('linear', 'previous', 'center', 'clip' or a number).§filloutliers([1 2 3 100 5], 'linear')
smoothdata§y = smoothdata(x, 'movmean', fenetre)§Lisse des données ; la fenêtre est à donner.§Smooths data; the window must be given.§smoothdata([1 5 2 8 3], 'movmean', 3)
standardizeMissing§y = standardizeMissing(x, code)§Transforme un code de valeur absente (ex. -99) en NaN.§Turns a missing-value code (e.g. -99) into NaN.§standardizeMissing([1 -99 3], -99)
anymissing§tf = anymissing(x)§Vrai s'il manque au moins une valeur.§True if at least one value is missing.§anymissing([1 NaN])
findgroups§[g, noms] = findgroups(x)§Numérote les groupes de valeurs identiques.§Numbers groups of identical values.§[g, id] = findgroups([5 7 5])
splitapply§y = splitapply(@f, x, g)§Applique une fonction à chaque groupe.§Applies a function to each group.§splitapply(@sum, [1 2 3], [1 2 1])
tabulate§tabulate(x)§Tableau des valeurs, effectifs et pourcentages.§Table of values, counts and percentages.§tabulate([1 1 2 3 3 3])
normfit§[mu, s] = normfit(x)§Moyenne et écart type estimés.§Estimated mean and standard deviation.§[mu, s] = normfit([2 4 6 8])
xcorr§[r, decalages] = xcorr(x, y)§Corrélation croisée de deux signaux.§Cross-correlation of two signals.§xcorr([1 2 3])
randsample,datasample§y = {n}(donnees, k)§Tire k éléments au hasard.§Draws k elements at random.§rng(1); {n}([10 20 30 40], 2)
normrnd,unifrnd§r = {n}(a, b, lignes, colonnes)§Nombres aléatoires : loi normale (moyenne, écart type) ou uniforme (bornes). Suite différente de Matlab.§Random numbers: normal (mean, deviation) or uniform (bounds). The sequence differs from Matlab.§rng(1); r = {n}(0, 1, 1, 3)
exprnd,poissrnd§r = {n}(moyenne, lignes, colonnes)§Nombres aléatoires de loi exponentielle ou de Poisson.§Exponential or Poisson random numbers.§rng(1); r = {n}(3, 1, 3)
binornd§r = binornd(n, p, lignes, colonnes)§Nombres aléatoires de loi binomiale.§Binomial random numbers.§rng(1); r = binornd(10, 0.5, 1, 3)
exppdf,expcdf§y = {n}(x, moyenne)§Loi exponentielle : densité ou probabilité cumulée.§Exponential law: density or cumulative probability.§{n}(1, 2)
unifpdf,unifcdf§y = {n}(x, a, b)§Loi uniforme sur [a, b] : densité ou probabilité cumulée.§Uniform law on [a, b]: density or cumulative probability.§{n}(2, 0, 4)
poisspdf§y = poisspdf(k, lambda)§Probabilité d'exactement k événements (loi de Poisson).§Probability of exactly k events (Poisson law).§poisspdf(2, 3)
binocdf§p = binocdf(k, n, prob)§Probabilité d'au plus k succès en n essais.§Probability of at most k successes in n trials.§binocdf(2, 4, 0.5)
binoinv§k = binoinv(p, n, prob)§Plus petit nombre de succès dont la probabilité cumulée atteint p.§Smallest number of successes whose cumulative probability reaches p.§binoinv(0.5, 10, 0.5)
tpdf,tcdf§y = {n}(t, ddl)§Loi de Student : densité ou probabilité cumulée.§Student law: density or cumulative probability.§{n}(1, 10)
chi2pdf,chi2inv§y = {n}(x, ddl)§Loi du khi-deux : densité, ou valeur pour une probabilité donnée.§Chi-square law: density, or value for a given probability.§{n}(0.95, 2)
fpdf,fcdf,finv§y = {n}(x, ddl1, ddl2)§Loi de Fisher : densité, probabilité cumulée ou inverse.§F law: density, cumulative probability or inverse.§{n}(0.5, 3, 10)
geopdf§y = geopdf(k, p)§Loi géométrique : k échecs avant le premier succès.§Geometric law: k failures before the first success.§geopdf(2, 0.3)
lognpdf,logncdf§y = {n}(x, mu, sigma)§Loi log-normale.§Log-normal law.§{n}(1, 0, 1)
gampdf,betapdf§y = {n}(x, a, b)§Densité de la loi gamma ou bêta.§Gamma or beta density.§{n}(0.5, 2, 3)

# texte
replace§t = replace(s, ancien, nouveau)§Remplace un ou plusieurs textes, dans un texte ou des cellules.§Replaces one or several texts, in a text or cells.§replace('bonjour', 'o', '0')
join§s = join(cellules, separateur)§Assemble des textes avec un séparateur.§Joins texts with a separator.§join({'a', 'b', 'c'}, '-')
split§c = split(s) // split(s, separateur)§Découpe un texte en une colonne de cellules.§Splits a text into a column of cells.§split('a,b,c', ',')
splitlines§c = splitlines(s)§Découpe un texte ligne par ligne.§Splits a text into lines.§splitlines(sprintf('a\nb'))
compose§c = compose(format, A)§Applique un format à chaque ligne de A.§Applies a format to each row of A.§compose('n=%d', [1; 2])
pad§t = pad(s, largeur, cote, caractere)§Complète un texte jusqu'à une largeur ('left', 'right', 'both').§Pads a text to a width ('left', 'right', 'both').§['[' pad('ab', 5, 'left') ']']
strjust§t = strjust(s, cote)§Aligne un texte à 'left', 'right' ou 'center'.§Justifies text 'left', 'right' or 'center'.§['[' strjust('ab  ', 'right') ']']
extractBetween§t = extractBetween(s, debut, fin)§Texte compris entre deux marqueurs ou positions.§Text between two markers or positions.§extractBetween('x[ab]y', '[', ']')
eraseBetween§t = eraseBetween(s, debut, fin)§Efface le texte entre deux marqueurs.§Erases the text between two markers.§eraseBetween('x[ab]y', '[', ']')
replaceBetween§t = replaceBetween(s, debut, fin, nouveau)§Remplace le texte entre deux marqueurs.§Replaces the text between two markers.§replaceBetween('x[ab]y', '[', ']', 'z')
insertAfter,insertBefore§t = {n}(s, repere, ajout)§Insère du texte après ou avant un repère ou une position.§Inserts text after or before a marker or position.§{n}('abc', 'b', '-')
regexptranslate§p = regexptranslate('escape', s)§Prépare un texte pour l'utiliser dans une expression régulière.§Prepares a text for use in a regular expression.§regexptranslate('escape', 'a.b')

# erreurs
mustBeNumeric,mustBePositive,mustBeNonnegative,mustBeInteger,mustBeFinite,mustBeReal,mustBeNonempty,mustBeVector§{n}(x)§Arrête le programme avec un message si la valeur ne respecte pas la condition.§Stops the program with a message if the value breaks the condition.§{n}(1); disp('ok')
mustBeText§mustBeText(s)§Vérifie que la valeur est un texte.§Checks that the value is text.§mustBeText('a'); disp('ok')
mustBeMember§mustBeMember(x, choix)§Vérifie que la valeur fait partie des choix.§Checks that the value is one of the choices.§mustBeMember(2, [1 2 3]); disp('ok')

# session
ispc,isunix,ismac§tf = {n}()§Indique le système sur lequel tourne le programme.§Tells which system the program runs on.§{n}
isdeployed§tf = isdeployed()§Toujours faux dans MiniLab (programme non compilé).§Always false in MiniLab (program not compiled).§isdeployed
namelengthmax§n = namelengthmax()§Longueur maximale d'un nom.§Maximum length of a name.§namelengthmax

# fichiers
tempdir,tempname§d = {n}()§Dossier temporaire du système, ou nom de fichier temporaire libre.§System temporary folder, or an unused temporary file name.§t = {n};
jsonencode§texte = jsonencode(valeur)§Convertit une structure ou un tableau en texte JSON.§Converts a struct or array to JSON text.§jsonencode(struct('a', 1, 'b', 'x'))
jsondecode§valeur = jsondecode(texte)§Lit un texte JSON.§Reads JSON text.§s = jsondecode('{"a":[1,2]}')
writelines§writelines(cellules, fichier)§Écrit une ligne de texte par cellule.§Writes one line of text per cell.§writelines({'a', 'b'}, 't.txt')
readlines§c = readlines(fichier)§Lit un fichier texte, une cellule par ligne.§Reads a text file, one cell per line.§writelines({'a', 'b'}, 't.txt'); c = readlines('t.txt')
zip§zip(archive, fichiers)§Crée une archive .zip.§Creates a .zip archive.§writelines({'a'}, 't.txt'); zip('z', 't.txt')
unzip§unzip(archive, dossier)§Extrait une archive .zip ; les fichiers qui sortiraient du dossier sont refusés.§Extracts a .zip archive; files that would leave the folder are refused.§writelines({'a'}, 't.txt'); zip('z', 't.txt'); delete('t.txt'); unzip('z.zip')

# trigonometrie
acotd,acscd,asecd§a = {n}(x)§Arc réciproque, résultat en degrés.§Inverse function, result in degrees.§{n}(2)
# elementaire
erfcx,erfi,dawson§y = {n}(x)§Fonction spéciale liée à la fonction d'erreur.§Special function related to the error function.§{n}(0.5)
sinint,cosint§y = {n}(x)§Sinus ou cosinus intégral.§Sine or cosine integral.§{n}(1)
betaincinv§x = betaincinv(y, a, b)§Inverse de la fonction bêta incomplète.§Inverse of the incomplete beta function.§betaincinv(0.3, 2, 3)
gammaincinv§x = gammaincinv(y, a)§Inverse de la fonction gamma incomplète.§Inverse of the incomplete gamma function.§gammaincinv(0.4, 2)
airy§w = airy(x) // airy(k, x)§Fonctions d'Airy et leurs dérivées.§Airy functions and their derivatives.§airy(1)
legendre§P = legendre(n, x)§Fonctions de Legendre associées, un ordre par ligne.§Associated Legendre functions, one order per row.§legendre(2, [0 0.5])
rats§s = rats(x)§Écrit un nombre sous forme de fraction approchée.§Writes a number as an approximate fraction.§rats(0.75)
# creation
sparse§S = sparse(i, j, v, m, n) // sparse(A)§Construit une matrice à partir d'indices et de valeurs. MiniLab la garde en entier en mémoire.§Builds a matrix from indices and values. MiniLab keeps it fully in memory.§sparse([1 2], [1 2], [7 8], 3, 3)
full,issparse§{n}(S)§full rend la matrice complète ; issparse répond toujours faux dans MiniLab.§full returns the full matrix; issparse is always false in MiniLab.§{n}(speye(2))
spalloc§S = spalloc(m, n, nz)§Matrice de zéros m sur n.§m by n matrix of zeros.§spalloc(2, 3, 4)
spconvert§S = spconvert(T)§Matrice à partir de lignes [i j valeur].§Matrix from [i j value] rows.§spconvert([1 1 5; 2 3 6])
speye§I = speye(m, n)§Matrice identité.§Identity matrix.§speye(3)
spones§R = spones(S)§Remplace les valeurs non nulles par 1.§Replaces nonzero values with 1.§spones([0 3; 2 0])
spdiags§A = spdiags(B, d, m, n) // [B, d] = spdiags(A)§Construit ou extrait des diagonales.§Builds or extracts diagonals.§spdiags([1 2 3]', 0, 3, 3)
sprand,sprandn§S = {n}(m, n, densite)§Matrice aléatoire avec une part donnée de valeurs non nulles.§Random matrix with a given share of nonzeros.§{n}(3, 3, 0.4)
complex§z = complex(a, b)§Nombre complexe a + bi.§Complex number a + bi.§complex([1 2], [3 4])
# algebre
pcg§x = pcg(A, b, tol, maxit)§Gradient conjugué pour un système symétrique défini positif.§Conjugate gradient for a symmetric positive definite system.§pcg([4 1; 1 3], [1; 2])
gmres,bicg,bicgstab,cgs,qmr§x = {n}(A, b)§Résout A*x = b par itérations (MiniLab utilise GMRES).§Solves A*x = b iteratively (MiniLab uses GMRES).§{n}([4 1; 2 3], [1; 2])
eigs§d = eigs(A, k) // [V, D] = eigs(A, k)§Les k plus grandes valeurs propres en module.§The k largest eigenvalues in magnitude.§eigs([2 0 0; 0 5 0; 0 0 1], 2)
svds§s = svds(A, k)§Les k plus grandes valeurs singulières.§The k largest singular values.§svds([3 0; 0 4], 1)
sylvester§X = sylvester(A, B, C)§Résout A*X + X*B = C.§Solves A*X + X*B = C.§sylvester([1 0; 0 2], [3 0; 0 4], [1 1; 1 1])
lscov§x = lscov(A, b, poids)§Moindres carrés pondérés.§Weighted least squares.§lscov([1 1; 1 2; 1 3], [1; 2; 2])
subspace§t = subspace(A, B)§Angle entre deux sous-espaces.§Angle between two subspaces.§subspace([1; 0], [1; 1])
isdefinite§isdefinite(A)§Vrai si A est symétrique définie positive.§True if A is symmetric positive definite.§isdefinite([2 1; 1 2])
# tableaux
transpose,ctranspose,uplus§B = {n}(A)§Écriture fonction des opérateurs .' , ' et +.§Function form of the .' , ' and + operators.§{n}([1 2; 3 4])
convn§C = convn(A, B, forme)§Convolution à une ou deux dimensions.§One or two dimensional convolution.§convn([1 2; 3 4], [1 1])
# complexes
cplxpair§y = cplxpair(x)§Range les paires conjuguées puis les réels.§Sorts conjugate pairs, then reals.§cplxpair([3 1-2i 1+2i])
# analyse
fftn,ifftn§Y = {n}(X)§Transformée de Fourier (ou inverse) sur toutes les dimensions.§Fourier transform (or inverse) along all dimensions.§{n}([1 2; 3 4])
interpft§y = interpft(x, n)§Rééchantillonne un signal périodique.§Resamples a periodic signal.§interpft([1 2 3 2], 8)
del2§L = del2(U, h)§Laplacien discret (divisé par 4).§Discrete Laplacian (divided by 4).§del2(magic(4))
divergence§d = divergence(X, Y, U, V)§Divergence d'un champ de vecteurs plan.§Divergence of a planar vector field.§divergence(magic(3), magic(3))
curl§[curlz, cav] = curl(X, Y, U, V)§Rotationnel plan ; avec une seule sortie, la vitesse angulaire.§Planar curl; with one output, the angular velocity.§curl(magic(3), magic(3))
integral3,triplequad§q = {n}(f, x1, x2, y1, y2, z1, z2)§Intégrale triple.§Triple integral.§{n}(@(x, y, z) x.*y.*z, 0, 1, 0, 1, 0, 1)
quadv§q = quadv(f, a, b)§Intégrale simple (comme integral).§Single integral (like integral).§quadv(@(x) x.^2, 0, 1)
quad2d§q = quad2d(f, a, b, c, d)§Intégrale double (comme integral2).§Double integral (like integral2).§quad2d(@(x, y) x.*y, 0, 1, 0, 1)
# polynomes
mkpp§pp = mkpp(ruptures, coefs)§Crée un polynôme par morceaux.§Creates a piecewise polynomial.§ppval(mkpp([0 1 2], [1 0; 2 1]), 0.5)
unmkpp§[br, co] = unmkpp(pp)§Lit les parties d'un polynôme par morceaux.§Reads the parts of a piecewise polynomial.§[br, co] = unmkpp(mkpp([0 1], [1 0]))
ppval§v = ppval(pp, x)§Évalue un polynôme par morceaux.§Evaluates a piecewise polynomial.§ppval(mkpp([0 1], [2 1]), 0.5)
residue§[r, p, k] = residue(b, a)§Décomposition en éléments simples.§Partial fraction expansion.§[r, p, k] = residue([1 3], [1 3 2])
polyeig§e = polyeig(A0, A1)§Valeurs propres d'un problème polynomial.§Eigenvalues of a polynomial problem.§polyeig([2 0; 0 3], -eye(2))
inpolygon§[dedans, bord] = inpolygon(x, y, xv, yv)§Points situés dans un polygone.§Points inside a polygon.§inpolygon([0.5 2], [0.5 0.5], [0 1 1 0], [0 0 1 1])
convhull§[k, aire] = convhull(x, y)§Enveloppe convexe.§Convex hull.§convhull([0 1 1 0 0.5], [0 0 1 1 0.5])
rectint§a = rectint(A, B)§Aire commune à des rectangles [x y l h].§Overlap area of [x y w h] rectangles.§rectint([0 0 2 2], [1 1 2 2])
rotx,roty,rotz§R = {n}(angle)§Matrice de rotation 3D, angle en degrés.§3D rotation matrix, angle in degrees.§{n}(90)
# statistiques
center§y = center(x)§Retire la moyenne.§Removes the mean.§center([1 2 6])
spearman,kendall§r = {n}(x, y)§Corrélation des rangs.§Rank correlation.§{n}([1 2 3 4]', [1 3 2 4]')
# logique
bitget§b = bitget(a, n)§Lit un bit.§Reads a bit.§bitget(10, 1:4)
bitset§c = bitset(a, n, v)§Change un bit.§Sets a bit.§bitset(10, 1)
bitcmp§c = bitcmp(a, type)§Inverse tous les bits.§Flips all bits.§bitcmp(uint8(5))
is_function_handle§is_function_handle(f)§Vrai si f est une fonction @.§True if f is a function handle.§is_function_handle(@sin)
# session
inputdlg§rep = inputdlg(questions, titre)§Demande des valeurs dans une fenêtre.§Asks for values in a dialog.§rep = inputdlg({'Entrez n'}, 'Saisie')
questdlg§choix = questdlg(question, titre, b1, b2, defaut)§Question à boutons.§Question with buttons.§choix = questdlg('Continuer ?', 'MiniLab', 'Oui', 'Non', 'Oui')
menu§k = menu(titre, c1, c2)§Menu de choix numérotés.§Numbered choice menu.§k = menu('Couleur', 'Rouge', 'Bleu')
listdlg§[k, ok] = listdlg('ListString', liste)§Choisir dans une liste.§Pick from a list.§k = listdlg('ListString', {'A', 'B'})
errordlg,warndlg,helpdlg§{n}(message, titre)§Affiche un message.§Shows a message.§{n}('Terminé')
uigetfile,uiputfile§[f, d] = {n}(filtre, titre)§Choisir un fichier.§Choose a file.§f = {n}('*.m')
uigetdir§d = uigetdir(depart, titre)§Choisir un dossier.§Choose a folder.§d = uigetdir()
# graphiques3d
waterfall,meshz,surfl§{n}(X, Y, Z)§Variante de tracé de surface.§Surface plot variant.§[X, Y] = meshgrid(-2:0.5:2); {n}(X, Y, X.*Y)
ribbon§ribbon(Y)§Courbes en rubans 3D.§Curves drawn as 3D ribbons.§ribbon(magic(3))
stem3,fill3§{n}(x, y, z)§Points en bâtons ou polygone dans l'espace.§Stems or a filled polygon in space.§{n}([0 1 1], [0 0 1], [0 1 2])
contour3§contour3(X, Y, Z, n)§Courbes de niveau en 3D.§3D contour lines.§contour3(magic(5))
quiver3§quiver3(x, y, z, u, v, w)§Flèches dans l'espace.§Arrows in space.§quiver3(0, 0, 0, 1, 1, 1)
trisurf,trimesh§{n}(T, x, y, z)§Surface faite de triangles.§Surface made of triangles.§{n}([1 2 3], [0 1 0], [0 0 1], [1 2 3])
triplot§triplot(T, x, y)§Dessine des triangles.§Draws triangles.§triplot([1 2 3], [0 1 0], [0 0 1])
fsurf,ezsurf§{n}(f, [a b])§Surface d'une fonction de x et y.§Surface of a function of x and y.§{n}(@(x, y) x.^2 - y.^2, [-2 2])
# graphiques
fcontour,fimplicit§{n}(f, [a b])§Courbes de niveau, ou courbe f(x, y) = 0.§Contours, or the curve f(x, y) = 0.§{n}(@(x, y) x.^2 + y.^2 - 1, [-2 2])
ezplot§ezplot(f, [a b])§Trace une fonction (comme fplot).§Plots a function (like fplot).§ezplot(@(x) sin(x), [0 6])
swarmchart§swarmchart(x, y)§Nuage de points écartés par groupe.§Jittered scatter by group.§swarmchart([1 1 1 2 2], [1 1.1 1 2 3])
boxchart§boxchart(y)§Boîtes à moustaches.§Box plot.§boxchart([1 2 3 4 10])
heatmap§heatmap(M)§Tableau coloré avec ses valeurs.§Colored table with its values.§heatmap(magic(3))
donutchart§donutchart(valeurs, noms)§Diagramme en anneau.§Donut chart.§donutchart([3 2 1], {'A', 'B', 'C'})
pareto§pareto(valeurs)§Barres triées et cumul.§Sorted bars with running total.§pareto([3 9 1])
compass,feather§{n}(u, v)§Flèches depuis l'origine ou le long de l'axe.§Arrows from the origin or along the axis.§{n}([1 0], [0 1])
plotmatrix§plotmatrix(X)§Nuages de points deux à deux.§Pairwise scatter plots.§plotmatrix(magic(3))
plotyy§plotyy(x1, y1, x2, y2)§Deux courbes, deux axes verticaux.§Two curves, two vertical axes.§plotyy(1:3, [1 2 3], 1:3, [100 50 10])
rgb2gray,rgb2hsv,hsv2rgb§{n}(C)§Conversion de couleurs.§Color conversion.§{n}([0.2 0.4 0.6])
im2double§D = im2double(I)§Valeurs entre 0 et 1.§Values between 0 and 1.§im2double(uint8(255))
# decoration
xticklabels,yticklabels§{n}(textes)§Texte des graduations.§Tick labels.§plot(1:3); {n}({'a', 'b', 'c'})
zticklabels§zticklabels(textes)§Texte des graduations de l'axe z (graphique 3D).§Z tick labels (3D plot).§surf(magic(3)); zticklabels({'a', 'b', 'c'})
xtickangle,ytickangle§{n}(angle)§Incline les graduations.§Rotates tick labels.§plot(1:3); {n}(45)
subtitle§subtitle(texte)§Sous-titre du graphique.§Plot subtitle.§plot(1:3); title('T'); subtitle('S')
caxis,clim§{n}([min max])§Limites de l'échelle de couleurs.§Color scale limits.§surf(magic(4)); {n}([1 10])
daspect,pbaspect§{n}([x y z])§Proportions des axes.§Axis proportions.§plot(1:3); {n}([1 1 1])
rectangle§rectangle('Position', [x y l h])§Dessine un rectangle.§Draws a rectangle.§rectangle('Position', [0 0 2 1])
cla§cla§Efface les axes courants.§Clears the current axes.§plot(1:3); cla
"""
