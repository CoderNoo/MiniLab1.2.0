"""datetime, duration, calendarDuration : valeurs vérifiées à la main, comportement de MATLAB (hors fuseaux horaires)."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter

bad, total = [], 0
def run(code):
    out = []
    it = Interpreter(write=out.append, read=lambda p: "o")
    it.cwd = tempfile.mkdtemp()
    try:
        it.run(code)
    except Exception as e:
        out.append("ERREUR " + str(getattr(e, "message", e)))
    return "".join(out)

def check(code, *expected):
    global total
    total += 1
    text = run(code)
    for e in expected:
        if e not in text:
            bad.append(f"{code} : « {e} » absent de {text!r}")

T = "t = datetime(2026, 12, 28, 18, 30, 15);\n"
# création
check("t = datetime(2026,12,28)", "t =", "datetime", "28-Dec-2026")
check(T + "disp(t)", "28-Dec-2026 18:30:15")
check("disp(datetime('2026-12-28'))", "28-Dec-2026")
check("disp(datetime('28/12/2026', 'InputFormat', 'dd/MM/yyyy'))", "28-Dec-2026")
check("disp(datetime('12/28/2026'))", "28-Dec-2026")
check("disp(datetime(2026,13,1))", "01-Jan-2027")
check("disp(datetime(2026,1,32))", "01-Feb-2026")
check("d = datetime({'2026-01-01';'2026-02-01'}); disp(size(d)); d", "2     1", "2×1 datetime array", "01-Feb-2026")
check("d = datetime([2026 1 2; 2027 3 4])", "02-Jan-2026", "04-Mar-2027")
check("d = datetime(2026, 1:3, 1)", "1×3 datetime array", "01-Mar-2026")
check("disp(datetime(2026,12,28,'Format','dd/MM/yyyy'))", "28/12/2026")
check(T + "t.Format = 'eeee d MMMM yyyy HH:mm'; disp(t)", "Monday 28 December 2026 18:30")
check(T + "disp(class(t)); disp(isdatetime(t))", "datetime", "1")
check("disp(datetime(739000, 'ConvertFrom', 'datenum') == datetime(datestr(739000)))", "1")
check("disp(datetime(0, 'ConvertFrom', 'posixtime'))", "01-Jan-1970")
check("disp(datetime(20261228, 'ConvertFrom', 'yyyymmdd'))", "28-Dec-2026")
check("x = NaT; disp(isnat(x)); disp(x)", "1", "NaT")
check("t = datetime; disp(year(t) >= 2026)", "1")
check("disp(datetime('tomorrow') - datetime('today'))", "24:00:00")
check("datetime(5)", "ERREUR", "ConvertFrom")
check("datetime('bonjour')", "ERREUR", "illisible")
# composantes
check(T + "disp([year(t) month(t) day(t) hour(t) minute(t) second(t)])", "2026", "12", "28", "18", "30", "15")
check(T + "disp([t.Year t.Month t.Day])", "2026     12     28")
check(T + "disp(day(t,'name')); disp(month(t,'name'))", "Monday", "December")
check(T + "disp([weekday(t) day(t,'dayofyear') week(t) quarter(t)])", "2   362    53     4")
check(T + "[a,m,j] = ymd(t); [h,mi,s] = hms(t); disp([a m j h mi s])", "2026")
check(T + "disp(yyyymmdd(t))", "20261228")
check(T + "disp(timeofday(t))", "18:30:15")
check(T + "t.Year = 2027; disp(t)", "28-Dec-2027 18:30:15")
check(T + "t.Day = t.Day + 5; disp(t)", "02-Jan-2027")
check(T + "disp(datestr(t)); disp(datestr(t, 'yyyy-mm-dd'))", "28-Dec-2026 18:30:15", "2026-12-28")
check(T + "disp(datenum(t) - datenum(2026,12,28))", "0.7710")
check(T + "s = string(t); disp(s); c = char(t); disp(class(c))", "28-Dec-2026", "char")
check(T + "fprintf('Le %s\\n', t)", "Le 28-Dec-2026 18:30:15")
check(T + "x = ['Date : ' char(t)]", "Date : 28-Dec-2026")
check("disp(year(739000))", "2023")
# arithmétique
check("a = datetime(2026,1,1); b = datetime(2026,3,1); d = b - a", "duration", "1416:00:00")
check("disp(days(datetime(2026,3,1) - datetime(2026,1,1)))", "59")
check(T + "disp(t + 3); disp(t - 1)", "31-Dec-2026 18:30:15", "27-Dec-2026")
check(T + "disp(t + hours(6))", "29-Dec-2026 00:30:15")
check("disp(datetime(2026,1,31) + calmonths(1))", "28-Feb-2026")
check("disp(datetime(2024,2,29) + calyears(1))", "28-Feb-2025")
check("disp(datetime(2026,1,1) + calweeks(2) + caldays(1))", "16-Jan-2026")
check("disp(datetime(2026,3,31) - calmonths(1))", "28-Feb-2026")
check("disp(datetime(2026,1,1) > datetime(2025,1,1))", "1")
check("disp(datetime(2026,1,1) == '2026-01-01')", "1")
check("d = datetime(2026,1,1) + caldays(0:2); d", "1×3 datetime array", "03-Jan-2026")
check("datetime(2026,1,1) + datetime(2026,1,1)", "ERREUR", "impossible")
check("datetime(2026,1,1) * 2", "ERREUR", "impossible")
check("sum(datetime(2026,1,1:3))", "ERREUR", "pas de sens")
# intervalles et statistiques
check("d = datetime(2026,1,30):datetime(2026,2,2); disp(numel(d)); disp(d(end))", "4", "02-Feb-2026")
check("d = datetime(2026,1,31):calmonths(1):datetime(2026,4,30); d", "28-Feb-2026", "31-Mar-2026", "30-Apr-2026")
check("d = datetime(2026,1,1):hours(12):datetime(2026,1,2); disp(numel(d))", "3")
check("h = hours(1):hours(1):hours(3); disp(hours(sum(h)))", "6")
check("for d = datetime(2026,1,1):datetime(2026,1,3); disp(day(d)); end", "1", "3")
check("d = linspace(datetime(2026,1,1), datetime(2026,1,3), 3); disp(d(2))", "02-Jan-2026")
check("d = datetime(2026,[3 1 2],1); [s,i] = sort(d); disp(i); disp(s(1))", "2     3     1", "01-Jan-2026")
check("d = datetime(2026,1,[5 2 9]); disp(min(d)); disp(max(d)); disp(mean(d(1:2)))", "02-Jan-2026", "09-Jan-2026", "12:00:00")
check("d = datetime(2026,1,[1 4 9]); x = diff(d); disp(days(x))", "3     5")
check("d = [datetime(2026,1,1) datetime(2026,1,2)]; disp(size(d)); e = d'; disp(size(e))", "1     2", "2     1")
check("d = datetime(2026,1,1:4); d(2) = []; disp(numel(d)); d(3) = datetime(2030,1,1); disp(d(3))", "3", "01-Jan-2030")
check("d = NaT(1,2); d(4) = datetime(2026,1,1); disp(isnat(d))", "1   1   1   0")
check("d = datetime(2026,1,1:4); disp(d(d > datetime(2026,1,2)))", "03-Jan-2026", "04-Jan-2026")
check("s.d = datetime(2026,1,1); disp(s.d.Year); c = {s.d}", "2026", "01-Jan-2026")
# outils de calendrier
check(T + "disp(dateshift(t,'start','month')); disp(dateshift(t,'end','month'))", "01-Dec-2026", "31-Dec-2026")
check(T + "disp(dateshift(t,'start','week')); disp(dateshift(t,'start','quarter')); disp(dateshift(t,'start','day'))", "27-Dec-2026", "01-Oct-2026", "28-Dec-2026")
check(T + "disp(dateshift(t,'dayofweek','Friday'))", "01-Jan-2027")
check("disp(between(datetime(2026,1,15), datetime(2027,3,20)))", "1y 2mo 5d")
check("disp(between(datetime(2026,3,1), datetime(2026,1,1)))", "-2mo")
check("disp(calmonths(between(datetime(2026,1,1), datetime(2027,3,1))))", "14")
check(T + "disp(isbetween(t, datetime(2026,1,1), datetime(2026,12,31)))", "1")
check("disp(isweekend(datetime(2026,12,26))); disp(isweekend(datetime(2026,12,28)))", "1", "0")
# durées
check("d = duration(1,30,0)", "duration", "01:30:00")
check("disp(duration('02:15:30'))", "02:15:30")
check("d = hours(1.5)", "1.5 hr")
check("disp(days(1)); disp(days(3)); disp(minutes(90)); disp(years(1))", "1 day", "3 days", "90 min", "1 yr")
check("disp(minutes(duration(1,30,0)))", "90")
check("disp(hours(1) + minutes(30))", "1.5 hr")
check("d = duration(1,0,0)*3; disp(d); disp(d/duration(0,30,0))", "03:00:00", "6")
check("disp(hours(1) > minutes(30))", "1")
check("d = duration(1,30,0); d.Format = 'h'; disp(d)", "1.5 hr")
check("d = duration(26,0,0); d.Format = 'dd:hh:mm:ss'; disp(d)", "1:02:00:00")
check("disp(floor(hours(2.7)))", "2 hr")
check("disp(mean([hours(1) hours(3)])); disp(abs(-minutes(5)))", "2 hr", "5 min")
check("[h,m,s] = hms(duration(2,5,9)); disp([h m s])", "2     5     9")
check("disp(seconds(1) + 1)", "86401 sec")
# calendrier
check("c = calmonths(14)", "calendarDuration", "1y 2mo")
check("disp(caldays(3) + calmonths(1))", "1mo 3d")
# tables
check("Jour = datetime(2026,1,[3 1 2])'; V = [1;2;3]; T = table(Jour, V); S = sortrows(T, 'Jour'); disp(S.V'); S", "2     3     1", "01-Jan-2026")
check("Jour = datetime(2026,1,1:3)'; T = table(Jour); R = T(T.Jour > datetime(2026,1,1), :); disp(height(R))", "2")
# tracés
check("d = datetime(2026,1,1:10); plot(d, 1:10); xlim([d(1) d(5)]); disp('ok')", "ok")
check("plot(1:3, hours(1:3)); disp('ok')", "ok")
# fonctions déjà là inchangées
check("disp(max([1 5 2])); disp(sort([3 1 2])); disp(round(2.6)); disp(isequal(1,1))", "5", "1     2     3", "3")

print(f"{total - len({b.split(' : «')[0] for b in bad})}/{total} cas")
print("\n".join(bad))
sys.exit(1 if bad else 0)
