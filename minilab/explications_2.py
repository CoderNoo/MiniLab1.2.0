"""Explications détaillées, lot 2 : fenêtre de commande, fichiers, dates, graphiques, erreurs, statistiques."""

TEXTE = r"""
@whos
B Affiche un tableau de toutes vos variables avec leur nom, leur taille et leur classe. Pratique pour vérifier ce que contient vraiment une variable quand un calcul échoue.§Shows a table of all your variables with name, size and class. Handy to check what a variable really holds when a calculation fails.
F whos§Liste toutes les variables, triées par nom.§Lists every variable, sorted by name.
E A = zeros(2,3); nom = 'Ana'; whos§A apparaît en 2x3 double, nom en 1x3 char.§A shows as 2x3 double, nom as 1x3 char.
V clear size class
@help
B Affiche une aide courte sur une fonction directement dans la fenêtre de commande. Utile pour retrouver une syntaxe sans quitter ce que vous faites ; l'aide est désactivée en mode examen.§Prints short help about a function in the command window. Useful to check a syntax without leaving your work; help is disabled in exam mode.
F help§Affiche la liste des catégories.§Prints the list of categories.
F help nom§nom est une fonction (ou un de vos fichiers .m, ou une catégorie) dont on veut l'aide.§nom is a function (or one of your .m files, or a category) you want help on.
E help mean§Affiche la fiche de mean.§Prints the sheet for mean.
V doc lookfor which
@doc
B Ouvre la documentation détaillée d'une fonction, avec ses formes d'appel et des exemples. À préférer à help quand vous découvrez une fonction.§Opens the detailed documentation of a function, with call forms and examples. Prefer it to help when a function is new to you.
F doc§Ouvre l'accueil de la documentation.§Opens the documentation home.
F doc nom§Ouvre la fiche de la fonction nom.§Opens the page of function nom.
E doc linspace§Ouvre la fiche de linspace.§Opens the linspace page.
V help lookfor
@lookfor
B Cherche un mot dans les noms et les résumés des fonctions. C'est ce qu'il faut quand vous savez ce que vous voulez faire mais pas le nom de la fonction.§Searches a word in function names and summaries. Use it when you know what you want to do but not the function name.
F lookfor mot§mot est le texte cherché (en français ou en anglais) ; au plus 40 fonctions sont listées.§mot is the searched text (French or English); at most 40 functions are listed.
E lookfor moyenne§Liste les fonctions dont la fiche parle de moyenne.§Lists the functions whose summary mentions a mean.
V help doc which
@edit
B Ouvre un fichier .m dans l'éditeur, pour écrire ou corriger un script ou une fonction.§Opens a .m file in the editor, to write or fix a script or function.
F edit§Ouvre l'éditeur sans fichier précis.§Opens the editor with no particular file.
F edit nom§nom est le fichier, cherché dans le dossier courant ; l'extension .m est ajoutée si besoin.§nom is the file, in the current folder; .m is added if missing.
E edit calcul_moyenne§Ouvre calcul_moyenne.m.§Opens calcul_moyenne.m.
V run type cd
@run
B Exécute un script .m en donnant son chemin, même s'il se trouve dans un autre dossier.§Runs a .m script given its path, even if it lives in another folder.
F run('dossier/script.m')§Le texte est le chemin du script, absolu ou à partir du dossier courant ; .m est facultatif.§The text is the script path, absolute or from the current folder; .m is optional.
E fid = fopen('demo_run.m','w'); fprintf(fid, 'disp(7*6)\n'); fclose(fid); run('demo_run'), delete demo_run.m§Crée un petit script, l'exécute (affiche 42) puis le supprime.§Creates a small script, runs it (prints 42) then deletes it.
V edit cd evalc
@save
B Enregistre des variables dans un fichier .mat pour les retrouver plus tard avec load. Les nombres, les matrices et les textes d'une ligne sont enregistrés ; les cellules et les structures sont ignorées avec un avertissement.§Saves variables to a .mat file so load can bring them back later. Numbers, matrices and one-line texts are saved; cells and structs are skipped with a warning.
F save fichier§Enregistre toutes les variables dans fichier.mat.§Saves every variable to fichier.mat.
F save fichier x y§N'enregistre que les variables x et y.§Saves only variables x and y.
E notes = [12 15 9]; save('classe', 'notes'), clear notes, load classe, notes§La variable disparaît puis revient depuis le fichier.§The variable is removed then comes back from the file.
X Une cellule ou une structure n'est pas retrouvée après load.§A cell or struct is missing after load.§save ne les enregistre pas : convertissez-les en matrices ou textes.§save does not store them: convert them to matrices or text first.
V load writematrix clear
@load
B Recharge les variables d'un fichier .mat enregistré avec save. Elles reprennent leur nom d'origine et remplacent les variables de même nom.§Loads the variables of a .mat file written by save. They keep their names and replace variables with the same names.
F load fichier§Recharge toutes les variables de fichier.mat.§Loads every variable of fichier.mat.
F load fichier x§Ne recharge que la variable x.§Loads only variable x.
E a = 1; b = 2; save paire, clear, load paire b, whos§Seule b est rechargée.§Only b is loaded.
V save readmatrix whos
@cd
B Change le dossier de travail, celui où MiniLab cherche et écrit vos fichiers.§Changes the working folder, where MiniLab looks for and writes your files.
F cd dossier§dossier est le chemin voulu ; .. remonte d'un niveau.§dossier is the target path; .. goes up one level.
F d = cd§Sans argument, renvoie le chemin du dossier courant.§With no argument, returns the current folder path.
E mkdir essais_cd, cd essais_cd, pwd, cd ..§Crée un dossier, y entre, affiche le chemin puis revient.§Creates a folder, enters it, shows the path and comes back.
X Dossier introuvable.§Folder not found.§Tapez ls pour voir les noms exacts.§Type ls to see the exact names.
V pwd ls mkdir
@pwd
B Donne le chemin du dossier de travail. Utile quand un fichier est « introuvable ».§Gives the working folder path. Useful when a file is "not found".
F d = pwd§d reçoit le chemin sous forme de texte.§d receives the path as text.
E chemin = fullfile(pwd, 'data.csv')§Construit le chemin complet d'un fichier du dossier courant.§Builds the full path of a file in the current folder.
V cd ls fullfile
@ls,dir
B Affiche les noms des fichiers et dossiers du dossier courant. Dans MiniLab, {n} ne fait qu'afficher et ne prend aucun filtre.§Prints the names of files and folders in the current folder. In MiniLab, {n} only prints and takes no filter.
F {n}§Affiche tous les noms, triés.§Prints all names, sorted.
E mkdir demo_liste, cd demo_liste, fclose(fopen('a.txt','w')); {n}, cd ..§Le dossier ne contient que a.txt.§The folder only holds a.txt.
V cd pwd isfile
@csvread
B Lit les nombres d'un fichier CSV et les range dans une matrice. Une ligne d'en-têtes purement textuelle est ignorée ; les cases non numériques deviennent NaN.§Reads the numbers of a CSV file into a matrix. A purely textual header line is skipped; non-numeric cells become NaN.
F A = csvread('fichier.csv')§Le texte est le nom du fichier ; A reçoit le tableau de nombres.§The text is the file name; A receives the table of numbers.
E csvwrite('notes.csv', [10 12; 14 16]); A = csvread('notes.csv')§Écrit puis relit la même matrice 2×2.§Writes then reads back the same 2×2 matrix.
V readmatrix csvwrite readtable
@csvwrite
B Écrit une matrice de nombres dans un fichier texte, une ligne par rangée, valeurs séparées par des virgules. Une confirmation est demandée avant d'écraser un fichier existant.§Writes a numeric matrix to a text file, one line per row, comma separated. It asks before overwriting an existing file.
F csvwrite('fichier.csv', A)§D'abord le nom du fichier, puis la matrice A.§File name first, then the matrix A.
E csvwrite('carres.csv', [(1:4)' ((1:4).^2)']), type carres.csv§Deux colonnes : les nombres et leurs carrés.§Two columns: numbers and their squares.
X L'ordre des arguments est inversé avec writematrix.§Argument order is reversed compared with writematrix.§csvwrite(nom, A), mais writematrix(A, nom).§csvwrite(name, A), but writematrix(A, name).
V writematrix csvread dlmwrite
@isfile
B Répond vrai (1) si le fichier existe, faux (0) sinon. À tester avant de lire un fichier pour éviter une erreur.§Returns true (1) if the file exists, false (0) otherwise. Test it before reading to avoid an error.
F tf = isfile('nom')§nom est un chemin, absolu ou à partir du dossier courant.§nom is a path, absolute or from the current folder.
E if ~isfile('absent.txt'), disp('pas encore créé'), end§Le message s'affiche car le fichier n'existe pas.§The message shows because the file does not exist.
V isfolder exist delete
@isfolder,isdir
B Répond vrai (1) si le nom désigne un dossier existant. Un fichier ordinaire donne faux.§Returns true (1) if the name is an existing folder. A plain file gives false.
F tf = {n}('nom')§nom est le chemin à tester.§nom is the path to test.
E if ~{n}('sorties'), mkdir sorties, end, {n}('sorties')§Crée le dossier s'il manque, puis affiche 1.§Creates the folder if missing, then shows 1.
V isfile mkdir exist
@fullfile
B Assemble des morceaux de chemin avec le bon séparateur pour votre système. Évite d'écrire à la main les / ou \.§Joins path pieces with the right separator for your system. No need to type / or \ yourself.
F p = fullfile(dossier, sousdossier, nom)§Chaque argument est un texte ; p est le chemin assemblé.§Each argument is text; p is the joined path.
E p = fullfile('tp', 'seance2', 'releve.csv'), [d, n, e] = fileparts(p)§Assemble un chemin, puis le redécoupe.§Builds a path, then splits it again.
V fileparts filesep pwd
@mkdir
B Crée un dossier, par exemple pour ranger les résultats d'un TP. Les dossiers intermédiaires sont créés aussi, et un dossier déjà présent ne provoque pas d'erreur.§Creates a folder, e.g. to store results. Missing parent folders are created too, and an existing folder is not an error.
F mkdir nom§nom est le dossier à créer.§nom is the folder to create.
E mkdir('bilan/figures'), isfolder('bilan/figures')§Crée deux niveaux d'un coup ; affiche 1.§Creates two levels at once; shows 1.
V rmdir isfolder cd
@now
B Renvoie la date et l'heure actuelles sous forme d'un numéro de jour (la partie décimale représente l'heure). Pratique pour calculer des durées.§Returns the current date and time as a serial day number (the fraction is the time of day). Handy to compute durations.
F t = now§t est un nombre de jours, comme ceux de datenum.§t is a day count, like datenum's.
E datestr(now, 'HH:MM')§Affiche l'heure actuelle.§Shows the current time.
E jours = floor(datenum(2030,1,1) - now)§Nombre de jours restant avant 2030.§Days left before 2030.
V datenum datestr clock tic
@clock
B Donne la date et l'heure actuelles dans un vecteur de six nombres. Utile pour récupérer l'année ou l'heure séparément.§Gives current date and time as a six-number vector. Useful to get the year or hour separately.
F c = clock§c = [année mois jour heure minute secondes].§c = [year month day hour minute seconds].
E c = clock; annee = c(1), heure = c(4)§Extrait l'année et l'heure.§Extracts the year and the hour.
V now date etime
@date
B Donne la date du jour sous forme de texte, au format jj-mm-aaaa.§Gives today's date as text, in dd-mm-yyyy form.
F d = date§d est un texte comme '05-03-2027'.§d is text like '05-03-2027'.
E fprintf('Rapport du %s\n', date)§Place la date du jour dans un titre.§Puts today's date in a heading.
V now datestr clock
@weekday
B Dit quel jour de la semaine tombe une date : 1 = dimanche, 2 = lundi, jusqu'à 7 = samedi.§Tells the day of the week of a date: 1 = Sunday, 2 = Monday, up to 7 = Saturday.
F n = weekday(d)§d est un numéro de jour (datenum) ou une date datetime ; n va de 1 à 7.§d is a day number (datenum) or a datetime; n goes from 1 to 7.
E n = weekday(datenum(2026, 7, 14))§Le 14 juillet 2026 est un mardi : n vaut 3.§14 July 2026 is a Tuesday: n is 3.
X Erreur avec une date écrite en texte.§Error with a date given as text.§Convertissez-la d'abord : weekday(datenum('2026-07-14')).§Convert first: weekday(datenum('2026-07-14')).
V datenum datestr date
@fplot
B Trace directement la courbe d'une fonction, sans préparer vous-même les points x et y. La fonction est évaluée en 200 points.§Plots a function's curve directly, without building x and y yourself. The function is sampled at 200 points.
F fplot(f)§f est une fonction @(x) ; l'intervalle est [-5 5].§f is an @(x) function; the interval is [-5 5].
F fplot(f, [a b])§Trace f entre a et b.§Plots f between a and b.
E fplot(@(x) exp(-x/3).*sin(2*x), [0 10])§Une oscillation amortie.§A damped oscillation.
V plot linspace fimplicit
@barh
B Dessine des barres horizontales, une par valeur. Plus lisible que bar quand les étiquettes sont longues.§Draws horizontal bars, one per value. Easier to read than bar when labels are long.
F barh(y)§y donne la longueur de chaque barre, placées en 1, 2, 3...§y gives each bar length, placed at 1, 2, 3...
F barh(x, y)§x donne la position verticale de chaque barre, y sa longueur.§x gives each bar's vertical position, y its length.
E barh([2019 2020 2021], [40 55 70]), xlabel('ventes')§Une barre par année.§One bar per year.
V bar hist pareto
@hist
B Compte combien de valeurs tombent dans chaque intervalle et dessine ces effectifs en barres. Sert à voir la forme d'une série de mesures.§Counts how many values fall in each interval and draws the counts as bars. Shows the shape of a data set.
F hist(x)§x est la série de valeurs ; 10 classes.§x is the data; 10 bins.
F hist(x, n)§n est le nombre de classes.§n is the number of bins.
E hist([8 9 10 10 11 11 11 12 12 14], 4)§Répartition de dix notes en 4 classes.§Ten marks spread over 4 bins.
X « hist ne retourne aucune valeur ».§"hist returns no value".§Dans MiniLab hist dessine seulement ; pour les effectifs, utilisez histcounts.§In MiniLab hist only draws; use histcounts for the counts.
V histogram histcounts bar
@area
B Trace une courbe et colorie la surface qui la sépare de l'axe horizontal. Utile pour montrer une quantité cumulée ou un volume.§Draws a curve and colours the area between it and the horizontal axis. Good for showing amounts or volumes.
F area(y)§y contre les positions 1, 2, 3...§y against positions 1, 2, 3...
F area(x, y)§x donne les abscisses, y les hauteurs.§x gives abscissas, y heights.
E x = linspace(0, pi, 50); area(x, sin(x))§L'aire sous une arche de sinus.§The area under one sine arch.
V plot fill trapz
@fill
B Dessine un polygone rempli à partir des coordonnées de ses sommets. Le contour est refermé automatiquement.§Draws a filled polygon from its vertex coordinates. The outline is closed automatically.
F fill(x, y)§x et y sont les coordonnées des sommets.§x and y are the vertex coordinates.
F fill(x, y, 'couleur')§La couleur est une lettre comme 'r', 'g', 'b' ou un nom.§The colour is a letter like 'r', 'g', 'b' or a name.
E t = linspace(0, 2*pi, 7); fill(cos(t), sin(t), 'g'), axis equal§Un hexagone vert.§A green hexagon.
V patch area plot
@stem
B Dessine chaque valeur comme un bâton terminé par un point. Convient aux signaux échantillonnés et aux suites.§Draws each value as a stick ending in a dot. Suited to sampled signals and sequences.
F stem(y)§y aux positions 1, 2, 3...§y at positions 1, 2, 3...
F stem(x, y)§Les bâtons sont placés aux abscisses x.§Sticks are placed at abscissas x.
E n = 0:10; stem(n, 0.8.^n)§Une suite géométrique qui décroît.§A decaying geometric sequence.
V stairs plot bar
@stairs
B Trace les valeurs en marches d'escalier : chaque valeur reste constante jusqu'à la suivante.§Plots values as steps: each value holds until the next one.
F stairs(y)§y aux positions 1, 2, 3...§y at positions 1, 2, 3...
F stairs(x, y)§x donne les instants où la valeur change.§x gives the instants where the value changes.
E t = 0:5; stairs(t, [0 1 1 3 2 2])§Un signal constant par morceaux.§A piecewise constant signal.
V stem plot
@errorbar
B Trace des points reliés avec, pour chacun, une barre verticale montrant son incertitude. Typique des résultats de TP.§Plots joined points, each with a vertical bar showing its uncertainty. Typical for lab results.
F errorbar(x, y, e)§x et y sont les mesures ; e l'incertitude de chaque point (la barre va de y-e à y+e).§x and y are measurements; e the uncertainty of each (the bar spans y-e to y+e).
E x = 1:5; y = [2.1 3.9 6.2 7.8 10.1]; errorbar(x, y, 0.3*ones(1,5))§La même incertitude sur chaque mesure.§Same uncertainty on each measurement.
X Erreur « attend x, y et l'erreur ».§Error "expects x, y and the error".§MiniLab demande les trois arguments, e ayant une valeur par point.§MiniLab needs all three, e having one value per point.
V plot std polyfit
@semilogx,loglog
B Comme plot, mais avec une échelle logarithmique : semilogx sur l'axe x, loglog sur les deux axes. Sert quand les valeurs couvrent plusieurs ordres de grandeur.§Like plot, with a logarithmic scale: semilogx on x, loglog on both axes. Useful when values span several orders of magnitude.
F {n}(x, y)§x et y sont les données (positives sur un axe logarithmique).§x and y are the data (positive on a log axis).
F {n}(x, y, 'r--')§Le texte règle couleur et style de la ligne.§The text sets line colour and style.
E f = logspace(0, 4, 100); {n}(f, 1./sqrt(1 + (f/100).^2)), grid on§La réponse d'un filtre sur quatre décades.§A filter response over four decades.
V plot semilogy logspace
@imagesc
B Affiche une matrice comme une image : chaque case a une couleur selon sa valeur, l'échelle étant ajustée aux données.§Shows a matrix as an image: each cell is coloured by its value, with the scale fitted to the data.
F imagesc(A)§A est la matrice à visualiser ; la ligne 1 est en haut.§A is the matrix to view; row 1 is at the top.
E [X, Y] = meshgrid(-3:0.1:3); imagesc(exp(-X.^2 - Y.^2)), colorbar§Une tache claire au centre.§A bright spot in the middle.
V image pcolor colorbar
@mesh
B Dessine une surface 3D sous forme de grillage. La hauteur en chaque point vient de la matrice Z.§Draws a 3D surface as a wire grid. The height at each point comes from matrix Z.
F mesh(Z)§Les colonnes et lignes de Z servent de coordonnées.§Z's columns and rows serve as coordinates.
F mesh(X, Y, Z)§X et Y sont les grilles (voir meshgrid), Z les hauteurs.§X and Y are the grids (see meshgrid), Z the heights.
E [X, Y] = meshgrid(-3:0.25:3); mesh(X, Y, sin(X).*cos(Y))§Un relief ondulé.§A wavy landscape.
X Erreur sur la taille de X, Y, Z.§Error about X, Y, Z sizes.§Z doit avoir au moins 2 lignes et 2 colonnes ; utilisez meshgrid et les opérateurs .* .^.§Z needs at least 2 rows and columns; use meshgrid and .* .^ operators.
V surf meshgrid contour
@contour
B Trace les courbes de niveau d'une surface, comme sur une carte topographique : chaque ligne relie des points de même hauteur.§Draws level lines of a surface, like a topographic map: each line joins points of equal height.
F contour(Z)§10 niveaux.§10 levels.
F contour(X, Y, Z, n)§X, Y grilles, Z hauteurs, n nombre de niveaux.§X, Y grids, Z heights, n number of levels.
E [X, Y] = meshgrid(-2:0.1:2); contour(X, Y, X.*exp(-X.^2 - Y.^2), 15)§Un creux et une bosse.§A dip and a bump.
V contourf mesh meshgrid
@contourf
B Comme contour, mais remplit de couleur l'espace entre les courbes de niveau.§Like contour, but fills the space between level lines with colour.
F contourf(Z)§10 niveaux.§10 levels.
F contourf(X, Y, Z, n)§n est le nombre de niveaux.§n is the number of levels.
E [X, Y] = meshgrid(-2:0.1:2); contourf(X, Y, sin(X) + cos(Y), 8), colorbar§Des zones colorées avec leur échelle.§Coloured zones with their scale.
V contour imagesc colorbar
@plot3
B Trace une courbe dans l'espace en reliant les points (x, y, z) dans l'ordre.§Draws a curve in space by joining the points (x, y, z) in order.
F plot3(x, y, z)§Trois vecteurs de même longueur.§Three vectors of the same length.
F plot3(x, y, z, 'r--')§Le texte règle la couleur et le style.§The text sets colour and style.
E t = linspace(0, 6*pi, 200); plot3(t.*cos(t), t.*sin(t), t)§Une spirale qui s'élargit.§A widening spiral.
V scatter3 plot view
@scatter3
B Place un nuage de points dans l'espace, sans les relier.§Places a cloud of points in space, without joining them.
F scatter3(x, y, z)§Trois vecteurs de même longueur : les coordonnées de chaque point.§Three vectors of equal length: each point's coordinates.
E rng(1); scatter3(randn(1,100), randn(1,100), randn(1,100))§Cent points dispersés autour de l'origine.§A hundred points scattered around the origin.
V plot3 scatter view
@view
B Choisit l'angle sous lequel on regarde un graphique 3D.§Chooses the angle from which a 3D plot is seen.
F view(azimut, elevation)§Deux angles en degrés : rotation autour de l'axe vertical, puis hauteur du regard.§Two angles in degrees: rotation around the vertical axis, then viewing height.
F view(2)§Vue de dessus.§Top view.
F view(3)§Vue 3D habituelle (-37,5° ; 30°).§Usual 3D view (-37.5°, 30°).
E [X, Y] = meshgrid(-2:0.2:2); surf(X, Y, X.^2 - Y.^2), view(0, 0)§La selle vue de face.§The saddle seen from the front.
V surf mesh plot3
@colorbar
B Ajoute à côté du graphique la barre qui dit quelle valeur correspond à chaque couleur.§Adds beside the plot the bar telling which value each colour stands for.
F colorbar§S'applique au dernier tracé coloré (surf, contourf, imagesc…).§Applies to the last coloured plot (surf, contourf, imagesc…).
E imagesc([1 5 9; 2 6 10]), colormap(jet), colorbar§L'échelle va de 1 à 10.§The scale runs from 1 to 10.
X « tracez d'abord surf, contourf ou imagesc ».§"plot surf, contourf or imagesc first".§Appelez colorbar après un tracé coloré.§Call colorbar after a coloured plot.
V colormap imagesc caxis
@clf
B Efface tout le contenu de la figure courante sans fermer sa fenêtre, pour repartir d'un dessin vide.§Erases the current figure without closing its window, to start a fresh drawing.
F clf§Efface la figure courante.§Clears the current figure.
E plot(1:5), clf, bar([3 1 2])§Seul le diagramme en barres reste.§Only the bar chart remains.
V close figure cla hold
@sgtitle
B Écrit un titre général au-dessus de toute la figure, utile quand elle contient plusieurs sous-graphiques.§Writes a global title above the whole figure, useful with several subplots.
F sgtitle('texte')§Le texte est le titre de la figure.§The text is the figure title.
E subplot(1,2,1), plot(1:3), title('a'), subplot(1,2,2), plot(3:-1:1), title('b'), sgtitle('Comparaison')§Un titre commun aux deux graphiques.§One title for both plots.
V title subplot subtitle
@zlabel
B Donne un nom à l'axe vertical z d'un graphique 3D. S'il n'y a pas encore d'axes 3D, ils sont créés.§Names the vertical z axis of a 3D plot. 3D axes are created if needed.
F zlabel('texte')§Le texte affiché le long de l'axe z.§The text shown along the z axis.
E t = 0:0.1:10; plot3(cos(t), sin(t), t), zlabel('altitude (m)')§Nomme l'axe vertical d'une hélice.§Labels the vertical axis of a helix.
V xlabel ylabel zlim
@xticks,yticks
B Choisit à quels endroits de l'axe ({n}) apparaissent les graduations. Utile pour n'afficher que des valeurs parlantes.§Chooses where the tick marks appear on the axis ({n}). Useful to show only meaningful values.
F {n}(valeurs)§valeurs est un vecteur croissant de positions.§valeurs is an increasing vector of positions.
E x = linspace(0, 2*pi, 100); plot(x, sin(x)), {n}([0 1 2])§Trois graduations seulement.§Only three ticks.
X Erreur quand on appelle {n} sans argument.§Error when calling {n} with no argument.§MiniLab ne permet pas de relire les graduations : donnez toujours le vecteur.§MiniLab cannot read ticks back: always pass the vector.
V xticklabels yticklabels xlim
@xline
B Ajoute une ligne verticale en pointillés pour repérer une valeur de x.§Adds a dashed vertical line marking an x value.
F xline(v)§v est l'abscisse ; un vecteur donne plusieurs lignes.§v is the abscissa; a vector gives several lines.
E x = 0:0.1:5; plot(x, x.*exp(-x)), xline(1)§Repère le maximum de la courbe.§Marks the maximum of the curve.
V yline plot text
@yline
B Ajoute une ligne horizontale en pointillés pour repérer un seuil ou une moyenne.§Adds a dashed horizontal line marking a threshold or a mean.
F yline(v)§v est l'ordonnée ; un vecteur donne plusieurs lignes.§v is the ordinate; a vector gives several lines.
E y = [12 9 15 11 14]; bar(y), yline(mean(y))§La moyenne tracée sur les barres.§The mean drawn over the bars.
V xline mean
@text
B Écrit un texte à un endroit précis du graphique, choisi dans les coordonnées des axes.§Writes text at a given place on the plot, in axis coordinates.
F text(x, y, 'texte')§x et y sont la position (un seul nombre chacun), puis le texte.§x and y are the position (one number each), then the text.
E x = linspace(0, pi, 50); plot(x, sin(x)), text(pi/2, 1, 'maximum')§Annote le sommet de la courbe.§Labels the top of the curve.
V title xlabel legend
@narginchk
B À placer au début de votre fonction : vérifie que l'appelant a donné un nombre d'arguments acceptable, sinon une erreur claire arrête tout.§Put it at the top of your function: checks the caller passed an acceptable number of arguments, otherwise a clear error stops everything.
F narginchk(min, max)§min et max sont les nombres d'arguments d'entrée tolérés (Inf pour sans limite).§min and max are the allowed input counts (Inf for no limit).
E try, narginchk(1, 2), catch e, disp(e.message), end§Hors d'une fonction il n'y a aucun argument : le message d'erreur s'affiche.§Outside a function there are no arguments, so the error message shows.
V nargoutchk nargin print_usage
@nargoutchk
B Dans une fonction, vérifie combien de sorties l'appelant demande.§Inside a function, checks how many outputs the caller asks for.
F nargoutchk(min, max)§min et max encadrent le nombre de sorties acceptées.§min and max bound the accepted number of outputs.
E try, nargoutchk(1, 2), catch e, disp(e.message), end§Sans sortie demandée, le message s'affiche.§With no output requested, the message shows.
V narginchk nargout
@assert
B Arrête le programme avec un message si une condition est fausse. Sert de garde-fou ou à tester que vos résultats sont corrects.§Stops the program with a message if a condition is false. Use it as a guard or to test your results.
F assert(condition)§La condition doit être vraie pour tous ses éléments.§The condition must be true for all its elements.
F assert(condition, 'message %d', v)§Message personnalisé, avec le format de fprintf.§Custom message, using fprintf formats.
F assert(valeur, attendu)§Avec deux nombres : erreur s'ils ne sont pas exactement égaux.§With two numbers: error if they are not exactly equal.
E x = -3; try, assert(x > 0, 'x = %d est négatif', x), catch e, disp(e.message), end§Affiche le message avec la valeur fautive.§Shows the message with the offending value.
X Deux réels presque égaux font échouer le test.§Two nearly equal reals fail the test.§Comparez avec une tolérance : assert(abs(a-b) < 1e-9).§Compare with a tolerance: assert(abs(a-b) < 1e-9).
V error validateattributes MException
@MException
B Prépare un objet d'erreur avec un identifiant et un message, que vous lancerez ensuite avec throw. Dans MiniLab c'est une structure (champs message, identifier, stack).§Builds an error object with an identifier and a message, to be launched later with throw. In MiniLab it is a struct (fields message, identifier, stack).
F ME = MException('id:cas', 'message %d', v)§L'identifiant classe l'erreur ; le message accepte les formats de fprintf et leurs valeurs v.§The identifier classifies the error; the message takes fprintf formats with values v.
E try, throw(MException('tp:age', 'Âge %d impossible', -2)), catch e, disp(e.identifier), disp(e.message), end§Lance l'erreur puis lit son identifiant et son message.§Throws the error then reads its identifier and message.
V throw rethrow error getReport
@rethrow,throw,throwAsCaller
B Lance une erreur à partir d'un objet d'erreur. Dans MiniLab, throw, rethrow et throwAsCaller font exactement la même chose.§Raises an error from an error object. In MiniLab, throw, rethrow and throwAsCaller behave exactly the same.
F {n}(ME)§ME est l'erreur attrapée par catch ou créée avec MException.§ME is the error caught by catch or built with MException.
E try, try, error('tp:div', 'division impossible'), catch e, disp('vu'), {n}(e); end, catch f, disp(f.identifier), end§L'erreur est signalée puis relancée au niveau supérieur, qui lit son identifiant.§The error is noted then raised to the outer level, which reads its identifier.
V MException error getReport
@getReport
B Transforme une erreur attrapée en texte « Erreur : message », pratique pour l'afficher ou l'écrire dans un journal.§Turns a caught error into the text "Erreur : message", handy to display or log it.
F texte = getReport(ME)§ME est l'erreur reçue par catch ; le texte contient son message.§ME is the error received by catch; the text holds its message.
E try, ones(2,3)*ones(2,3), catch e, fprintf('%s\n', getReport(e)), end§Affiche l'erreur de dimensions sans arrêter le programme.§Shows the dimension error without stopping the program.
V MException rethrow error
@print_usage
B Dans votre fonction, signale qu'elle a été mal appelée : elle s'arrête avec « Utilisation incorrecte de la fonction ».§Inside your function, reports it was called wrongly: it stops with an "incorrect usage" error.
F print_usage()§Sans argument.§No argument.
E try, print_usage(), catch e, disp(e.message), end§Affiche le message d'utilisation incorrecte.§Shows the incorrect-usage message.
V narginchk error
@validateattributes
B Vérifie en une ligne le type et les propriétés d'une valeur ; erreur si une exigence n'est pas remplie, rien sinon.§Checks a value's type and properties in one line; errors if a requirement fails, otherwise does nothing.
F validateattributes(x, {'numeric'}, {'positive', 'integer'})§x est la valeur ; la 1re cellule liste les classes admises ; la 2e les propriétés (positive, nonnegative, nonzero, integer, scalar, vector, row, column, finite, real, nonempty, nonnan).§x is the value; first cell lists allowed classes; second the properties (positive, nonnegative, nonzero, integer, scalar, vector, row, column, finite, real, nonempty, nonnan).
E try, validateattributes(2.5, {'numeric'}, {'integer'}), catch e, disp(e.message), end§2,5 n'est pas un entier : le message le dit.§2.5 is not an integer: the message says so.
X Une propriété mal orthographiée ne provoque aucune erreur.§A misspelled property raises no error.§MiniLab ignore les propriétés qu'il ne connaît pas : recopiez celles de la liste.§MiniLab ignores unknown properties: use those listed.
V assert validatestring isa
@validatestring
B Vérifie qu'un texte correspond à l'un des choix permis, même abrégé et sans tenir compte des majuscules, et renvoie le choix complet.§Checks a text matches one of the allowed choices, even abbreviated and ignoring case, and returns the full choice.
F s = validatestring(texte, {'choix1', 'choix2'})§texte est la saisie, la cellule les choix ; s est le premier choix qui commence ainsi.§texte is the input, the cell the choices; s is the first choice that starts that way.
E couleur = validatestring('Ro', {'vert', 'rouge'})§L'abréviation devient 'rouge'.§The abbreviation becomes 'rouge'.
V assert strcmpi
@normpdf
B Donne la hauteur de la courbe en cloche (densité de la loi normale) en x. Sert à tracer la courbe ; ce n'est pas une probabilité.§Gives the height of the bell curve (normal density) at x. Used to draw the curve; it is not a probability.
F y = normpdf(x)§Loi centrée réduite : moyenne 0, écart type 1.§Standard law: mean 0, standard deviation 1.
F y = normpdf(x, mu, sigma)§mu est la moyenne, sigma l'écart type ; x peut être un vecteur.§mu is the mean, sigma the standard deviation; x may be a vector.
E x = 60:0.5:140; plot(x, normpdf(x, 100, 15))§La cloche centrée sur 100.§The bell centred on 100.
V normcdf norminv normrnd
@normcdf
B Donne la probabilité qu'une grandeur normale soit inférieure ou égale à x.§Gives the probability that a normal quantity is at most x.
F p = normcdf(x)§Moyenne 0, écart type 1.§Mean 0, standard deviation 1.
F p = normcdf(x, mu, sigma)§mu moyenne, sigma écart type ; p est entre 0 et 1.§mu mean, sigma standard deviation; p lies between 0 and 1.
E p = normcdf(12, 10, 2) - normcdf(8, 10, 2)§Probabilité de tomber entre 8 et 12 : environ 0,68.§Probability of falling between 8 and 12: about 0.68.
X On cherche la probabilité de dépasser x et on obtient l'inverse.§Looking for P(X > x) you get the opposite.§Calculez 1 - normcdf(x, mu, sigma).§Compute 1 - normcdf(x, mu, sigma).
V norminv normpdf
@norminv
B Fait l'inverse de normcdf : pour une probabilité p, trouve la valeur x en dessous de laquelle se trouve cette proportion.§Inverse of normcdf: for a probability p, finds the value x below which that proportion lies.
F x = norminv(p)§Loi centrée réduite.§Standard law.
F x = norminv(p, mu, sigma)§p entre 0 et 1, mu moyenne, sigma écart type.§p between 0 and 1, mu mean, sigma standard deviation.
E seuil = norminv(0.90, 100, 15)§90 % des valeurs sont sous ce seuil (environ 119,2).§90% of values are below this threshold (about 119.2).
V normcdf normpdf
@binopdf
B Probabilité d'obtenir exactement x succès sur n essais indépendants, comme le nombre de « pile » en n lancers.§Probability of exactly x successes in n independent trials, like the number of heads in n tosses.
F y = binopdf(x, n, p)§x nombre de succès (peut être un vecteur), n nombre d'essais, p probabilité d'un succès.§x success count (may be a vector), n number of trials, p success probability.
E y = binopdf(0:4, 4, 0.5)§Les probabilités de 0 à 4 piles : 0,0625 0,25 0,375 0,25 0,0625.§Probabilities of 0 to 4 heads: 0.0625 0.25 0.375 0.25 0.0625.
V binocdf binornd poisspdf
@poisscdf
B Probabilité d'observer au plus x événements quand leur nombre suit une loi de Poisson (appels, pannes...).§Probability of at most x events when their count follows a Poisson law (calls, failures...).
F p = poisscdf(x, lambda)§x nombre d'événements, lambda leur nombre moyen.§x event count, lambda their mean number.
E p = 1 - poisscdf(0, 2)§Probabilité d'au moins un événement quand on en attend 2.§Probability of at least one event when 2 are expected.
V poisspdf binocdf
@tinv
B Donne la valeur de Student à utiliser pour un intervalle de confiance quand l'échantillon est petit.§Gives the Student value to use for a confidence interval with a small sample.
F t = tinv(p, nu)§p probabilité cumulée (0,975 pour 95 % bilatéral), nu degrés de liberté (souvent n-1).§p cumulative probability (0.975 for two-sided 95%), nu degrees of freedom (often n-1).
E x = [9 11 10 12 8]; marge = tinv(0.975, numel(x)-1)*std(x)/sqrt(numel(x))§Demi-largeur de l'intervalle à 95 % autour de la moyenne.§Half-width of the 95% interval around the mean.
V ttest norminv
@chi2cdf
B Probabilité qu'une loi du khi-deux prenne une valeur au plus égale à x. Sert aux tests d'ajustement et d'indépendance.§Probability that a chi-square law is at most x. Used in goodness-of-fit and independence tests.
F p = chi2cdf(x, nu)§x la statistique du test, nu les degrés de liberté.§x the test statistic, nu the degrees of freedom.
E p_critique = 1 - chi2cdf(7.2, 2)§La probabilité critique d'une statistique de 7,2 (environ 0,027).§The p-value of a statistic of 7.2 (about 0.027).
V chi2inv chi2pdf
@ttest
B Teste si la moyenne d'une série diffère d'une valeur de référence. h = 1 signifie que l'écart est significatif, h = 0 qu'on ne peut pas conclure à une différence.§Tests whether the mean of a series differs from a reference value. h = 1 means a significant difference, h = 0 that none can be concluded.
F [h, p] = ttest(x)§Compare la moyenne de x à 0.§Compares the mean of x with 0.
F [h, p, ci, stats] = ttest(x, m, 'Alpha', a)§m valeur de référence, a le seuil (0,05 par défaut) ; p probabilité critique, ci intervalle de confiance, stats (tstat, df, sd).§m reference value, a the level (0.05 by default); p p-value, ci confidence interval, stats (tstat, df, sd).
E avant = [80 85 78 90 88]; apres = [76 82 77 85 84]; [h, p] = ttest(avant - apres)§Test apparié : la différence est significative (h = 1).§Paired test: the difference is significant (h = 1).
V ttest2 anova1 tinv
@ttest2
B Teste si deux groupes indépendants ont des moyennes différentes, en supposant des variances égales.§Tests whether two independent groups have different means, assuming equal variances.
F [h, p, ci, stats] = ttest2(x, y)§x et y les deux échantillons (tailles libres) ; ci encadre la différence des moyennes.§x and y the two samples (any sizes); ci brackets the difference of means.
F h = ttest2(x, y, 'Alpha', 0.01)§Seuil plus exigeant.§Stricter level.
E [h, p, ci] = ttest2([20 22 19 21], [27 29 28 26])§Les deux groupes sont nettement différents : h = 1.§The two groups clearly differ: h = 1.
V ttest anova1
@anova1
B Compare les moyennes de plusieurs groupes d'un coup. Une petite valeur de p (sous 0,05) indique qu'au moins un groupe diffère des autres.§Compares the means of several groups at once. A small p (below 0.05) means at least one group differs.
F p = anova1(Y)§Chaque colonne de Y est un groupe.§Each column of Y is a group.
F p = anova1(y, groupes)§y toutes les valeurs, groupes leur étiquette (cellule de textes ou numéros).§y all values, groupes their labels (cell of texts or numbers).
E p = anova1([12 14 13 20 21 19], [1 1 1 2 2 2])§Deux groupes très éloignés : p est minuscule.§Two well separated groups: p is tiny.
X Aucun tableau ni graphique n'apparaît.§No table or figure appears.§MiniLab renvoie seulement p ; tracez boxplot pour voir les groupes.§MiniLab only returns p; use boxplot to see the groups.
V ttest2 boxplot
@boxplot
B Résume une série par une boîte : trait central = médiane, bords = quartiles, points isolés = valeurs aberrantes. Idéal pour comparer des groupes.§Summarises a series with a box: middle line = median, edges = quartiles, lone points = outliers. Great to compare groups.
F boxplot(x)§x vecteur : une boîte.§x vector: one box.
F boxplot(M)§Matrice : une boîte par colonne (les NaN sont ignorés).§Matrix: one box per column (NaN ignored).
E rng(2); boxplot([10 + randn(30,1), 12 + 2*randn(30,1)])§Deux groupes de dispersion différente.§Two groups with different spread.
V median iqr hist anova1
@rng
B Fixe le point de départ des nombres aléatoires pour obtenir les mêmes tirages à chaque exécution. Très utile pour déboguer ou rendre un TP reproductible.§Sets the starting point of random numbers so each run draws the same values. Great for debugging or reproducible work.
F rng(graine)§graine est un entier positif ou nul.§graine is a non-negative integer.
F rng('default')§Équivaut à la graine 0.§Same as seed 0.
F rng('shuffle')§Graine imprévisible.§Unpredictable seed.
E rng(42); u = randi(10, 1, 5); rng(42); isequal(u, randi(10, 1, 5))§Les deux tirages sont identiques : affiche 1.§Both draws are identical: shows 1.
V rand randn randi randperm
@eval
B Exécute un texte comme s'il était une ligne de code. À réserver aux cas où le code doit être fabriqué pendant l'exécution.§Runs a text as if it were a line of code. Keep it for cases where code must be built at run time.
F eval(code)§code est le texte à exécuter.§code is the text to run.
F eval(code, secours)§Si code échoue, le texte secours est exécuté.§If code fails, the fallback text is run.
E for k = 1:3, eval(sprintf('v%d = k^2;', k)); end, v3§Crée v1, v2, v3 ; v3 vaut 9.§Creates v1, v2, v3; v3 is 9.
X v = eval('2+3') produit une erreur.§v = eval('2+3') raises an error.§Dans MiniLab eval ne renvoie rien : écrivez eval('v = 2+3;').§In MiniLab eval returns nothing: write eval('v = 2+3;').
V evalc evalin str2double feval
@evalc
B Exécute du code et capture ce qu'il aurait affiché dans un texte, au lieu de l'écrire à l'écran.§Runs code and captures what it would print into a text, instead of showing it.
F t = evalc(code)§code est le texte à exécuter, t l'affichage obtenu.§code is the text to run, t the captured output.
E t = evalc('disp(6*7)'); n = str2double(t)§Récupère 42 depuis l'affichage.§Recovers 42 from the output.
V eval sprintf
@evalin
B Exécute du code dans un autre espace de variables : 'base' (la fenêtre de commande) ou 'caller' (celui qui a appelé votre fonction).§Runs code in another variable space: 'base' (command window) or 'caller' (whoever called your function).
F evalin('base', code)§Le premier texte choisit l'espace, le second est le code.§The first text picks the space, the second is the code.
E evalin('base', 'compteur = 10;'), compteur§La variable est créée dans l'espace de base.§The variable is created in the base workspace.
X r = evalin('base', 'x') produit une erreur.§r = evalin('base', 'x') raises an error.§Dans MiniLab evalin ne renvoie rien : passez la valeur en argument de votre fonction.§In MiniLab evalin returns nothing: pass the value as a function argument.
V assignin eval
@assignin
B Crée ou modifie une variable dans l'espace 'base' ou 'caller', par exemple depuis une fonction.§Creates or changes a variable in the 'base' or 'caller' space, e.g. from a function.
F assignin('base', 'nom', valeur)§L'espace, le nom de la variable (texte), puis sa valeur.§The space, the variable name (text), then its value.
E assignin('base', 'seuil', 0.5), seuil§La variable seuil apparaît avec la valeur 0,5.§Variable seuil appears with value 0.5.
V evalin eval
@mfilename
B Donne le nom du fichier .m en cours d'exécution, sans extension. Dans la fenêtre de commande le texte est vide.§Gives the name of the running .m file, without extension. In the command window the text is empty.
F nom = mfilename§Aucun argument.§No argument.
E prefixe = [mfilename '_resultats.csv']§Un nom de fichier basé sur le script en cours.§A file name based on the running script.
V run which
@drawnow
B Demande que les graphiques soient mis à jour tout de suite, au milieu d'une boucle par exemple.§Asks for plots to be refreshed right away, for instance inside a loop.
F drawnow§Aucun argument.§No argument.
E for k = 1:3, plot(1:10, (1:10)*k), ylim([0 30]), drawnow; end§La droite est redessinée à chaque tour.§The line is redrawn at each turn.
V pause plot figure
@beep
B Commande acceptée pour les programmes Matlab ; elle ne produit aucun son audible dans MiniLab.§Accepted for Matlab programs; it makes no audible sound in MiniLab.
F beep§Aucun argument.§No argument.
E disp('calcul terminé'), beep§Le message reste le vrai signal.§The message is the real signal.
V disp msgbox
@exit,quit
B Dans MiniLab, {n} ne ferme rien : la commande rappelle de fermer la fenêtre pour quitter.§In MiniLab, {n} closes nothing: it reminds you to close the window to quit.
F {n}§Affiche le rappel.§Prints the reminder.
E disp('fin'), {n}§Affiche « fin » puis le rappel.§Prints "fin" then the reminder.
V close
@fgetl
B Lit une ligne d'un fichier ouvert avec fopen, sans le retour à la ligne. Chaque appel avance à la suivante.§Reads one line of a file opened with fopen, without the newline. Each call moves to the next.
F ligne = fgetl(fid)§fid est le numéro donné par fopen ; ligne vaut -1 à la fin.§fid is the number from fopen; ligne is -1 at the end.
E f = fopen('l.txt','w'); fprintf(f,'un\ndeux\n'); fclose(f); f = fopen('l.txt'); while ~feof(f), disp(fgetl(f)), end, fclose(f); delete l.txt§Parcourt le fichier ligne par ligne.§Walks the file line by line.
V fgets feof fopen readlines
@fgets
B Comme fgetl, mais la ligne garde son caractère de fin de ligne.§Like fgetl, but the line keeps its newline character.
F ligne = fgets(fid)§fid vient de fopen ; -1 à la fin du fichier.§fid comes from fopen; -1 at end of file.
E f = fopen('g.txt','w'); fprintf(f,'abc\n'); fclose(f); f = fopen('g.txt'); n = length(fgets(f)), fclose(f); delete g.txt§La longueur est 4 : trois lettres et le saut de ligne.§Length is 4: three letters and the newline.
V fgetl feof
@feof
B Indique si la lecture est arrivée au bout du fichier. Sert de condition d'arrêt d'une boucle de lecture.§Tells whether reading reached the end of the file. Used to stop a reading loop.
F tf = feof(fid)§fid vient de fopen ; tf vaut 1 à la fin.§fid comes from fopen; tf is 1 at the end.
E f = fopen('e.txt','w'); fprintf(f,'a\nb\nc\n'); fclose(f); f = fopen('e.txt'); n = 0; while ~feof(f), fgetl(f); n = n+1; end, n, fclose(f); delete e.txt§Compte les lignes : 3.§Counts the lines: 3.
V fgetl fclose frewind
@frewind
B Replace la lecture au début du fichier, pour le relire sans le rouvrir.§Moves reading back to the start of the file, to read it again without reopening.
F frewind(fid)§fid est le fichier ouvert.§fid is the open file.
E f = fopen('r.txt','w'); fprintf(f,'x\ny\n'); fclose(f); f = fopen('r.txt'); fgetl(f); frewind(f), debut = fgetl(f), fclose(f); delete r.txt§On relit la première ligne.§The first line is read again.
V fgetl feof fopen
@fputs,fwrite
B Écrit un texte tel quel dans un fichier ouvert en écriture : les % et \n ne sont pas interprétés.§Writes a text as is into a file open for writing: % and \n are not interpreted.
F {n}(fid, texte)§fid vient de fopen(..., 'w'), texte est ce qui est écrit.§fid comes from fopen(..., 'w'), texte is what gets written.
E f = fopen('w.txt','w'); {n}(f, ['total : 100%' newline]); fclose(f); type w.txt, delete w.txt§Le signe % est conservé.§The % sign is kept.
X '\n' apparaît en toutes lettres dans le fichier.§'\n' appears literally in the file.§Utilisez newline, ou fprintf qui interprète \n.§Use newline, or fprintf which interprets \n.
V fprintf fopen fclose
@fileread
B Renvoie tout le contenu d'un fichier texte dans une seule chaîne.§Returns the whole content of a text file as one string.
F texte = fileread('fichier')§Le texte est le nom du fichier.§The text is the file name.
E f = fopen('m.txt','w'); fprintf(f,'a;b;c'); fclose(f); parts = strsplit(fileread('m.txt'), ';'), delete m.txt§Lit puis découpe le contenu.§Reads then splits the content.
V readlines fopen type
@type
B Affiche le contenu d'un fichier texte dans la fenêtre de commande, sans le charger dans une variable.§Prints a text file in the command window without loading it into a variable.
F type fichier§fichier est le nom, avec son extension.§fichier is the name, with its extension.
E writematrix(magic(3), 't.csv'), type t.csv, delete t.csv§Montre ce qui a vraiment été écrit.§Shows what was really written.
V fileread edit ls
@delete
B Supprime un fichier du disque. MiniLab demande confirmation, car la suppression est définitive.§Deletes a file from disk. MiniLab asks for confirmation since deletion is permanent.
F delete fichier§fichier est le nom à supprimer.§fichier is the name to remove.
E fclose(fopen('tmp.txt','w')); delete tmp.txt, isfile('tmp.txt')§Après confirmation, affiche 0.§After confirming, shows 0.
V isfile rmdir clear
@fscanf
B Lit des nombres dans un fichier ouvert, selon un format comme %d (entiers) ou %f (réels).§Reads numbers from an open file, following a format such as %d (integers) or %f (reals).
F x = fscanf(fid, '%f')§fid vient de fopen ; x est une colonne de tous les nombres lus.§fid comes from fopen; x is a column of all numbers read.
F x = fscanf(fid, '%d', [m n])§Range les valeurs en m lignes, colonne par colonne (n peut être Inf).§Arranges values in m rows, column by column (n may be Inf).
V sscanf fprintf readmatrix
@sscanf
B Extrait les nombres contenus dans un texte, selon un format.§Extracts the numbers contained in a text, following a format.
F x = sscanf(texte, '%f')§texte à analyser ; x colonne de nombres.§texte to parse; x a column of numbers.
F x = sscanf(texte, '%d', [m n])§Mise en forme en matrice.§Shapes the result as a matrix.
E v = sscanf('12,7,30', '%d,')'§Les virgules font partie du format : [12 7 30].§Commas are part of the format: [12 7 30].
X [x, n] = sscanf(...) échoue.§[x, n] = sscanf(...) fails.§Une seule sortie dans MiniLab : utilisez numel(x).§Only one output in MiniLab: use numel(x).
V fscanf str2double str2num
@fflush,echo,diary,what,keyboard
B La commande {n} est acceptée pour que les programmes venus de Matlab tournent, mais elle n'a aucun effet dans MiniLab.§{n} is accepted so Matlab programs run, but has no effect in MiniLab.
F {n}§Ne fait rien.§Does nothing.
E {n}, disp('suite du programme')§L'exécution continue normalement.§Execution just goes on.
V disp whos
@addpath
B Ajoute un dossier à la liste où MiniLab cherche vos fonctions et scripts, après le dossier courant. Utile pour ranger vos fonctions à part.§Adds a folder to the places where MiniLab looks for your functions and scripts, after the current folder. Handy to keep functions apart.
F addpath('dossier')§dossier est un dossier existant ; il reste pris en compte jusqu'à la fermeture de MiniLab ou rmpath.§folder must exist; it stays until MiniLab closes or rmpath.
E mkdir('outils'), addpath('outils'), path§path affiche le dossier courant puis les dossiers ajoutés.§path shows the current folder, then the added ones.
X « Dossier introuvable ».§“Folder not found”.§Le dossier doit exister : vérifiez son nom, ou créez-le avec mkdir.§The folder must exist: check its name, or create it with mkdir.
V rmpath path cd
@rmpath
B Retire un dossier ajouté par addpath : ses fonctions ne sont plus trouvées.§Removes a folder added with addpath: its functions are no longer found.
F rmpath('dossier')§Un dossier absent de la liste est simplement ignoré.§A folder not in the list is simply ignored.
E mkdir('outils'), addpath('outils'), rmpath('outils'), path§Seul le dossier courant reste.§Only the current folder remains.
V addpath path
@path,which
B path affiche le dossier courant puis les dossiers ajoutés par addpath ; which dit d'où vient une fonction (intégrée ou fichier à vous).§path shows the current folder then those added with addpath; which tells where a function comes from (built-in or your file).
F path§Affiche le dossier de travail.§Prints the working folder.
F which nom§nom est la fonction cherchée.§nom is the function looked up.
E which mean§Indique que mean est intégrée à MiniLab.§Says mean is built into MiniLab.
V exist pwd help
@filesep,pathsep
B filesep est le caractère entre dossiers (/ ou \), pathsep celui qui sépare une liste de chemins (: ou ;).§filesep is the character between folders (/ or \), pathsep the one separating a list of paths (: or ;).
F c = {n}§c est un caractère, qui dépend du système.§c is one character, depending on the system.
E parts = strsplit(['a' {n} 'b'], {n})§Découpe avec le bon séparateur.§Splits with the right separator.
V fullfile fileparts
@fileparts
B Sépare un chemin en dossier, nom et extension. Utile pour fabriquer un nouveau nom de fichier à partir d'un autre.§Splits a path into folder, name and extension. Useful to build a new file name from another.
F [dossier, nom, ext] = fileparts(chemin)§ext contient le point ; une partie absente donne un texte vide.§ext includes the dot; a missing part gives empty text.
E [~, nom] = fileparts('tp/releve.csv'); sortie = [nom '_propre.csv']§Donne 'releve_propre.csv'.§Gives 'releve_propre.csv'.
V fullfile filesep
@datenum
B Convertit une date en un nombre de jours. Avec deux nombres de ce type, une soustraction donne l'écart en jours ; ils servent aussi à trier des dates.§Converts a date to a day count. Subtracting two such numbers gives the gap in days; they also help sorting dates.
F d = datenum(annee, mois, jour, h, mi, s)§Des nombres ; l'heure est facultative.§Numbers; the time is optional.
F d = datenum('2026-07-14')§Un texte de date au format année-mois-jour.§A date text in year-month-day form.
F d = datenum(texte, 'dd/mm/yyyy')§Le second texte décrit la disposition de la date.§The second text describes the date layout.
E duree = datenum(2027,3,1) - datenum(2027,2,1)§Février 2027 compte 28 jours.§February 2027 has 28 days.
X Une date française comme '05/03/2027' est mal comprise.§A date like '05/03/2027' is misread.§Précisez le format : datenum(texte, 'dd/mm/yyyy').§Give the format: datenum(text, 'dd/mm/yyyy').
V datestr weekday now
@datestr
B Transforme un nombre de jours (de datenum ou now) en texte lisible.§Turns a day number (from datenum or now) into readable text.
F texte = datestr(d)§Format par défaut comme '14-Jul-2026'.§Default format like '14-Jul-2026'.
F texte = datestr(d, 'yyyy-mm-dd HH:MM:SS')§Le second texte choisit le format : mm = mois, MM = minutes.§The second text picks the format: mm = month, MM = minutes.
E s = datestr(datenum(2026,1,1) + 100, 'dd/mm/yyyy')§La date cent jours après le 1er janvier 2026.§The date a hundred days after 1 January 2026.
V datenum date now
@etime
B Calcule le nombre de secondes entre deux instants donnés comme ceux de clock.§Computes the seconds between two instants given in clock form.
F s = etime(t1, t0)§t0 est le début, t1 la fin, chacun [année mois jour heure minute seconde].§t0 is the start, t1 the end, each [year month day hour minute second].
E s = etime([2026 5 1 10 0 0], [2026 5 1 9 45 0])§Un quart d'heure : 900 secondes.§A quarter of an hour: 900 seconds.
V clock tic toc
@cputime
B Temps de calcul consommé par MiniLab depuis son démarrage, en secondes. La différence de deux lectures mesure le coût d'un calcul.§Processor time used by MiniLab since it started, in seconds. The difference of two readings measures a computation's cost.
F t = cputime§Aucun argument.§No argument.
E t0 = cputime; x = sum(rand(1,1e5)); duree = cputime - t0§Mesure le temps processeur d'une somme.§Measures the processor time of a sum.
V tic toc clock
@logspace
B Crée des valeurs espacées régulièrement en échelle logarithmique, par exemple des fréquences couvrant plusieurs décades.§Creates values evenly spaced on a logarithmic scale, e.g. frequencies across several decades.
F v = logspace(a, b, n)§Les valeurs vont de 10^a à 10^b ; n est leur nombre.§Values go from 10^a to 10^b; n is how many.
E v = logspace(-1, 2, 4)§Donne 0,1 1 10 100.§Gives 0.1 1 10 100.
X logspace(1, 100, 5) donne des nombres gigantesques.§logspace(1, 100, 5) gives huge numbers.§a et b sont les exposants : écrivez logspace(0, 2, 5).§a and b are exponents: write logspace(0, 2, 5).
V linspace semilogx log10
@ndgrid
B Construit des grilles de coordonnées où x change d'une ligne à l'autre, l'inverse de meshgrid.§Builds coordinate grids where x changes from row to row, unlike meshgrid.
F [X, Y] = ndgrid(x, y)§X et Y ont numel(x) lignes et numel(y) colonnes.§X and Y have numel(x) rows and numel(y) columns.
E [L, C] = ndgrid(1:3, 1:4); T = 10*L + C§Chaque case vaut 10×ligne + colonne.§Each cell is 10×row + column.
V meshgrid repmat
@squeeze
B Retire les dimensions de taille 1. Les tableaux de MiniLab n'ayant que deux dimensions, elle ne change rien et sert à la compatibilité.§Removes dimensions of size 1. MiniLab arrays being 2-D only, it changes nothing and exists for compatibility.
F B = squeeze(A)§A est renvoyé tel quel s'il est 2-D.§A comes back unchanged if 2-D.
E B = squeeze(ones(1,4)), size(B)§La taille reste 1x4.§The size stays 1x4.
V reshape permute size
@nonzeros
B Rassemble en une colonne tous les éléments non nuls, lus colonne par colonne.§Gathers all non-zero elements into one column, read column by column.
F v = nonzeros(A)§A est un vecteur ou une matrice.§A is a vector or matrix.
E v = nonzeros([5 0; 0 7; 2 0])§Donne 5, 2, 7.§Gives 5, 2, 7.
V find nnz any
@maxk
B Donne les k plus grandes valeurs, de la plus grande à la plus petite, avec leurs positions.§Gives the k largest values, biggest first, with their positions.
F v = maxk(x, k)§x est la série, k le nombre de valeurs voulues.§x is the data, k how many values.
F [v, i] = maxk(x, k)§i donne la position de chaque valeur dans x.§i gives each value's position in x.
E notes = [11 17 9 15 13]; [podium, rang] = maxk(notes, 3)§Les trois meilleures notes et leurs positions 2, 4, 5.§The three best marks and their positions 2, 4, 5.
V mink max sort
@mink
B Donne les k plus petites valeurs, de la plus petite à la plus grande, avec leurs positions.§Gives the k smallest values, smallest first, with their positions.
F v = mink(x, k)§x est la série, k le nombre de valeurs voulues.§x is the data, k how many values.
F [v, i] = mink(x, k)§i donne la position de chaque valeur dans x.§i gives each value's position in x.
E temps = [52 48 61 47]; [t, coureur] = mink(temps, 2)§Les deux meilleurs temps : 47 (n° 4) et 48 (n° 2).§The two best times: 47 (no. 4) and 48 (no. 2).
V maxk min sort
@rmmissing
B Supprime les données manquantes (NaN) : les éléments d'un vecteur, ou les lignes entières d'une matrice qui en contiennent.§Removes missing data (NaN): elements of a vector, or whole matrix rows containing any.
F B = rmmissing(A)§A vecteur ou matrice ; B est plus petit si des NaN existaient.§A is a vector or matrix; B is smaller if there were NaN.
E B = rmmissing([1 10; NaN 20; 3 30])§La deuxième ligne disparaît.§The second row is dropped.
V ismissing isnan fillmissing
@ismissing
B Repère les valeurs manquantes : vrai à chaque endroit qui contient NaN.§Spots missing values: true wherever there is a NaN.
F tf = ismissing(A)§tf a la taille de A.§tf has the size of A.
E x = [4 NaN 7 NaN]; manquants = sum(ismissing(x))§Compte 2 valeurs manquantes.§Counts 2 missing values.
V isnan rmmissing fillmissing
@range
B Donne l'étendue d'une série : maximum moins minimum.§Gives the spread of a series: maximum minus minimum.
F r = range(x)§x vecteur donne un nombre ; matrice donne une valeur par colonne.§A vector gives one number; a matrix one value per column.
E r = range([18 22; 25 19; 21 30])§Étendue de chaque colonne : 7 et 11.§Spread of each column: 7 and 11.
V max min bounds std
@bounds
B Renvoie en un appel le plus petit et le plus grand élément.§Returns the smallest and largest elements in one call.
F [mini, maxi] = bounds(x)§mini puis maxi.§Minimum first, then maximum.
E [bas, haut] = bounds([12 -3 8 20])§bas = -3 et haut = 20.§bas = -3 and haut = 20.
V min max range
@normalize
B Ramène des données à une moyenne de 0 et un écart type de 1, pour comparer des grandeurs d'unités différentes.§Rescales data to mean 0 and standard deviation 1, to compare quantities with different units.
F z = normalize(x)§x vecteur, ou matrice traitée colonne par colonne.§x vector, or matrix processed column by column.
E z = normalize([150 160 170 180]), moyenne = mean(z)§La moyenne du résultat est nulle.§The result has zero mean.
V zscore rescale std
@movmean
B Lisse une série en remplaçant chaque point par la moyenne de ses voisins ; utile contre le bruit de mesure.§Smooths a series by replacing each point with the mean of its neighbours; useful against measurement noise.
F y = movmean(x, k)§k est la largeur de la fenêtre ; aux extrémités elle est raccourcie.§k is the window width; it shrinks at the ends.
E y = movmean([2 8 2 8 2 8], 3)§Les oscillations sont fortement atténuées.§The oscillations are strongly damped.
V mean smoothdata movmedian filter
@cov
B Mesure comment des séries varient. Pour une série c'est la variance ; pour deux, une matrice dont les cases hors diagonale indiquent si elles varient ensemble.§Measures how series vary. For one series it is the variance; for two, a matrix whose off-diagonal terms show if they vary together.
F c = cov(x)§Variance du vecteur x.§Variance of vector x.
F C = cov(x, y)§Matrice 2×2 : variances sur la diagonale, covariance ailleurs.§2×2 matrix: variances on the diagonal, covariance elsewhere.
E C = cov([1 2 3 4], [8 6 4 2])§La covariance négative montre que y baisse quand x monte.§The negative covariance shows y falls as x rises.
V var corrcoef std
@corrcoef
B Mesure de -1 à 1 à quel point deux séries suivent une droite : 1 elles montent ensemble, -1 l'une monte quand l'autre descend, 0 pas de lien linéaire.§Measures from -1 to 1 how closely two series follow a line: 1 rise together, -1 one rises as the other falls, 0 no linear link.
F R = corrcoef(x, y)§R est 2×2 ; le coefficient est R(1,2).§R is 2×2; the coefficient is R(1,2).
E R = corrcoef([1 2 3 4 5], [10 8 6 4 2]); r = R(1,2)§Relation parfaitement décroissante : r = -1.§Perfectly decreasing relation: r = -1.
V corr cov polyfit
@corr
B Calcule la corrélation entre deux séries, de -1 à 1, et renvoie directement le coefficient.§Computes the correlation of two series, from -1 to 1, returning the coefficient itself.
F r = corr(x, y)§x et y de même longueur.§x and y of the same length.
E r = corr([1 2 3 4]', [3 5 7 9]')§Points parfaitement alignés : r = 1.§Perfectly aligned points: r = 1.
V corrcoef cov
@skewness
B Indique si une distribution penche d'un côté : positif quand de grandes valeurs rares étirent la droite, négatif à gauche, 0 si symétrique.§Tells if a distribution leans: positive when rare large values stretch the right, negative the left, 0 if symmetric.
F s = skewness(x)§x est la série de valeurs.§x is the data.
E s = skewness([1 2 3 4 5])§Série symétrique : 0.§Symmetric series: 0.
V kurtosis mean median
@kurtosis
B Indique le poids des valeurs extrêmes : environ 3 pour une loi normale, plus si les queues sont épaisses.§Shows the weight of extreme values: about 3 for a normal law, more with heavy tails.
F k = kurtosis(x)§x est la série de valeurs.§x is the data.
E k = kurtosis([5 5 5 5 5 5 5 30])§Une valeur isolée fait grimper l'indicateur bien au-dessus de 3.§One lone value pushes it well above 3.
V skewness std
@linsolve
B Résout un système d'équations linéaires A x = b, comme A\b.§Solves a linear system A x = b, like A\b.
F x = linsolve(A, b)§A matrice des coefficients, b colonne des seconds membres, x les inconnues.§A coefficient matrix, b right-hand column, x the unknowns.
E A = [2 1; 1 3]; b = [5; 10]; x = linsolve(A, b)§Solution x = 1, y = 3.§Solution x = 1, y = 3.
X « la matrice est singulière ».§"the matrix is singular".§Des équations sont redondantes ou contradictoires : vérifiez avec rank ou rcond.§Some equations are redundant or conflicting: check with rank or rcond.
V mldivide inv rank rcond
@rcond
B Estime la fiabilité de la résolution d'un système : proche de 1 tout va bien, proche de 0 la matrice est presque singulière et le résultat douteux.§Estimates how reliable solving a system will be: near 1 is fine, near 0 the matrix is almost singular and results doubtful.
F r = rcond(A)§A matrice carrée.§A square matrix.
E r = rcond([1 1; 1 1.000001])§Deux lignes presque identiques : r est minuscule.§Two nearly identical rows: r is tiny.
V cond det linsolve
@svd
B Décompose une matrice en valeurs singulières, qui disent de combien elle étire l'espace. Sert à connaître le rang ou à compresser des données.§Splits a matrix into singular values, which tell how much it stretches space. Used to find rank or compress data.
F s = svd(A)§Colonne des valeurs singulières, de la plus grande à la plus petite.§Column of singular values, largest first.
F [U, S, V] = svd(A)§Trois matrices telles que U*S*V' redonne A.§Three matrices such that U*S*V' gives back A.
E A = [2 1; 1 2]; [U, S, V] = svd(A); err = norm(U*S*V' - A)§L'erreur de reconstruction est quasi nulle.§The reconstruction error is near zero.
V eig rank norm
@fft,ifft
B La transformée de Fourier (fft) montre les fréquences présentes dans un signal ; ifft fait le chemin inverse.§The Fourier transform (fft) reveals the frequencies in a signal; ifft goes back.
F y = {n}(x)§x est le signal (ou le spectre pour ifft) ; le résultat est en général complexe.§x is the signal (or spectrum for ifft); the result is usually complex.
E t = (0:63)/64; x = sin(2*pi*5*t); [m, i] = max(abs(fft(x(1:64)))); frequence = i - 1§Retrouve la fréquence de 5 Hz du signal.§Finds back the 5 Hz frequency of the signal.
E x = [1 2 3 4]; r = real(ifft(fft(x)))§L'aller-retour redonne le signal.§The round trip gives the signal back.
X On lit des nombres complexes impossibles à tracer.§You get complex numbers that won't plot as expected.§Tracez abs(y) pour l'amplitude.§Plot abs(y) for the amplitude.
V abs nextpow2 filter
@nextpow2
B Trouve l'exposant de la première puissance de 2 au moins égale à n, pour choisir une taille de FFT.§Finds the exponent of the first power of 2 at least n, to pick an FFT size.
F p = nextpow2(n)§n un nombre ; p tel que 2^p >= n.§n a number; p such that 2^p >= n.
E N = 2^nextpow2(1000)§Donne 1024.§Gives 1024.
V fft log2
@gradient
B Estime la pente en chaque point d'une suite de valeurs, par exemple la vitesse à partir de positions.§Estimates the slope at each point of a value series, e.g. speed from positions.
F g = gradient(f)§Points espacés de 1 ; g a la taille de f.§Points 1 apart; g has the size of f.
F g = gradient(f, h)§h est l'écart entre deux points.§h is the spacing between points.
E t = 0:0.5:2; p = t.^2; v = gradient(p, 0.5)§La vitesse approche 2t (moins précis aux bords).§Speed approaches 2t (less accurate at the ends).
V diff polyder trapz
@spline
B Fait passer une courbe lisse par vos points et l'évalue entre eux.§Fits a smooth curve through your points and evaluates it between them.
F yi = spline(x, y, xi)§x, y les points connus ; xi les abscisses où l'on veut une valeur.§x, y the known points; xi where values are wanted.
E x = 0:4; y = [0 1 0 1 0]; xi = linspace(0,4,100); plot(x, y, 'o', xi, spline(x, y, xi))§Une courbe ondulée passe par les cinq points.§A wavy curve goes through the five points.
X La courbe dépasse les valeurs des points.§The curve overshoots the data.§Utilisez pchip, qui conserve la forme.§Use pchip, which preserves shape.
V pchip interp1 polyfit
@pchip
B Interpole en douceur sans créer de bosses artificielles : entre deux points, la courbe reste entre leurs valeurs.§Interpolates smoothly without artificial bumps: between two points the curve stays between their values.
F yi = pchip(x, y, xi)§x, y points connus ; xi où évaluer.§x, y known points; xi where to evaluate.
E v = pchip(1:4, [0 0 1 1], 1.5)§Reste à 0 là où les données sont plates.§Stays at 0 where data is flat.
V spline interp1
@interp2
B Estime une valeur entre les nœuds d'un tableau à deux dimensions, par exemple une température sur une carte.§Estimates a value between the nodes of a 2-D table, e.g. a temperature on a map.
F zi = interp2(x, y, Z, xi, yi)§x repère les colonnes de Z, y ses lignes ; (xi, yi) est le point cherché.§x locates Z's columns, y its rows; (xi, yi) is the wanted point.
E zi = interp2(0:10:20, 0:1, [10 20 30; 20 30 40], 5, 0.5)§Entre quatre valeurs connues : 20.§Between four known values: 20.
X La forme courte interp2(Z, xi, yi) échoue.§The short form interp2(Z, xi, yi) fails.§Donnez les cinq arguments.§Give all five arguments.
V interp1 meshgrid spline
@quad,quadl,quadgk
B Calcule l'intégrale d'une fonction entre a et b. Dans MiniLab, préférez integral pour un code nouveau ; {n} sert aux anciens programmes.§Computes the integral of a function from a to b. Prefer integral in new code; {n} serves older programs.
F q = {n}(f, a, b)§f une fonction @(x), a et b les bornes.§f an @(x) function, a and b the bounds.
E q = {n}(@(x) 1./x, 1, exp(1))§L'intégrale de 1/x entre 1 et e vaut 1.§The integral of 1/x from 1 to e is 1.
V integral trapz dblquad
@dblquad
B Calcule l'intégrale d'une fonction de deux variables sur un rectangle (un volume sous une surface).§Integrates a two-variable function over a rectangle (a volume under a surface).
F q = dblquad(f, xa, xb, ya, yb)§f est @(x, y) ; x va de xa à xb, y de ya à yb.§f is @(x, y); x from xa to xb, y from ya to yb.
E q = dblquad(@(x, y) x.^2 + y.^2, 0, 1, 0, 1)§La valeur exacte est 2/3.§The exact value is 2/3.
V integral quad trapz
@cart2pol
B Convertit un point donné par x et y en angle et distance à l'origine.§Converts a point given by x and y into angle and distance from the origin.
F [theta, r] = cart2pol(x, y)§theta est l'angle en radians, r la distance.§theta is the angle in radians, r the distance.
E [theta, r] = cart2pol(0, 3)§Point sur l'axe vertical : angle pi/2, distance 3.§Point on the vertical axis: angle pi/2, distance 3.
V pol2cart atan2 hypot
@pol2cart
B Convertit un angle et une distance en coordonnées x et y.§Converts an angle and a distance into x and y coordinates.
F [x, y] = pol2cart(theta, r)§theta en radians, r le rayon.§theta in radians, r the radius.
E a = linspace(0, 2*pi, 50); [x, y] = pol2cart(a, 2); plot(x, y), axis equal§Un cercle de rayon 2.§A circle of radius 2.
V cart2pol polarplot
@unwrap
B Supprime les sauts artificiels d'environ 2π dans une suite d'angles, comme une phase qui « repart à zéro ».§Removes artificial jumps of about 2π in a series of angles, like a phase wrapping around.
F q = unwrap(p)§p angles en radians.§p angles in radians.
E q = unwrap([3 -3 -2.5])§Le saut de 3 à -3 devient une montée régulière vers 3,28.§The jump from 3 to -3 becomes a smooth rise to 3.28.
V angle mod
@sinc
B Calcule sin(πx)/(πx), la fonction typique du filtrage et de l'échantillonnage ; elle vaut 1 en 0 et 0 aux autres entiers.§Computes sin(πx)/(πx), typical in filtering and sampling; it is 1 at 0 and 0 at other integers.
F y = sinc(x)§x nombre ou tableau.§x number or array.
E x = -5:0.05:5; plot(x, sinc(x))§Le pic central et ses rebonds.§The central peak and its ripples.
V sin fft
@realsqrt,reallog,realpow
B Versions de sqrt, log et power qui refusent les résultats complexes : une erreur signale aussitôt une donnée invalide.§Versions of sqrt, log and power that refuse complex results: an error flags invalid data at once.
F y = realsqrt(x)§Racine carrée d'un x positif.§Square root of a non-negative x.
F y = reallog(x)§Logarithme naturel d'un x positif.§Natural log of a positive x.
F y = realpow(a, b)§a à la puissance b, si le résultat est réel.§a to the power b, if the result is real.
E try, realsqrt(-4), catch e, disp(e.message), end§Au lieu de 2i, on obtient une erreur.§Instead of 2i you get an error.
V sqrt log power
@bitand,bitor,bitxor
B Combine deux entiers positifs bit par bit : ET, OU ou OU exclusif selon la fonction.§Combines two non-negative integers bit by bit: AND, OR or exclusive OR depending on the function.
F c = {n}(a, b)§a et b entiers (ou tableaux d'entiers).§a and b integers (or arrays).
E c = {n}(6, 3), dec2bin(c)§6 vaut 110 et 3 vaut 011 en binaire.§6 is 110 and 3 is 011 in binary.
V bitshift dec2bin and or
@bitshift
B Décale les bits d'un entier : vers la gauche multiplie par 2 à chaque cran, vers la droite divise.§Shifts an integer's bits: left multiplies by 2 per step, right divides.
F c = bitshift(a, n)§a entier, n nombre de crans (négatif vers la droite).§a integer, n steps (negative shifts right).
E c = bitshift(40, -3)§40 divisé par 8 donne 5.§40 divided by 8 gives 5.
V bitand dec2bin
@strtok
B Détache le premier mot d'un texte et renvoie aussi le reste ; en boucle, on découpe mot à mot.§Cuts off the first word of a text and returns the rest too; in a loop it splits word by word.
F [mot, reste] = strtok(texte)§Séparateur : les espaces.§Separator: white space.
F [mot, reste] = strtok(texte, separateurs)§Les caractères qui séparent.§The separating characters.
E [nom, reste] = strtok('Ana;12;Lyon', ';')§nom = 'Ana', reste commence par ';'.§nom = 'Ana', reste starts with ';'.
V strsplit strjoin regexp
@strip
B Enlève les espaces au début et à la fin d'un texte, par exemple après une saisie.§Removes leading and trailing spaces from a text, e.g. after user input.
F s = strip(texte)§Les espaces intérieurs sont gardés.§Inner spaces are kept.
E s = ['[' strip('   ok   ') ']']§Les crochets montrent que les espaces ont disparu.§The brackets show the spaces are gone.
V strtrim pad
@rat
B Écrit un nombre sous forme de fraction approchée.§Writes a number as an approximate fraction.
F texte = rat(x)§x le nombre ; texte comme '3/4'.§x the number; text like '3/4'.
E texte = rat(0.125)§Donne '1/8'.§Gives '1/8'.
V num2str sprintf round
@structfun
B Applique la même fonction à chaque champ d'une structure et rassemble les résultats en colonne.§Applies the same function to every field of a struct and gathers results in a column.
F r = structfun(f, s)§f fonction d'un champ, s structure ; une valeur scalaire par champ.§f function of one field, s the struct; one scalar per field.
F r = structfun(f, s, 'UniformOutput', false)§Pour des résultats de tailles ou types variés : r est une structure.§For results of various sizes or types: r is a struct.
E s.maths = [12 15]; s.info = [18 14]; moyennes = structfun(@mean, s)§La moyenne de chaque matière.§The mean of each subject.
V cellfun arrayfun fieldnames
@containers.Map
B Crée un dictionnaire : on range des valeurs sous des clés (texte ou nombre) et on les retrouve par la clé. Deux variables qui désignent la même Map voient les mêmes changements.§Creates a dictionary: values are stored under keys (text or number) and found by key. Two variables naming the same Map see the same changes.
F m = containers.Map()§Vide, clés textes.§Empty, text keys.
F m = containers.Map({'a','b'}, {1, 2})§Les clés puis les valeurs, dans le même ordre.§Keys then values, in the same order.
F m = containers.Map('KeyType', 'double', 'ValueType', 'any')§Vide, avec des clés numériques.§Empty, with numeric keys.
E stock = containers.Map({'vis','clou'}, {40, 15}); stock('vis') = stock('vis') - 5; reste = stock('vis')§Met à jour la quantité : 35.§Updates the quantity: 35.
X « La clé n'existe pas dans la Map ».§"Key does not exist in the Map".§Testez d'abord avec isKey.§Test with isKey first.
V isKey keys values remove
@isKey
B Dit si une clé est présente dans un dictionnaire, avant de la lire.§Says whether a key is in a dictionary, before reading it.
F tf = isKey(m, cle)§m la Map, cle la clé cherchée.§m the Map, cle the key.
E m = containers.Map(); if ~isKey(m, 'total'), m('total') = 0; end, m('total')§Initialise la clé seulement si elle manque.§Initialises the key only if missing.
V containers.Map keys remove
@keys,values
B Donne dans une cellule les clés triées (keys) ou les valeurs correspondantes (values) d'une Map.§Gives a cell of a Map's sorted keys (keys) or the matching values (values).
F c = {n}(m)§m est la Map ; l'ordre suit les clés triées.§m is the Map; order follows sorted keys.
E m = containers.Map({'zoe','ali'}, {9, 14}); c = {n}(m)§L'ordre est celui des clés triées : ali avant zoe.§Order follows sorted keys: ali before zoe.
V containers.Map isKey remove
@remove
B Retire une clé et sa valeur d'un dictionnaire.§Removes a key and its value from a dictionary.
F remove(m, cle)§La Map est modifiée directement.§The Map is changed in place.
E m = containers.Map({'x','y','z'}, {1,2,3}); remove(m, 'y'); k = keys(m)§Restent x et z.§x and z remain.
V containers.Map isKey keys
@gcf
B Donne le numéro de la figure courante, pour la passer à saveas ou la réutiliser.§Gives the current figure number, to pass to saveas or reuse.
F h = gcf§h est la poignée de la figure.§h is the figure handle.
E plot(1:4); h = gcf§Renvoie 1 pour la première figure.§Returns 1 for the first figure.
V gca figure saveas
@gca
B Donne le repère (les axes) courant, pour lire ou changer ses réglages avec get et set.§Gives the current axes, to read or change its settings with get and set.
F ax = gca§ax désigne le repère.§ax refers to the axes.
E plot(1:10); set(gca, 'YLim', [0 20]); lim = get(gca, 'YLim')§L'axe vertical va de 0 à 20.§The vertical axis spans 0 to 20.
V gcf set get axes
@axes
B Crée un repère dans la figure, ou active celui qui existe déjà.§Creates an axes in the figure, or activates the existing one.
F ax = axes§ax désigne le repère.§ax refers to the axes.
E figure; ax = axes; set(ax, 'XLim', [0 8])§Un repère vide gradué de 0 à 8.§An empty axes from 0 to 8.
V gca subplot figure
@set
B Change l'apparence d'un tracé ou d'un repère après coup.§Changes the look of a plot or axes afterwards.
F set(h, 'Propriete', valeur)§h vient de plot, line ou gca ; on peut enchaîner plusieurs paires (LineWidth, Color, LineStyle, XLim...).§h comes from plot, line or gca; several pairs may follow (LineWidth, Color, LineStyle, XLim...).
E h = plot([0 1 0]); set(h, 'Color', 'r', 'LineStyle', '--')§La courbe devient rouge et pointillée.§The curve turns red and dashed.
V get gca gcf
@get
B Lit la valeur actuelle d'un réglage d'un tracé ou d'un repère.§Reads the current value of a plot or axes setting.
F valeur = get(h, 'Propriete')§h la poignée, le texte le nom de la propriété.§h the handle, the text the property name.
E h = plot(1:3); set(h, 'Color', 'r'); c = get(h, 'Color')§La couleur est donnée en RGB : [1 0 0].§Colour comes as RGB: [1 0 0].
V set gca
@ishandle
B Vérifie qu'une poignée désigne encore un objet graphique existant, par exemple avant de le modifier.§Checks a handle still points to an existing graphic object, e.g. before changing it.
F tf = ishandle(h)§h la poignée à tester.§h the handle to test.
E h = plot(1:3); a = ishandle(h), b = ishandle(999)§Vrai pour le tracé, faux pour un nombre au hasard.§True for the plot, false for a random number.
V ishold gcf close
@ishold
B Indique si hold on est actif, c'est-à-dire si le prochain tracé s'ajoutera au graphique.§Tells whether hold on is active, i.e. the next plot will be added to the graph.
F tf = ishold§Vrai après hold on.§True after hold on.
E plot(1:3); a = ishold, hold on; b = ishold, hold off§Affiche 0 puis 1.§Shows 0 then 1.
V hold ishandle
@line
B Ajoute une ligne au graphique sans effacer ce qui s'y trouve déjà, même sans hold on.§Adds a line to the plot without erasing what is there, even without hold on.
F line(x, y)§Coordonnées des points reliés.§Coordinates of the joined points.
F h = line(x, y, 'Color', 'r')§Paires propriété-valeur ; h permet de la modifier ensuite.§Property-value pairs; h lets you change it later.
E plot(0:5, (0:5).^2); line([0 5], [0 25], 'Color', 'r')§Une corde rouge sur la parabole.§A red chord on the parabola.
V plot hold xline patch
@patch
B Dessine un polygone rempli à partir de ses sommets. Dans MiniLab, elle ne renvoie pas de poignée.§Draws a filled polygon from its vertices. In MiniLab it returns no handle.
F patch(x, y, 'couleur')§x, y les sommets, puis la couleur.§x, y the vertices, then the colour.
E patch([0 4 4 0], [0 0 2 2], 'y'), axis equal§Un rectangle jaune.§A yellow rectangle.
X h = patch(...) provoque une erreur.§h = patch(...) raises an error.§Appelez patch sans sortie.§Call patch with no output.
V fill rectangle line
@saveas
B Enregistre la figure dans une image, par exemple pour l'insérer dans un rapport. Le fichier existant n'est remplacé qu'après confirmation.§Saves the figure as an image, e.g. for a report. An existing file is replaced only after confirming.
F saveas(gcf, 'nom.png')§La figure puis le nom du fichier avec son extension.§The figure then the file name with its extension.
E plot(1:10, (1:10).^2); saveas(gcf, 'parabole.png'), isfile('parabole.png')§Crée l'image, puis vérifie qu'elle existe.§Creates the image, then checks it exists.
V print exportgraphics gcf
@print
B Enregistre la figure courante dans un fichier image. Ce n'est pas une impression sur papier.§Saves the current figure to an image file. It does not print on paper.
F print('-dpng', 'nom')§Le format puis le nom, entre parenthèses et apostrophes.§Format then name, in parentheses with quotes.
E plot([2 4 3]); print('-dpng', 'courbe')§Crée courbe.png.§Creates courbe.png.
X print -dpng nom donne une erreur de syntaxe.§print -dpng nom gives a syntax error.§Écrivez print('-dpng', 'nom').§Write print('-dpng', 'nom').
V saveas exportgraphics
@yyaxis
B Permet deux échelles verticales sur un même graphique, pour comparer deux grandeurs d'ordres différents.§Gives two vertical scales on one plot, to compare quantities of different magnitude.
F yyaxis left§Les tracés suivants utilisent l'axe de gauche.§Following plots use the left axis.
F yyaxis right§Les tracés suivants utilisent l'axe de droite.§Following plots use the right axis.
E t = 1:5; yyaxis left; plot(t, [15 18 21 19 16]); ylabel('°C'); yyaxis right; plot(t, [0 2 10 4 1]); ylabel('mm')§Température à gauche, pluie à droite.§Temperature left, rain right.
V plotyy ylabel hold
@colormap
B Choisit le jeu de couleurs utilisé par les surfaces et les images.§Chooses the colour set used by surfaces and images.
F colormap(nom)§Un nom comme jet, hot, gray, parula, ou une matrice n×3.§A name like jet, hot, gray, parula, or an n×3 matrix.
E imagesc(magic(8)); colormap(gray); colorbar§L'image passe en niveaux de gris.§The image turns grayscale.
V colorbar jet parula imagesc
@polarplot,polar
B Trace une courbe en donnant pour chaque point un angle et un rayon ; idéal pour les rosaces et les diagrammes d'antenne.§Plots a curve from an angle and radius per point; ideal for roses and antenna patterns.
F {n}(theta, r)§theta angles en radians, r distances au centre, même longueur.§theta angles in radians, r distances, same length.
E t = linspace(0, 2*pi, 200); {n}(t, abs(sin(3*t)))§Une rosace à six pétales.§A six-petal rose.
V pol2cart compass plot
@msgbox
B Affiche un message dans une petite boîte et dans la fenêtre de commande, pour informer l'utilisateur de votre programme.§Shows a message in a small box and in the command window, to inform your program's user.
F msgbox(message)§Le texte à afficher.§The text to show.
F msgbox(message, titre)§Avec un titre de boîte.§With a box title.
E msgbox(sprintf('Moyenne : %.1f', mean([12 15 16])), 'Résultat')§Affiche la moyenne calculée.§Shows the computed mean.
V errordlg warndlg questdlg disp
@waitbar
B Dans MiniLab, waitbar n'affiche pas de barre de progression : elle se comporte comme msgbox et montre un simple message.§In MiniLab, waitbar draws no progress bar: it behaves like msgbox and shows a plain message.
F waitbar(message)§Le texte à afficher.§The text to show.
E waitbar('Calcul en cours'), s = sum(1:1e5)§Annonce le calcul avant de le lancer.§Announces the computation before running it.
X waitbar(0.5, 'message') provoque une erreur.§waitbar(0.5, 'message') raises an error.§Donnez seulement un texte, ou utilisez fprintf pour l'avancement.§Pass text only, or use fprintf to report progress.
V msgbox fprintf disp
@parula,hot,gray,cool,spring,summer,autumn,winter,bone,copper,hsv,viridis,turbo,pink
B Fournit la palette {n} sous forme de tableau de couleurs RGB, à donner à colormap.§Provides the {n} palette as a table of RGB colours, to pass to colormap.
F C = {n}(n)§n couleurs, une par ligne (valeurs entre 0 et 1).§n colours, one per row (values between 0 and 1).
E imagesc(magic(6)); colormap({n}(16)); colorbar§L'image utilise 16 teintes de cette palette.§The image uses 16 shades of this palette.
V colormap jet colorbar
@jet
B Palette arc-en-ciel allant du bleu au rouge, sous forme de tableau RGB pour colormap.§Rainbow palette from blue to red, as an RGB table for colormap.
F C = jet(n)§n couleurs, une par ligne (valeurs entre 0 et 1).§n colours, one per row (values between 0 and 1).
E C = jet(3)§Bleu, cyan et jaune sur trois lignes.§Blue, cyan and yellow on three rows.
V colormap parula hot
@pcolor
B Affiche les valeurs d'une matrice comme une carte de couleurs vue de dessus.§Shows a matrix's values as a colour map seen from above.
F pcolor(C)§C la matrice des valeurs.§C the value matrix.
F pcolor(X, Y, C)§X et Y placent les cases.§X and Y position the cells.
E [X, Y] = meshgrid(-2:0.2:2); pcolor(X, Y, X.*Y); colorbar§Quatre quadrants de couleurs opposées.§Four quadrants of contrasting colours.
V imagesc contourf surf
@quiver
B Dessine une flèche en chaque point pour représenter un champ de vecteurs (vitesse, force, gradient).§Draws an arrow at each point to show a vector field (velocity, force, gradient).
F quiver(x, y, u, v)§(x, y) départs des flèches, (u, v) leurs composantes.§(x, y) arrow origins, (u, v) their components.
E [x, y] = meshgrid(-2:0.5:2); quiver(x, y, -y, x), axis equal§Un champ qui tourne autour de l'origine.§A field rotating around the origin.
V quiver3 meshgrid gradient
@surfc,meshc
B Dessine une surface 3D comme surf ou mesh. Dans MiniLab, les courbes de niveau sous la surface ne sont pas tracées.§Draws a 3D surface like surf or mesh. In MiniLab the level lines under the surface are not drawn.
F {n}(X, Y, Z)§Grilles X, Y et hauteurs Z.§Grids X, Y and heights Z.
E [X, Y] = meshgrid(-3:0.3:3); {n}(X, Y, exp(-(X.^2 + Y.^2)/3))§Une colline en forme de cloche.§A bell-shaped hill.
X Les courbes de niveau attendues n'apparaissent pas.§Expected contour lines are missing.§Tracez contour(X, Y, Z) dans une autre figure.§Draw contour(X, Y, Z) in another figure.
V surf mesh contour
@shading
B Règle l'apparence des facettes d'une surface : avec ou sans lignes, lisse ou non.§Sets how surface facets look: with or without lines, smooth or not.
F shading interp§Aspect lissé sans lignes.§Smooth look without lines.
F shading flat§Facettes unies sans lignes.§Uniform facets without lines.
F shading faceted§Aspect normal avec lignes.§Normal look with lines.
E surf(magic(6)); shading flat§Le quadrillage noir disparaît.§The dark grid lines vanish.
V surf colormap pcolor
@image
B Affiche une matrice comme une image. Dans MiniLab elle se comporte comme imagesc : les couleurs sont ajustées aux valeurs.§Shows a matrix as an image. In MiniLab it behaves like imagesc: colours are scaled to the values.
F image(C)§C la matrice à afficher.§C the matrix to show.
E image([1 0 1; 0 1 0; 1 0 1]); colormap(gray)§Un damier noir et blanc.§A black and white checkerboard.
V imagesc colormap pcolor
@zlim
B Fixe l'intervalle affiché sur l'axe vertical z d'un graphique 3D.§Sets the range shown on the vertical z axis of a 3D plot.
F zlim([zmin zmax])§Les deux bornes dans un vecteur.§Both bounds in one vector.
E t = 0:0.1:10; plot3(cos(t), sin(t), t); zlim([0 5])§Ne montre que le bas de l'hélice.§Shows only the bottom of the helix.
X « le graphique courant n'est pas en 3D ».§"the current plot is not 3D".§Tracez d'abord avec surf, mesh ou plot3.§Plot with surf, mesh or plot3 first.
V xlim ylim zlabel view
@strvcat
B Empile des textes de longueurs différentes en une matrice de caractères, en complétant par des espaces et en sautant les textes vides.§Stacks texts of different lengths into a char matrix, padding with spaces and skipping empty ones.
F S = strvcat(t1, t2, t3)§Chaque texte devient une ligne.§Each text becomes a row.
E S = strvcat('lundi', 'mardi', '', 'jeudi'), n = size(S, 1)§Trois lignes : le texte vide est ignoré.§Three rows: the empty text is skipped.
V char cellstr
@newline
B Donne le caractère de fin de ligne, pour composer un texte sur plusieurs lignes entre crochets.§Gives the newline character, to build multi-line text inside brackets.
F c = newline§Aucun argument.§No argument.
E msg = ['Nom : Ana' newline 'Note : 15']; disp(msg)§Affiche deux lignes.§Shows two lines.
V sprintf splitlines strjoin
@strlength
B Compte les caractères d'un texte, ou de chaque texte d'une cellule.§Counts the characters of a text, or of each text in a cell.
F n = strlength(s)§s texte ou cellule de textes ; n un nombre par texte.§s a text or cell of texts; n one number per text.
E n = strlength({'oui', 'peut-être'})§Donne 3 et 9.§Gives 3 and 9.
V length numel
@permute
B Échange les dimensions d'un tableau. MiniLab étant limité à deux dimensions, [2 1] équivaut à la transposée (sans conjugaison).§Swaps an array's dimensions. MiniLab being 2-D only, [2 1] is the transpose (without conjugation).
F B = permute(A, ordre)§ordre est [2 1] pour échanger, [1 2] pour ne rien changer.§ordre is [2 1] to swap, [1 2] to keep.
E B = permute([1 2 3; 4 5 6], [2 1]), size(B)§La matrice 2×3 devient 3×2.§The 2×3 matrix becomes 3×2.
V reshape squeeze
@issquare
B Dit si une matrice a autant de lignes que de colonnes, condition pour det, inv ou eig.§Says whether a matrix has as many rows as columns, required by det, inv or eig.
F tf = issquare(A)§Vrai ou faux.§True or false.
E A = [1 2 3; 4 5 6]; if ~issquare(A), disp('pas carrée'), end§Le message s'affiche.§The message shows.
V size isvector det
@toeplitz
B Construit une matrice dont chaque diagonale contient la même valeur ; on la rencontre en traitement du signal.§Builds a matrix with a constant value along each diagonal; common in signal processing.
F T = toeplitz(c)§c est la première colonne ; la matrice est symétrique.§c is the first column; the matrix is symmetric.
F T = toeplitz(c, r)§r est la première ligne.§r is the first row.
E T = toeplitz([2 -1 0 0])§La matrice tridiagonale des différences finies.§The tridiagonal finite-difference matrix.
V hankel diag
@vander
B Construit la matrice de Vandermonde, dont chaque ligne contient les puissances d'une valeur, de la plus haute à 1 ; utile pour ajuster un polynôme.§Builds the Vandermonde matrix: each row holds the powers of one value, highest down to 1; useful to fit a polynomial.
F V = vander(c)§c est le vecteur des valeurs ; V est carrée.§c is the value vector; V is square.
E x = [0 1 2]; p = vander(x) \ [1; 3; 7]§Coefficients du polynôme passant par les trois points : 1, 1, 1.§Coefficients of the polynomial through the three points: 1, 1, 1.
V polyfit polyval
@hilb
B Construit la matrice de Hilbert, célèbre pour être très difficile à résoudre avec précision ; sert à tester les erreurs d'arrondi.§Builds the Hilbert matrix, famous for being very hard to solve accurately; used to test rounding errors.
F H = hilb(n)§n la taille ; H(i,j) = 1/(i+j-1).§n the size; H(i,j) = 1/(i+j-1).
E H = hilb(8); x = H \ (H*ones(8,1)); erreur = max(abs(x - 1))§La solution devrait être 1 partout : l'écart montre la perte de précision.§The solution should be all ones: the gap shows lost precision.
V invhilb rcond cond
"""
