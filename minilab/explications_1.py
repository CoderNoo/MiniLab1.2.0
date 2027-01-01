"""Explications détaillées, lot 1 : mathématiques, nombres, matrices, ensembles, statistiques, types et textes.
Même format que explications.py."""

TEXTE = r"""
@log10
B Donne la puissance à laquelle il faut élever 10 pour obtenir x. Sert à comparer des ordres de grandeur très différents (décibels, pH).§Gives the power 10 must be raised to in order to get x. Used to compare very different orders of magnitude (decibels, pH).
F y = log10(x)§x est un nombre ou un tableau ; y a la même taille.§x is a number or an array; y has the same size.
E y = log10([1 10 100 5000])§Donne 0, 1, 2 puis environ 3,7.§Gives 0, 1, 2 then about 3.7.
E gain = 20*log10(2)§Doubler une amplitude ajoute environ 6 décibels.§Doubling an amplitude adds about 6 decibels.
X Le résultat est un nombre complexe.§The result is a complex number.§x est négatif : vérifiez vos données. log10(0) donne -Inf.§x is negative: check your data. log10(0) gives -Inf.
V log log2 power
@log2
B Donne la puissance à laquelle il faut élever 2 pour obtenir x. Utile en informatique : nombre de bits, nombre de divisions par deux.§Gives the power 2 must be raised to in order to get x. Useful in computing: number of bits, number of halvings.
F y = log2(x)§x est un nombre ou un tableau.§x is a number or an array.
E bits = ceil(log2(1000))§Il faut 10 bits pour distinguer 1000 valeurs.§10 bits are needed to tell 1000 values apart.
X La forme [f, e] = log2(x) est refusée.§The form [f, e] = log2(x) is rejected.§MiniLab ne renvoie qu'une sortie : le logarithme.§MiniLab returns a single output: the logarithm.
V log log10 nextpow2
@log1p
B Calcule log(1 + x) sans perdre de précision quand x est minuscule, par exemple un petit taux d'intérêt.§Computes log(1 + x) without losing precision when x is tiny, such as a small interest rate.
F y = log1p(x)§x est la quantité ajoutée à 1.§x is the amount added to 1.
E format long; a = log1p(1e-15), b = log(1 + 1e-15)§a est juste ; b est faux d'environ 11 % à cause de l'arrondi de 1 + x.§a is right; b is off by about 11% because 1 + x is rounded.
V expm1 log
@expm1
B Calcule exp(x) - 1 sans perdre de précision quand x est très petit.§Computes exp(x) - 1 without losing precision when x is very small.
F y = expm1(x)§x est l'exposant ; y vaut exp(x) - 1.§x is the exponent; y equals exp(x) - 1.
E format long; a = expm1(1e-15), b = exp(1e-15) - 1§a est juste ; b est faux d'environ 11 %.§a is right; b is off by about 11%.
V log1p exp
@nthroot
B Donne la racine n-ième réelle d'un nombre. Contrairement à x^(1/3), la racine cubique d'un négatif reste réelle.§Gives the real n-th root of a number. Unlike x^(1/3), the cube root of a negative number stays real.
F y = nthroot(x, n)§x est le nombre, n l'ordre de la racine.§x is the number, n the order of the root.
E a = nthroot([8 27 -125], 3)§Donne 2, 3 et -5.§Gives 2, 3 and -5.
E b = (-8)^(1/3), c = nthroot(-8, 3)§b est complexe, c vaut -2.§b is complex, c is -2.
X Erreur avec un nombre négatif.§Error with a negative number.§La racine paire d'un négatif n'est pas réelle : n doit être impair.§An even root of a negative number is not real: n must be odd.
V sqrt power
@power
B Élève à une puissance élément par élément. C'est la forme « fonction » de l'opérateur .^, pratique avec bsxfun ou arrayfun.§Raises to a power element by element. It is the function form of the .^ operator, handy with bsxfun or arrayfun.
F y = power(a, b)§a contient les bases, b les exposants (même taille, ou un seul nombre).§a holds the bases, b the exponents (same size, or a single number).
E y = power(2, 0:4)§Les puissances de 2 : 1, 2, 4, 8, 16.§The powers of 2: 1, 2, 4, 8, 16.
X On attendait un produit matriciel.§A matrix product was expected.§power travaille case par case ; pour A*A, utilisez mpower ou A^2.§power works cell by cell; for A*A use mpower or A^2.
V mpower nthroot sqrt
@hypot
B Calcule la longueur de l'hypoténuse d'un triangle rectangle, sqrt(a² + b²), même avec des nombres énormes.§Computes the hypotenuse of a right triangle, sqrt(a² + b²), even with huge numbers.
F c = hypot(a, b)§a et b sont les deux côtés ; les tableaux sont traités case par case.§a and b are the two sides; arrays are handled element by element.
E c = hypot([3 5], [4 12])§Donne 5 et 13.§Gives 5 and 13.
E c = hypot(1e200, 1e200)§sqrt((1e200)^2 + ...) donnerait Inf ; hypot reste juste.§sqrt((1e200)^2 + ...) would give Inf; hypot stays correct.
V sqrt norm abs
@sign
B Indique le signe de chaque valeur : 1 si positive, -1 si négative, 0 si nulle.§Tells the sign of each value: 1 if positive, -1 if negative, 0 if zero.
F s = sign(x)§x est un nombre ou un tableau.§x is a number or an array.
E x = [-3 2]; d = sign(x) .* sqrt(abs(x))§Racine qui garde le signe d'origine.§A square root that keeps the original sign.
V abs
@gamma
B Prolonge la factorielle à tous les nombres : gamma(n) vaut (n-1)! quand n est entier. Sert en probabilités et en physique.§Extends the factorial to all numbers: gamma(n) equals (n-1)! for an integer n. Used in probability and physics.
F y = gamma(x)§x est un nombre ou un tableau.§x is a number or an array.
E y = gamma(0.5)^2§gamma(1/2) est la racine de pi : on retrouve 3,1416.§gamma(1/2) is the square root of pi: we get 3.1416.
X Le résultat est décalé d'un rang.§The result is shifted by one.§Pour obtenir n!, écrivez gamma(n+1) ou factorial(n).§For n!, write gamma(n+1) or factorial(n).
V factorial gammaln beta
@erf
B Fonction d'erreur : elle sert à calculer des probabilités pour la loi normale.§The error function: used to compute probabilities for the normal distribution.
F y = erf(x)§x est un nombre ou un tableau ; y est entre -1 et 1.§x is a number or an array; y lies between -1 and 1.
E p = erf(1/sqrt(2))§Environ 68 % des valeurs d'une loi normale sont à moins d'un écart-type de la moyenne.§About 68% of normal values lie within one standard deviation of the mean.
V erfc erfinv normcdf
@idivide
B Divise des entiers en choisissant comment arrondir le quotient. L'opérateur / arrondit au plus proche, idivide tronque par défaut.§Divides integers while choosing how the quotient is rounded. The / operator rounds to nearest, idivide truncates by default.
F q = idivide(a, b)§a divisé par b, arrondi vers zéro ; au moins l'un des deux est un entier typé.§a divided by b, rounded towards zero; at least one must be a typed integer.
F q = idivide(a, b, 'floor')§Le troisième argument choisit l'arrondi, par exemple 'floor' (vers le bas) ou 'ceil' (vers le haut).§The third argument picks the rounding, such as 'floor' (down) or 'ceil' (up).
E q = idivide(int32(17), int32(5)), r = rem(int32(17), int32(5))§Quotient 3 et reste 2.§Quotient 3 and remainder 2.
E q = idivide(int32(17), int32(5), 'ceil')§Nombre de boîtes de 5 pour ranger 17 objets : 4.§Number of boxes of 5 needed for 17 items: 4.
X Erreur « au moins un argument doit être un entier ».§Error saying at least one argument must be an integer.§Convertissez avec int32, par exemple idivide(int32(7), 2).§Convert with int32, e.g. idivide(int32(7), 2).
V rem mod floor int32
@gcd
B Donne le plus grand nombre entier qui divise à la fois a et b. Sert à simplifier des fractions.§Gives the largest integer dividing both a and b. Used to simplify fractions.
F g = gcd(a, b)§a et b sont des entiers, ou des tableaux d'entiers de même taille (ou un seul nombre).§a and b are integers, or integer arrays of the same size (or a single number).
E a = 84; b = 36; g = gcd(a, b); fraction = [a b]/g§84/36 se simplifie en 7/3.§84/36 simplifies to 7/3.
X Erreur sur des nombres à virgule.§Error with decimal numbers.§gcd n'accepte que des entiers : utilisez round si besoin.§gcd only accepts integers: use round if needed.
V lcm factor rats
@lcm
B Donne le plus petit multiple commun à a et b. Sert à trouver quand deux cycles retombent ensemble.§Gives the smallest common multiple of a and b. Used to find when two cycles line up again.
F m = lcm(a, b)§a et b sont des entiers ou des tableaux d'entiers.§a and b are integers or integer arrays.
E m = lcm(12, [8 15])§Donne 24 et 60.§Gives 24 and 60.
V gcd factor
@factorial
B Calcule le produit 1×2×…×n : c'est le nombre de façons de ranger n objets.§Computes 1×2×…×n: the number of ways to order n objects.
F f = factorial(n)§n est un entier positif ou nul, ou un tableau de tels entiers.§n is a non-negative integer, or an array of them.
E f = factorial(0:5)§Donne 1, 1, 2, 6, 24, 120.§Gives 1, 1, 2, 6, 24, 120.
X Le résultat est Inf.§The result is Inf.§Au-delà de 170!, le nombre dépasse la capacité d'un double ; au-delà de 21!, il est arrondi.§Beyond 170! the number exceeds a double; beyond 21! it is rounded.
V nchoosek gamma perms prod
@nchoosek
B Compte les façons de choisir k objets parmi n quand l'ordre ne compte pas (combinaisons).§Counts the ways of choosing k items among n when order does not matter (combinations).
F c = nchoosek(n, k)§n objets en tout, k choisis ; 0 <= k <= n <= 1000. Renvoie un nombre.§n items in total, k chosen; 0 <= k <= n <= 1000. Returns a number.
E c = nchoosek(49, 6)§Nombre de grilles d'un loto 6 sur 49 : 13983816.§Number of tickets in a 6-of-49 lottery: 13983816.
X nchoosek([1 2 3], 2) donne une erreur.§nchoosek([1 2 3], 2) raises an error.§MiniLab compte seulement : il ne liste pas les combinaisons d'un vecteur.§MiniLab only counts: it does not list the combinations of a vector.
V factorial perms
@perms
B Liste tous les ordres possibles des éléments d'un vecteur, une permutation par ligne.§Lists every possible ordering of the elements of a vector, one per row.
F P = perms(v)§v est un vecteur de 8 éléments au plus ; P a factorial(numel(v)) lignes, dans l'ordre lexicographique inversé.§v is a vector of at most 8 elements; P has factorial(numel(v)) rows, in reverse lexicographic order.
E P = perms([10 20 30]); nombre = size(P, 1)§Trois éléments donnent 6 ordres.§Three elements give 6 orderings.
V randperm factorial nchoosek
@primes
B Donne la liste des nombres premiers jusqu'à n.§Gives the list of prime numbers up to n.
F p = primes(n)§n est la borne (comprise) ; p est un vecteur ligne.§n is the limit (included); p is a row vector.
E combien = numel(primes(100))§Il y a 25 nombres premiers jusqu'à 100.§There are 25 primes up to 100.
V isprime factor
@isprime
B Teste si des nombres sont premiers (divisibles seulement par 1 et eux-mêmes).§Tests whether numbers are prime (divisible only by 1 and themselves).
F tf = isprime(x)§x est un nombre ou un tableau ; tf contient vrai ou faux à chaque place.§x is a number or an array; tf holds true or false at each place.
E x = 10:20; p = x(isprime(x))§Garde les premiers : 11, 13, 17, 19.§Keeps the primes: 11, 13, 17, 19.
V primes factor
@factor
B Décompose un entier en produit de nombres premiers.§Breaks an integer into a product of prime numbers.
F f = factor(n)§n est un entier positif ; f liste les facteurs du plus petit au plus grand, avec répétitions.§n is a positive integer; f lists the factors from smallest to largest, with repeats.
E f = factor(84), verification = prod(f)§84 = 2×2×3×7.§84 = 2×2×3×7.
V primes isprime gcd
@tan
B Tangente d'un angle en radians : la pente correspondant à cet angle.§Tangent of an angle in radians: the slope matching that angle.
F y = tan(x)§x est en radians, nombre ou tableau.§x is in radians, number or array.
E hauteur = 20 * tan(35*pi/180)§Hauteur d'un arbre vu sous 35° à 20 m.§Height of a tree seen at 35° from 20 m.
X tan(pi/2) donne un nombre énorme au lieu de Inf.§tan(pi/2) gives a huge number instead of Inf.§pi n'est pas exact en machine. Pour des degrés, utilisez tand.§pi is not exact in the computer. For degrees use tand.
V tand atan cot
@sec
B Sécante d'un angle en radians, c'est-à-dire 1/cos(x).§Secant of an angle in radians, i.e. 1/cos(x).
F y = sec(x)§x est en radians.§x is in radians.
E y = sec([0 pi/3 pi])§Donne 1, 2 et -1 (aux arrondis près).§Gives 1, 2 and -1 (up to rounding).
V cos asec secd
@csc
B Cosécante d'un angle en radians, c'est-à-dire 1/sin(x).§Cosecant of an angle in radians, i.e. 1/sin(x).
F y = csc(x)§x est en radians ; csc(0) donne Inf.§x is in radians; csc(0) gives Inf.
E y = csc(pi/6)§sin(30°) vaut 0,5, donc on obtient 2.§sin(30°) is 0.5, so we get 2.
V sin acsc cscd
@cot
B Cotangente d'un angle en radians, c'est-à-dire 1/tan(x).§Cotangent of an angle in radians, i.e. 1/tan(x).
F y = cot(x)§x est en radians ; cot(0) donne Inf.§x is in radians; cot(0) gives Inf.
E distance = 10 * cot(pi/6)§Distance à un poteau de 10 m vu sous 30°.§Distance to a 10 m pole seen at 30°.
V tan acot cotd
@sind,cosd,tand
B Calcule {n} pour un angle donné en degrés. Les angles remarquables tombent juste (cosd(90) vaut exactement 0).§Computes {n} for an angle given in degrees. Notable angles come out exact (cosd(90) is exactly 0).
F y = {n}(x)§x est en degrés, nombre ou tableau.§x is in degrees, number or array.
E y = {n}([0 45 180])§Trois angles à la fois, sans convertir en radians.§Three angles at once, no conversion to radians.
V sin cos tan deg2rad
@asin
B Retrouve un angle à partir de son rapport trigonométrique (asin). Le résultat est en radians.§Recovers an angle from its trigonometric ratio (asin). The result is in radians.
F a = asin(x)§x est le rapport connu ; a est l'angle en radians.§x is the known ratio; a is the angle in radians.
E a = asin(0.5) * 180/pi§On convertit l'angle obtenu en degrés.§The angle is converted to degrees.
X Le résultat est complexe.§The result is complex.§x sort de l'intervalle [-1, 1] : bornez-le avec min(max(x, -1), 1) si c'est un arrondi.§x is outside [-1, 1]: clamp it with min(max(x, -1), 1) if it is rounding noise.
V atan2 sin cos tan
@acos
B Retrouve un angle à partir de son rapport trigonométrique (acos). Le résultat est en radians.§Recovers an angle from its trigonometric ratio (acos). The result is in radians.
F a = acos(x)§x est le rapport connu ; a est l'angle en radians.§x is the known ratio; a is the angle in radians.
E a = acos(0.5) * 180/pi§On convertit l'angle obtenu en degrés.§The angle is converted to degrees.
X Le résultat est complexe.§The result is complex.§x sort de l'intervalle [-1, 1] : bornez-le avec min(max(x, -1), 1) si c'est un arrondi.§x is outside [-1, 1]: clamp it with min(max(x, -1), 1) if it is rounding noise.
V atan2 sin cos tan
@atan
B Retrouve un angle à partir de son rapport trigonométrique (atan). Le résultat est en radians.§Recovers an angle from its trigonometric ratio (atan). The result is in radians.
F a = atan(x)§x est le rapport connu ; a est l'angle en radians.§x is the known ratio; a is the angle in radians.
E a = atan(0.5) * 180/pi§On convertit l'angle obtenu en degrés.§The angle is converted to degrees.
V atan2 sin cos tan
@asind
B Retrouve un angle, directement en degrés, à partir d'un rapport trigonométrique.§Recovers an angle, directly in degrees, from a trigonometric ratio.
F a = asind(x)§x est le rapport ; a est en degrés.§x is the ratio; a is in degrees.
E a = asind(1)§Angle dont le rapport vaut 1.§Angle whose ratio is 1.
X Le résultat est complexe.§The result is complex.§x sort de l'intervalle [-1, 1] : bornez-le avec min(max(x, -1), 1) si c'est un arrondi.§x is outside [-1, 1]: clamp it with min(max(x, -1), 1) if it is rounding noise.
V asin acos atan rad2deg
@acosd
B Retrouve un angle, directement en degrés, à partir d'un rapport trigonométrique.§Recovers an angle, directly in degrees, from a trigonometric ratio.
F a = acosd(x)§x est le rapport ; a est en degrés.§x is the ratio; a is in degrees.
E a = acosd(1)§Angle dont le rapport vaut 1.§Angle whose ratio is 1.
X Le résultat est complexe.§The result is complex.§x sort de l'intervalle [-1, 1] : bornez-le avec min(max(x, -1), 1) si c'est un arrondi.§x is outside [-1, 1]: clamp it with min(max(x, -1), 1) if it is rounding noise.
V asin acos atan rad2deg
@atand
B Retrouve un angle, directement en degrés, à partir d'un rapport trigonométrique.§Recovers an angle, directly in degrees, from a trigonometric ratio.
F a = atand(x)§x est le rapport ; a est en degrés.§x is the ratio; a is in degrees.
E a = atand(1)§Angle dont le rapport vaut 1.§Angle whose ratio is 1.
V asin acos atan rad2deg
@atan2
B Donne l'angle du point (x, y) vu de l'origine, dans le bon quadrant, entre -pi et pi.§Gives the angle of the point (x, y) seen from the origin, in the right quadrant, between -pi and pi.
F a = atan2(y, x)§y est l'ordonnée (en premier !), x l'abscisse.§y is the vertical coordinate (first!), x the horizontal one.
E a = atan2([1 1 -1], [1 -1 -1]) * 180/pi§Donne 45, 135 et -135 degrés.§Gives 45, 135 and -135 degrees.
X L'angle obtenu est faux.§The angle is wrong.§L'ordre est atan2(y, x), pas (x, y).§The order is atan2(y, x), not (x, y).
V atan angle cart2pol
@sinh,cosh,tanh
B Calcule {n}, une fonction hyperbolique construite avec des exponentielles. On la rencontre pour les câbles suspendus ou les réseaux de neurones.§Computes {n}, a hyperbolic function built from exponentials. Found in hanging cables and neural networks.
F y = {n}(x)§x est un nombre ou un tableau (ce n'est pas un angle).§x is a number or an array (not an angle).
E x = linspace(-2, 2, 50); plot(x, {n}(x))§Trace l'allure de la courbe.§Plots the shape of the curve.
V asinh acosh atanh exp
@asinh
B Fonction réciproque hyperbolique asinh : retrouve x à partir du résultat de la fonction hyperbolique.§Inverse hyperbolic function asinh: recovers x from the result of the hyperbolic function.
F y = asinh(x)§x est la valeur connue, nombre ou tableau.§x is the known value, number or array.
E x = asinh(sinh(2))§On retrouve 2.§We get 2 back.
V sinh cosh tanh
@acosh
B Fonction réciproque hyperbolique acosh : retrouve x à partir du résultat de la fonction hyperbolique.§Inverse hyperbolic function acosh: recovers x from the result of the hyperbolic function.
F y = acosh(x)§x est la valeur connue, nombre ou tableau.§x is the known value, number or array.
E x = acosh(cosh(2))§On retrouve 2.§We get 2 back.
X Le résultat est complexe.§The result is complex.§acosh demande x >= 1.§acosh needs x >= 1.
V sinh cosh tanh
@atanh
B Fonction réciproque hyperbolique atanh : retrouve x à partir du résultat de la fonction hyperbolique.§Inverse hyperbolic function atanh: recovers x from the result of the hyperbolic function.
F y = atanh(x)§x est la valeur connue, nombre ou tableau.§x is the known value, number or array.
E x = atanh(tanh(0.7))§On retrouve 0,7.§We get 0.7 back.
X Le résultat est Inf ou complexe.§The result is Inf or complex.§atanh demande x strictement entre -1 et 1.§atanh needs x strictly between -1 and 1.
V sinh cosh tanh
@deg2rad
B Convertit des degrés en radians, l'unité attendue par sin, cos et tan.§Converts degrees to radians, the unit expected by sin, cos and tan.
F r = deg2rad(d)§d est en degrés, nombre ou tableau ; r en radians.§d is in degrees, number or array; r in radians.
E h = 10 * sin(deg2rad(30))§Hauteur atteinte par une échelle de 10 m inclinée à 30°.§Height reached by a 10 m ladder tilted 30°.
V rad2deg sind
@rad2deg
B Convertit des radians en degrés, plus faciles à lire.§Converts radians to degrees, which are easier to read.
F d = rad2deg(r)§r est en radians ; d en degrés.§r is in radians; d in degrees.
E angle_pente = rad2deg(atan(0.08))§Une pente de 8 % fait environ 4,6°.§An 8% slope is about 4.6°.
V deg2rad atand
@real
B Garde la partie réelle d'un nombre complexe.§Keeps the real part of a complex number.
F a = real(z)§z est un nombre ou un tableau, complexe ou non.§z is a number or array, complex or not.
E a = real(roots([1 2 5]))§Parties réelles des deux racines : -1 et -1.§Real parts of the two roots: -1 and -1.
V imag abs angle
@imag
B Donne la partie imaginaire d'un nombre complexe (le coefficient de i).§Gives the imaginary part of a complex number (the coefficient of i).
F b = imag(z)§z est un nombre ou un tableau ; b est réel.§z is a number or array; b is real.
E r = roots([1 2 5]); b = imag(r)§Les racines -1±2i ont pour parties imaginaires 2 et -2.§The roots -1±2i have imaginary parts 2 and -2.
V real isreal
@conj
B Change le signe de la partie imaginaire : a+bi devient a-bi.§Flips the sign of the imaginary part: a+bi becomes a-bi.
F w = conj(z)§z est un nombre ou un tableau complexe.§z is a complex number or array.
E z = 2 - 5i; m = z * conj(z)§z multiplié par son conjugué donne le carré du module : 29.§z times its conjugate gives the squared modulus: 29.
V real imag abs
@angle
B Donne l'angle (l'argument) d'un nombre complexe dans le plan, en radians entre -pi et pi.§Gives the angle (argument) of a complex number in the plane, in radians between -pi and pi.
F t = angle(z)§z est un nombre ou un tableau complexe.§z is a complex number or array.
E t = rad2deg(angle([1i -1 -1i]))§Donne 90, 180 et -90 degrés.§Gives 90, 180 and -90 degrees.
V abs atan2
@isreal
B Répond vrai si la valeur est stockée sans partie imaginaire.§Answers true if the value is stored without an imaginary part.
F tf = isreal(x)§x est une valeur quelconque ; tf est un seul vrai/faux pour tout le tableau.§x is any value; tf is a single true/false for the whole array.
E tf = isreal(sqrt(-4))§La racine d'un négatif est complexe : faux.§The root of a negative number is complex: false.
X isreal(1+0i) répond faux.§isreal(1+0i) answers false.§MiniLab garde la partie imaginaire nulle (MATLAB répondrait vrai) : testez all(imag(x(:)) == 0).§MiniLab keeps the zero imaginary part (MATLAB would say true): test all(imag(x(:)) == 0).
V imag real isnumeric
@i,j
B {n} désigne l'unité imaginaire, dont le carré vaut -1. Elle sert à écrire des nombres complexes.§{n} is the imaginary unit, whose square is -1. It is used to write complex numbers.
F z = a + b*{n}§a est la partie réelle, b la partie imaginaire.§a is the real part, b the imaginary part.
E z = 3 + 4{n}; r = abs(z)§4{n} collé s'écrit sans *. Le module vaut 5.§4{n} can be written without *. The modulus is 5.
X {n} ne vaut plus la racine de -1.§{n} is no longer the square root of -1.§Vous avez créé une variable {n} (souvent dans une boucle). Faites clear {n}, ou écrivez 1{n}.§You created a variable named {n} (often in a loop). Use clear {n}, or write 1{n}.
V real imag complex
@pi
B La constante 3,14159…, présente dans tous les calculs de cercles et d'angles.§The constant 3.14159…, found in every circle and angle calculation.
F pi§Aucun argument : la valeur elle-même.§No argument: the value itself.
E r = 5; aire = pi * r^2§Aire d'un disque de rayon 5.§Area of a disc of radius 5.
V deg2rad sin e
@e
B La constante 2,71828…, base des logarithmes naturels. C'est un ajout de MiniLab.§The constant 2.71828…, base of natural logarithms. It is a MiniLab addition.
F e§Aucun argument.§No argument.
E capital = 1000 * e^(0.05*2)§Intérêt composé en continu à 5 % pendant 2 ans.§Continuous compound interest at 5% over 2 years.
X Le programme ne marche pas dans MATLAB.§The program fails in MATLAB.§Écrivez exp(1), qui marche partout.§Write exp(1), which works everywhere.
V exp log pi
@Inf,inf
B {n} représente l'infini : plus grand que tout nombre. Il apparaît par exemple quand on divise par zéro.§{n} stands for infinity: larger than any number. It appears for instance when dividing by zero.
F {n}§Aucun argument ; -{n} est l'infini négatif.§No argument; -{n} is negative infinity.
E meilleur = {n}; for v = [8 3 9], meilleur = min(meilleur, v); end, meilleur§Valeur de départ commode pour chercher un minimum : ici 3.§A handy starting value when searching for a minimum: here 3.
V isinf isfinite NaN
@NaN,nan
B {n} marque un résultat indéfini ou une donnée manquante. Tout calcul avec lui redonne NaN.§{n} marks an undefined result or missing data. Any calculation with it gives NaN again.
F {n}§Aucun argument.§No argument.
E x = [4 {n} 6]; m = mean(x(~isnan(x)))§On écarte la valeur manquante avant la moyenne : 5.§The missing value is removed before averaging: 5.
X Le test x == NaN répond toujours faux.§The test x == NaN is always false.§Utilisez isnan(x).§Use isnan(x).
V isnan Inf
@eps
B Écart entre 1 et le nombre suivant que l'ordinateur sait écrire (environ 2,2e-16). Sert de tolérance pour comparer des réels.§Gap between 1 and the next number the computer can store (about 2.2e-16). Used as a tolerance when comparing reals.
F eps§Aucun argument dans l'usage normal.§No argument in normal use.
E a = 0.1 + 0.2; egal = abs(a - 0.3) < 10*eps§a == 0.3 est faux, mais la comparaison avec tolérance est vraie.§a == 0.3 is false, but the comparison with tolerance is true.
X eps(1000) ne donne pas l'écart autour de 1000.§eps(1000) does not give the gap around 1000.§MiniLab renvoie toujours l'écart autour de 1 : multipliez par la grandeur, eps*1000.§MiniLab always returns the gap around 1: multiply by the magnitude, eps*1000.
V flintmax realmin
@realmax,realmin
B {n} est une limite des nombres réels : realmax est le plus grand, realmin le plus petit positif normal.§{n} is a limit of real numbers: realmax is the largest, realmin the smallest normal positive one.
F {n}§Aucun argument.§No argument.
E v = {n}§Affiche la valeur de la limite.§Shows the value of the limit.
V eps flintmax intmax
@flintmax
B Le plus grand entier jusqu'auquel un double compte sans sauter de valeur : 2^53.§The largest integer up to which a double counts without skipping values: 2^53.
F flintmax§Aucun argument.§No argument.
E perdu = (flintmax + 1) == flintmax§Vrai : au-delà de cette limite, ajouter 1 ne change rien.§True: beyond this limit, adding 1 changes nothing.
V intmax realmax eps
@true,false
B La valeur logique {n}, seule ou répétée dans une matrice. Sert d'interrupteur ou de masque de départ.§The logical value {n}, alone or repeated in a matrix. Used as a switch or a starting mask.
F {n}§Une seule valeur logique.§A single logical value.
F {n}(m, n)§Matrice de m lignes et n colonnes remplie de {n}.§Matrix with m rows and n columns filled with {n}.
E masque = {n}(1, 4); masque(2) = ~masque(2)§Quatre valeurs identiques, puis on inverse la deuxième.§Four identical values, then the second is flipped.
V logical zeros ones
@randn
B Tire des nombres au hasard autour de 0, selon la courbe en cloche (moyenne 0, écart-type 1). Sert à simuler des mesures bruitées.§Draws random numbers around 0 following the bell curve (mean 0, standard deviation 1). Used to simulate noisy measurements.
F r = randn(n)§Matrice n×n.§An n×n matrix.
F r = randn(m, n)§m lignes, n colonnes.§m rows, n columns.
E tailles = 170 + 8*randn(1, 1000); hist(tailles)§1000 tailles simulées : moyenne 170, écart-type 8.§1000 simulated heights: mean 170, standard deviation 8.
X randn(1000) bloque ou affiche énormément.§randn(1000) produces a huge output.§Un seul argument crée une matrice carrée : écrivez randn(1, 1000).§A single argument makes a square matrix: write randn(1, 1000).
V rand randi rng
@randperm
B Mélange les entiers de 1 à n : idéal pour tirer au sort sans répétition.§Shuffles the integers 1 to n: ideal for drawing without repeats.
F p = randperm(n)§n nombres tous différents, en vecteur ligne.§n distinct numbers, as a row vector.
E noms = {'Ana','Ben','Cléo'}; ordre = noms(randperm(3))§Ordre de passage tiré au sort.§A random running order.
X randperm(n, k) donne quand même n nombres.§randperm(n, k) still gives n numbers.§MiniLab ignore k : prenez p = randperm(n); p(1:k).§MiniLab ignores k: use p = randperm(n); p(1:k).
V randi rand
@colon
B Forme fonction de l'opérateur « : » : fabrique une suite régulière de nombres.§Function form of the ':' operator: builds an evenly stepped sequence.
F v = colon(a, b)§De a à b par pas de 1 (comme a:b).§From a to b in steps of 1 (like a:b).
F v = colon(a, pas, b)§De a à b avec le pas indiqué (comme a:pas:b).§From a to b with the given step (like a:step:b).
E v = colon(10, -3, 1)§Compte à rebours : 10, 7, 4, 1.§Countdown: 10, 7, 4, 1.
X La suite est vide.§The sequence is empty.§Pour descendre, le pas doit être négatif : 5:-1:1.§To count down, the step must be negative: 5:-1:1.
V linspace
@diag
B Passe d'un vecteur à une matrice diagonale, ou extrait la diagonale d'une matrice.§Goes from a vector to a diagonal matrix, or extracts the diagonal of a matrix.
F D = diag(v)§v est un vecteur : D le place sur la diagonale, des zéros ailleurs.§v is a vector: D puts it on the diagonal with zeros elsewhere.
F D = diag(v, k)§k décale la diagonale : positif au-dessus, négatif au-dessous.§k shifts the diagonal: positive above, negative below.
F d = diag(A)§A est une matrice : d est sa diagonale en colonne.§A is a matrix: d is its diagonal as a column.
E A = diag([2 2 2]) + diag([-1 -1], 1) + diag([-1 -1], -1)§Matrice à trois bandes, fréquente en physique.§A three-band matrix, common in physics.
V eye trace triu
@blanks
B Crée un texte fait de n espaces, pour aligner un affichage.§Creates a text made of n spaces, to align output.
F s = blanks(n)§n est le nombre d'espaces.§n is the number of spaces.
E s = ['Total' blanks(5) '42']§Cinq espaces entre le mot et le nombre.§Five spaces between the word and the number.
V deblank pad repmat
@ndims
B Donne le nombre de dimensions d'un tableau. MiniLab n'a que des tableaux à 2 dimensions.§Gives the number of dimensions of an array. MiniLab only has 2-dimensional arrays.
F d = ndims(A)§A est un tableau ; d vaut 2.§A is an array; d is 2.
E d = ndims(1:10)§Même un vecteur a 2 dimensions : 1×10.§Even a vector has 2 dimensions: 1×10.
V size numel length
@cat
B Colle des matrices les unes sous les autres ou côte à côte.§Glues matrices one below the other or side by side.
F C = cat(dim, A, B)§dim = 1 empile les lignes, dim = 2 colle les colonnes ; on peut donner plus de deux matrices.§dim = 1 stacks rows, dim = 2 joins columns; more than two matrices are allowed.
E C = cat(2, [1; 2], [3; 4])§Deux colonnes côte à côte : [1 3; 2 4].§Two columns side by side: [1 3; 2 4].
X cat(3, A, B) est refusé.§cat(3, A, B) is rejected.§MiniLab se limite à deux dimensions.§MiniLab is limited to two dimensions.
V horzcat vertcat repmat
@flip
B Renverse l'ordre des éléments.§Reverses the order of elements.
F B = flip(A)§Inverse un vecteur ; pour une matrice, inverse l'ordre des lignes.§Reverses a vector; for a matrix, reverses the row order.
F B = flip(A, dim)§dim = 1 : haut/bas ; dim = 2 : gauche/droite.§dim = 1: up/down; dim = 2: left/right.
E B = flip(magic(3), 2)§La matrice est vue dans un miroir vertical.§The matrix is mirrored left to right.
V fliplr flipud rot90
@rot90
B Fait tourner une matrice par quarts de tour, dans le sens inverse des aiguilles d'une montre.§Rotates a matrix by quarter turns, counterclockwise.
F B = rot90(A)§Un quart de tour.§One quarter turn.
F B = rot90(A, k)§k quarts de tour ; k négatif tourne dans l'autre sens.§k quarter turns; negative k turns the other way.
E B = rot90([1 2; 3 4], -1)§Sens horaire : [3 1; 4 2].§Clockwise: [3 1; 4 2].
V flip fliplr
@circshift
B Fait glisser les éléments ; ceux qui sortent d'un côté reviennent de l'autre.§Slides elements; those leaving one side come back on the other.
F B = circshift(A, k)§k positions vers la droite ou vers le bas ; négatif dans l'autre sens.§k places to the right or down; negative goes the other way.
F B = circshift(A, k, dim)§dim = 1 décale les lignes, dim = 2 les colonnes.§dim = 1 shifts rows, dim = 2 columns.
E jours = circshift(1:7, -2)§Commence au troisième : 3 4 5 6 7 1 2.§Starts at the third: 3 4 5 6 7 1 2.
V flip sort
@triu
B Garde la diagonale et ce qui est au-dessus ; le reste devient zéro.§Keeps the diagonal and what is above; the rest becomes zero.
F B = triu(A)§A est une matrice ; B a la même taille.§A is a matrix; B has the same size.
F B = triu(A, k)§Commence à la diagonale k (1 exclut la diagonale principale).§Starts at diagonal k (1 excludes the main diagonal).
E B = triu(ones(4), 1)§Des 1 strictement au-dessus de la diagonale.§Ones strictly above the diagonal.
V tril diag istriu
@tril
B Garde la diagonale et ce qui est au-dessous ; le reste devient zéro.§Keeps the diagonal and what is below; the rest becomes zero.
F B = tril(A)§A est une matrice ; B a la même taille.§A is a matrix; B has the same size.
F B = tril(A, k)§S'arrête à la diagonale k (-1 exclut la diagonale principale).§Stops at diagonal k (-1 excludes the main diagonal).
E B = tril(ones(4), -1)§Des 1 strictement au-dessous de la diagonale.§Ones strictly below the diagonal.
V triu diag istril
@sub2ind
B Transforme une position (ligne, colonne) en un numéro unique, compté colonne après colonne.§Turns a (row, column) position into a single number, counted column by column.
F i = sub2ind(size(A), ligne, colonne)§Taille de la matrice, puis lignes et colonnes (nombres ou vecteurs de même longueur).§The matrix size, then rows and columns (numbers or vectors of the same length).
E A = zeros(3); A(sub2ind(size(A), [1 2 3], [3 2 1])) = 1§Met des 1 sur l'anti-diagonale.§Puts ones on the anti-diagonal.
X Erreur « indice hors de la matrice ».§Error saying the index is outside the matrix.§Vérifiez l'ordre : la ligne d'abord, puis la colonne.§Check the order: row first, then column.
V ind2sub find numel
@ind2sub
B Fait l'inverse de sub2ind : retrouve la ligne et la colonne d'un numéro d'élément.§The reverse of sub2ind: finds the row and column of an element number.
F [r, c] = ind2sub(size(A), i)§i est un numéro ou un vecteur de numéros ; r et c sont les positions.§i is a number or vector of numbers; r and c are the positions.
E A = [4 9; 7 2]; [m, i] = max(A(:)); [r, c] = ind2sub(size(A), i)§Position du plus grand élément : ligne 1, colonne 2.§Position of the largest element: row 1, column 2.
V sub2ind find max
@sortrows
B Trie des lignes entières d'une matrice ou d'une table, sans les casser.§Sorts whole rows of a matrix or table without breaking them apart.
F B = sortrows(A)§Trie selon la 1re colonne, puis la suivante en cas d'égalité.§Sorts by column 1, then the next in case of ties.
F B = sortrows(A, colonne)§Colonne(s) de tri ; un numéro négatif trie en ordre décroissant.§Sorting column(s); a negative number sorts in descending order.
F [B, i] = sortrows(A)§i indique l'ancien numéro de chaque ligne.§i gives the former number of each row.
F T2 = sortrows(T, 'Age', 'descend')§Pour une table : nom de la colonne et sens du tri.§For a table: column name and sort direction.
E notes = [1 12; 2 17; 3 9]; classement = sortrows(notes, -2)§Classe les élèves de la meilleure note à la moins bonne.§Ranks students from best to worst mark.
V sort issorted unique
@union
B Opération d'ensembles union sur deux listes de nombres. Le résultat est trié, sans doublons.§Set operation union on two lists of numbers. The result is sorted, without duplicates.
F c = union(a, b)§a et b sont des vecteurs ; c est le nouveau vecteur.§a and b are vectors; c is the new vector.
E c = union([5 1], [3 1])§Tout ce qui est dans l'un ou l'autre : 1 3 5.§Everything in either one: 1 3 5.
X Erreur avec des cellules de textes.§Error with cell arrays of text.§MiniLab n'applique union qu'aux nombres (et caractères).§MiniLab applies union to numbers (and characters) only.
V unique ismember
@intersect
B Opération d'ensembles intersect sur deux listes de nombres. Le résultat est trié, sans doublons.§Set operation intersect on two lists of numbers. The result is sorted, without duplicates.
F c = intersect(a, b)§a et b sont des vecteurs ; c est le nouveau vecteur.§a and b are vectors; c is the new vector.
E c = intersect([2 4 6 8], [3 4 5 6])§Les valeurs communes : 4 et 6.§The shared values: 4 and 6.
X Erreur avec des cellules de textes.§Error with cell arrays of text.§MiniLab n'applique intersect qu'aux nombres (et caractères).§MiniLab applies intersect to numbers (and characters) only.
V unique ismember
@setdiff
B Opération d'ensembles setdiff sur deux listes de nombres. Le résultat est trié, sans doublons.§Set operation setdiff on two lists of numbers. The result is sorted, without duplicates.
F c = setdiff(a, b)§a et b sont des vecteurs ; c est le nouveau vecteur.§a and b are vectors; c is the new vector.
E absents = setdiff(1:6, [2 5 3])§Ce qui est dans le premier mais pas le second : 1 4 6.§In the first but not the second: 1 4 6.
X Erreur avec des cellules de textes.§Error with cell arrays of text.§MiniLab n'applique setdiff qu'aux nombres (et caractères).§MiniLab applies setdiff to numbers (and characters) only.
V unique ismember
@setxor
B Opération d'ensembles setxor sur deux listes de nombres. Le résultat est trié, sans doublons.§Set operation setxor on two lists of numbers. The result is sorted, without duplicates.
F c = setxor(a, b)§a et b sont des vecteurs ; c est le nouveau vecteur.§a and b are vectors; c is the new vector.
E c = setxor([1 2 3], [3 4])§Ce qui n'est que d'un seul côté : 1 2 4.§Found on one side only: 1 2 4.
X Erreur avec des cellules de textes.§Error with cell arrays of text.§MiniLab n'applique setxor qu'aux nombres (et caractères).§MiniLab applies setxor to numbers (and characters) only.
V unique ismember
@isequal
B Répond par un seul vrai/faux : les deux valeurs ont-elles la même taille et le même contenu ?§Answers a single true/false: do the two values have the same size and content?
F tf = isequal(a, b)§a et b sont des nombres, tableaux, textes ou structures ; d'autres valeurs peuvent être ajoutées.§a and b are numbers, arrays, texts or structures; more values may be added.
E tf = isequal('Oui', 'oui')§Faux : la casse compte.§False: case matters.
X Des tableaux contenant NaN sont jugés différents.§Arrays containing NaN are judged different.§Utilisez isequaln.§Use isequaln.
V isequaln strcmp eq
@isequaln
B Comme isequal, mais deux NaN placés au même endroit comptent comme égaux.§Like isequal, but two NaN at the same place count as equal.
F tf = isequaln(a, b)§a et b sont les valeurs à comparer.§a and b are the values to compare.
E a = [1 NaN 3]; s = isequal(a, a), t = isequaln(a, a)§s est faux, t est vrai.§s is false, t is true.
V isequal isnan
@issorted
B Vérifie qu'une liste est déjà rangée du plus petit au plus grand.§Checks whether a list is already ordered from smallest to largest.
F tf = issorted(x)§x est un vecteur ; les égalités sont permises.§x is a vector; ties are allowed.
E tf = issorted([2 2 7 10])§Vrai : la liste ne descend jamais.§True: the list never goes down.
X issorted(x, 'descend') répond faux pour une liste décroissante.§issorted(x, 'descend') answers false for a descending list.§MiniLab ignore l'option : testez issorted(flip(x)).§MiniLab ignores the option: test issorted(flip(x)).
V sort flip
@cummax
B cummax garde, à chaque position, l'extrême rencontré depuis le début (un record courant).§cummax keeps, at each position, the extreme seen since the start (a running record).
F m = cummax(x)§x est un vecteur ; pour une matrice, le calcul se fait colonne par colonne.§x is a vector; for a matrix it works column by column.
E records = cummax([12 15 11 18 16])§Record de score après chaque partie : 12 15 15 18 18.§Best score after each game: 12 15 15 18 18.
V cumsum max min
@cummin
B cummin garde, à chaque position, l'extrême rencontré depuis le début (un record courant).§cummin keeps, at each position, the extreme seen since the start (a running record).
F m = cummin(x)§x est un vecteur ; pour une matrice, le calcul se fait colonne par colonne.§x is a vector; for a matrix it works column by column.
E plus_bas = cummin([50 47 52 45 49])§Prix le plus bas vu jusqu'ici : 50 47 47 45 45.§Lowest price seen so far: 50 47 47 45 45.
V cumsum max min
@rms
B Valeur efficace : racine de la moyenne des carrés. Elle mesure l'intensité d'un signal qui oscille autour de zéro.§Root mean square: the square root of the mean of the squares. It measures the strength of a signal oscillating around zero.
F r = rms(x)§x est un vecteur ; pour une matrice, un résultat par colonne.§x is a vector; for a matrix, one result per column.
E t = linspace(0, 1, 1000); r = rms(325*sin(2*pi*50*t))§La tension du secteur de crête 325 V vaut environ 230 V efficaces.§A 325 V peak mains voltage is about 230 V rms.
V mean std norm
@geomean
B geomean résume des valeurs positives par une moyenne différente de la moyenne ordinaire.§geomean summarizes positive values with a mean different from the ordinary one.
F m = geomean(x)§x est un vecteur de valeurs positives ; pour une matrice, une moyenne par colonne.§x is a vector of positive values; for a matrix, one mean per column.
E taux = geomean([1.10 0.90 1.20]) - 1§Croissance moyenne sur trois ans : environ 5,9 % par an.§Average growth over three years: about 5.9% per year.
X Le résultat est NaN.§The result is NaN.§Une valeur est négative : la moyenne géométrique demande des valeurs positives.§A value is negative: the geometric mean needs positive values.
V mean median
@harmmean
B harmmean résume des valeurs positives par une moyenne différente de la moyenne ordinaire.§harmmean summarizes positive values with a mean different from the ordinary one.
F m = harmmean(x)§x est un vecteur de valeurs positives ; pour une matrice, une moyenne par colonne.§x is a vector of positive values; for a matrix, one mean per column.
E v = harmmean([60 40])§Vitesse moyenne d'un aller à 60 et d'un retour à 40 km/h : 48.§Average speed for going at 60 and returning at 40 km/h: 48.
V mean median
@prctile
B Donne la valeur sous laquelle se trouve un certain pourcentage des données.§Gives the value below which a certain percentage of the data lies.
F p = prctile(x, p)§x contient les données, p un ou plusieurs pourcentages de 0 à 100.§x holds the data, p one or more percentages from 0 to 100.
E q = prctile(1:100, [25 50 75])§Les trois quartiles : 25,5, 50,5 et 75,5.§The three quartiles: 25.5, 50.5 and 75.5.
X prctile(x, 0.5) ne donne pas la médiane.§prctile(x, 0.5) does not give the median.§p est en pourcentage : écrivez 50.§p is a percentage: write 50.
V quantile median iqr
@quantile
B Donne la valeur sous laquelle se trouve une certaine fraction des données.§Gives the value below which a certain fraction of the data lies.
F p = quantile(x, p)§x contient les données, p des fractions de 0 à 1.§x holds the data, p fractions from 0 to 1.
E q = quantile([2 4 6 8 10], 0.5)§La fraction 0,5 est la médiane : 6.§Fraction 0.5 is the median: 6.
X quantile(x, 50) renvoie le maximum.§quantile(x, 50) returns the maximum.§p est une fraction : écrivez 0.5, ou utilisez prctile(x, 50).§p is a fraction: write 0.5, or use prctile(x, 50).
V prctile median iqr
@histc
B Compte combien de valeurs tombent entre des bornes que vous choisissez.§Counts how many values fall between limits you choose.
F n = histc(x, bords)§bords est la liste croissante des limites ; la dernière case compte seulement les valeurs égales au dernier bord.§bords is the increasing list of limits; the last bin only counts values equal to the last edge.
E n = histc([4 11 15 8 20], [0 10 20])§Deux valeurs entre 0 et 10, deux entre 10 et 20, une égale à 20.§Two values between 0 and 10, two between 10 and 20, one equal to 20.
V histcounts hist
@histcounts
B Calcule les effectifs d'un histogramme sans dessiner de graphique.§Computes histogram counts without drawing a chart.
F [n, bords] = histcounts(x)§Les intervalles sont choisis automatiquement.§Bins are chosen automatically.
F [n, bords] = histcounts(x, k)§k intervalles de même largeur.§k bins of equal width.
F [n, bords] = histcounts(x, bords)§Les limites sont données par vous ; le dernier intervalle inclut sa borne droite.§You give the limits; the last bin includes its right edge.
E n = histcounts([5 12 14 19 20], [0 10 15 20])§Effectifs par tranche : 1, 2, 2.§Counts per range: 1, 2, 2.
V histc hist accumarray
@accumarray
B Range des valeurs dans des cases numérotées et additionne celles qui ont le même numéro : pratique pour faire des totaux par groupe.§Puts values into numbered boxes and adds those sharing a number: handy for totals per group.
F A = accumarray(indices, valeurs)§indices donne la case de chaque valeur (à partir de 1) ; une case sans valeur vaut 0.§indices gives the box of each value (from 1); an empty box holds 0.
F A = accumarray(indices, valeurs, [], f)§f remplace la somme, par exemple @max ou @mean.§f replaces the sum, such as @max or @mean.
E meilleur = accumarray([1; 2; 2; 1], [12; 15; 9; 17], [], @max)§Meilleure note de chaque groupe : 17 et 15.§Best mark of each group: 17 and 15.
V splitapply sum unique
@trace
B Additionne les éléments de la diagonale d'une matrice.§Adds up the diagonal elements of a matrix.
F t = trace(A)§A est une matrice carrée.§A is a square matrix.
E A = [2 1; 1 3]; t = trace(A), s = sum(eig(A))§La trace égale aussi la somme des valeurs propres : 5.§The trace also equals the sum of the eigenvalues: 5.
V diag det eig
@vecnorm
B Calcule la longueur (norme) de vecteurs ; sur une matrice, une longueur par colonne.§Computes the length (norm) of vectors; on a matrix, one length per column.
F n = vecnorm(v)§v est un vecteur ou une matrice.§v is a vector or a matrix.
E n = vecnorm([3 6; 4 8])§Les deux colonnes ont pour longueurs 5 et 10.§The two columns have lengths 5 and 10.
V norm hypot
@kron
B Produit de Kronecker : chaque élément de A est remplacé par cet élément multiplié par toute la matrice B.§Kronecker product: each element of A is replaced by that element times the whole matrix B.
F K = kron(A, B)§K a size(A) .* size(B) lignes et colonnes.§K has size(A) .* size(B) rows and columns.
E K = kron(eye(2), [1 2; 3 4])§Répète B en blocs sur la diagonale.§Repeats B as blocks along the diagonal.
V repmat blkdiag
@rref
B Échelonne une matrice par la méthode de Gauss-Jordan. Appliquée à [A b], elle fait apparaître la solution du système.§Reduces a matrix by Gauss-Jordan elimination. Applied to [A b], it reveals the solution of the system.
F R = rref(A)§A est la matrice, souvent la matrice augmentée [A b].§A is the matrix, often the augmented [A b].
E R = rref([2 1 5; 1 -1 1])§La dernière colonne donne x = 2 et y = 1.§The last column gives x = 2 and y = 1.
X Une ligne [0 0 … 1] apparaît.§A row [0 0 … 1] appears.§Le système n'a pas de solution.§The system has no solution.
V mldivide rank inv
@lu
B Décompose une matrice en un triangle inférieur et un triangle supérieur : c'est l'élimination de Gauss mise en mémoire.§Splits a matrix into a lower and an upper triangle: Gaussian elimination written down.
F [L, U] = lu(A)§L*U redonne A ; les échanges de lignes sont cachés dans L.§L*U gives back A; row swaps are hidden inside L.
F [L, U, P] = lu(A)§P note les échanges de lignes : P*A = L*U.§P records row swaps: P*A = L*U.
E A = [1 2; 3 4]; [L, U, P] = lu(A); ecart = norm(P*A - L*U)§L'écart est nul aux arrondis près.§The difference is zero up to rounding.
V qr chol mldivide
@qr
B Décompose A en une matrice orthogonale Q fois une matrice triangulaire R. Sert aux moindres carrés.§Splits A into an orthogonal matrix Q times a triangular matrix R. Used for least squares.
F [Q, R] = qr(A)§Q*R redonne A ; Q'*Q vaut l'identité.§Q*R gives back A; Q'*Q is the identity.
E A = [1 1; 1 2; 1 3]; [Q, R] = qr(A); ecart = norm(A - Q*R)§Vérifie la décomposition : écart quasi nul.§Checks the factorization: nearly zero difference.
V lu orth
@chol
B Trouve R triangulaire telle que R'*R = A, pour une matrice symétrique définie positive. C'est une sorte de racine carrée.§Finds a triangular R with R'*R = A, for a symmetric positive definite matrix. A kind of square root.
F R = chol(A)§A est symétrique définie positive.§A is symmetric positive definite.
E A = [9 3; 3 5]; R = chol(A), verif = R'*R§R = [3 1; 0 2].§R = [3 1; 0 2].
X Erreur « pas définie positive ».§Error saying not positive definite.§Vérifiez avec eig(A) : toutes les valeurs propres doivent être positives.§Check with eig(A): all eigenvalues must be positive.
V lu eig sqrtm
@expm
B Exponentielle d'une matrice entière, utile pour résoudre des systèmes d'équations différentielles x' = A x.§Exponential of a whole matrix, useful to solve differential systems x' = A x.
F E = expm(A)§A est une matrice carrée.§A is a square matrix.
E t = pi/2; E = expm(t*[0 -1; 1 0])§On obtient la rotation d'un quart de tour.§We get a quarter-turn rotation.
X Le résultat diffère de exp(A).§The result differs from exp(A).§exp agit case par case, expm sur la matrice entière.§exp works element by element, expm on the whole matrix.
V exp logm sqrtm
@pinv
B Pseudo-inverse : un « inverse » qui existe aussi pour les matrices rectangulaires. Donne la meilleure solution approchée.§Pseudo-inverse: an "inverse" that also exists for rectangular matrices. Gives the best approximate solution.
F P = pinv(A)§A est quelconque ; x = pinv(A)*b est la solution aux moindres carrés.§A is any matrix; x = pinv(A)*b is the least-squares solution.
E x = pinv([1; 1; 1]) * [2; 4; 9]§La meilleure valeur unique est la moyenne : 5.§The best single value is the average: 5.
V inv mldivide lsqminnorm
@cond
B Mesure à quel point un système A x = b amplifie les erreurs. Proche de 1 : fiable ; très grand : résultats douteux.§Measures how much a system A x = b amplifies errors. Near 1: reliable; very large: doubtful results.
F c = cond(A)§A est une matrice.§A is a matrix.
E c1 = cond(eye(3)), c2 = cond([1 2; 2 4.001])§La seconde matrice est presque singulière : conditionnement énorme.§The second matrix is nearly singular: huge condition number.
V rank det condest
@null
B Trouve les directions x pour lesquelles A*x = 0 (le noyau de la matrice).§Finds the directions x for which A*x = 0 (the kernel of the matrix).
F N = null(A)§Les colonnes de N sont des vecteurs unitaires et perpendiculaires ; N est vide si seul 0 convient.§The columns of N are unit, perpendicular vectors; N is empty if only 0 works.
E A = [1 2 3]; N = null(A); verif = A*N§Deux directions, toutes envoyées sur zéro.§Two directions, both sent to zero.
V orth rank rref
@orth
B Donne des vecteurs unitaires perpendiculaires qui engendrent les mêmes directions que les colonnes de A.§Gives perpendicular unit vectors spanning the same directions as the columns of A.
F Q = orth(A)§Le nombre de colonnes de Q est le rang de A.§The number of columns of Q is the rank of A.
E Q = orth([2 4; 0 0])§Les deux colonnes sont alignées : un seul vecteur de base.§The two columns are aligned: a single basis vector.
V null qr rank
@issymmetric
B Vérifie la forme d'une matrice (issymmetric) et répond par un seul vrai/faux.§Checks the shape of a matrix (issymmetric) and answers a single true/false.
F tf = issymmetric(A)§A est la matrice à tester.§A is the matrix to test.
E A = [2 5; 5 1]; tf = issymmetric(A)§Vrai : A est égale à sa transposée.§True: A equals its transpose.
V transpose triu tril diag
@isdiag
B Vérifie la forme d'une matrice (isdiag) et répond par un seul vrai/faux.§Checks the shape of a matrix (isdiag) and answers a single true/false.
F tf = isdiag(A)§A est la matrice à tester.§A is the matrix to test.
E tf = isdiag([4 0; 0 7])§Vrai : tout est nul hors de la diagonale.§True: all zero off the diagonal.
V transpose triu tril diag
@istriu
B Vérifie la forme d'une matrice (istriu) et répond par un seul vrai/faux.§Checks the shape of a matrix (istriu) and answers a single true/false.
F tf = istriu(A)§A est la matrice à tester.§A is the matrix to test.
E tf = istriu(triu(magic(4)))§Vrai : rien sous la diagonale.§True: nothing below the diagonal.
V transpose triu tril diag
@istril
B Vérifie la forme d'une matrice (istril) et répond par un seul vrai/faux.§Checks the shape of a matrix (istril) and answers a single true/false.
F tf = istril(A)§A est la matrice à tester.§A is the matrix to test.
E tf = istril([1 0; 3 4])§Vrai : rien au-dessus de la diagonale.§True: nothing above the diagonal.
V transpose triu tril diag
@poly
B Construit le polynôme qui a les racines voulues ; pour une matrice carrée, donne son polynôme caractéristique.§Builds the polynomial having the wanted roots; for a square matrix, gives its characteristic polynomial.
F p = poly(r)§r est la liste des racines ; p les coefficients, du plus haut degré au terme constant.§r lists the roots; p the coefficients, highest degree first.
F p = poly(A)§A carrée : les racines de p sont les valeurs propres.§A square: the roots of p are the eigenvalues.
E p = poly([-1 1 2])§x³ - 2x² - x + 2.§x³ - 2x² - x + 2.
V roots polyval eig
@polyder
B Dérive un polynôme donné par ses coefficients.§Differentiates a polynomial given by its coefficients.
F d = polyder(p)§p va du plus haut degré au terme constant ; d aussi.§p goes from highest degree to constant; so does d.
E d = polyder([1 -4 3]); sommet = roots(d)§La parabole x² - 4x + 3 a son sommet en x = 2.§The parabola x² - 4x + 3 has its vertex at x = 2.
V polyint polyval
@polyint
B Calcule une primitive d'un polynôme.§Computes an antiderivative of a polynomial.
F q = polyint(p)§Constante d'intégration nulle.§Integration constant equal to zero.
F q = polyint(p, k)§k est la constante d'intégration.§k is the integration constant.
E q = polyint([2 0]); aire = polyval(q, 3) - polyval(q, 0)§Intégrale de 2x de 0 à 3 : 9.§Integral of 2x from 0 to 3: 9.
V polyder trapz integral
@conv
B Multiplie deux polynômes, ou « fait glisser » un filtre sur un signal (convolution).§Multiplies two polynomials, or slides a filter over a signal (convolution).
F c = conv(a, b)§a et b sont des vecteurs ; c a numel(a)+numel(b)-1 éléments.§a and b are vectors; c has numel(a)+numel(b)-1 elements.
F c = conv(a, b, 'same')§Garde la partie centrale, de la longueur de a.§Keeps the central part, as long as a.
E y = conv([3 6 9 12], [1 1 1]/3, 'same')§Moyenne glissante sur 3 points (les bords sont atténués).§3-point moving average (the edges are damped).
V deconv filter movmean
@deconv
B Divise un polynôme par un autre et donne le quotient et le reste.§Divides one polynomial by another and gives quotient and remainder.
F [q, r] = deconv(u, v)§u est le dividende, v le diviseur ; u = conv(v, q) + r.§u is the dividend, v the divisor; u = conv(v, q) + r.
E [q, r] = deconv([1 0 0 -1], [1 -1])§(x³-1)/(x-1) = x²+x+1, reste nul.§(x³-1)/(x-1) = x²+x+1, zero remainder.
V conv roots polyval
@filter
B Transforme un signal point par point à partir des valeurs actuelles et passées : lissage, cumul, etc.§Transforms a signal sample by sample from current and past values: smoothing, running sums, etc.
F y = filter(b, a, x)§b pèse les entrées, a les sorties passées (a(1) = 1 en général), x est le signal.§b weights the inputs, a the past outputs (a(1) = 1 usually), x is the signal.
E y = filter(ones(1,3)/3, 1, [3 6 9 12 15])§Moyenne des 3 dernières valeurs ; le début part de zéro : 1 3 6 9 12.§Average of the last 3 values; the start counts zeros: 1 3 6 9 12.
V conv cumsum movmean
@integral2
B Intégrale d'une fonction de deux variables sur un rectangle : par exemple le volume sous une surface.§Integral of a two-variable function over a rectangle, such as the volume under a surface.
F q = integral2(f, xa, xb, ya, yb)§f est @(x,y) ; x va de xa à xb, y de ya à yb.§f is @(x,y); x goes from xa to xb, y from ya to yb.
E q = integral2(@(x,y) x.^2 + y.^2, -1, 1, -1, 1)§Vaut 8/3.§Equals 8/3.
X Erreur dans la fonction.§Error inside the function.§Utilisez les opérateurs point (.*, .^) car x et y peuvent être des tableaux.§Use dot operators (.*, .^) since x and y may be arrays.
V integral trapz
@cumtrapz
B Aire cumulée sous une courbe de points : à chaque position, l'aire parcourue depuis le début.§Running area under a curve of points: at each position, the area covered since the start.
F q = cumtrapz(y)§Points espacés de 1.§Points spaced 1 apart.
F q = cumtrapz(x, y)§x donne les positions ; q a la taille de y et commence à 0.§x gives positions; q has the size of y and starts at 0.
E t = 0:3; v = [0 2 4 6]; distance = cumtrapz(t, v)§La distance au fil du temps : 0 1 4 9.§Distance over time: 0 1 4 9.
V trapz cumsum integral
@fminbnd
B Cherche le point le plus bas d'une fonction entre deux bornes.§Finds the lowest point of a function between two bounds.
F x = fminbnd(f, a, b)§f est une fonction d'une variable, [a, b] l'intervalle de recherche.§f is a one-variable function, [a, b] the search interval.
F [x, fx] = fminbnd(f, a, b)§fx est la valeur de f au minimum.§fx is the value of f at the minimum.
E x = fminbnd(@(x) -x.*(10 - x), 0, 10)§Maximiser une aire revient à minimiser son opposé : x = 5.§Maximizing an area means minimizing its opposite: x = 5.
X Le maximum est cherché mais on obtient un minimum.§A maximum was wanted but a minimum is returned.§Passez -f à la fonction.§Pass -f to the function.
V fminsearch fzero
@ode23
B Résout y' = f(t, y) à partir d'une valeur de départ, comme ode45.§Solves y' = f(t, y) from a starting value, like ode45.
F [t, y] = ode23(f, [t0 tf], y0)§f donne la pente, [t0 tf] la durée, y0 la valeur initiale ; t et y sont en colonnes.§f gives the slope, [t0 tf] the time span, y0 the initial value; t and y are columns.
E [t, y] = ode23(@(t,y) 0.5*y*(1 - y/100), [0 20], 5); plot(t, y)§Croissance logistique d'une population.§Logistic growth of a population.
V ode45 integral
@isinf
B Teste chaque élément (isinf) et renvoie un tableau de vrai/faux de même taille.§Tests each element (isinf) and returns a true/false array of the same size.
F tf = isinf(x)§x est un nombre ou un tableau.§x is a number or array.
E y = 1 ./ [2 0 4]; y(isinf(y)) = 0§Remplace la division par zéro par 0.§Replaces the division by zero with 0.
V isnan Inf any
@isfinite
B Teste chaque élément (isfinite) et renvoie un tableau de vrai/faux de même taille.§Tests each element (isfinite) and returns a true/false array of the same size.
F tf = isfinite(x)§x est un nombre ou un tableau.§x is a number or array.
E x = [3 NaN 5 Inf]; s = sum(x(isfinite(x)))§Somme des seules vraies valeurs : 8.§Sum of the real values only: 8.
V isnan Inf any
@isnumeric
B Répond vrai ou faux à la question « est-ce du type testé par isnumeric ? ». Sert à vérifier les arguments d'une fonction.§Answers true or false to "is this the type tested by isnumeric?". Used to check function arguments.
F tf = isnumeric(x)§x est n'importe quelle valeur ; tf est un seul vrai/faux.§x is any value; tf is a single true/false.
E a = isnumeric(3.5), b = isnumeric(true)§Vrai pour un nombre, faux pour une valeur logique.§True for a number, false for a logical value.
V class isa
@ischar
B Répond vrai ou faux à la question « est-ce du type testé par ischar ? ». Sert à vérifier les arguments d'une fonction.§Answers true or false to "is this the type tested by ischar?". Used to check function arguments.
F tf = ischar(x)§x est n'importe quelle valeur ; tf est un seul vrai/faux.§x is any value; tf is a single true/false.
E a = ischar('abc'), b = ischar({'abc'})§Un texte oui, une cellule non.§A text yes, a cell no.
V class isa
@islogical
B Répond vrai ou faux à la question « est-ce du type testé par islogical ? ». Sert à vérifier les arguments d'une fonction.§Answers true or false to "is this the type tested by islogical?". Used to check function arguments.
F tf = islogical(x)§x est n'importe quelle valeur ; tf est un seul vrai/faux.§x is any value; tf is a single true/false.
E tf = islogical([1 2] > 1)§Une comparaison donne un tableau logique : vrai.§A comparison gives a logical array: true.
V class isa
@iscell
B Répond vrai ou faux à la question « est-ce du type testé par iscell ? ». Sert à vérifier les arguments d'une fonction.§Answers true or false to "is this the type tested by iscell?". Used to check function arguments.
F tf = iscell(x)§x est n'importe quelle valeur ; tf est un seul vrai/faux.§x is any value; tf is a single true/false.
E a = iscell({1, 'a'}), b = iscell([1 2])§Seuls les tableaux à accolades sont des cellules.§Only brace arrays are cells.
V class isa
@isstruct
B Répond vrai ou faux à la question « est-ce du type testé par isstruct ? ». Sert à vérifier les arguments d'une fonction.§Answers true or false to "is this the type tested by isstruct?". Used to check function arguments.
F tf = isstruct(x)§x est n'importe quelle valeur ; tf est un seul vrai/faux.§x is any value; tf is a single true/false.
E s.nom = 'Ana'; tf = isstruct(s)§Une variable à champs : vrai.§A variable with fields: true.
V class isa
@isinteger
B Répond vrai ou faux à la question « est-ce du type testé par isinteger ? ». Sert à vérifier les arguments d'une fonction.§Answers true or false to "is this the type tested by isinteger?". Used to check function arguments.
F tf = isinteger(x)§x est n'importe quelle valeur ; tf est un seul vrai/faux.§x is any value; tf is a single true/false.
E a = isinteger(3), b = isinteger(int8(3))§Teste le type, pas la valeur : 3 est un double.§Tests the type, not the value: 3 is a double.
X isinteger(3) répond faux.§isinteger(3) answers false.§Pour savoir si un nombre est entier : x == round(x).§To know whether a number is whole: x == round(x).
V class isa
@isfloat
B Répond vrai ou faux à la question « est-ce du type testé par isfloat ? ». Sert à vérifier les arguments d'une fonction.§Answers true or false to "is this the type tested by isfloat?". Used to check function arguments.
F tf = isfloat(x)§x est n'importe quelle valeur ; tf est un seul vrai/faux.§x is any value; tf is a single true/false.
E a = isfloat(pi), b = isfloat(int32(1))§Un double oui, un entier typé non.§A double yes, a typed integer no.
V class isa
@iscellstr
B Répond vrai ou faux à la question « est-ce du type testé par iscellstr ? ». Sert à vérifier les arguments d'une fonction.§Answers true or false to "is this the type tested by iscellstr?". Used to check function arguments.
F tf = iscellstr(x)§x est n'importe quelle valeur ; tf est un seul vrai/faux.§x is any value; tf is a single true/false.
E a = iscellstr({'x', 'y'}), b = iscellstr({'x', 2})§Vrai seulement si chaque case est un texte.§True only if every cell is text.
V class isa
@isobject
B Répond vrai ou faux à la question « est-ce du type testé par isobject ? ». Sert à vérifier les arguments d'une fonction.§Answers true or false to "is this the type tested by isobject?". Used to check function arguments.
F tf = isobject(x)§x est n'importe quelle valeur ; tf est un seul vrai/faux.§x is any value; tf is a single true/false.
E tf = isobject([1 2 3])§Un tableau ordinaire n'est pas un objet : faux.§An ordinary array is not an object: false.
V class isa
@isscalar
B Teste la forme d'un tableau avec isscalar : un seul vrai/faux.§Tests the shape of an array with isscalar: a single true/false.
F tf = isscalar(x)§x est la valeur à examiner.§x is the value to examine.
E a = isscalar(7), b = isscalar([7 8])§Un seul élément ou pas.§A single element or not.
V size numel isempty
@isvector
B Teste la forme d'un tableau avec isvector : un seul vrai/faux.§Tests the shape of an array with isvector: a single true/false.
F tf = isvector(x)§x est la valeur à examiner.§x is the value to examine.
E a = isvector([1; 2; 3]), b = isvector(eye(2))§Une ligne ou une colonne oui, une matrice non.§A row or column yes, a matrix no.
V size numel isempty
@isrow
B Teste la forme d'un tableau avec isrow : un seul vrai/faux.§Tests the shape of an array with isrow: a single true/false.
F tf = isrow(x)§x est la valeur à examiner.§x is the value to examine.
E a = isrow('abc'), b = isrow([1; 2])§Un texte est une ligne de caractères.§A text is a row of characters.
V size numel isempty
@iscolumn
B Teste la forme d'un tableau avec iscolumn : un seul vrai/faux.§Tests the shape of an array with iscolumn: a single true/false.
F tf = iscolumn(x)§x est la valeur à examiner.§x is the value to examine.
E x = (1:3)'; tf = iscolumn(x)§La transposée d'une ligne est une colonne.§A transposed row is a column.
V size numel isempty
@ismatrix
B Teste la forme d'un tableau avec ismatrix : un seul vrai/faux.§Tests the shape of an array with ismatrix: a single true/false.
F tf = ismatrix(x)§x est la valeur à examiner.§x is the value to examine.
E tf = ismatrix(5)§Tout tableau à 2 dimensions compte, même un seul nombre.§Any 2-dimensional array counts, even a single number.
V size numel isempty
@isa
B Vérifie qu'une valeur appartient à un type ou à une famille de types.§Checks whether a value belongs to a type or a family of types.
F tf = isa(x, 'classe')§'classe' peut être un type précis ('int8', 'char') ou une famille ('numeric', 'integer', 'float').§'classe' may be a precise type ('int8', 'char') or a family ('numeric', 'integer', 'float').
E a = isa(uint8(4), 'integer'), b = isa(4, 'integer')§Le premier est vrai, le second faux (4 est un double).§The first is true, the second false (4 is a double).
V class isnumeric isinteger
@class
B Donne le nom du type d'une valeur : 'double', 'char', 'logical', 'cell', 'struct'…§Gives the type name of a value: 'double', 'char', 'logical', 'cell', 'struct'…
F c = class(x)§x est n'importe quelle valeur ; c est un texte.§x is any value; c is a text.
E c = class(int16(5) * 2.7)§Un calcul avec un entier typé reste de ce type : 'int16'.§A calculation with a typed integer keeps that type: 'int16'.
V isa isnumeric
@xor
B OU exclusif : vrai si exactement une des deux conditions est vraie.§Exclusive or: true if exactly one of the two conditions is true.
F tf = xor(a, b)§a et b sont des valeurs ou tableaux logiques (ou des nombres, 0 = faux).§a and b are logical values or arrays (or numbers, 0 = false).
E tf = xor([true true false false], [true false true false])§Donne 0 1 1 0.§Gives 0 1 1 0.
V and or not
@double
B Convertit en nombre réel ordinaire, le type de calcul par défaut.§Converts to an ordinary real number, the default calculation type.
F y = double(x)§x est un entier, une valeur logique ou un texte (on obtient les codes des caractères).§x is an integer, logical value or text (giving character codes).
E y = double(int32(7)) / 2§Après conversion, la division garde la virgule : 3,5.§After conversion, division keeps the decimals: 3.5.
V int32 logical char str2double
@single
B Convertit en nombre réel. Dans MiniLab, il n'y a pas de simple précision : le résultat est un double.§Converts to a real number. MiniLab has no single precision: the result is a double.
F y = single(x)§x est la valeur à convertir.§x is the value to convert.
E c = class(single(2.5))§Affiche 'double'.§Shows 'double'.
V double
@logical
B Transforme des nombres en vrai/faux : 0 devient faux, tout le reste vrai. Sert surtout à fabriquer des masques.§Turns numbers into true/false: 0 becomes false, anything else true. Mostly used to build masks.
F tf = logical(x)§x est un nombre ou un tableau.§x is a number or array.
E v = [10 20 30]; w = v(logical([1 0 1]))§Garde le 1er et le 3e : 10 et 30.§Keeps the 1st and 3rd: 10 and 30.
V true false find
@int8,int16,int32,int64
B Crée un entier signé de type {n}. La valeur est arrondie ; au-delà des limites, elle reste bloquée au bord.§Creates a signed integer of type {n}. The value is rounded; beyond the limits it saturates.
F y = {n}(x)§x est un nombre ou un tableau.§x is a number or array.
E a = {n}(-2.5), b = {n}(7) / {n}(2)§Les demis s'arrondissent en s'éloignant de zéro : -3 et 4.§Halves round away from zero: -3 and 4.
X Erreur « Opération impossible entre » deux types.§Error saying the operation is impossible between two types.§On ne mélange pas deux types entiers : convertissez-les dans le même.§Two integer types cannot be mixed: convert to the same one.
V intmax intmin double idivide
@uint8,uint16,uint32,uint64
B Crée un entier positif de type {n}. La valeur est arrondie ; les négatifs deviennent 0.§Creates a non-negative integer of type {n}. The value is rounded; negatives become 0.
F y = {n}(x)§x est un nombre ou un tableau.§x is a number or array.
E d = {n}(3) - {n}(10)§La soustraction s'arrête à 0 au lieu de devenir négative.§Subtraction stops at 0 instead of going negative.
V intmax int32 double
@intmax,intmin
B Donne la limite d'un type entier : intmax la plus grande valeur, intmin la plus petite.§Gives the limit of an integer type: intmax the largest value, intmin the smallest.
F m = {n}§Sans argument : la limite de int32.§No argument: the int32 limit.
F m = {n}('type')§'type' est 'int8', 'uint16', 'int64', etc.§'type' is 'int8', 'uint16', 'int64', etc.
E m = {n}('int16')§Limite des entiers sur 16 bits.§Limit of 16-bit integers.
V realmax flintmax int32
@dec2bin
B Écrit un entier positif en binaire, sous forme de texte.§Writes a non-negative integer in binary, as text.
F s = dec2bin(n)§n est un entier ou un vecteur (une ligne de texte par nombre).§n is an integer or vector (one text row per number).
F s = dec2bin(n, largeur)§Complète avec des zéros à gauche jusqu'à la largeur voulue.§Pads with leading zeros to the wanted width.
E s = dec2bin(13, 8)§Donne '00001101'.§Gives '00001101'.
X Erreur avec un nombre négatif.§Error with a negative number.§Seuls les entiers positifs ou nuls sont acceptés.§Only non-negative integers are accepted.
V bin2dec dec2hex dec2base
@dec2hex
B Écrit un entier positif en hexadécimal (base 16), sous forme de texte.§Writes a non-negative integer in hexadecimal (base 16), as text.
F s = dec2hex(n)§n est un entier ou un vecteur.§n is an integer or a vector.
F s = dec2hex(n, largeur)§largeur fixe le nombre minimal de chiffres.§largeur sets the minimum number of digits.
E s = [dec2hex(255, 2) dec2hex(128, 2) dec2hex(0, 2)]§Code couleur d'un orange : 'FF8000'.§Color code of an orange: 'FF8000'.
V hex2dec dec2bin
@bin2dec
B Lit un texte écrit en base 2 (bin2dec) ou 16 (hex2dec) et donne le nombre ordinaire.§Reads a text written in base 2 (bin2dec) or 16 (hex2dec) and gives the ordinary number.
F n = bin2dec(s)§s est le texte ; les espaces sont ignorés.§s is the text; spaces are ignored.
E n = bin2dec('1111 1111')§Huit bits à 1 : 255.§Eight bits set: 255.
V dec2bin dec2hex base2dec
@hex2dec
B Lit un texte écrit en base 2 (bin2dec) ou 16 (hex2dec) et donne le nombre ordinaire.§Reads a text written in base 2 (bin2dec) or 16 (hex2dec) and gives the ordinary number.
F n = hex2dec(s)§s est le texte ; les espaces sont ignorés.§s is the text; spaces are ignored.
E n = hex2dec('1F4')§Donne 500.§Gives 500.
V dec2bin dec2hex base2dec
@dec2base
B Convertit entre nombre ordinaire et écriture dans une base de 2 à 36.§Converts between ordinary numbers and writing in a base from 2 to 36.
F r = dec2base(x, base)§x est un entier positif, base un entier de 2 à 36 ; r est un texte.§x is a non-negative integer, base from 2 to 36; r is text.
E r = dec2base(100, 8)§100 en base 8 s'écrit '144'.§100 in base 8 is '144'.
V dec2bin dec2hex
@base2dec
B Convertit entre nombre ordinaire et écriture dans une base de 2 à 36.§Converts between ordinary numbers and writing in a base from 2 to 36.
F n = base2dec(s, base)§s est le texte à lire, base sa base.§s is the text to read, base its base.
E n = base2dec('2101', 3)§Donne 64.§Gives 64.
V dec2bin dec2hex
@int2str
B Arrondit à l'entier puis transforme en texte, pour composer des messages.§Rounds to an integer then turns into text, to build messages.
F s = int2str(x)§x est un nombre ou un tableau.§x is a number or array.
E s = ['Score : ' int2str(17.8)]§Donne 'Score : 18'.§Gives 'Score : 18'.
X int2str(2.5) donne '2'.§int2str(2.5) gives '2'.§MiniLab arrondit les demis vers le pair : écrivez int2str(round(x)).§MiniLab rounds halves to even: write int2str(round(x)).
V num2str sprintf round
@mat2str
B Écrit une matrice comme le code qui la recrée : utile pour la recopier ou l'afficher sur une ligne.§Writes a matrix as the code that recreates it: useful to copy it or show it on one line.
F s = mat2str(A)§A est une matrice numérique ou logique ; s est un texte.§A is a numeric or logical matrix; s is text.
E s = mat2str(eye(2))§Donne '[1 0;0 1]'.§Gives '[1 0;0 1]'.
X mat2str(A, 3) ne réduit pas le nombre de chiffres.§mat2str(A, 3) does not reduce the digits.§MiniLab ignore la précision : arrondissez avant, mat2str(round(A, 2)).§MiniLab ignores the precision: round first, mat2str(round(A, 2)).
V num2str str2num disp
@str2num
B Lit un texte contenant un nombre, un calcul simple ou une liste, et en donne la valeur.§Reads a text holding a number, a simple calculation or a list, and gives its value.
F x = str2num(s)§s est le texte, par exemple '[1 2 3]' ou '2+3'.§s is the text, such as '[1 2 3]' or '2+3'.
E v = str2num('[4 8 15]'); total = sum(v)§Le texte devient un vecteur : total 27.§The text becomes a vector: total 27.
X Un texte illisible donne NaN.§Unreadable text gives NaN.§Vérifiez avec isnan ; pour un seul nombre, préférez str2double.§Check with isnan; for a single number prefer str2double.
V str2double num2str
@char
B Fabrique du texte à partir de codes de caractères, ou empile plusieurs textes en lignes de même longueur.§Builds text from character codes, or stacks several texts into rows of equal length.
F s = char(codes)§codes est un nombre ou vecteur de codes (65 = 'A').§codes is a number or vector of codes (65 = 'A').
F c = char('a', 'bb')§Chaque texte devient une ligne, complétée par des espaces.§Each text becomes a row, padded with spaces.
E alphabet = char('a':'z' - 32)§En retirant 32 aux codes, on obtient les majuscules.§Subtracting 32 from the codes gives capitals.
V double cellstr string upper
@string
B Transforme une valeur en texte. MiniLab ne distingue pas "string" et texte en caractères.§Turns a value into text. MiniLab does not distinguish strings from character text.
F s = string(x)§x est un nombre ou un texte.§x is a number or text.
E s = ['Total : ' string(42)]§Le nombre est collé au texte.§The number is joined to the text.
X class(string(1)) répond 'char'.§class(string(1)) answers 'char'.§Il n'y a pas de type string séparé ; pour un tableau de textes, utilisez une cellule {'a','b'}.§There is no separate string type; for a list of texts use a cell {'a','b'}.
V num2str sprintf char
@strfind
B Cherche un morceau de texte et donne toutes les positions où il commence.§Searches for a piece of text and gives every position where it starts.
F i = strfind(s, motif)§s est le texte, motif ce qu'on cherche ; i est vide si rien n'est trouvé.§s is the text, motif what we look for; i is empty if nothing is found.
E i = strfind('abracadabra', 'abra'), trouve = ~isempty(i)§Positions 1 et 8.§Positions 1 and 8.
V contains regexp count strrep
@deblank
B Enlève les espaces à la fin d'un texte ; ceux du début restent.§Removes spaces at the end of a text; leading ones stay.
F r = deblank(s)§s est le texte à nettoyer.§s is the text to clean.
E s = ['<' deblank('titre    ') '>']§Les espaces de droite disparaissent : '<titre>'.§The trailing spaces vanish: '<titre>'.
X Les espaces du début sont toujours là.§Leading spaces are still there.§Utilisez strtrim, qui nettoie les deux côtés.§Use strtrim, which cleans both ends.
V strtrim blanks
@strcmpi
B Compare deux textes sans tenir compte des majuscules.§Compares two texts ignoring upper and lower case.
F tf = strcmpi(a, b)§a et b sont des textes ; si l'un est une cellule, on obtient un résultat par case.§a and b are texts; if one is a cell, one result per cell.
E tf = strcmpi({'OUI', 'non', 'Oui'}, 'oui')§Donne 1 0 1.§Gives 1 0 1.
X == donne une erreur ou compare lettre par lettre.§== raises an error or compares letter by letter.§Pour des textes, utilisez strcmp ou strcmpi.§For texts use strcmp or strcmpi.
V strcmp lower
@strncmp
B Compare seulement le début de deux textes ; la version avec i ignore la casse.§Compares only the beginning of two texts; the i version ignores case.
F tf = strncmp(a, b, n)§a et b sont les textes, n le nombre de caractères comparés.§a and b are the texts, n the number of characters compared.
E tf = strncmp({'data1.csv', 'Data2.csv', 'note.txt'}, 'data', 4)§Seul le premier commence par 'data' en minuscules.§Only the first begins with lowercase 'data'.
X Faux alors que le début est identique.§False although the beginning matches.§Si un texte a moins de n caractères, la réponse est fausse.§If a text is shorter than n characters, the answer is false.
V strcmp startsWith
@strncmpi
B Compare seulement le début de deux textes ; la version avec i ignore la casse.§Compares only the beginning of two texts; the i version ignores case.
F tf = strncmpi(a, b, n)§a et b sont les textes, n le nombre de caractères comparés.§a and b are the texts, n the number of characters compared.
E tf = strncmpi({'data1.csv', 'Data2.csv', 'note.txt'}, 'data', 4)§Les deux premiers conviennent.§The first two match.
X Faux alors que le début est identique.§False although the beginning matches.§Si un texte a moins de n caractères, la réponse est fausse.§If a text is shorter than n characters, the answer is false.
V strcmp startsWith
@startsWith
B Vérifie avec startsWith le début ou la fin d'un texte.§Checks the beginning or end of a text with startsWith.
F tf = startsWith(s, motif)§s est un texte ou une cellule ; motif peut être une cellule de plusieurs choix.§s is a text or cell; motif may be a cell of several choices.
E tf = startsWith({'img01', 'doc', 'img02'}, 'img')§Donne 1 0 1.§Gives 1 0 1.
X L'option 'IgnoreCase' n'a pas d'effet.§The 'IgnoreCase' option has no effect.§Comparez en minuscules : startsWith(lower(s), motif).§Compare in lowercase: startsWith(lower(s), motif).
V contains strncmp regexp
@endsWith
B Vérifie avec endsWith le début ou la fin d'un texte.§Checks the beginning or end of a text with endsWith.
F tf = endsWith(s, motif)§s est un texte ou une cellule ; motif peut être une cellule de plusieurs choix.§s is a text or cell; motif may be a cell of several choices.
E tf = endsWith('photo.jpg', {'.png', '.jpg'})§Vrai : l'une des deux extensions convient.§True: one of the two extensions fits.
X L'option 'IgnoreCase' n'a pas d'effet.§The 'IgnoreCase' option has no effect.§Comparez en minuscules : endsWith(lower(s), motif).§Compare in lowercase: endsWith(lower(s), motif).
V contains strncmp regexp
@reverse
B Écrit un texte à l'envers.§Writes a text backwards.
F r = reverse(s)§s est un texte ou une cellule de textes.§s is a text or cell of texts.
E mot = 'kayak'; palindrome = strcmp(mot, reverse(mot))§Vrai : le mot se lit dans les deux sens.§True: the word reads both ways.
V flip fliplr
@erase
B Retire d'un texte toutes les occurrences d'un motif.§Removes every occurrence of a pattern from a text.
F r = erase(s, motif)§s est le texte, motif ce qu'il faut supprimer.§s is the text, motif what to remove.
E tel = erase('509-37-12-00', '-')§Numéro sans tirets.§The number without dashes.
V strrep regexprep count
@count
B Compte combien de fois un motif apparaît dans un texte, sans chevauchement.§Counts how many times a pattern appears in a text, without overlap.
F r = count(s, motif)§s est le texte (ou une cellule), motif ce qu'on compte.§s is the text (or a cell), motif what we count.
E n = count('le chat et le chien', 'le')§Donne 2.§Gives 2.
V strfind contains erase
@extractBefore
B Récupère avec extractBefore la partie d'un texte située d'un côté d'un repère.§Gets with extractBefore the part of a text on one side of a marker.
F r = extractBefore(s, motif)§s est le texte, motif le repère (la première occurrence compte).§s is the text, motif the marker (the first occurrence counts).
E nom = extractBefore('rapport.pdf', '.')§Le nom sans extension : 'rapport'.§The name without extension: 'rapport'.
X Le repère est absent et on récupère tout le texte.§The marker is absent and the whole text is returned.§Testez d'abord contains(s, motif). Une position numérique n'est pas acceptée : utilisez s(1:k).§Test contains(s, motif) first. A numeric position is not accepted: use s(1:k).
V split contains strfind
@extractAfter
B Récupère avec extractAfter la partie d'un texte située d'un côté d'un repère.§Gets with extractAfter the part of a text on one side of a marker.
F r = extractAfter(s, motif)§s est le texte, motif le repère (la première occurrence compte).§s is the text, motif the marker (the first occurrence counts).
E domaine = extractAfter('ana@exemple.org', '@')§Donne 'exemple.org'.§Gives 'exemple.org'.
X Le repère est absent et on récupère tout le texte.§The marker is absent and the whole text is returned.§Testez d'abord contains(s, motif). Une position numérique n'est pas acceptée : utilisez s(1:k).§Test contains(s, motif) first. A numeric position is not accepted: use s(1:k).
V split contains strfind
@isspace
B Examine un texte caractère par caractère avec isspace et répond vrai ou faux pour chacun.§Examines a text character by character with isspace and answers true or false for each.
F tf = isspace(s)§s est le texte ; tf a la même longueur.§s is the text; tf has the same length.
E s = 'a b c'; s(isspace(s)) = []§Supprime tous les espaces : 'abc'.§Removes every space: 'abc'.
V isstrprop
@isletter
B Examine un texte caractère par caractère avec isletter et répond vrai ou faux pour chacun.§Examines a text character by character with isletter and answers true or false for each.
F tf = isletter(s)§s est le texte ; tf a la même longueur.§s is the text; tf has the same length.
E n = sum(isletter('R2-D2'))§Deux lettres.§Two letters.
V isstrprop
@isdigit
B Examine un texte caractère par caractère avec isdigit et répond vrai ou faux pour chacun.§Examines a text character by character with isdigit and answers true or false for each.
F tf = isdigit(s)§s est le texte ; tf a la même longueur.§s is the text; tf has the same length.
E s = 'Lot 42B'; chiffres = s(isdigit(s))§Garde les chiffres : '42'.§Keeps the digits: '42'.
V isstrprop
@isstrprop
B Teste chaque caractère d'un texte selon la catégorie demandée.§Tests each character of a text against the requested category.
F tf = isstrprop(s, categorie)§categorie : 'alpha', 'digit', 'alphanum', 'upper', 'lower', 'wspace' ou 'punct'.§categorie: 'alpha', 'digit', 'alphanum', 'upper', 'lower', 'wspace' or 'punct'.
E mdp = 'Soleil8'; solide = any(isstrprop(mdp, 'upper')) && any(isstrprop(mdp, 'digit'))§Vérifie la présence d'une majuscule et d'un chiffre.§Checks for a capital and a digit.
V isletter isspace isdigit
@regexp,regexpi
B Recherche avec une expression régulière, un mini-langage de motifs (\d = chiffre, \w = lettre, + = répété). regexpi ignore la casse.§Searches with a regular expression, a small pattern language (\d = digit, \w = letter, + = repeated). regexpi ignores case.
F i = {n}(s, motif)§Positions de début de chaque correspondance.§Start positions of each match.
F r = {n}(s, motif, 'match')§Les textes trouvés, en cellule ; autres choix : 'tokens', 'names', 'split' ; ajoutez 'once' pour la première seulement.§The found texts, as a cell; other choices: 'tokens', 'names', 'split'; add 'once' for the first only.
E t = {n}('prix: 25 HTG', '(\d+)\s*(\w+)', 'tokens', 'once')§Les parenthèses isolent le montant et la monnaie.§Parentheses isolate the amount and the currency.
X Le point correspond à n'importe quel caractère.§The dot matches any character.§Pour un vrai point, écrivez \. dans le motif.§For a real dot write \. in the pattern.
V regexprep strfind split
@regexprep
B Remplace tout ce qui correspond à un motif (expression régulière).§Replaces everything matching a pattern (regular expression).
F r = regexprep(s, motif, remplacement)§$1, $2… dans le remplacement reprennent les groupes entre parenthèses.§$1, $2… in the replacement reuse the bracketed groups.
E r = regexprep('trop    d''espaces', '\s+', ' ')§Réduit les espaces répétés à un seul.§Collapses repeated spaces into one.
V regexp strrep erase
@cellstr
B Transforme un tableau de caractères à plusieurs lignes en cellule, une case par ligne, sans les espaces de fin.§Turns a multi-row character array into a cell, one entry per row, without trailing spaces.
F c = cellstr(s)§s est le tableau de texte.§s is the character array.
E c = cellstr(['lun'; 'mar'; 'mer']); premier = c{1}§Trois textes indépendants.§Three separate texts.
V char iscellstr
@num2cell
B Range chaque élément d'un tableau dans sa propre case de cellule. Utile pour mêler ensuite des nombres et du texte.§Puts each element of an array into its own cell. Useful to later mix numbers and text.
F r = num2cell(x)§x est un tableau ; r est une cellule de même taille.§x is an array; r is a cell of the same size.
E c = num2cell([12 15 9])§Trois cases contenant chacune un nombre.§Three cells holding one number each.
V cell struct2cell iscell
@cell2mat
B Recolle le contenu d'une cellule en une seule matrice.§Glues the contents of a cell back into one matrix.
F r = cell2mat(c)§c est une cellule de nombres (ou de textes) dont les blocs s'emboîtent.§c is a cell of numbers (or texts) whose blocks fit together.
E m = cell2mat({[1; 2], [3 4; 5 6]})§Les blocs côte à côte donnent une matrice 2×3.§Side-by-side blocks give a 2×3 matrix.
V cell struct2cell iscell
@numfields
B Compte les champs d'une structure.§Counts the fields of a structure.
F r = numfields(s)§s est une structure ; r est un nombre. Pour les noms, utilisez fieldnames.§s is a structure; r is a number. For the names use fieldnames.
E p.nom = 'Ana'; p.age = 20; p.ville = 'Jacmel'; n = numfields(p)§Trois champs.§Three fields.
V fieldnames isfield
@setfield
B Accède à un champ dont le nom est contenu dans un texte, par exemple choisi par l'utilisateur.§Accesses a field whose name is held in a text, for instance chosen by the user.
F s2 = setfield(s, 'champ', valeur)§Renvoie une copie de s avec le champ écrit ; s ne change pas.§Returns a copy of s with the field written; s is unchanged.
E s = struct(); matiere = 'maths'; s = setfield(s, matiere, 17)§Crée le champ maths.§Creates the maths field.
X La structure n'a pas changé.§The structure did not change.§Récupérez le résultat : s = setfield(s, ...).§Keep the result: s = setfield(s, ...).
V isfield fieldnames rmfield
@getfield
B Accède à un champ dont le nom est contenu dans un texte, par exemple choisi par l'utilisateur.§Accesses a field whose name is held in a text, for instance chosen by the user.
F v = getfield(s, 'champ')§v est le contenu du champ demandé.§v is the content of the requested field.
E s.x = 3; s.y = 4; champ = 'y'; v = getfield(s, champ)§Lit le champ dont le nom est dans la variable : 4.§Reads the field named by the variable: 4.
X Erreur « Champ inexistant ».§Error saying the field does not exist.§Testez avec isfield(s, champ).§Test with isfield(s, champ).
V isfield fieldnames rmfield
@rmfield
B Renvoie une structure sans le champ désigné.§Returns a structure without the named field.
F s2 = rmfield(s, 'champ')§s est la structure, 'champ' le nom à retirer.§s is the structure, 'champ' the name to remove.
E p = struct('nom', 'Ben', 'code', 1234); p = rmfield(p, 'code')§Retire une donnée à ne pas afficher.§Removes data that should not be shown.
X Erreur si le champ n'existe pas.§Error when the field does not exist.§Testez avec isfield d'abord.§Test with isfield first.
V fieldnames isfield
@orderfields
B Range les champs d'une structure par ordre alphabétique.§Sorts the fields of a structure alphabetically.
F s2 = orderfields(s)§s est la structure ; les valeurs suivent leurs noms.§s is the structure; values follow their names.
E s = orderfields(struct('poire', 3, 'banane', 5, 'kaki', 1))§Affiche banane, kaki, poire.§Shows banane, kaki, poire.
V fieldnames isfield
@struct2cell
B Extrait les valeurs d'une structure dans une cellule en colonne, sans les noms.§Extracts the values of a structure into a column cell, without the names.
F c = struct2cell(s)§s est une structure simple ; c suit l'ordre des champs.§s is a single structure; c follows the field order.
E s = struct('a', 4, 'b', 9); total = sum(cell2mat(struct2cell(s)))§Additionne les valeurs de tous les champs : 13.§Adds the values of all fields: 13.
V fieldnames cell struct
@cell2struct
B Construit une structure à partir d'une cellule de valeurs et d'une liste de noms.§Builds a structure from a cell of values and a list of names.
F s = cell2struct(valeurs, noms, dim)§valeurs et noms sont des cellules de même longueur ; dim est la dimension le long de laquelle sont les champs (1 : colonne, 2 : ligne).§valeurs and noms are cells of equal length; dim is the dimension holding the fields (1: column, 2: row).
E s = cell2struct({'Léa', 19}, {'nom', 'age'}, 2)§Les valeurs sont en ligne, donc dim = 2.§Values are in a row, so dim = 2.
V fieldnames cell struct
@bsxfun
B Applique une opération entre deux tableaux en répétant automatiquement la dimension qui ne contient qu'un élément.§Applies an operation between two arrays, automatically repeating any dimension holding a single element.
F C = bsxfun(f, A, B)§f est une fonction à deux entrées (@plus, @times…), A et B les tableaux.§f is a two-input function (@plus, @times…), A and B the arrays.
E T = bsxfun(@times, (1:5)', 1:5)§Table de multiplication 5×5.§A 5×5 multiplication table.
V plus times repmat arrayfun
@func2str
B Passe d'une fonction à son texte et inversement : utile pour l'afficher ou la choisir à partir d'un texte.§Goes from a function to its text and back: useful to display it or pick it from a text.
F r = func2str(f)§f est une poignée de fonction ; r est son écriture en texte.§f is a function handle; r is its text form.
E f = @(t) 3*t + 2; titre = ['y = ' func2str(f)]§Titre construit à partir de la formule.§A title built from the formula.
V feval
@str2func
B Passe d'une fonction à son texte et inversement : utile pour l'afficher ou la choisir à partir d'un texte.§Goes from a function to its text and back: useful to display it or pick it from a text.
F f = str2func(s)§s est un nom de fonction ('cos') ou une formule '@(x) ...' ; f s'utilise comme une fonction.§s is a function name ('cos') or a formula '@(x) ...'; f is used like a function.
E f = str2func('@(x) x.^2 - 1'); y = f([1 2 3])§Donne 0 3 8.§Gives 0 3 8.
V feval
@deal
B Affecte plusieurs variables en une seule ligne.§Assigns several variables in a single line.
F [a, b] = deal(x, y)§a reçoit x, b reçoit y.§a receives x, b receives y.
F [a, b] = deal(x)§Avec une seule entrée, chaque sortie reçoit x.§With a single input, every output receives x.
E a = 1; b = 2; [a, b] = deal(b, a)§Échange deux variables.§Swaps two variables.
V size
@nargin
B Dans une fonction, indique combien d'arguments l'appelant a donnés. Sert à fournir des valeurs par défaut.§Inside a function, tells how many arguments the caller gave. Used to supply default values.
F nargin§Aucun argument ; à utiliser dans un fichier de fonction.§No argument; use it inside a function file.
E function r = saluer(nom), if nargin < 1, nom = 'ami'; end, r = ['Bonjour ' nom]; end§nom prend une valeur par défaut s'il manque.§nom gets a default value when missing.
V exist nargin nargout
@nargout
B Dans une fonction, indique combien de résultats l'appelant demande. Permet d'éviter un calcul inutile.§Inside a function, tells how many results the caller asks for. Lets you skip useless work.
F nargout§Aucun argument ; à utiliser dans un fichier de fonction.§No argument; use it inside a function file.
E function [s, m] = bilan(v), s = sum(v); if nargout > 1, m = mean(v); end, end§La moyenne n'est calculée que si elle est demandée.§The mean is computed only when requested.
V exist nargin nargout
@warning
B Signale un problème sans arrêter le programme, contrairement à error.§Reports a problem without stopping the program, unlike error.
F warning('message')§Affiche « Attention : message ».§Shows the message as a warning.
F warning('format %d', valeur)§Le message est composé comme avec fprintf.§The message is built as with fprintf.
E stock = 2; if stock < 5, warning('Stock bas : %d', stock), end§Le programme continue après l'avertissement.§The program goes on after the warning.
X warning('off') affiche « off » au lieu de couper les avertissements.§warning('off') prints "off" instead of silencing warnings.§MiniLab ne permet pas de désactiver les avertissements.§MiniLab cannot turn warnings off.
V error disp fprintf
@exist
B Dit si un nom est déjà utilisé, et par quoi.§Tells whether a name is already used, and by what.
F r = exist('nom')§r vaut 1 (variable), 2 (fichier .m du dossier courant), 5 (fonction de MiniLab) ou 0 (rien).§r is 1 (variable), 2 (.m file in the current folder), 5 (MiniLab function) or 0 (nothing).
E if ~exist('compteur'), compteur = 0; end, compteur = compteur + 1§Crée la variable seulement la première fois.§Creates the variable only the first time.
V isvarname isfield who
@isvarname
B Vérifie qu'un texte peut servir de nom de variable : une lettre d'abord, puis lettres, chiffres ou _.§Checks that a text can be a variable name: a letter first, then letters, digits or _.
F tf = isvarname('nom')§Répond vrai ou faux.§Answers true or false.
E a = isvarname('note_2'), b = isvarname('2note')§Un nom ne commence pas par un chiffre.§A name cannot start with a digit.
V exist iskeyword isvarname
@iskeyword
B Vérifie si un texte est un mot réservé du langage (if, for, end…).§Checks whether a text is a reserved word of the language (if, for, end…).
F tf = iskeyword('mot')§Répond vrai ou faux ; le mot est obligatoire.§Answers true or false; the word is required.
E a = iskeyword('while'), b = iskeyword('pi')§pi est une fonction, pas un mot réservé.§pi is a function, not a reserved word.
V exist iskeyword isvarname
@pause
B Fait attendre le programme, par exemple entre deux étapes d'une animation.§Makes the program wait, for example between two steps of an animation.
F pause(secondes)§Durée d'attente, qui peut être décimale.§Waiting time, which may be fractional.
E for k = 3:-1:1, disp(k), pause(0.2), end§Un compte à rebours.§A countdown.
V tic toc input
@display
B Affiche une valeur précédée de son nom, comme quand on omet le point-virgule.§Shows a value with its name, as when the semicolon is omitted.
F display(x)§x est une variable ou une valeur (affichée alors sous le nom ans).§x is a variable or a value (then shown as ans).
E total = 4*25; display(total)§Affiche total = 100.§Shows total = 100.
V disp fprintf
@format
B Règle le nombre de décimales à l'écran. La valeur en mémoire ne change pas.§Sets how many decimals are shown. The stored value does not change.
F format long§Beaucoup de chiffres.§Many digits.
F format short§4 décimales, le réglage habituel.§4 decimals, the usual setting.
F format§Sans rien : revient au réglage habituel.§With nothing: back to the usual setting.
E format bank; prix = 1234.5678, format short§Deux décimales, comme pour de l'argent.§Two decimals, as for money.
E format rat; r = 0.75, format short§Affiche la fraction 3/4.§Shows the fraction 3/4.
V disp fprintf num2str
@more
B Accepté pour la compatibilité avec les scripts MATLAB : MiniLab n'interrompt pas l'affichage page par page.§Accepted for compatibility with MATLAB scripts: MiniLab does not page the output.
F more off§Sans effet visible.§No visible effect.
E more off; disp(1:5)§Un script MATLAB commençant ainsi fonctionne.§A MATLAB script starting this way works.
V exist pwd
@ver
B Indique le nom du logiciel : MiniLab.§Tells the name of the software: MiniLab.
F ver§Écrit le nom ; il n'y a pas de liste de boîtes à outils.§Prints the name; there is no toolbox list.
E ver§Affiche MiniLab.§Shows MiniLab.
V exist pwd
@version
B Renvoie le texte qui identifie le logiciel.§Returns the text identifying the software.
F v = version§v est un texte.§v is a text.
E v = version; est_minilab = strcmp(v, 'MiniLab')§Permet à un script de savoir qu'il tourne dans MiniLab.§Lets a script know it runs in MiniLab.
V exist pwd
@computer
B Donne un code qui identifie le type de système de l'ordinateur.§Gives a code identifying the computer's system type.
F c = computer§c est un texte, différent sous Windows, Mac et Linux.§c is a text, different on Windows, Mac and Linux.
E c = computer§Affiche le code de votre système.§Shows the code of your system.
V exist pwd
@plus
B plus est la forme « fonction » d'un opérateur élément par élément. Elle sert quand il faut passer une opération à bsxfun ou arrayfun.§plus is the function form of an element-wise operator. Used when an operation must be passed to bsxfun or arrayfun.
F c = plus(a, b)§a et b sont des tableaux de même taille, ou des nombres seuls.§a and b are arrays of the same size, or single numbers.
E c = plus([1 2], [10; 20])§Comme a + b : les dimensions se répètent, résultat 2×2.§Like a + b: dimensions expand, 2×2 result.
V bsxfun arrayfun
@minus
B minus est la forme « fonction » d'un opérateur élément par élément. Elle sert quand il faut passer une opération à bsxfun ou arrayfun.§minus is the function form of an element-wise operator. Used when an operation must be passed to bsxfun or arrayfun.
F c = minus(a, b)§a et b sont des tableaux de même taille, ou des nombres seuls.§a and b are arrays of the same size, or single numbers.
E ecarts = minus([14 11 17], 12)§Comme v - 12 : 2 -1 5.§Like v - 12: 2 -1 5.
V bsxfun arrayfun
@times
B times est la forme « fonction » d'un opérateur élément par élément. Elle sert quand il faut passer une opération à bsxfun ou arrayfun.§times is the function form of an element-wise operator. Used when an operation must be passed to bsxfun or arrayfun.
F c = times(a, b)§a et b sont des tableaux de même taille, ou des nombres seuls.§a and b are arrays of the same size, or single numbers.
E c = times([2 3 4], [5 6 7])§Comme .* : 10 18 28.§Like .*: 10 18 28.
V bsxfun arrayfun
@rdivide
B rdivide est la forme « fonction » d'un opérateur élément par élément. Elle sert quand il faut passer une opération à bsxfun ou arrayfun.§rdivide is the function form of an element-wise operator. Used when an operation must be passed to bsxfun or arrayfun.
F c = rdivide(a, b)§a et b sont des tableaux de même taille, ou des nombres seuls.§a and b are arrays of the same size, or single numbers.
E c = rdivide([10 20 30], [2 5 10])§Comme ./ : 5 4 3.§Like ./: 5 4 3.
V bsxfun arrayfun
@ldivide
B ldivide est la forme « fonction » d'un opérateur élément par élément. Elle sert quand il faut passer une opération à bsxfun ou arrayfun.§ldivide is the function form of an element-wise operator. Used when an operation must be passed to bsxfun or arrayfun.
F c = ldivide(a, b)§a et b sont des tableaux de même taille, ou des nombres seuls.§a and b are arrays of the same size, or single numbers.
E c = ldivide([2 5 10], [10 20 30])§Division « à l'envers » : b divisé par a, donc 5 4 3.§Reversed division: b divided by a, so 5 4 3.
X Le quotient est inversé.§The quotient is upside down.§ldivide(a, b) calcule b ./ a.§ldivide(a, b) computes b ./ a.
V bsxfun arrayfun
@mtimes
B Forme fonction du produit matriciel A*B (lignes par colonnes).§Function form of the matrix product A*B (rows by columns).
F C = mtimes(A, B)§Le nombre de colonnes de A doit égaler le nombre de lignes de B.§The number of columns of A must equal the number of rows of B.
E s = mtimes([2 3], [4; 5])§Produit ligne par colonne : 2×4 + 3×5 = 23.§Row times column: 2×4 + 3×5 = 23.
V times mpower dot
@mrdivide
B Forme fonction de A/B : cherche x tel que x*B = A.§Function form of A/B: finds x with x*B = A.
F x = mrdivide(A, B)§A et B ont le même nombre de colonnes.§A and B have the same number of columns.
E x = mrdivide([6 8], [2 0; 0 4])§x vaut [3 2].§x is [3 2].
V inv linsolve pinv
@mldivide
B Forme fonction de A\B : résout le système A*x = B.§Function form of A\B: solves the system A*x = B.
F x = mldivide(A, B)§A contient les coefficients, B le second membre.§A holds the coefficients, B the right-hand side.
E x = mldivide([1 1; 1 -1], [10; 2])§Deux nombres de somme 10 et de différence 2 : 6 et 4.§Two numbers with sum 10 and difference 2: 6 and 4.
V inv linsolve pinv
@mpower
B Forme fonction de A^n : multiplie une matrice carrée par elle-même.§Function form of A^n: multiplies a square matrix by itself.
F C = mpower(A, n)§A est une matrice carrée ou un nombre, n l'exposant.§A is a square matrix or a number, n the exponent.
E F = mpower([1 1; 1 0], 10)§Les puissances de cette matrice donnent la suite de Fibonacci (55).§Powers of this matrix give the Fibonacci sequence (55).
V power mtimes expm
@eq
B eq est la forme « fonction » d'une comparaison ; le résultat est vrai ou faux pour chaque élément.§eq is the function form of a comparison; the result is true or false for each element.
F tf = eq(a, b)§a et b sont de même taille, ou l'un est un seul nombre.§a and b have the same size, or one is a single number.
E tf = eq([5 7 5], 5)§Égal à (==) : 1 0 1.§Equal to (==): 1 0 1.
V isequal find any
@lt
B lt est la forme « fonction » d'une comparaison ; le résultat est vrai ou faux pour chaque élément.§lt is the function form of a comparison; the result is true or false for each element.
F tf = lt(a, b)§a et b sont de même taille, ou l'un est un seul nombre.§a and b have the same size, or one is a single number.
E tf = lt([8 10 12], 10)§Strictement inférieur (<) : 1 0 0.§Strictly less (<): 1 0 0.
V isequal find any
@gt
B gt est la forme « fonction » d'une comparaison ; le résultat est vrai ou faux pour chaque élément.§gt is the function form of a comparison; the result is true or false for each element.
F tf = gt(a, b)§a et b sont de même taille, ou l'un est un seul nombre.§a and b have the same size, or one is a single number.
E tf = gt([8 10 12], 10)§Strictement supérieur (>) : 0 0 1.§Strictly greater (>): 0 0 1.
V isequal find any
@le
B le est la forme « fonction » d'une comparaison ; le résultat est vrai ou faux pour chaque élément.§le is the function form of a comparison; the result is true or false for each element.
F tf = le(a, b)§a et b sont de même taille, ou l'un est un seul nombre.§a and b have the same size, or one is a single number.
E tf = le([8 10 12], 10)§Inférieur ou égal (<=) : 1 1 0.§Less or equal (<=): 1 1 0.
V isequal find any
@ge
B ge est la forme « fonction » d'une comparaison ; le résultat est vrai ou faux pour chaque élément.§ge is the function form of a comparison; the result is true or false for each element.
F tf = ge(a, b)§a et b sont de même taille, ou l'un est un seul nombre.§a and b have the same size, or one is a single number.
E tf = ge([8 10 12], 10)§Supérieur ou égal (>=) : 0 1 1.§Greater or equal (>=): 0 1 1.
V isequal find any
@ne
B ne est la forme « fonction » d'une comparaison ; le résultat est vrai ou faux pour chaque élément.§ne is the function form of a comparison; the result is true or false for each element.
F tf = ne(a, b)§a et b sont de même taille, ou l'un est un seul nombre.§a and b have the same size, or one is a single number.
E tf = ne([5 7 5], 5)§Différent de (~=) : 0 1 0.§Different from (~=): 0 1 0.
V isequal find any
@and
B Forme fonction de & : vrai quand les deux conditions sont vraies.§Function form of &: true when both conditions are true.
F tf = and(a, b)§a et b sont logiques ou numériques (0 = faux).§a and b are logical or numeric (0 = false).
E age = [15 22 40]; tf = and(age >= 18, age < 30)§Seul le deuxième est dans la tranche.§Only the second is in the range.
V xor not any all
@or
B Forme fonction de | : vrai quand au moins une condition est vraie.§Function form of |: true when at least one condition is true.
F tf = or(a, b)§a et b sont logiques ou numériques (0 = faux).§a and b are logical or numeric (0 = false).
E x = [-5 3 12]; dehors = or(x < 0, x > 10)§Valeurs hors de l'intervalle : 1 0 1.§Values outside the range: 1 0 1.
V xor not any all
@not
B Forme fonction de ~ : le vrai devient faux et inversement.§Function form of ~: true becomes false and vice versa.
F r = not(a)§a est logique ou numérique.§a is logical or numeric.
E present = [true false true]; absents = find(not(present))§Numéro de l'absent : 2.§Number of the absent one: 2.
V and or xor
@uminus
B Forme fonction du signe moins : change le signe.§Function form of the minus sign: flips the sign.
F r = uminus(a)§a est un nombre ou un tableau.§a is a number or array.
E r = uminus([3 -4 0])§Donne -3 4 0.§Gives -3 4 0.
V and or xor
@who
B Liste les noms des variables en mémoire.§Lists the names of the variables in memory.
F who§Aucun argument ; pour la taille et la classe, utilisez whos.§No argument; for size and class use whos.
E a = 5; nom = 'Ana'; who§Affiche a et nom.§Shows a and nom.
V whos clear exist
"""
