"""Analyse lexicale et syntaxique du langage .m.  Les noeuds sont des tuples."""
import re


class MError(Exception):
    def __init__(self, message, line=None):
        super().__init__(message)
        self.message, self.line, self.file, self.incomplete = message, line, None, False
        self.col = None            # colonne (à partir de 1) pour les erreurs de syntaxe
        self.fix = None            # (mot, [remplacements proposés])
        self.calls, self.pending, self.identifier = [], None, ""


KEYWORDS = {"if", "elseif", "else", "end", "for", "while", "switch", "case", "otherwise",
            "break", "continue", "return", "function", "try", "catch", "global", "persistent"}
COMMANDS = {"clc", "clear", "clearvars", "close", "format", "hold", "grid", "who", "whos", "figure",
            "axis", "cd", "help", "doc", "lookfor", "more", "mkdir", "ver", "colorbar", "view", "clf", "pwd", "ls", "dir", "edit", "run", "save", "load", "type", "delete", "which", "echo", "diary", "what", "addpath", "rmpath", "yyaxis", "shading", "colormap", "drawnow", "beep", "exit", "quit", "syms"}
OPS = ["==", "~=", "<=", ">=", "&&", "||", ".*", "./", ".\\", ".^", ".'",
       "+", "-", "*", "/", "\\", "^", "<", ">", "&", "|", "~", "=", "(", ")",
       "[", "]", "{", "}", ",", ";", ":", ".", "@", "'", "!"]
NUMBER = re.compile(r"(\d+(\.(?![*/\\^'])\d*)?|\.\d+)([eE][+-]?\d+)?([ij](?![A-Za-z0-9_]))?")
NAME = re.compile(r"[^\W\d]\w*")


class Token:
    __slots__ = ("kind", "value", "line", "space", "col")

    def __init__(self, kind, value, line, space, col=1):
        self.kind, self.value, self.line, self.space, self.col = kind, value, line, space, col

    def __repr__(self):
        return f"{self.kind}:{self.value!r}"


def tokenize(src):
    try:
        return _tokenize(src)
    except MError as e:
        if e.col is None and hasattr(e, "pos"):
            e.col = e.pos - src.rfind("\n", 0, e.pos)
        raise


def _tokenize(src):
    tokens, stack, opened = [], [], []      # stack : crochets/parenthèses ouverts
    i, line, n, space = 0, 1, len(src), False

    def add(kind, value):
        nonlocal space
        tokens.append(Token(kind, value, line, space, i - src.rfind("\n", 0, i)))
        space = False

    def at_statement_start():
        return not stack and (not tokens or tokens[-1].kind == "nl" or tokens[-1].value in (";", ","))

    def value_before():
        if not tokens:
            return False
        t = tokens[-1]
        return t.kind in ("num", "name", "str") or t.value in (")", "]", "}", "'", ".'") or \
            (t.kind == "kw" and t.value == "end" and bool(stack))

    while i < n:
        c = src[i]
        if c in " \t\r":
            i, space = i + 1, True
            continue
        if c == "%" or c == "#":
            start = src.rfind("\n", 0, i) + 1
            end = src.find("\n", i)
            end = n if end < 0 else end
            if src[start:end].strip() in ("%{", "#{"):          # commentaire en bloc
                m = re.compile(r"^[ \t]*[%#]\}[ \t\r]*$", re.M).search(src, end)
                stop = m.end() if m else n
                line += src.count("\n", i, stop)
                i = stop
            else:
                i = end
            continue
        if src.startswith("...", i):                             # suite de ligne
            end = src.find("\n", i)
            i = n if end < 0 else end + 1
            line += 1
            space = True
            continue
        if c == "\n":
            if stack and stack[-1] in "[{":
                add("op", ";")
            elif not stack:
                add("nl", "\n")
            i, line = i + 1, line + 1
            continue
        m = re.compile(r"0[xX][0-9a-fA-F]+|0[bB][01]+").match(src, i)
        if m:
            add("num", float(int(m.group(0), 0)))
            i = m.end()
            continue
        m = NUMBER.match(src, i)
        if m and (c.isdigit() or c == "."):
            text = m.group(0)
            if text[-1] in "ij":
                add("num", complex(0, float(text[:-1])))
            else:
                add("num", float(text))
            i = m.end()
            continue
        m = NAME.match(src, i)
        if m:
            word = m.group(0)
            field = bool(tokens) and tokens[-1].value == "." and tokens[-1].kind == "op"
            start_stmt = at_statement_start()
            i = m.end()
            if word == "parfor" and not field:
                word = "for"
            if word in KEYWORDS and not field:
                add("kw", word)
                continue
            add("name", word)
            # syntaxe « commande » : hold on, format long, close all, clear x y
            if start_stmt and word in COMMANDS:
                rest = re.compile(r"[ \t]+([A-Za-z\.\~/\\0-9_][^;,\n%]*)").match(src, i)
                if word == "clearvars":                          # « clearvars -except x »
                    rest = re.compile(r"[ \t]+((?:-except\b)?[^;,\n%=(]*)").match(src, i) or rest
                if word in ("help", "doc", "format"):           # « help + », « format + »
                    rest = re.compile(r"[ \t]+(?![=(])([^ \t;,\n]+)").match(src, i) or rest
                if rest and (word in ("help", "doc", "format") or not re.match(r"[ \t]*[=(]", src[i:])):
                    for arg in rest.group(1).split():
                        add("cmdarg", arg)
                    i = rest.end()
            continue
        if c == '"' or c == "'":
            transpose = c == "'" and value_before() and not (space and stack and stack[-1] in "[{")
            if not transpose:
                j, out = i + 1, []
                while True:
                    if j >= n or src[j] == "\n":
                        e = MError("Chaîne de caractères non terminée (guillemet manquant).", line)
                        e.pos = i
                        raise e
                    if src[j] == c:
                        if j + 1 < n and src[j + 1] == c:
                            out.append(c)
                            j += 2
                            continue
                        break
                    out.append(src[j])
                    j += 1
                add("str", "".join(out))
                i = j + 1
                continue
        for op in OPS:
            if src.startswith(op, i):
                if src.startswith("!=", i):
                    op = "!="
                break
        else:
            e = MError(f"Caractère non reconnu : « {c} ».", line)
            e.pos = i
            raise e
        i += len(op)
        value = {"!=": "~=", "!": "~"}.get(op, op)
        if value in ("(", "[", "{"):
            add("op", value)
            tokens[-1].col -= 1
            stack.append(value)
            opened.append((line, tokens[-1].col))
            continue
        if value in (")", "]", "}"):
            pair = {")": "(", "]": "[", "}": "{"}[value]
            if not stack or stack[-1] != pair:
                e = MError(f"« {value} » sans ouverture correspondante.", line)
                e.pos = i - 1
                raise e
            stack.pop()
            opened.pop()
        add("op", value)
        tokens[-1].col -= len(value)
    if stack:
        e = MError(f"« {stack[-1]} » n'a pas été refermé(e).", opened[-1][0])
        e.col = opened[-1][1]
        e.incomplete = True
        raise e
    tokens.append(Token("eof", None, line, False))
    return tokens


BINARY = [("||",), ("&&",), ("|",), ("&",), ("==", "~=", "<", "<=", ">", ">="), None,
          ("+", "-"), ("*", "/", "\\", ".*", "./", ".\\")]


def source_text(tokens):
    """Texte d'un morceau de code, reconstruit à partir de ses lexèmes."""
    out = []
    for k, t in enumerate(tokens):
        if t.space and k:
            out.append(" ")
        if t.kind == "str":
            out.append("'" + str(t.value).replace("'", "''") + "'")
        elif t.kind == "num":
            value = t.value
            out.append(f"{value.imag:g}i" if isinstance(value, complex) else f"{value:.15g}")
        else:
            out.append(str(t.value))
    return "".join(out)


class Parser:
    def __init__(self, src):
        self.t = tokenize(src)
        self.i = 0
        self.ctx = []          # "m" = dans une matrice, "p" = parenthèses, "x" = indice
        self.blocks = []       # blocs ouverts : (mot-clé, ligne)
        self.hoisted = []      # fonctions imbriquées, remontées au niveau du fichier

    # --- utilitaires ---
    @property
    def cur(self):
        return self.t[self.i]

    def peek(self, k=1):
        return self.t[min(self.i + k, len(self.t) - 1)]

    def is_op(self, *v):
        return self.cur.kind == "op" and self.cur.value in v

    def is_kw(self, *v):
        return self.cur.kind == "kw" and self.cur.value in v

    def take(self):
        t = self.t[self.i]
        self.i += 1
        return t

    def error(self, msg):
        e = MError(msg, self.cur.line)
        e.col = self.cur.col
        e.incomplete = self.cur.kind == "eof"
        raise e

    def expect(self, v):
        if not (self.cur.kind in ("op", "kw") and self.cur.value == v):
            found = "la fin du code" if self.cur.kind == "eof" else \
                "la fin de ligne" if self.cur.kind == "nl" else f"« {self.cur.value} »"
            self.error(f"Erreur de syntaxe : « {v} » attendu, mais {found} trouvé.")
        return self.take()

    def skip_separators(self):
        while self.cur.kind == "nl" or self.is_op(";", ","):
            self.take()

    # --- programme ---
    def program(self):
        body, functions = [], {}
        while True:
            self.skip_separators()
            if self.cur.kind == "eof":
                break
            if self.is_kw("function"):
                f = self.function()
                functions[f["name"]] = f
                for g in self.hoisted:
                    functions.setdefault(g["name"], g)
                self.hoisted = []
            else:
                if self.is_kw("end", "else", "elseif", "case", "otherwise", "catch"):
                    self.error(f"« {self.cur.value} » inattendu : aucun bloc ouvert ne lui correspond.")
                body.append(self.statement())
        return body, functions

    def function(self):
        line = self.take().line
        outs = []
        if self.is_op("["):
            self.take()
            while not self.is_op("]"):
                if self.is_op(",", ";"):
                    self.take()
                    continue
                outs.append(self.name())
            self.take()
            self.expect("=")
            name = self.name()
        else:
            name = self.name()
            if self.is_op("="):
                self.take()
                outs, name = [name], self.name()
        params = []
        if self.is_op("("):
            self.take()
            while not self.is_op(")"):
                if self.is_op(","):
                    self.take()
                elif self.is_op("~"):
                    self.take()
                    params.append("~")
                else:
                    params.append(self.name())
            self.take()
        body = self.block("end", eof_ok=True)
        if self.is_kw("end"):
            self.take()
        return {"name": name, "params": params, "outs": outs, "body": body, "line": line}

    def name(self):
        if self.cur.kind != "name":
            self.error("Erreur de syntaxe : un nom est attendu.")
        return self.take().value

    def block(self, *stops, eof_ok=False):
        body = []
        while True:
            self.skip_separators()
            if self.cur.kind == "eof":
                if eof_ok:
                    return body
                kw, line = self.blocks[-1] if self.blocks else ("bloc", self.cur.line)
                e = MError(f"Bloc non terminé : le « {kw} » de la ligne {line} n'a pas de « end ».", line)
                e.incomplete = True
                raise e
            if self.cur.kind == "kw" and self.cur.value in stops:
                return body
            if self.is_kw("function"):
                if eof_ok:                       # fonction imbriquée (ou suivante, si les fonctions n'ont pas de « end »)
                    self.hoisted.append(self.function())
                    continue
                self.error("Bloc non terminé : il manque un « end » avant « function ».")
            if self.is_kw("else", "elseif", "case", "otherwise", "catch"):
                self.error(f"« {self.cur.value} » inattendu à cet endroit.")
            body.append(self.statement())

    def end_of_statement(self):
        """Retourne True si le résultat doit être affiché (pas de point-virgule)."""
        if self.is_op(";"):
            self.take()
            return False
        if self.is_op(",") or self.cur.kind == "nl":
            self.take()
            return True
        if self.cur.kind == "eof":
            return True
        if self.is_op(")", "]", "}"):
            self.error(f"« {self.cur.value} » inattendu.")
        self.error("Erreur de syntaxe : opérateur, virgule ou point-virgule manquant "
                   f"avant « {self.cur.value} ».")

    def statement(self):
        line = self.cur.line
        if self.cur.kind == "name" and self.cur.value in ("elif", "def", "endif", "endfor", "endwhile", "endfunction", "endswitch", "end_try_catch") \
                and self.peek().value != "=":
            right = {"elif": "elseif", "def": "function", "endfunction": "end", "endswitch": "end", "end_try_catch": "end"}.get(self.cur.value, "end")
            e = MError(f"« {self.cur.value} » n'existe pas dans ce langage : écrivez « {right} ».", line)
            e.col, e.fix = self.cur.col, (self.cur.value, [right])
            raise e
        if self.cur.kind == "kw" and self.cur.value in ("if", "for", "while", "switch", "try"):
            self.blocks.append((self.cur.value, line))
            try:
                return self.keyword_statement(line)
            finally:
                self.blocks.pop()
        return self.keyword_statement(line)

    def keyword_statement(self, line):
        if self.cur.kind == "kw":
            k = self.take().value
            if k == "if":
                branches, other = [], []
                cond = self.expr()
                branches.append((cond, self.block("elseif", "else", "end")))
                while True:
                    k2 = self.take()
                    if k2.value == "elseif":
                        cond = self.expr()
                        branches.append((cond, self.block("elseif", "else", "end")))
                    elif k2.value == "else":
                        other = self.block("end")
                    else:
                        break
                return ("if", line, branches, other)
            if k == "for":
                paren = self.is_op("(")
                if paren:
                    self.take()
                var = self.name()
                self.expect("=")
                it = self.expr()
                if paren:
                    self.expect(")")
                body = self.block("end")
                self.take()
                return ("for", line, var, it, body)
            if k == "while":
                cond = self.expr()
                body = self.block("end")
                self.take()
                return ("while", line, cond, body)
            if k == "switch":
                value = self.expr()
                cases, other = [], []
                self.skip_separators()
                while self.is_kw("case", "otherwise"):
                    if self.take().value == "case":
                        c = self.expr()
                        cases.append((c, self.block("case", "otherwise", "end")))
                    else:
                        other = self.block("case", "otherwise", "end")
                self.expect("end")
                return ("switch", line, value, cases, other)
            if k == "try":
                body = self.block("catch", "end")
                ident, handler = None, []
                if self.take().value == "catch":
                    if self.cur.kind == "name":
                        ident = self.take().value
                    handler = self.block("end")
                    self.take()
                return ("try", line, body, ident, handler)
            if k in ("global", "persistent"):
                names = []
                while self.cur.kind == "name":
                    names.append(self.take().value)
                self.end_of_statement()
                return (k, line, names)
            if k in ("break", "continue", "return"):
                self.end_of_statement()
                return (k, line)
            self.i -= 1
            self.error(f"« {k} » inattendu.")

        if self.cur.kind == "name" and self.peek().kind == "cmdarg":
            name = self.take().value
            args = []
            while self.cur.kind == "cmdarg":
                args.append(self.take().value)
            return ("command", line, name, args, self.end_of_statement())

        if self.is_op("[") and self.is_multi_assign():
            self.take()
            targets = []
            while not self.is_op("]"):
                if self.is_op(","):
                    self.take()
                elif self.is_op("~"):
                    self.take()
                    targets.append(None)
                else:
                    targets.append(self.target(self.postfix()))
            self.take()
            self.expect("=")
            value = self.expr()
            return ("multi", line, targets, value, self.end_of_statement())

        e = self.expr()
        if self.is_op("+", "-", "*", "/") and self.peek().value == "=":
            self.error(f"L'opérateur « {self.cur.value}= » n'existe pas : écrivez par exemple "
                       f"x = x {self.cur.value} 1.")
        if self.is_op("="):
            target = self.target(e)
            self.take()
            value = self.expr()
            return ("assign", line, target, value, self.end_of_statement())
        return ("expr", line, e, self.end_of_statement())

    def is_multi_assign(self):
        depth, k = 0, self.i
        while self.t[k].kind not in ("eof", "nl"):
            v = self.t[k].value if self.t[k].kind == "op" else None
            if v == "[":
                depth += 1
            elif v == "]":
                depth -= 1
                if depth == 0:
                    nxt = self.t[k + 1]
                    return nxt.kind == "op" and nxt.value == "="
            k += 1
        return False

    def target(self, e):
        if e[0] == "id":
            return (e[1], [])
        if e[0] == "chain" and e[1][0] == "id":
            return (e[1][1], e[2])
        self.error("Le membre de gauche d'une affectation doit être une variable "
                   "(pour comparer, utilisez « == »).")

    # --- expressions ---
    def expr(self):
        if self.is_op("@") and self.peek().value == "(":
            self.take()
            self.take()
            params = []
            while not self.is_op(")"):
                if self.is_op(","):
                    self.take()
                else:
                    params.append(self.name())
            self.take()
            saved, self.ctx = self.ctx, []
            start = self.i
            body = self.expr()
            self.ctx = saved
            return ("anon", params, body, source_text(self.t[start:self.i]))
        return self.binary(0)

    def in_matrix_split(self):
        """Dans [a -b], l'espace avant « - » sépare deux éléments."""
        return (self.ctx and self.ctx[-1] == "m" and self.cur.space
                and self.is_op("+", "-") and not self.peek().space)

    def binary(self, level):
        if level == len(BINARY):
            return self.unary()
        ops = BINARY[level]
        if ops is None:                      # niveau « intervalle » a:b:c
            if self.is_op(":") and self.ctx and self.ctx[-1] == "x" and \
                    self.peek().value in (")", ",", "}"):
                self.take()
                return ("colon",)
            first = self.binary(level + 1)
            if not self.is_op(":"):
                return first
            self.take()
            second = self.binary(level + 1)
            if self.is_op(":"):
                self.take()
                return ("range", first, second, self.binary(level + 1))
            return ("range", first, None, second)
        left = self.binary(level + 1)
        while self.cur.kind == "op" and self.cur.value in ops and not self.in_matrix_split():
            op = self.take().value
            left = ("bin", op, left, self.binary(level + 1))
        return left

    def unary(self):
        if self.is_op("-", "+", "~"):
            op = self.take().value
            return ("un", op, self.unary())
        return self.power()

    def power(self):
        left = self.postfix()
        while self.is_op("^", ".^"):
            op = self.take().value
            if self.is_op("-", "+", "~"):
                sign = self.take().value
                right = ("un", sign, self.postfix())
            else:
                right = self.postfix()
            left = ("bin", op, left, right)
        return left

    def arguments(self, close):
        args = []
        self.ctx.append("x")
        while not self.is_op(close):
            args.append(self.expr())
            if self.is_op(","):
                self.take()
            elif not self.is_op(close):
                self.expect(close)
        self.take()
        self.ctx.pop()
        return args

    def postfix(self):
        base = self.primary()
        chain = []
        while True:
            matrix = self.ctx and self.ctx[-1] == "m"
            if self.is_op("(") and not (matrix and self.cur.space):
                self.take()
                chain.append(("()", self.arguments(")")))
            elif self.is_op("{") and not (matrix and self.cur.space):
                self.take()
                chain.append(("{}", self.arguments("}")))
            elif self.is_op(".") and not (matrix and self.cur.space):
                self.take()
                if self.is_op("("):                      # s.(nom) : champ dynamique
                    self.take()
                    inner = self.expr()
                    if not self.is_op(")"):
                        self.error("Erreur de syntaxe : « ) » attendue après le nom du champ.")
                    self.take()
                    chain.append((".", ("dyn", inner)))
                else:
                    chain.append((".", self.name()))
            elif self.is_op("'", ".'") and not (matrix and self.cur.space):
                op = self.take().value
                inner = ("chain", base, chain) if chain else base
                base, chain = ("un", op, inner), []
            else:
                break
        return ("chain", base, chain) if chain else base

    def primary(self):
        t = self.cur
        if t.kind == "num":
            self.take()
            return ("num", t.value)
        if t.kind == "str":
            self.take()
            return ("str", t.value)
        if t.kind == "name":
            self.take()
            return ("id", t.value)
        if self.is_kw("end") and "x" in self.ctx:
            self.take()
            return ("end",)
        if self.is_op("("):
            self.take()
            self.ctx.append("p")
            e = self.expr()
            self.ctx.pop()
            self.expect(")")
            return ("paren", e)
        if self.is_op("["):
            self.take()
            return ("matrix", self.rows("]"))
        if self.is_op("{"):
            self.take()
            return ("cell", self.rows("}"))
        if self.is_op("@"):
            self.take()
            return ("funchandle", self.name())
        if self.is_op(":") and self.ctx and self.ctx[-1] == "x":
            self.take()
            return ("colon",)
        if t.value == "=" and self.t[self.i - 1].value in ("+", "-", "*", "/"):
            op = self.t[self.i - 1].value
            self.error(f"L'opérateur « {op}= » n'existe pas : écrivez par exemple x = x {op} 1.")
        if t.value == "=":
            self.error("« = » inattendu : « = » sert à affecter ; pour comparer, écrivez « == ».")
        found = {"eof": "fin du code", "nl": "fin de ligne"}.get(t.kind, f"« {t.value} »")
        self.error(f"Expression incomplète ou invalide ({found} inattendu).")

    def rows(self, close):
        rows, row = [], []
        self.ctx.append("m")
        while not self.is_op(close):
            if self.is_op(";"):
                self.take()
                if row:
                    rows.append(row)
                row = []
            elif self.is_op(","):
                self.take()
            else:
                row.append(self.expr())
        self.take()
        self.ctx.pop()
        if row:
            rows.append(row)
        return rows


def parse(src):
    return Parser(src).program()
