"""Cohérence de l'interface : mêmes mots, mêmes icônes, mêmes règles d'écriture dans tous les onglets rubans."""
import collections, html, os, re, sys
RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
page = open(os.path.join(RACINE, "ui", "index.html"), encoding="utf-8").read()
bad = []
def problem(text): bad.append(text); print("ECHEC " + text)
tabs = re.findall(r'<div class="ribbon" data-panel="(\w+)"[^>]*>(.*?)\n  </div>', page, re.S)
icons, labels, buttons = collections.defaultdict(list), collections.defaultdict(set), 0
for tab, body in tabs:
    captions = []
    for group, caption in re.findall(r'<div class="group">(.*?)<small>(.*?)</small></div>', body, re.S):
        caption = html.unescape(caption); captions.append(caption)
        if not caption[0].isupper() or caption.endswith("."): problem(f"{tab} : légende de groupe mal écrite « {caption} »")
        found = re.findall(r'<button id="(\w+)" class="tool" title="([^"]*)"[^>]*><i>(.*?)</i><span>(.*?)</span></button>', group)
        if len(found) > 8: problem(f"{tab} : groupe « {caption} » trop chargé ({len(found)} boutons)")
        for ident, title, icon, label in found:
            buttons += 1; title, label = html.unescape(title), html.unescape(label)
            if not label[0].isupper() or label.endswith("."): problem(f"{tab}/{ident} : libellé « {label} »")
            if len(label) > 22: problem(f"{tab}/{ident} : libellé trop long « {label} »")
            if not title or title.endswith(".") or not (title[0].isupper() or title[0].isdigit()): problem(f"{tab}/{ident} : infobulle « {title} »")
            if title.lower().rstrip(" ") == label.lower() or len(title) < len(label) + 4:
                problem(f"{tab}/{ident} : l'infobulle « {title} » n'explique rien de plus que « {label} »")
            for jargon in ("NaN", ".mat", "subplot", "hold", "breakpoint", "workspace"):
                if jargon.lower() in label.lower(): problem(f"{tab}/{ident} : jargon dans le libellé « {label} »")
            if not icon.strip(): problem(f"{tab}/{ident} : pas d'icône")
            icons[icon].append((tab, ident, label)); labels[label].add(icon)
    if len(set(captions)) != len(captions): problem(f"{tab} : deux groupes portent la même légende {captions}")
    if not 2 <= len(captions) <= 6: problem(f"{tab} : {len(captions)} groupes (2 à 6 attendus)")
for icon, uses in icons.items():           # une icône = une action ; deux actions du même verbe peuvent la partager
    verbs = {label.split()[0].lower().rstrip("s") for _, _, label in uses} | {label.split()[0].lower() for _, _, label in uses}
    if len({label for _, _, label in uses}) > 1 and len({l.split()[0].lower() for _, _, l in uses}) > 1 and len({l.split()[0].lower()[:5] for _, _, l in uses}) > 1:
        problem(f"icône {icon} pour des actions différentes : {[(t, l) for t, _, l in uses]}")
for label, ics in labels.items():
    if len(ics) > 1: problem(f"« {label} » a des icônes différentes : {ics}")
for a, b in (("Sauvegarder", "Enregistrer"), ("Rafraîchir", "Actualiser"), ("Remettre à zéro", "Réinitialiser"), ("Réglages", "Paramètres"), ("Préférences", "Paramètres"), ("réglages", "paramètres"), ("remettre à zéro", "réinitialiser"), ("Rapport d'erreur", "Signaler un problème")):
    count = sum(open(os.path.join(RACINE, "ui", f), encoding="utf-8").read().count(a) for f in ("index.html", "app.js", "onglets.js", "plus.js", "docs.js"))
    if count: problem(f"vocabulaire : « {a} » employé {count} fois (le mot de l'interface est « {b} »)")

# dialogues : chaque confirmation nomme son action (jamais « Oui »), les boutons ont les mots habituels
def top_level_args(text, start):
    depth, args, cur, quote, esc = 0, [], "", None, False
    for ch in text[start:]:
        if quote:
            cur += ch
            if esc: esc = False
            elif ch == "\\": esc = True
            elif ch == quote: quote = None
            continue
        if ch in "\"'`": quote = ch; cur += ch; continue
        if ch in "([{": depth += 1
        elif ch in ")]}":
            if depth == 0: args.append(cur.strip()); return args
            depth -= 1
        elif ch == "," and depth == 0: args.append(cur.strip()); cur = ""; continue
        cur += ch
    return args
confirmations = 0
for name in ("app.js", "onglets.js", "plus.js"):
    code = open(os.path.join(RACINE, "ui", name), encoding="utf-8").read()
    for m in re.finditer(r"confirmBox\(", code):
        if code[max(0, m.start() - 6):m.start()] in ("const ", "ction "): continue
        if re.match(r"\s*=>", code[m.end():m.end() + 6]): continue
        confirmations += 1
        args = top_level_args(code, m.end())
        if len(args) < 2 or not args[1].startswith('"'): problem(f"{name} : une confirmation ne nomme pas son action : {args[0][:60]}")
    for word in ('["Oui"', '["Non"', '["Ok"', '["Valider"'):
        if word in code: problem(f"{name} : bouton de dialogue {word[2:-1]} (employez le nom de l'action)")
# Structure du HTML : un div mal fermé casse tout le ruban
from html.parser import HTMLParser
class _Struct(HTMLParser):
    def __init__(self):
        super().__init__(); self.stack = []
    def handle_starttag(self, tag, attrs):
        if tag != "div": return
        cl = (dict(attrs).get("class") or "").split()
        if "group" in cl and not any("ribbon" in c for c in self.stack): problem("un groupe de boutons est hors d'un ruban")
        if "ribbon" in cl and self.stack and self.stack[-1] != "header" and "ribbon" in self.stack: problem("ruban imbriqué dans un ruban")
        self.stack.append("ribbon" if "ribbon" in cl else "div")
    def handle_endtag(self, tag):
        if tag == "div":
            if not self.stack: problem("</div> en trop")
            else: self.stack.pop()
_st = _Struct(); _st.feed(open(os.path.join(RACINE, "ui", "index.html"), encoding="utf-8").read())
if _st.stack: problem(f"{len(_st.stack)} <div> non fermé(s)")
# Chaque bouton à icône a son dessin dans ui/icones.js (plus d'emoji, un seul style)
_ic = open(os.path.join(RACINE, "ui", "icones.js"), encoding="utf-8").read()
_map = dict(re.findall(r'(\w+):"(\w+)"', _ic[_ic.index("const B = {"):_ic.index("const E = {")]))
_names = set(re.findall(r"^    (\w+): '", _ic, re.M))
_html = open(os.path.join(RACINE, "ui", "index.html"), encoding="utf-8").read()
for bid in re.findall(r'<button id="(\w+)" class="tool"', _html):
    if bid not in _map: problem(f"bouton {bid} sans icône dans icones.js")
for bid, nm in _map.items():
    if nm not in _names: problem(f"icône inconnue {nm} (bouton {bid})")
print(f"{confirmations} confirmations contrôlées")
print(f"{buttons} boutons contrôlés" + (f", {len(bad)} incohérence(s)" if bad else ", tout est cohérent")); sys.exit(1 if bad else 0)
