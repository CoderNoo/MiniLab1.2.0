"""Fiches ajoutées en 1.2.7 (même format que fiches.py). « # clé » seul revient à une catégorie existante."""

EXTRA = r"""
# erreurs§Erreurs et validation§Errors and validation
narginchk§narginchk(minimum, maximum)§Vérifie, au début d'une fonction, le nombre d'arguments reçus ; sinon l'erreur est claire.§Checks, at the top of a function, how many arguments were received; otherwise a clear error is raised.§try, narginchk(2, 3), catch e, disp(e.message), end
nargoutchk§nargoutchk(minimum, maximum)§Vérifie le nombre de sorties demandées à une fonction.§Checks how many outputs were requested from a function.§
assert§assert(condition) // assert(condition, 'message')§Arrête le programme avec un message si la condition est fausse : un garde-fou très pratique.§Stops the program with a message if the condition is false: a very handy safeguard.§try, assert(1 > 2, 'x doit être positif'), catch e, disp(e.message), end
MException§ME = MException('id:court', 'Message %d', valeur)§Crée un objet d'erreur (champs identifier, message) à lancer avec throw ou error.§Creates an error object (fields identifier, message) to raise with throw or error.§ME = MException('app:valeur', 'Valeur %d refusée', 7); disp(ME.message)
rethrow,throw,throwAsCaller§{n}(ME)§Relance une erreur déjà attrapée par try/catch, pour que l'appelant la traite.§Raises again an error already caught by try/catch, so the caller can handle it.§try, try, error('a:b', 'interne'); catch e, rethrow(e); end, catch e2, disp(e2.message), end
getReport§texte = getReport(ME)§Renvoie le message d'une erreur attrapée sous forme de texte.§Returns the message of a caught error as text.§try, error('oups'), catch e, disp(getReport(e)), end
print_usage§print_usage()§Dans votre fonction : signale que la fonction a été appelée de façon incorrecte.§Inside your function: reports that it was called incorrectly.§
validateattributes§validateattributes(x, {'numeric'}, {'positive', 'scalar'})§Vérifie la classe et les propriétés d'une valeur (positive, scalar, integer, vector, nonempty…).§Checks the class and properties of a value (positive, scalar, integer, vector, nonempty…).§validateattributes(5, {'numeric'}, {'positive', 'scalar'}); disp('ok')
validatestring§s = validatestring(texte, {'choix1', 'choix2'})§Accepte une abréviation et renvoie le choix complet, ou une erreur si rien ne correspond.§Accepts an abbreviation and returns the full choice, or an error if nothing matches.§validatestring('lin', {'linear', 'cubic'})

# statistiques
normpdf§y = normpdf(x, mu, sigma)§Densité de la loi normale (par défaut moyenne 0, écart type 1) : la hauteur de la courbe en cloche en x.§Normal distribution density (default mean 0, standard deviation 1): the height of the bell curve at x.§normpdf(0)
normcdf§p = normcdf(x, mu, sigma)§Probabilité qu'une variable normale soit inférieure ou égale à x (par défaut moyenne 0, écart type 1).§Probability that a normal variable is less than or equal to x (default mean 0, standard deviation 1).§normcdf(1.96)
norminv§x = norminv(p, mu, sigma)§Fonction inverse de normcdf : la valeur x dont la probabilité cumulée vaut p.§Inverse of normcdf: the value x whose cumulative probability is p.§norminv(0.975)
binopdf§y = binopdf(x, n, p)§Probabilité d'obtenir exactement x succès en n essais, chacun réussissant avec la probabilité p.§Probability of exactly x successes in n trials, each succeeding with probability p.§binopdf(3, 10, 0.5)
poisscdf§p = poisscdf(x, lambda)§Probabilité qu'une variable de Poisson de moyenne lambda soit inférieure ou égale à x.§Probability that a Poisson variable with mean lambda is less than or equal to x.§poisscdf(2, 3)
tinv§t = tinv(p, nu)§Valeur de la loi de Student à nu degrés de liberté dont la probabilité cumulée vaut p (utile pour les intervalles de confiance).§Student t value with nu degrees of freedom whose cumulative probability is p (useful for confidence intervals).§tinv(0.975, 10)
chi2cdf§p = chi2cdf(x, nu)§Probabilité cumulée de la loi du khi-deux à nu degrés de liberté.§Cumulative probability of the chi-square distribution with nu degrees of freedom.§chi2cdf(3.84, 1)
ttest§[h, p, ci, stats] = ttest(x, m) // ttest(x, m, 'Alpha', 0.01)§Test t sur un échantillon : la moyenne de x est-elle différente de m (0 par défaut) ? h vaut 1 si oui au seuil alpha (0,05 par défaut) ; p est la probabilité critique, ci l'intervalle de confiance de la moyenne.§One-sample t-test: does the mean of x differ from m (0 by default)? h is 1 if so at level alpha (0.05 by default); p is the p-value, ci the confidence interval of the mean.§[h, p] = ttest([5.1 4.9 5.6 5.8 6.1 5.3], 5)
ttest2§[h, p, ci, stats] = ttest2(x, y)§Test t sur deux échantillons indépendants (variances supposées égales) : leurs moyennes diffèrent-elles ? Mêmes sorties que ttest.§Two-sample t-test (equal variances assumed): do their means differ? Same outputs as ttest.§[h, p] = ttest2([1 2 3 4 5], [3 4 5 6 9])
anova1§p = anova1(y) // p = anova1(y, groupes)§Analyse de variance à un facteur : les moyennes des groupes (une colonne par groupe) sont-elles toutes égales ? Renvoie la probabilité critique p ; MiniLab n'affiche pas le tableau d'ANOVA.§One-way analysis of variance: are all group means equal (one column per group)? Returns the p-value; MiniLab does not display the ANOVA table.§anova1([1 2 3; 2 3 4; 5 6 7; 1 3 5])
boxplot§boxplot(x)§Boîte à moustaches : médiane, quartiles et valeurs extrêmes. Une boîte par colonne si x est une matrice.§Box plot: median, quartiles and outliers. One box per column if x is a matrix.§boxplot([1 2 3 9; 2 3 4 5])

# statistiques
rng§rng(graine) // rng('default') // rng('shuffle')§Fixe la suite de nombres aléatoires : avec la même graine, rand, randn et randi redonnent les mêmes valeurs.§Fixes the random sequence: with the same seed, rand, randn and randi give the same values again.§rng(3); a = rand; rng(3); b = rand; a == b

# programmation
eval§eval(code) // eval(code, codeSiErreur)§Exécute du texte comme du code ; le second texte est exécuté si le premier échoue.§Runs text as code; the second text runs if the first fails.§eval('y = 3 * 4;'); disp(y)
evalc§texte = evalc(code)§Exécute du code et renvoie ce qu'il aurait affiché, sous forme de texte.§Runs code and returns what it would have displayed, as text.§s = evalc('disp(42)'); disp(strtrim(s))
evalin§evalin('base', code)§Exécute du code dans l'espace de travail 'base' ou 'caller'.§Runs code in the 'base' or 'caller' workspace.§
assignin§assignin('base', 'nom', valeur)§Crée une variable dans l'espace de travail 'base' ou 'caller'.§Creates a variable in the 'base' or 'caller' workspace.§
mfilename§nom = mfilename§Nom du fichier .m en cours d'exécution (sans extension).§Name of the .m file being run (without extension).§
drawnow§drawnow§Demande l'affichage immédiat des graphiques en cours.§Asks for pending plots to be drawn right away.§
beep§beep§Émet un signal (sans effet visible ici).§Makes a beep (no visible effect here).§
exit,quit§{n}§Ferme MiniLab.§Closes MiniLab.§

# fichiers
fopen§fid = fopen('fichier', 'r' | 'w' | 'a')§Ouvre un fichier texte pour lire (r), écrire (w) ou ajouter (a). Renvoie un identifiant fid, ou -1 en cas d'échec.§Opens a text file to read (r), write (w) or append (a). Returns a file id fid, or -1 on failure.§fid = fopen('essai_doc.txt', 'w'); fprintf(fid, 'bonjour\n'); fclose(fid); type essai_doc.txt; delete essai_doc.txt
fclose§fclose(fid) // fclose('all')§Ferme un fichier ouvert (à ne pas oublier !).§Closes an open file (don't forget it!).§fid = fopen('essai_doc.txt', 'w'); fclose(fid); delete essai_doc.txt
fgetl§ligne = fgetl(fid)§Lit la ligne suivante sans le saut de ligne ; renvoie -1 à la fin du fichier.§Reads the next line without the line break; returns -1 at the end of the file.§fid = fopen('essai_doc.txt', 'w'); fprintf(fid, 'a\nb\n'); fclose(fid); fid = fopen('essai_doc.txt'); fgetl(fid), fgetl(fid), fgetl(fid), fclose(fid); delete essai_doc.txt
fgets§ligne = fgets(fid)§Comme fgetl, mais garde le saut de ligne.§Like fgetl, but keeps the line break.§fid = fopen('essai_doc.txt', 'w'); fprintf(fid, 'a\n'); fclose(fid); fid = fopen('essai_doc.txt'); double(fgets(fid)), fclose(fid); delete essai_doc.txt
feof§tf = feof(fid)§Vrai quand on a lu tout le fichier : sert à écrire while ~feof(fid).§True once the whole file has been read: used as while ~feof(fid).§
frewind§frewind(fid)§Retourne au début du fichier ouvert.§Goes back to the start of the open file.§
fputs,fwrite§{n}(fid, texte)§Écrit du texte brut dans un fichier ouvert (sans mise en forme).§Writes plain text to an open file (no formatting).§
fileread§texte = fileread('fichier')§Renvoie tout le contenu d'un fichier texte dans une chaîne.§Returns the whole content of a text file as one string.§fid = fopen('essai_doc.txt', 'w'); fprintf(fid, 'salut'); fclose(fid); fileread('essai_doc.txt'), delete essai_doc.txt
type§type fichier§Affiche le contenu d'un fichier texte dans la fenêtre de commande.§Shows the content of a text file in the command window.§
delete§delete fichier§Supprime un fichier (après confirmation, par sécurité).§Deletes a file (after a confirmation, for safety).§
fscanf§x = fscanf(fid, '%f') // x = fscanf(fid, '%d', [m n])§Lit des nombres dans un fichier selon un format (%d entier, %f réel).§Reads numbers from a file according to a format (%d integer, %f real).§fid = fopen('essai_doc.txt', 'w'); fprintf(fid, '1 2 3'); fclose(fid); fid = fopen('essai_doc.txt'); x = fscanf(fid, '%d')', fclose(fid); delete essai_doc.txt
sscanf§x = sscanf(texte, '%d') // x = sscanf(texte, '%f', [m n])§Extrait des nombres d'un texte selon un format.§Extracts numbers from a text according to a format.§sscanf('3.5 2.5', '%f')'
fflush,echo,diary,what,keyboard§{n}§Commandes de compatibilité : acceptées pour que les programmes Matlab s'exécutent, sans effet ici.§Compatibility commands: accepted so Matlab programs run, with no effect here.§
addpath,rmpath§addpath('dossier')§Accepté par compatibilité : MiniLab cherche vos fonctions dans le dossier courant.§Accepted for compatibility: MiniLab looks for your functions in the current folder.§
path,which§{n} nom§Affiche le dossier courant ou l'emplacement d'une fonction.§Shows the current folder or where a function lives.§which sin
filesep,pathsep§c = {n}§Séparateur de dossiers du système (/ ou \) ou de chemins.§System folder separator (/ or \) or path separator.§filesep
fileparts§[dossier, nom, ext] = fileparts(chemin)§Découpe un chemin en dossier, nom et extension.§Splits a path into folder, name and extension.§[d, n, e] = fileparts('tp1/notes.csv')
datenum§d = datenum(a, m, j, h, mi, s) // d = datenum('2026-12-10') // d = datenum('10/12/2026', 'dd/mm/yyyy')§Convertit une date (chiffres ou texte) en nombre de jours : utile pour trier et calculer des écarts.§Converts a date (numbers or text) to a number of days: useful for sorting and computing differences.§datenum('2026-12-10') - datenum('2026-01-01')
datestr§texte = datestr(d) // datestr(d, 'yyyy-mm-dd HH:MM:SS')§Met une date en forme de texte.§Formats a date as text.§datestr(datenum(2020, 3, 15, 10, 30, 0), 'yyyy-mm-dd HH:MM:SS')
etime§s = etime(t1, t0)§Secondes écoulées entre deux dates [a m j h mi s] (comme celles de clock).§Seconds elapsed between two dates [y m d h mi s] (like those from clock).§etime([2020 1 1 0 0 30], [2020 1 1 0 0 0])
cputime§t = cputime§Temps de calcul consommé depuis le début, en secondes.§Computing time used so far, in seconds.§

# creation
logspace§v = logspace(a, b, n)§n valeurs réparties régulièrement entre 10^a et 10^b (échelle logarithmique).§n values evenly spread between 10^a and 10^b (log scale).§logspace(0, 2, 3)
ndgrid§[X, Y] = ndgrid(x, y)§Grilles de coordonnées (x varie selon les lignes) pour calculer une fonction de deux variables.§Coordinate grids (x varies down the rows) to evaluate a function of two variables.§[X, Y] = ndgrid(1:2, 1:3)

# tableaux
squeeze§B = squeeze(A)§Supprime les dimensions de taille 1 (sans effet sur une matrice 2-D).§Removes dimensions of size 1 (no effect on a 2-D matrix).§squeeze([1 2 3])
nonzeros§v = nonzeros(A)§Colonne contenant les éléments non nuls de A.§Column holding the non-zero elements of A.§nonzeros([0 2 0 5])'
maxk,mink§[v, i] = {n}(x, k)§Les k plus grandes (maxk) ou plus petites (mink) valeurs, avec leurs positions.§The k largest (maxk) or smallest (mink) values, with their positions.§[v, i] = maxk([3 9 1 7], 2)
rmmissing§B = rmmissing(A)§Retire les NaN d'un vecteur (ou les lignes contenant un NaN).§Removes NaNs from a vector (or the rows containing a NaN).§rmmissing([1 NaN 3])
ismissing§tf = ismissing(A)§Vrai là où il manque une valeur (NaN).§True where a value is missing (NaN).§ismissing([1 NaN 3])

# statistiques
range§r = range(x)§Écart entre le maximum et le minimum.§Gap between the maximum and the minimum.§range([2 9 4])
bounds§[mn, mx] = bounds(x)§Minimum et maximum en un seul appel.§Minimum and maximum in one call.§[a, b] = bounds([4 1 9])
normalize§z = normalize(x)§Centre et réduit : moyenne 0 et écart-type 1.§Centers and scales: mean 0 and standard deviation 1.§normalize([1 2 3])
movmean§y = movmean(x, k)§Moyenne mobile sur une fenêtre de k éléments (lissage).§Moving average over a window of k elements (smoothing).§movmean([1 2 3 4 5], 3)
cov§c = cov(x) // c = cov(x, y)§Variance d'un vecteur, ou matrice de covariance de deux séries.§Variance of a vector, or covariance matrix of two series.§cov([1 2 3 4])
corrcoef,corr§R = {n}(x, y)§Coefficient de corrélation entre deux séries (proche de 1 : elles évoluent ensemble).§Correlation coefficient between two series (near 1: they move together).§corrcoef([1 2 3], [2 4 7])
skewness§s = skewness(x)§Asymétrie d'une distribution (0 pour une distribution symétrique).§Asymmetry of a distribution (0 for a symmetric one).§skewness([1 2 3 10])
kurtosis§k = kurtosis(x)§Aplatissement d'une distribution (3 pour une loi normale).§Flatness of a distribution (3 for a normal law).§kurtosis([1 2 3 4 10])

# algebre
linsolve§x = linsolve(A, b)§Résout A x = b (comme A\b).§Solves A x = b (like A\b).§linsolve([2 0; 0 4], [2; 4])
rcond§r = rcond(A)§Estime si A est bien conditionnée : proche de 0, A est presque singulière.§Estimates if A is well conditioned: near 0, A is almost singular.§rcond(eye(3))
svd§s = svd(A) // [U, S, V] = svd(A)§Décomposition en valeurs singulières.§Singular value decomposition.§svd([3 0; 0 4])'
fft,ifft§y = {n}(x)§Transformée de Fourier rapide et son inverse : analyse des fréquences d'un signal.§Fast Fourier transform and its inverse: frequency analysis of a signal.§abs(fft([1 0 -1 0]))
nextpow2§p = nextpow2(n)§Plus petit p tel que 2^p ≥ n (pratique avant une FFT).§Smallest p such that 2^p ≥ n (handy before an FFT).§nextpow2(100)
gradient§g = gradient(f) // g = gradient(f, h)§Dérivée numérique d'une suite de valeurs.§Numerical derivative of a sequence of values.§gradient([1 4 9 16])

# polynomes
spline§yi = spline(x, y, xi)§Interpolation par une courbe lisse (spline cubique) passant par tous les points.§Interpolation with a smooth cubic spline through all the points.§spline([0 1 2 3], [0 1 8 27], 1.5)
pchip§yi = pchip(x, y, xi)§Interpolation lisse qui évite les dépassements (conserve la forme des données).§Smooth interpolation that avoids overshoot (keeps the shape of the data).§pchip([0 1 2 3], [0 1 8 27], 1.5)
interp2§zi = interp2(x, y, Z, xi, yi)§Interpolation sur une grille de valeurs à deux dimensions.§Interpolation on a two-dimensional grid of values.§interp2(1:2, 1:2, [1 2; 3 4], 1.5, 1.5)

# analyse
quad,quadl,quadgk§q = {n}(f, a, b)§Intégrale numérique d'une fonction entre a et b (comme integral).§Numerical integral of a function between a and b (like integral).§quad(@(x) x.^2, 0, 3)
dblquad§q = dblquad(f, xa, xb, ya, yb)§Intégrale double d'une fonction f(x, y) sur un rectangle.§Double integral of a function f(x, y) over a rectangle.§dblquad(@(x, y) x.*y, 0, 1, 0, 2)
cart2pol§[theta, r] = cart2pol(x, y)§Convertit des coordonnées cartésiennes en polaires.§Converts Cartesian coordinates to polar.§[t, r] = cart2pol(1, 1)
pol2cart§[x, y] = pol2cart(theta, r)§Convertit des coordonnées polaires en cartésiennes.§Converts polar coordinates to Cartesian.§[x, y] = pol2cart(pi/2, 2)
unwrap§q = unwrap(p)§Corrige les sauts de 2π dans une suite d'angles.§Fixes the 2π jumps in a sequence of angles.§unwrap([0 3 6.5])

# elementaire
sinc§y = sinc(x)§Sinus cardinal sin(πx)/(πx) (vaut 1 en 0).§Sinc function sin(πx)/(πx) (equals 1 at 0).§sinc([0 0.5])
realsqrt,reallog,realpow§y = {n}(x)§Comme sqrt, log, power, mais erreur si le résultat serait complexe.§Like sqrt, log, power, but an error if the result would be complex.§realsqrt(16)
bitand,bitor,bitxor§c = {n}(a, b)§Opération bit à bit (ET, OU, OU exclusif) sur des entiers.§Bitwise operation (AND, OR, XOR) on integers.§bitand(12, 10)
bitshift§c = bitshift(a, n)§Décale les bits vers la gauche (n > 0) ou la droite (n < 0).§Shifts bits left (n > 0) or right (n < 0).§bitshift(1, 3)

# texte
strtok§[mot, reste] = strtok(texte)§Premier mot d'un texte, et le reste.§First word of a text, and the rest.§[m, r] = strtok('un deux trois')
strip§s = strip(texte)§Retire les espaces au début et à la fin.§Removes spaces at the start and end.§strip('  bonjour  ')
rat§texte = rat(x)§Valeur approchée par une fraction, sous forme de texte.§Value approximated by a fraction, as text.§rat(0.75)

# cellules
structfun§r = structfun(f, s) // r = structfun(f, s, 'UniformOutput', false)§Applique une fonction à chaque champ d'une structure.§Applies a function to each field of a structure.§s.a = 1; s.b = 4; structfun(@(v) v*2, s)'
containers.Map§m = containers.Map() // m = containers.Map(clés, valeurs) // m = containers.Map('KeyType', 'double', 'ValueType', 'any')§Dictionnaire : retrouve une valeur à partir d'une clé (texte ou nombre). Deux variables désignent la même Map.§Dictionary: finds a value from a key (text or number). Two variables point to the same Map.§m = containers.Map(); m('pomme') = 3; m('poire') = 5; m('pomme')
isKey§tf = isKey(m, clé)§Vrai si la clé existe dans la Map.§True if the key exists in the Map.§m = containers.Map({'a'}, {1}); isKey(m, 'a')
keys,values§c = {n}(m)§Liste des clés (triées) ou des valeurs d'une Map, dans une cellule.§List of the keys (sorted) or the values of a Map, in a cell.§m = containers.Map({'b', 'a'}, {2, 1}); keys(m)
remove§m = remove(m, clé)§Supprime une clé de la Map.§Removes a key from the Map.§m = containers.Map({'a', 'b'}, {1, 2}); remove(m, 'a'); m.Count

# graphiques
gcf,gca§h = {n}§Renvoie la figure (gcf) ou le repère (gca) courant, pour le régler avec set et get.§Returns the current figure (gcf) or axes (gca), to adjust with set and get.§plot(1:3); ax = gca; set(ax, 'XLim', [0 5]); get(ax, 'XLim')
axes§ax = axes§Crée ou active un repère dans la figure courante.§Creates or activates axes in the current figure.§
set§set(h, 'Propriété', valeur, …)§Modifie une propriété d'un tracé ou d'un repère (LineWidth, Color, XLim…).§Changes a property of a plot or axes (LineWidth, Color, XLim…).§h = plot(1:3); set(h, 'LineWidth', 3); get(h, 'LineWidth')
get§valeur = get(h, 'Propriété')§Lit une propriété d'un tracé ou d'un repère.§Reads a property of a plot or axes.§h = plot(1:3); get(h, 'LineWidth')
ishandle,ishold§tf = {n}(h)§Vrai si h désigne un objet graphique existant (ishandle), ou si hold on est actif (ishold).§True if h is an existing graphics object (ishandle), or if hold on is active (ishold).§h = plot(1:3); ishandle(h)
line§line(x, y)§Ajoute un segment ou une ligne au repère courant, sans effacer le reste.§Adds a segment or line to the current axes without clearing the rest.§plot(0, 0); line([0 1], [0 1])
patch§patch(x, y, 'couleur')§Dessine un polygone rempli.§Draws a filled polygon.§patch([0 1 0], [0 0 1], 'g')
saveas§saveas(gcf, 'figure.png')§Enregistre la figure dans un fichier image (confirmation avant de remplacer).§Saves the figure to an image file (asks before overwriting).§
print§print('-dpng', 'figure')§Enregistre la figure courante en image.§Saves the current figure as an image.§
yyaxis§yyaxis left | right§Choisit l'axe de gauche ou de droite pour tracer deux grandeurs d'échelles différentes.§Picks the left or right axis to plot two quantities of different scales.§yyaxis left; plot(1:3); yyaxis right; plot([10 20 30])
colormap§colormap(nom)§Choisit la palette de couleurs (parula, jet, hot, gray…).§Chooses the color palette (parula, jet, hot, gray…).§[X, Y] = meshgrid(-2:0.5:2); Z = X.^2 + Y.^2; surf(X, Y, Z); colormap(hot)
polarplot,polar§{n}(theta, r)§Trace une courbe en coordonnées polaires (angle, rayon).§Plots a curve in polar coordinates (angle, radius).§t = linspace(0, 2*pi, 100); polarplot(t, 1 + cos(t))
msgbox,waitbar§{n}(...)§Boîtes de dialogue de compatibilité : le message est affiché dans la fenêtre de commande.§Dialog boxes for compatibility: the message is shown in the command window.§

# graphiques3d
parula,jet,hot,gray,cool,spring,summer,autumn,winter,bone,copper,hsv,viridis,turbo,pink§C = {n}(n)§Palette de n couleurs (matrice n×3) à donner à colormap, par exemple colormap(jet).§Palette of n colors (n×3 matrix) to give to colormap, e.g. colormap(jet).§size({n}(8))
pcolor§pcolor(X, Y, C)§Carte de couleurs d'une matrice vue de dessus.§Color map of a matrix seen from above.§pcolor(magic(4))
quiver§quiver(x, y, u, v)§Champ de flèches (vecteurs) en chaque point.§Field of arrows (vectors) at each point.§quiver([0 1], [0 1], [1 1], [0 1])
surfc,meshc§{n}(X, Y, Z)§Surface ou maillage avec ses courbes de niveau en dessous.§Surface or mesh with its contour lines underneath.§[X, Y] = meshgrid(-2:0.5:2); Z = X.^2 + Y.^2; {n}(X, Y, Z)
shading§shading interp | flat | faceted§Règle l'aspect des facettes d'une surface (lisse avec interp).§Sets how the facets of a surface look (smooth with interp).§[X, Y] = meshgrid(-2:0.5:2); Z = X.^2 + Y.^2; surf(X, Y, Z); shading interp
image§image(C)§Affiche une matrice comme une image.§Shows a matrix as an image.§image(magic(4))
zlim§zlim([zmin zmax])§Fixe les limites de l'axe z d'un tracé 3D.§Sets the limits of the z axis of a 3-D plot.§[X, Y] = meshgrid(-2:0.5:2); Z = X.^2 + Y.^2; surf(X, Y, Z); zlim([0 10])
# texte
strvcat§S = strvcat('ab', '', 'cde')§Empile des textes en lignes d'une matrice de caractères (comme char, mais les textes vides sont ignorés).§Stacks texts as rows of a character matrix (like char, but empty texts are skipped).§size(strvcat('ab', '', 'cde'))
newline§c = newline§Le caractère de fin de ligne, pratique pour assembler un texte sur plusieurs lignes.§The end-of-line character, handy for building multi-line text.§['a' newline 'b']
strlength§n = strlength(s)§Nombre de caractères d'un texte (ou de chaque texte d'une cellule).§Number of characters in a text (or in each text of a cell array).§strlength('bonjour')

# tableaux
permute§B = permute(A, [2 1])§Réordonne les dimensions ; en 2D, [2 1] revient à la transposée.§Reorders dimensions; in 2-D, [2 1] is the transpose.§permute([1 2; 3 4], [2 1])
issquare§tf = issquare(A)§Vrai si la matrice a autant de lignes que de colonnes.§True if the matrix has as many rows as columns.§issquare(eye(3))

# creation
toeplitz§T = toeplitz(c) // T = toeplitz(c, r)§Matrice dont les diagonales sont constantes, à partir de sa première colonne (et première ligne).§Matrix with constant diagonals, built from its first column (and first row).§toeplitz([1 2 3])
vander§V = vander(c)§Matrice de Vandermonde : puissances décroissantes de chaque valeur de c.§Vandermonde matrix: decreasing powers of each value of c.§vander([1 2 3])
hilb§H = hilb(n)§Matrice de Hilbert n par n (éléments 1/(i+j-1)), classique pour tester la précision.§n-by-n Hilbert matrix (elements 1/(i+j-1)), a classic precision test.§hilb(3)

# statistiques
iqr§r = iqr(x)§Écart interquartile : distance entre le premier et le troisième quartile, peu sensible aux valeurs extrêmes.§Interquartile range: distance between the first and third quartiles, little affected by outliers.§iqr([1 2 3 4 5 6 7 8])
zscore§z = zscore(x)§Centre et réduit les données : (x - moyenne) / écart type.§Centers and scales data: (x - mean) / standard deviation.§zscore([1 2 3])
rescale§B = rescale(A) // B = rescale(A, l, u)§Ramène les valeurs dans l'intervalle [0, 1] (ou [l, u]).§Maps the values into the interval [0, 1] (or [l, u]).§rescale([1 2 3], 10, 20)

# conversion
cast§B = cast(A, 'int8')§Convertit une valeur vers le type indiqué par son nom.§Converts a value to the type given by name.§class(cast(5, 'int8'))
fdisp§fdisp(fid, x)§Comme disp, mais vers un fichier ouvert (fid 1 = fenêtre de commande).§Like disp, but to an open file (fid 1 = command window).§fdisp(1, [1 2 3])
erfc§y = erfc(x)§Fonction d'erreur complémentaire 1 - erf(x), précise pour les grands x.§Complementary error function 1 - erf(x), accurate for large x.§erfc(1)
exp2§y = exp2(x)§Calcule 2 puissance x.§Computes 2 to the power x.§exp2(10)

# fichiers
readcell§C = readcell('donnees.csv')§Lit un fichier CSV contenant du texte et des nombres ; donne un tableau de cellules (nombres et textes mélangés).§Reads a CSV file holding text and numbers; gives a cell array (numbers and texts mixed).§writecell({'x', 1; 'y', 2}, 'essai_cellules.csv'); C = readcell('essai_cellules.csv')
writecell§writecell(C, 'donnees.csv')§Écrit un tableau de cellules (textes et nombres) dans un fichier CSV.§Writes a cell array (texts and numbers) to a CSV file.§writecell({'a', 1; 'b', 2}, 'essai_cellules.csv'); disp(fileread('essai_cellules.csv'))
dlmread§A = dlmread('donnees.txt', ';')§Lit des nombres séparés par le séparateur donné (virgule, point-virgule, tabulation « \\t »).§Reads numbers separated by the given delimiter (comma, semicolon, tab “\\t”).§dlmwrite('essai_dlm.txt', [1 2; 3 4], ';'); dlmread('essai_dlm.txt', ';')
dlmwrite§dlmwrite('donnees.txt', A, ';')§Écrit une matrice dans un fichier texte avec le séparateur choisi.§Writes a matrix to a text file with the chosen delimiter.§dlmwrite('essai_dlm.txt', [1 2; 3 4], ';'); disp(fileread('essai_dlm.txt'))
importdata§A = importdata('donnees.csv')§Importe un fichier : une matrice si ce sont des nombres, sinon une structure avec data, textdata et colheaders (en-têtes de colonnes).§Imports a file: a matrix if all numbers, otherwise a structure with data, textdata and colheaders (column headings).§writecell({'x', 'y'; 1, 2; 3, 4}, 'essai_import.csv'); s = importdata('essai_import.csv'); disp(s.data)

# analyse
optimset§opts = optimset('TolX', 1e-8, 'MaxIter', 100)§Crée (ou complète) une structure d'options pour les solveurs.§Creates (or completes) an options structure for the solvers.§o = optimset('TolX', 1e-8); o.TolX
optimget§v = optimget(opts, 'TolX') // v = optimget(opts, 'TolX', defaut)§Lit une option ; sans elle, rend la valeur par défaut donnée (ou []).§Reads an option; without it, returns the default value given (or []).§o = optimset('TolX', 1e-8); optimget(o, 'tolx')
odeset§opts = odeset('RelTol', 1e-8, 'AbsTol', 1e-10)§Options pour ode45 et ode23 : précision relative (RelTol) et absolue (AbsTol).§Options for ode45 and ode23: relative (RelTol) and absolute (AbsTol) accuracy.§o = odeset('RelTol', 1e-8); [t, y] = ode45(@(t, y) -y, [0 1], 1, o); y(end)
fminunc§[x, fval, exitflag] = fminunc(f, x0)§Minimum d'une fonction de plusieurs variables sans contrainte, avec dérivées estimées (BFGS).§Unconstrained minimum of a multivariable function with estimated derivatives (BFGS).§x = fminunc(@(v) (v(1)-1)^2 + (v(2)+2)^2, [0 0])
fsolve§[x, fval, exitflag] = fsolve(f, x0)§Résout un système d'équations f(x) = 0 à partir de x0.§Solves a system of equations f(x) = 0 starting at x0.§x = fsolve(@(v) [v(1)^2 + v(2)^2 - 1; v(1) - v(2)], [1 0])
lsqcurvefit§[p, resnorm] = lsqcurvefit(f, p0, xdata, ydata)§Ajuste les paramètres p d'un modèle f(p, x) pour qu'il colle aux mesures (moindres carrés).§Fits the parameters p of a model f(p, x) to measurements (least squares).§x = 0:5; y = 2*exp(0.3*x); p = lsqcurvefit(@(p, x) p(1)*exp(p(2)*x), [1 0.1], x, y)
linprog§[x, fval, exitflag] = linprog(f, A, b, Aeq, beq, lb, ub)§Programmation linéaire : minimise f'x sous A x ≤ b, Aeq x = beq et lb ≤ x ≤ ub.§Linear programming: minimises f'x subject to A x ≤ b, Aeq x = beq and lb ≤ x ≤ ub.§[x, fval] = linprog([-1; -1], [1 2; 3 1], [4; 6], [], [], [0; 0], [])
# algebre
sqrtm§S = sqrtm(A)§Racine carrée d'une matrice carrée : S*S donne A (différent de sqrt(A), terme à terme).§Matrix square root of a square matrix: S*S gives A (unlike sqrt(A), element by element).§sqrtm([4 0; 0 9])
logm§L = logm(A)§Logarithme d'une matrice carrée (l'inverse de expm).§Logarithm of a square matrix (the inverse of expm).§logm(expm([1 0; 0 2]))
# fichiers
copyfile§ok = copyfile('source', 'destination')§Copie un fichier ou un dossier ; demande confirmation avant de remplacer un fichier existant.§Copies a file or a folder; asks before replacing an existing file.§fid = fopen('cp_doc.txt', 'w'); fclose(fid); copyfile('cp_doc.txt', 'cp_doc2.txt'); isfile('cp_doc2.txt')
movefile§ok = movefile('source', 'destination')§Déplace ou renomme un fichier ou un dossier ; demande confirmation avant de remplacer.§Moves or renames a file or a folder; asks before replacing.§fid = fopen('mv_doc.txt', 'w'); fclose(fid); movefile('mv_doc.txt', 'mv_doc2.txt'); isfile('mv_doc.txt')
rmdir§rmdir('dossier') // rmdir('dossier', 's')§Supprime un dossier vide ; avec 's', supprime aussi son contenu (après confirmation).§Removes an empty folder; with 's', also removes its contents (after confirmation).§mkdir rd_doc; rmdir('rd_doc'); isfolder('rd_doc')
# fichiers
textscan§C = textscan(texte, '%s %f') // C = textscan(fid, '%f %f', 'Delimiter', ',', 'HeaderLines', 1)§Lit des colonnes de texte et de nombres selon un format (%s texte, %f nombre, %d entier, %*s colonne ignorée). Donne une cellule de colonnes.§Reads columns of text and numbers following a format (%s text, %f number, %d integer, %*s skipped column). Returns a cell of columns.§C = textscan(sprintf('a,1\nb,2'), '%s %f', 'Delimiter', ','); C{2}'
# conversion
typecast§y = typecast(x, 'uint8')§Réinterprète les octets d'un vecteur dans un autre type, sans convertir les valeurs.§Reinterprets the bytes of a vector as another type, without converting the values.§typecast(uint8([1 0 0 0]), 'uint32')
# programmation
nargchk§msg = nargchk(minimum, maximum, n)§Vérifie un nombre d'arguments : rend un message d'erreur, ou un texte vide si tout va bien (préférez narginchk).§Checks a number of arguments: returns an error message, or empty text if all is well (prefer narginchk).§nargchk(1, 2, 3)
inputParser§p = inputParser§Crée un analyseur d'arguments : on y déclare les arguments obligatoires, optionnels et les paires nom-valeur, puis parse les vérifie.§Creates an argument parser: declare the required, optional and name-value arguments, then parse checks them.§p = inputParser; p.FunctionName = 'demo'; addRequired(p, 'x', @isnumeric); parse(p, 4); p.Results.x
addRequired§addRequired(p, 'nom', validateur)§Déclare un argument obligatoire (le validateur, facultatif, est une fonction qui rend vrai si la valeur convient).§Declares a required argument (the optional validator is a function returning true if the value is fine).§p = inputParser; addRequired(p, 'x', @isnumeric); parse(p, 3); p.Results.x
addOptional§addOptional(p, 'nom', défaut, validateur)§Déclare un argument optionnel positionnel, avec sa valeur par défaut.§Declares an optional positional argument, with its default value.§p = inputParser; addOptional(p, 'n', 5); parse(p); p.Results.n
addParameter,addParamValue§{n}(p, 'nom', défaut, validateur)§Déclare une paire 'nom', valeur facultative, avec sa valeur par défaut.§Declares an optional 'name', value pair, with its default value.§p = inputParser; {n}(p, 'mode', 'fast'); parse(p, 'mode', 'slow'); p.Results.mode
parse§parse(p, arg1, arg2, …)§Vérifie les arguments reçus et remplit p.Results (valeurs), p.UsingDefaults (valeurs par défaut utilisées) et p.Unmatched.§Checks the arguments received and fills p.Results (values), p.UsingDefaults (default values used) and p.Unmatched.§p = inputParser; addParameter(p, 'k', 1); parse(p); p.UsingDefaults
# fichiers
datevec§v = datevec(d) // [a, m, j, h, mi, s] = datevec('2026-12-10')§Découpe une date (nombre ou texte) en année, mois, jour, heure, minute, seconde.§Splits a date (number or text) into year, month, day, hour, minute, second.§datevec(datenum(2026, 12, 10, 18, 30, 0))
addtodate§d2 = addtodate(d, 1, 'month')§Ajoute des années, mois, jours, heures, minutes ou secondes à une date (31 janvier + 1 mois = fin février).§Adds years, months, days, hours, minutes or seconds to a date (31 January + 1 month = end of February).§datestr(addtodate(datenum(2026, 1, 31), 1, 'month'), 'yyyy-mm-dd')
eomday§j = eomday(annee, mois)§Nombre de jours d'un mois (tient compte des années bissextiles).§Number of days in a month (leap years included).§eomday(2028, 2)
# tables§Tables de données§Data tables
table§T = table(col1, col2, 'VariableNames', {'Nom', 'Age'})§Range des colonnes nommées de même longueur (nombres ou textes) : T.Age, T(2, :), T(T.Age > 20, :).§Stores named columns of equal length (numbers or text): T.Age, T(2, :), T(T.Age > 20, :).§Nom = {'Ana'; 'Luc'}; Age = [20; 31]; T = table(Nom, Age, 'VariableNames', {'Nom', 'Age'}); T(T.Age > 25, :)
array2table§T = array2table(A, 'VariableNames', {'a', 'b'})§Transforme une matrice en table : chaque colonne de la matrice devient une colonne nommée.§Turns a matrix into a table: each matrix column becomes a named column.§array2table(magic(3), 'VariableNames', {'a', 'b', 'c'})
table2array§A = table2array(T)§Ramène une table numérique à une matrice.§Brings a numeric table back to a matrix.§T = array2table([1 2; 3 4]); table2array(T)
istable§istable(x)§Vrai si x est une table.§True if x is a table.§istable(array2table([1 2]))
height,width§h = height(T) // w = width(T)§Nombre de lignes (height) ou de colonnes (width) d'une table ou d'une matrice.§Number of rows (height) or columns (width) of a table or matrix.§height(magic(4))
head,tail§T2 = head(T, k) // T2 = tail(T, k)§Les k premières (head) ou dernières (tail) lignes ; 8 par défaut.§The first (head) or last (tail) k rows; 8 by default.§head(array2table((1:20)'), 3)
summary§summary(T)§Affiche, pour chaque colonne, le minimum, la médiane et le maximum (nombre de valeurs différentes pour un texte).§Shows, for each column, the minimum, median and maximum (number of distinct values for text).§summary(array2table([1 5; 3 9; 2 7], 'VariableNames', {'x', 'y'}))
removevars§T2 = removevars(T, 'colonne') // T2 = removevars(T, {'a', 'b'})§Retire une ou plusieurs colonnes d'une table.§Removes one or more columns from a table.§T = array2table([1 2 3], 'VariableNames', {'a', 'b', 'c'}); removevars(T, 'b')
renamevars§T2 = renamevars(T, 'ancien', 'nouveau')§Renomme une ou plusieurs colonnes.§Renames one or more columns.§T = array2table([1 2], 'VariableNames', {'a', 'b'}); renamevars(T, 'a', 'x')
readtable§T = readtable('fichier.csv')§Lit un fichier CSV (séparateur , ; ou tabulation) : la première ligne donne les noms des colonnes.§Reads a CSV file (separator , ; or tab): the first line gives the column names.§writetable(array2table([1 2; 3 4], 'VariableNames', {'a', 'b'}), 'essai_table.csv'); readtable('essai_table.csv')
writetable§writetable(T, 'fichier.csv')§Enregistre une table dans un fichier CSV (demande confirmation si le fichier existe).§Saves a table to a CSV file (asks for confirmation if the file exists).§writetable(array2table([1 2; 3 4]), 'essai_table2.csv')
"""

# Détails : noms§entrées fr§entrées en§sorties fr§sorties en§erreurs fréquentes fr§en§exemples supplémentaires (séparés par @@)
DETAILS = r"""
zeros,ones§n : taille carrée ; (m, n) : m lignes et n colonnes.§n: square size; (m, n): m rows and n columns.§Une matrice remplie de 0 (zeros) ou de 1 (ones).§A matrix filled with 0 (zeros) or 1 (ones).§zeros(3) fait une matrice 3×3, pas un vecteur de 3 : écrivez zeros(1, 3) pour une ligne.§zeros(3) makes a 3×3 matrix, not a vector of 3: write zeros(1, 3) for a row.§{n}(2, 3)@@{n}(1, 4)@@A = {n}(2); A(1, 2) = 7
eye§n ou (m, n).§n or (m, n).§La matrice identité (1 sur la diagonale).§The identity matrix (1 on the diagonal).§Multiplier par eye(n) ne change rien : utile pour tester un calcul.§Multiplying by eye(n) changes nothing: handy to test a computation.§eye(3)@@A = [2 1; 4 3]; A * eye(2)
rand,randn,randi§rand(n) : valeurs entre 0 et 1 ; randn : loi normale ; randi(max, m, n) : entiers de 1 à max.§rand(n): values between 0 and 1; randn: normal law; randi(max, m, n): integers from 1 to max.§Une matrice de nombres aléatoires.§A matrix of random numbers.§Les valeurs changent à chaque exécution ; rng(1) fixe la suite pour retrouver les mêmes résultats.§Values change at each run; rng(1) fixes the sequence to get the same results again.§rng(1); size({n}(2, 3))@@rng(5); r = randi(6, 1, 5); all(r >= 1 & r <= 6)
linspace§début, fin, nombre de points (100 par défaut).§start, end, number of points (100 by default).§Un vecteur ligne de points régulièrement espacés, bornes comprises.§A row vector of evenly spaced points, bounds included.§Le troisième argument est le NOMBRE de points, pas le pas : pour un pas donné, utilisez début:pas:fin.§The third argument is the NUMBER of points, not the step: for a given step use start:step:end.§linspace(0, 1, 5)@@x = linspace(0, 2*pi, 4); round(sin(x) * 100) / 100
size§x et, au choix, un numéro de dimension.§x and, optionally, a dimension number.§[lignes, colonnes] = size(x), ou un seul nombre avec size(x, 1).§[rows, columns] = size(x), or a single number with size(x, 1).§Pour une chaîne ou un vecteur, length est souvent plus simple.§For a string or a vector, length is often simpler.§size(zeros(2, 5))@@[r, c] = size(magic(3))@@size(magic(4), 2)
length,numel§un vecteur, une matrice, une chaîne ou une cellule.§a vector, a matrix, a string or a cell.§length : la plus grande dimension ; numel : le nombre total d'éléments.§length: the largest dimension; numel: the total number of elements.§Sur une matrice 3×4, length vaut 4 mais numel vaut 12.§On a 3×4 matrix, length gives 4 but numel gives 12.§length([1 2 3 4])@@numel(ones(3, 4))@@length('bonjour')
reshape§x, puis le nouveau nombre de lignes et de colonnes (le produit doit rester le même).§x, then the new number of rows and columns (the product must stay the same).§Les mêmes éléments rangés autrement, colonne par colonne.§The same elements arranged differently, column by column.§« Impossible de remodeler » : 6 éléments ne peuvent pas devenir une 4×2. Utilisez [] pour laisser MiniLab calculer une dimension.§“Cannot reshape”: 6 elements cannot become a 4×2. Use [] to let MiniLab compute one dimension.§reshape(1:6, 2, 3)@@reshape(1:6, [], 2)
sum,prod§un vecteur ou une matrice ; en option la dimension (1 : colonnes, 2 : lignes).§a vector or a matrix; optionally the dimension (1: columns, 2: rows).§Somme ou produit : un nombre pour un vecteur, une ligne de totaux (par colonne) pour une matrice.§Sum or product: one number for a vector, a row of column totals for a matrix.§Pour le total de toute une matrice : sum(A(:)) ou sum(sum(A)).§For the total of a whole matrix: sum(A(:)) or sum(sum(A)).§{n}([1 2 3 4])@@A = [1 2; 3 4]; {n}(A)@@A = [1 2; 3 4]; {n}(A, 2)
mean,median§un vecteur ou une matrice ; en option la dimension.§a vector or a matrix; optionally the dimension.§La moyenne ou la médiane (valeur du milieu). Pour une matrice : une valeur par colonne.§The mean or the median (middle value). For a matrix: one value per column.§Un NaN dans les données donne NaN : retirez-le d'abord avec rmmissing.§A NaN in the data gives NaN: remove it first with rmmissing.§{n}([2 4 9])@@{n}([1 2; 3 8])@@{n}([1 2; 3 8], 2)
max,min§un vecteur ou une matrice ; ou deux tableaux de même taille à comparer.§a vector or a matrix; or two arrays of the same size to compare.§La plus grande (max) ou plus petite (min) valeur. Avec deux sorties : [valeur, position].§The largest (max) or smallest (min) value. With two outputs: [value, position].§Sur une matrice, le résultat est calculé par colonne ; pour la matrice entière : max(A(:)).§On a matrix the result is computed per column; for the whole matrix: max(A(:)).§{n}([3 9 2])@@[v, i] = {n}([3 9 2])@@{n}([1 5; 7 2])@@{n}([1 5 3], 4)
sort§un vecteur ou une matrice ; 'descend' pour l'ordre décroissant.§a vector or a matrix; 'descend' for decreasing order.§Les valeurs triées ; la deuxième sortie donne leur ancienne position.§The sorted values; the second output gives their old position.§Sur une matrice, chaque colonne est triée séparément ; sortrows trie les lignes entières.§On a matrix each column is sorted separately; sortrows sorts whole rows.§sort([3 1 2])@@sort([3 1 2], 'descend')@@[s, i] = sort([30 10 20])
find§une condition ou un tableau.§a condition or an array.§Les positions des éléments non nuls (donc de ceux qui vérifient la condition).§The positions of the non-zero elements (hence those that satisfy the condition).§find(x > 3) donne des positions, pas des valeurs : pour les valeurs, écrivez x(x > 3).§find(x > 3) gives positions, not values: for the values write x(x > 3).§x = [5 1 8 3]; find(x > 2)@@x = [5 1 8 3]; x(x > 2)@@find([0 1 0 1], 1)
cumsum,cumprod§un vecteur ou une matrice.§a vector or a matrix.§Somme ou produit cumulé : chaque élément est le total jusqu'à lui.§Running sum or product: each element is the total up to it.§Pour un vecteur de la même taille que l'entrée ; utile pour tracer une évolution.§Gives a vector the same size as the input; handy to plot an evolution.§{n}([1 2 3 4])@@{n}([1 2; 3 4])
any,all§un tableau de nombres ou de conditions.§an array of numbers or conditions.§any : vrai si au moins un élément est vrai ; all : vrai si tous le sont.§any: true if at least one element is true; all: true if all of them are.§Sur une matrice, any et all travaillent par colonne.§On a matrix, any and all work per column.§any([0 0 1])@@all([1 1 0])@@all([2 3] > 1)
mod,rem§mod(a, b) : a et b, scalaires ou tableaux de même taille.§mod(a, b): a and b, scalars or arrays of the same size.§Le reste de la division de a par b. mod suit le signe de b, rem celui de a.§The remainder of the division of a by b. mod follows the sign of b, rem that of a.§mod(-1, 3) vaut 2 alors que rem(-1, 3) vaut -1 : pour tester la parité, utilisez mod(n, 2) == 0.§mod(-1, 3) is 2 while rem(-1, 3) is -1: to test parity, use mod(n, 2) == 0.§{n}(10, 3)@@{n}(-1, 3)@@mod(1:6, 2) == 0
disp§une valeur ou un texte.§a value or a text.§Affiche la valeur sans son nom, ce qui est idéal pour un message.§Shows the value without its name, which is ideal for a message.§Pour mêler texte et nombre : disp(['n = ' num2str(n)]) ou fprintf.§To mix text and number: disp(['n = ' num2str(n)]) or fprintf.§disp('Bonjour')@@disp(pi)@@n = 4; disp(['n = ' num2str(n)])
fprintf§un format puis les valeurs : %d entier, %f réel, %.2f deux décimales, %s texte, %e puissance de 10, \n retour à la ligne.§a format then the values: %d integer, %f real, %.2f two decimals, %s text, %e power of 10, \n new line.§Affiche un texte formaté. Avec un fid, écrit dans un fichier.§Prints formatted text. With a fid, writes to a file.§Sans \n, la ligne suivante s'écrit à la suite. Un tableau est parcouru entièrement : le format est répété pour chaque élément.§Without \n, the next output continues on the same line. An array is read through completely: the format repeats for each element.§fprintf('pi = %.3f\n', pi)@@fprintf('%d, ', [1 2 3]); fprintf('\n')@@fprintf('%s a %d ans\n', 'Léa', 20)
sprintf§comme fprintf.§like fprintf.§Le texte formaté, renvoyé dans une chaîne au lieu d'être affiché.§The formatted text, returned in a string instead of being displayed.§Pratique pour les titres de graphiques : title(sprintf('t = %.1f s', t)).§Handy for plot titles: title(sprintf('t = %.1f s', t)).§sprintf('%05.1f', 3.14159)@@sprintf('%d-%d', 3, 4)@@s = sprintf('%d,', 1:3)
num2str,str2num,str2double§num2str : un nombre ; str2double : un texte.§num2str: a number; str2double: a text.§num2str : le nombre écrit en texte ; str2double : le nombre lu dans le texte (NaN si ce n'est pas un nombre).§num2str: the number written as text; str2double: the number read from the text (NaN if it is not a number).§Additionner '3' + '4' donne 103 (codes des caractères) : convertissez d'abord avec str2double.§Adding '3' + '4' gives 103 (character codes): convert first with str2double.§num2str(3.14159)@@num2str(42)@@str2double('2.5') * 2
strcat,strsplit,strjoin§strcat : des textes ; strsplit : un texte et un séparateur ; strjoin : une cellule de textes.§strcat: texts; strsplit: a text and a separator; strjoin: a cell of texts.§Colle des textes, découpe un texte en cellule de mots, ou recolle une cellule avec un séparateur.§Glues texts, splits a text into a cell of words, or glues a cell back with a separator.§Avec [a b], les espaces de fin sont gardés ; strcat('a ', 'b') les supprime.§With [a b], trailing spaces are kept; strcat('a ', 'b') drops them.§strcat('mini', 'lab')@@strsplit('a,b,c', ',')@@strjoin({'un', 'deux'}, ' - ')
cellfun,arrayfun§une fonction, puis une cellule (cellfun) ou un tableau (arrayfun).§a function, then a cell (cellfun) or an array (arrayfun).§Applique la fonction à chaque élément et rassemble les résultats.§Applies the function to each element and gathers the results.§Si la fonction renvoie du texte ou un vecteur, ajoutez 'UniformOutput', false : le résultat est alors une cellule.§If the function returns text or a vector, add 'UniformOutput', false: the result is then a cell.§cellfun(@numel, {'a', 'bcd', 'ef'})@@arrayfun(@(x) x^2, 1:4)@@cellfun(@upper, {'a', 'b'}, 'UniformOutput', false)
isempty§n'importe quelle valeur.§any value.§Vrai si la valeur ne contient aucun élément ([], '' ou {}).§True if the value holds no element ([], '' or {}).§Pour tester qu'une chaîne est vide, utilisez isempty(s) et non s == ''.§To test that a string is empty, use isempty(s) and not s == ''.§isempty([])@@isempty('abc')@@x = find([1 2] > 5); isempty(x)
plot§plot(y) ou plot(x, y), puis en option un style : 'r--' (rouge, tirets), 'o' (ronds), 'k-' (noir, trait).§plot(y) or plot(x, y), then optionally a style: 'r--' (red, dashed), 'o' (circles), 'k-' (black, solid).§Une courbe dans la figure courante ; renvoie un identifiant à régler avec set.§A curve in the current figure; returns a handle to adjust with set.§x et y doivent avoir la même longueur. Un nouveau plot efface le précédent, sauf après hold on.§x and y must have the same length. A new plot erases the previous one, except after hold on.§plot([1 4 9])@@x = 0:0.1:1; plot(x, x.^2, 'r--')@@x = 0:0.5:3; plot(x, x, 'o-', x, x.^2, 's-')
bar,hist,scatter§bar(y), hist(x, classes), scatter(x, y).§bar(y), hist(x, bins), scatter(x, y).§Diagramme en barres, histogramme ou nuage de points.§Bar chart, histogram or scatter plot.§hist compte les valeurs par classe ; pour tracer une courbe continue, préférez plot.§hist counts values per bin; to draw a continuous curve, prefer plot.§bar([5 3 8])@@hist([1 2 2 3 3 3 4], 4)@@scatter([1 2 3], [2 1 3])
subplot§subplot(lignes, colonnes, numéro).§subplot(rows, columns, number).§Découpe la figure en cases et choisit celle où tracer.§Splits the figure into panels and picks the one to draw in.§Le numéro compte ligne par ligne, en partant du haut à gauche.§The number counts row by row, starting at the top left.§subplot(1, 2, 1); plot(1:3); subplot(1, 2, 2); bar([2 1 3])
xlabel,ylabel,title,legend§un texte (legend : un texte par courbe).§a text (legend: one text per curve).§Habillent le graphique : noms des axes, titre, légende.§Decorate the plot: axis names, title, legend.§legend s'écrit après les plot, dans l'ordre des courbes.§legend comes after the plots, in the order of the curves.§plot(1:3); xlabel('temps'); ylabel('valeur'); title('essai')
fzero,fminsearch,integral,ode45§une fonction @(x) ... et un point de départ (ou des bornes).§a function @(x) ... and a starting point (or bounds).§fzero : un zéro ; fminsearch : un minimum ; integral : l'aire sous la courbe ; ode45 : la solution d'une équation différentielle.§fzero: a zero; fminsearch: a minimum; integral: the area under the curve; ode45: the solution of a differential equation.§fzero a besoin d'un point où la fonction change de signe, ou d'un point de départ proche du zéro cherché.§fzero needs an interval where the function changes sign, or a starting point near the zero.§fzero(@(x) x^2 - 2, 1)@@fminsearch(@(x) (x - 3)^2, 0)@@integral(@(x) x.^2, 0, 3)
polyfit,polyval§polyfit(x, y, degré) ; polyval(coefficients, x).§polyfit(x, y, degree); polyval(coefficients, x).§polyfit : les coefficients du polynôme qui approche les points ; polyval : sa valeur en x.§polyfit: the coefficients of the polynomial approximating the points; polyval: its value at x.§Les coefficients sont donnés du plus haut degré vers le plus bas : [a b] pour a*x + b.§Coefficients go from the highest degree to the lowest: [a b] for a*x + b.§p = polyfit([1 2 3], [2 4 6], 1)@@polyval([1 0 -1], 3)
inv,det,eig§une matrice carrée.§a square matrix.§Inverse, déterminant, valeurs propres.§Inverse, determinant, eigenvalues.§Une matrice singulière (det = 0) n'a pas d'inverse. Pour résoudre A x = b, A\b est plus fiable que inv(A)*b.§A singular matrix (det = 0) has no inverse. To solve A x = b, A\b is more reliable than inv(A)*b.§det([1 2; 3 4])@@inv([2 0; 0 4])@@eig([2 0; 0 3])
struct,fieldnames,isfield§struct('champ', valeur, …) ; fieldnames(s) ; isfield(s, 'champ').§struct('field', value, …); fieldnames(s); isfield(s, 'field').§Crée une structure (un « dossier » de champs nommés), liste ses champs ou teste leur présence.§Creates a structure (a “folder” of named fields), lists its fields or tests for their presence.§Pour une valeur qui est une cellule, enveloppez-la : struct('c', {{1, 2}}).§For a cell value, wrap it: struct('c', {{1, 2}}).§s = struct('nom', 'Ana', 'age', 20); s.age@@s.x = 1; s.y = 'a'; fieldnames(s)@@isfield(struct('a', 1), 'b')
upper,lower,strrep,strtrim,strcmp§un texte (strrep : texte, ancien, nouveau ; strcmp : deux textes).§a text (strrep: text, old, new; strcmp: two texts).§Majuscules, minuscules, remplacement, retrait des espaces de bord, comparaison de textes.§Upper case, lower case, replacement, trimming of edge spaces, text comparison.§Comparez des textes avec strcmp, pas avec == (qui compare lettre par lettre et exige la même longueur).§Compare texts with strcmp, not == (which compares letter by letter and needs the same length).§upper('abc')@@strrep('chat', 'c', 'b')@@strcmp('a', 'a')
"""

CATEGORY_NOTES = {
 "elementaire": ("Ces fonctions s'appliquent à chaque élément d'un vecteur ou d'une matrice : sqrt([1 4 9]) donne [1 2 3].", "These functions apply to every element of a vector or matrix: sqrt([1 4 9]) gives [1 2 3]."),
 "arrondi": ("round arrondit à l'entier le plus proche (0,5 s'éloigne de zéro). Pour des décimales : round(x, 2). mod suit le signe du diviseur, rem celui du dividende.", "round rounds to the nearest integer (0.5 moves away from zero). For decimals: round(x, 2). mod follows the sign of the divisor, rem that of the dividend."),
 "trigonometrie": ("Les fonctions sin, cos, tan travaillent en radians ; sind, cosd, tand en degrés.", "sin, cos, tan work in radians; sind, cosd, tand in degrees."),
 "creation": ("Pour construire un tableau : crochets [1 2; 3 4], suites a:pas:b, linspace, ou fonctions toutes prêtes (zeros, ones, eye, rand, magic).", "To build an array: brackets [1 2; 3 4], sequences a:step:b, linspace, or ready-made functions (zeros, ones, eye, rand, magic)."),
 "tableaux": ("Les indices commencent à 1 ; A(end) est le dernier élément ; A(:) met tout en une colonne ; A(2,:) est la ligne 2.", "Indices start at 1; A(end) is the last element; A(:) puts everything in one column; A(2,:) is row 2."),
 "recherche": ("Avec une condition, x(x > 3) donne les valeurs, find(x > 3) donne les positions, any/all résument une condition.", "With a condition, x(x > 3) gives the values, find(x > 3) the positions, any/all summarize a condition."),
 "statistiques": ("Sur une matrice, ces fonctions travaillent colonne par colonne ; ajoutez 2 comme dernier argument pour travailler ligne par ligne.", "On a matrix these functions work column by column; add 2 as last argument to work row by row."),
 "algebre": ("Pour résoudre A x = b, écrivez x = A\\b ; c'est plus précis que inv(A)*b. Les produits matriciels demandent des tailles compatibles (colonnes de A = lignes de B).", "To solve A x = b, write x = A\\b; it is more accurate than inv(A)*b. Matrix products need compatible sizes (columns of A = rows of B)."),
 "texte": ("Un texte est un vecteur de caractères entre apostrophes : 'abc'. Pour le comparer, utilisez strcmp ; pour le construire, [a b], strcat ou sprintf.", "A text is a vector of characters between quotes: 'abc'. To compare it use strcmp; to build it use [a b], strcat or sprintf."),
 "cellules": ("Une cellule {…} range des éléments de types différents. c{2} donne le contenu, c(2) donne une cellule. Une structure range des champs nommés : s.nom.", "A cell {…} holds elements of different types. c{2} gives the content, c(2) gives a cell. A structure holds named fields: s.name."),
 "fichiers": ("Ouvrez avec fopen, lisez ou écrivez, puis fermez avec fclose. Les fichiers sont cherchés dans le dossier courant ; écraser ou supprimer un fichier demande votre confirmation.", "Open with fopen, read or write, then close with fclose. Files are looked up in the current folder; overwriting or deleting a file asks for your confirmation."),
 "graphiques": ("Après une série de tracés, hold on les superpose, title/xlabel/ylabel/legend les décrivent, et set(h, 'LineWidth', 2) règle un tracé.", "After a series of plots, hold on overlays them, title/xlabel/ylabel/legend describe them, and set(h, 'LineWidth', 2) adjusts one."),
 "erreurs": ("Pour qu'une fonction se protège : narginchk au début, assert pour vérifier une condition, error pour signaler un problème, try/catch pour le rattraper.", "To make a function protect itself: narginchk at the top, assert to check a condition, error to report a problem, try/catch to handle it."),
}
