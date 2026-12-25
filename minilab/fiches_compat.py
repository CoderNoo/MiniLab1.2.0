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
"""
