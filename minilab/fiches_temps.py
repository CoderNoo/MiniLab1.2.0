"""Fiches des dates, des classeurs et du son (1.3.5), même format que fiches.py."""

EXTRA = r"""
# dates§Dates et durées§Dates and durations
datetime§datetime // datetime(an, mois, jour) // datetime(an, mois, jour, h, min, s) // datetime(texte, 'InputFormat', 'dd/MM/yyyy')§Une date et une heure. Sans argument : maintenant. 'today', 'tomorrow' et 'yesterday' sont acceptés ; 'Format' règle l'écriture ; 'ConvertFrom' lit un datenum, un posixtime, une date Excel ou 20261228. Les fuseaux horaires ne sont pas pris en charge.§A date and time. No argument: now. 'today', 'tomorrow' and 'yesterday' are accepted; 'Format' sets how it is written; 'ConvertFrom' reads a datenum, posixtime, Excel date or 20261228. Time zones are not supported.§d = datetime(2026, 12, 28, 'Format', 'dd/MM/yyyy')
NaT§NaT // NaT(1, n)§Date manquante (l'équivalent de NaN pour les dates) ; testez-la avec isnat.§Missing date (NaN for dates); test it with isnat.§d = NaT(1, 2)
duration§duration(h, min, s) // duration('01:30:00')§Une durée exacte, écrite hh:mm:ss. Changez son écriture avec d.Format = 'h' (ou 'm', 's', 'd').§An exact length of time, written hh:mm:ss. Change how it is written with d.Format = 'h' (or 'm', 's', 'd').§d = duration(1, 30, 0)
years,days,hours,minutes,seconds,milliseconds§d = {n}(x) // x = {n}(d)§Avec un nombre : crée une durée. Avec une durée : la convertit en nombre dans cette unité. days(t2 - t1) donne le nombre de jours entre deux dates.§With a number: makes a duration. With a duration: converts it to a number in that unit. days(t2 - t1) gives the number of days between two dates.§{n}(2)
calyears,calquarters,calmonths,calweeks,caldays§c = {n}(n)§Durée du calendrier : ajouter un mois garde le jour du mois, quelle que soit la longueur du mois.§Calendar duration: adding a month keeps the day of the month, whatever the month's length.§datetime(2026, 1, 31) + {n}(1)
calendarDuration§calendarDuration(annees, mois, jours)§Durée du calendrier faite d'années, de mois et de jours.§Calendar duration made of years, months and days.§calendarDuration(1, 2, 3)
year,quarter,month,week,day§v = {n}(t) // month(t, 'name') // day(t, 'name' | 'dayofweek' | 'dayofyear')§Extrait une partie d'une date. Les noms sont en anglais, comme dans Matlab.§Extracts one part of a date. Names are in English, as in Matlab.§{n}(datetime(2026, 12, 28))
hour,minute,second§v = {n}(t)§Extrait l'heure, les minutes ou les secondes d'une date.§Extracts the hour, minutes or seconds of a date.§{n}(datetime(2026, 12, 28, 18, 30, 15))
ymd,hms§[a, m, j] = ymd(t) // [h, mi, s] = hms(t)§Sépare une date en année, mois, jour, ou en heure, minutes, secondes.§Splits a date into year, month, day, or into hour, minute, second.§[a, m, j] = ymd(datetime(2026, 12, 28))
yyyymmdd,posixtime,exceltime§v = {n}(t)§Une date sous forme de nombre : 20261228, secondes depuis 1970, ou date Excel.§A date as a number: 20261228, seconds since 1970, or Excel date.§{n}(datetime(2026, 12, 28))
timeofday§d = timeofday(t)§La durée écoulée depuis minuit.§The time elapsed since midnight.§timeofday(datetime(2026, 12, 28, 18, 30, 0))
isdatetime,isduration,iscalendarduration§tf = {n}(x)§Vrai si la valeur est de ce type.§True if the value has that type.§{n}(hours(1))
isnat,isweekend§tf = {n}(t)§isnat repère les dates manquantes ; isweekend les samedis et dimanches.§isnat finds missing dates; isweekend finds Saturdays and Sundays.§{n}(datetime(2026, 12, 26))
isbetween§tf = isbetween(t, debut, fin)§Vrai pour les valeurs comprises entre les deux bornes, bornes incluses.§True for values between the two bounds, inclusive.§isbetween(datetime(2026, 6, 1), datetime(2026, 1, 1), datetime(2026, 12, 31))
dateshift§dateshift(t, 'start' | 'end', 'year' | 'quarter' | 'month' | 'week' | 'day') // dateshift(t, 'dayofweek', 'Friday')§Ramène une date au début ou à la fin d'une période, ou au prochain jour de la semaine voulu.§Moves a date to the start or end of a period, or to the next chosen weekday.§dateshift(datetime(2026, 12, 28), 'start', 'month')
between§c = between(t1, t2)§Écart entre deux dates en années, mois et jours.§Gap between two dates in years, months and days.§between(datetime(2026, 1, 15), datetime(2027, 3, 20))

# fichiers
readcell§C = readcell('classeur.xlsx')§Lit un fichier CSV ou un classeur .xlsx dans un tableau de cellules.§Reads a CSV file or .xlsx workbook into a cell array.§writecell({'a', 1}, 'c.xlsx'); C = readcell('c.xlsx')
writecell§writecell(C, 'classeur.xlsx')§Écrit un tableau de cellules dans un classeur .xlsx.§Writes a cell array to an .xlsx workbook.§writecell({'Nom', 'Note'; 'Ana', 15}, 'notes.xlsx')
xlsread§[nombres, textes, brut] = xlsread('classeur.xlsx', feuille)§Lit un classeur .xlsx. Les anciens fichiers .xls ne sont pas pris en charge.§Reads an .xlsx workbook. Old .xls files are not supported.§writematrix(magic(3), 'm.xlsx'); A = xlsread('m.xlsx')
xlswrite§xlswrite('classeur.xlsx', A)§Écrit un classeur .xlsx d'une feuille (confirmation avant de remplacer le fichier).§Writes a one-sheet .xlsx workbook (asks before replacing the file).§xlswrite('m.xlsx', magic(3))
audiowrite§audiowrite('son.wav', y, Fs)§Enregistre un son dans un fichier .wav : une colonne par voie, valeurs entre -1 et 1.§Saves a sound to a .wav file: one column per channel, values from -1 to 1.§Fs = 8000; y = sin(2*pi*440*(0:Fs-1)'/Fs); audiowrite('la.wav', y, Fs)
audioread§[y, Fs] = audioread('son.wav')§Lit un fichier .wav (PCM) : les échantillons et la fréquence d'échantillonnage.§Reads a .wav file (PCM): the samples and the sample rate.§audiowrite('s.wav', [0; 0.5], 1000); [y, Fs] = audioread('s.wav')
clearvars§clearvars x y // clearvars temp* // clearvars -except resultat§Supprime des variables ; * remplace n'importe quelle suite de lettres.§Deletes variables; * stands for any run of letters.§a = 1; b = 2; clearvars -except a
exportgraphics§exportgraphics(gcf, 'figure.pdf')§Enregistre la figure en PNG, PDF ou SVG.§Saves the figure as PNG, PDF or SVG.§plot(1:3); exportgraphics(gcf, 'courbe.png')
"""
