"""Tiny DAX evaluator covering only what the KR library and the reports use.

It is a simulation for catching logic, syntax and SVG mistakes offline. It is not the Power BI engine.
"""
import datetime as dt
import math
import re

TOKEN = re.compile(r"""\s+|//[^\n]*|(?P<str>"(?:[^"]|"")*")|(?P<num>\d+(?:\.\d+)?)|(?P<col>(?:'[^']+'|[A-Za-z_]\w*)\[[^\]]+\])
 |(?P<meas>\[[^\]]+\])|(?P<tab>'[^']+')|(?P<id>[A-Za-z_][\w.]*)|(?P<op>&&|\|\||<=|>=|<>|=>|[-+*/&<>=(),:])""", re.X)
PREC = {"||": 1, "&&": 2, "=": 4, "<": 4, ">": 4, "<=": 4, ">=": 4, "<>": 4, "&": 5, "+": 6, "-": 6, "*": 7, "/": 7}
REFS = {"COLUMNREF", "ANYREF", "MEASUREREF", "TABLEREF"}


def lex(text):
    out, i = [], 0
    while i < len(text):
        m = TOKEN.match(text, i)
        if not m:
            raise SyntaxError(f"Unexpected text: {text[i:i + 40]!r}")
        if m.lastgroup:
            out.append((m.lastgroup, m[0]))
        i = m.end()
    return out + [("end", "")]


class Parser:
    def __init__(self, text):
        self.t, self.i = lex(text), 0

    def peek(self):
        return self.t[self.i]

    def take(self, value=None):
        tok = self.t[self.i]
        if value and tok[1].upper() != value:
            raise SyntaxError(f"Expected {value}, got {tok} near {self.t[max(0, self.i - 6):self.i + 3]}")
        self.i += 1
        return tok

    def whole(self):
        e = self.expr()
        if self.peek()[0] != "end":
            raise SyntaxError(f"Trailing {self.peek()}")
        return e

    def expr(self):
        if self.peek()[1].upper() != "VAR":
            return self.binary(0)
        vs = []
        while self.peek()[1].upper() == "VAR":
            self.take()
            name = self.take()[1]
            self.take("=")
            vs.append((name, self.binary(0)))
        self.take("RETURN")
        return ("let", vs, self.expr())

    def binary(self, floor):
        if floor == 0 and self.peek()[1].upper() == "VAR":
            return self.expr()
        if self.peek()[1].upper() == "NOT":
            self.take()
            left = ("not", self.binary(3))
        else:
            left = self.unary()
        while self.peek()[0] == "op" and PREC.get(self.peek()[1], 0) > floor:
            op = self.take()[1]
            left = ("bin", op, left, self.binary(PREC[op]))
        return left

    def unary(self):
        kind, v = self.take()
        if v == "-":
            return ("neg", self.unary())
        if v == "(":
            e = self.expr()
            self.take(")")
            return e
        if kind == "str":
            return ("lit", v[1:-1].replace('""', '"'))
        if kind == "num":
            return ("lit", float(v) if "." in v else int(v))
        if kind == "col":
            table, col = v[:-1].split("[")
            return ("col", table.strip("'"), col)
        if kind == "meas":
            return ("meas", v[1:-1])
        if kind == "id" and self.peek()[1] == "(":
            self.take()
            args = []
            while self.peek()[1] != ")":
                args.append(("lit", None) if self.peek()[1] == "," else self.expr())
                if self.peek()[1] != ")":
                    self.take(",")
            self.take(")")
            return ("call", v, args)
        if kind == "id":
            return ("name", v)
        raise SyntaxError(f"Unexpected {kind} {v!r}")


def parse_functions(tmdl):
    out = {}
    for chunk in re.split(r"(?m)^function\s+", re.sub(r"(?m)^///.*\n", "", tmdl))[1:]:
        name, body = re.match(r"'?([\w.]+)'?\s*=\s*(.*)", chunk, re.S).groups()
        p = Parser(body)
        p.take("(")
        params = []
        while p.peek()[1] != ")":
            pname = p.take()[1]
            p.take(":")
            hints = []
            while p.peek()[1] not in (",", ")"):
                hints.append(p.take()[1].upper())
            params.append((pname, hints))
            if p.peek()[1] == ",":
                p.take()
        p.take(")")
        p.take("=>")
        out[name.upper()] = (params, p.whole())
    return out


def number(v):
    if v is None:
        return 0
    if isinstance(v, dt.date):
        return (v - dt.date(1899, 12, 30)).days
    return v


FRENCH = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def fmt(v, pattern, locale="en-US"):
    if v is None:
        return ""
    if pattern == "mmm":
        return FRENCH[v.month - 1] if locale.startswith("fr") else f"{v:%b}"
    if pattern == "d mmm":
        return f"{v.day} {v:%b}" if not locale.startswith("fr") else f"{v.day} {FRENCH[v.month - 1]}"
    v = number(v)
    parts = pattern.split(";")
    if len(parts) > 1:
        pattern = parts[0] if v > 0 or v == 0 and len(parts) == 2 else parts[1] if v < 0 else parts[-1]
        v = abs(v)
    m = re.search(r"(?:#,)?0(\.0+)?", pattern)
    scale = 100 if "%" in pattern else 1
    places = len(m[1]) - 1 if m[1] else 0
    n = v * scale
    r = math.floor(abs(n) * 10 ** places + 0.5 + 1e-9) / 10 ** places
    text = f"{r:,.{places}f}" if m[0].startswith("#,") else f"{r:.{places}f}"
    if locale.startswith("fr"):
        text = text.replace(",", "\u202f").replace(".", ",")
    return ("-" if n < 0 and r else "") + pattern[:m.start()] + text + pattern[m.end():]


class Engine:
    """tables: name -> rows. Each row also carries the columns of every table on the one side of its relationships."""

    def __init__(self, functions, measures=None, tables=None):
        self.fn, self.tables = functions, tables or {}
        self.measures = {k: Parser(v).whole() for k, v in (measures or {}).items()}

    def run(self, dax, filters=None):
        return self.ev(Parser(dax).whole(), {}, {}, filters or {})

    def rows(self, table, flt):
        """Rows of a table under the filters that can reach it, which is any column present on the row."""
        return [r for r in self.tables[table] if all(r[k] in v for k, v in flt.items() if k in r)]

    def ev(self, e, env, row, flt):
        k = e[0]
        if k == "lit":
            return e[1]
        if k == "let":
            env = dict(env)
            for n, x in e[1]:
                env[n.upper()] = ("val", self.ev(x, env, row, flt))
            return self.ev(e[2], env, row, flt)
        if k == "name":
            if e[1].upper() not in env:
                return self.rows(e[1], flt)
            kind, *v = env[e[1].upper()]
            return v[0] if kind == "val" else self.ev(v[0], v[1], row, flt)
        if k == "col":
            return row[e[1:]]
        if k == "meas":
            if e[1].startswith("@") or e[1] in row:
                return row[e[1]]
            return self.ev(self.measures[e[1]], {}, {}, self.transition(row, flt))
        if k == "neg":
            return -number(self.ev(e[1], env, row, flt))
        if k == "not":
            return not self.ev(e[1], env, row, flt)
        if k == "bin":
            return self.binary(e, env, row, flt)
        return self.call(e[1].upper(), e[2], env, row, flt)

    def transition(self, row, flt):
        return {**flt, **{c: {v} for c, v in row.items() if isinstance(c, tuple)}}

    def binary(self, e, env, row, flt):
        op, a = e[1], self.ev(e[2], env, row, flt)
        if op == "&&":
            return bool(a) and bool(self.ev(e[3], env, row, flt))
        if op == "||":
            return bool(a) or bool(self.ev(e[3], env, row, flt))
        b = self.ev(e[3], env, row, flt)
        if op == "&":
            return "".join("" if x is None else str(x) for x in (a, b))
        if op in "+-" and a is None and b is None or op in "*/" and (a is None or b is None):
            return None
        if isinstance(a, str) or isinstance(b, str):
            if op not in ("=", "<>") or not all(x is None or isinstance(x, str) for x in (a, b)):
                raise TypeError(f"Text and number mixed in {op}: {a!r} {b!r}")
            return (a or "").casefold() == (b or "").casefold() if op == "=" else (a or "").casefold() != (b or "").casefold()
        a, b = number(a), number(b)
        return {"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b, "=": lambda: a == b,
                "<>": lambda: a != b, "<": lambda: a < b, ">": lambda: a > b, "<=": lambda: a <= b, ">=": lambda: a >= b}[op]()

    def column(self, e, env):
        while e[0] == "name":
            _, e, env = env[e[1].upper()]
        return e[1:]

    def call(self, n, args, env, row, flt):
        ev = lambda i, r=row, f=flt: self.ev(args[i], env, r, f)
        if n in self.fn:
            params, body = self.fn[n]
            if len(params) != len(args):
                raise TypeError(f"{n} takes {len(params)} arguments, got {len(args)}")
            scope = {}
            for (p, hints), a in zip(params, args):
                if "EXPR" in hints or REFS & set(hints):
                    scope[p.upper()] = ("expr", a, env)
                    continue
                v = self.ev(a, env, row, flt)
                if "STRING" in hints and v is not None and not isinstance(v, str):
                    raise TypeError(f"{n} {p} expects text, got {v!r}")
                if {"DOUBLE", "VARIANT"} & set(hints) and isinstance(v, str):
                    raise TypeError(f"{n} {p} expects a number, got {v!r}")
                scope[p.upper()] = ("val", v)
            return self.ev(body, scope, {}, flt)
        if n == "IF":
            return ev(1) if ev(0) else ev(2) if len(args) > 2 else None
        if n == "SWITCH":
            x = ev(0)
            for i in range(1, len(args) - 1, 2):
                if ev(i) == x:
                    return ev(i + 1)
            return ev(len(args) - 1) if len(args) % 2 == 0 else None
        if n == "COALESCE":
            return next((v for i in range(len(args)) if (v := ev(i)) is not None), None)
        if n == "SUM":
            c = self.column(args[0], env)
            vals = [r[c] for r in self.rows(c[0], flt) if r[c] is not None]  # SUM skips blanks
            return sum(vals) if vals else None
        if n == "VALUES":
            c = self.column(args[0], env)
            return [{c: v} for v in sorted({r[c] for r in self.rows(c[0], flt)})]
        if n == "ALL":
            if args[0][0] == "name" and args[0][1] in self.tables:
                return self.tables[args[0][1]]
            c = self.column(args[0], env)
            return [{c: v} for v in sorted({r[c] for r in self.tables[c[0]]})]
        if n == "SELECTEDVALUE":
            c = self.column(args[0], env)
            found = {r[c] for r in self.rows(c[0], flt)}
            return found.pop() if len(found) == 1 else ev(1) if len(args) > 1 else None
        if n == "GENERATESERIES":
            return [{"Value": i} for i in range(ev(0), ev(1) + 1, ev(2))]
        if n == "RELATED":
            return row[args[0][1:]]
        if n == "CALCULATE":
            inner = self.transition(row, flt)
            for a in args[1:]:
                if a[:2] == ("call", "ALL"):  # lifts the filters on one table
                    inner = {c: v for c, v in inner.items() if c[0] != a[2][0][1]}
                    continue
                if a[:2] != ("bin", "=") or a[2][0] != "col":
                    raise NameError("Only Table[Column] = value filters are simulated")
                inner = {**inner, self.column(a[2], env): {self.ev(a[3], env, row, flt)}}
            return ev(0, {}, inner)
        if n in ("ADDCOLUMNS", "FILTER", "MINX", "MAXX", "SUMX", "CONCATENATEX"):
            rows = [(r, {**row, **r}) for r in ev(0)]
            if n == "ADDCOLUMNS":
                return [{**r, **{self.ev(args[i], env, row, flt): ev(i + 1, s) for i in range(1, len(args), 2)}} for r, s in rows]
            if n == "FILTER":
                return [r for r, s in rows if ev(1, s)]
            if n == "CONCATENATEX":
                if len(args) > 3:
                    rows = sorted(rows, key=lambda p: ev(3, p[1]))
                return ev(2).join(ev(1, s) for _, s in rows)
            vals = [v for _, s in rows if (v := ev(1, s)) is not None]
            return {"MINX": min, "MAXX": max, "SUMX": sum}[n](vals) if vals else None
        if n == "RANKX":
            mine = ev(1)
            return 1 + sum(ev(1, {**row, **r}) < mine for r in ev(0))
        if n == "TOPN":
            found = ev(1)
            for i in range(len(args) - 2, 1, -2):  # last key first, sorts are stable
                found = sorted(found, key=lambda r: ev(i, {**row, **r}) or 0, reverse=args[i + 1][1].upper() == "DESC")
            return found[:ev(0)]
        v = [ev(i) for i in range(len(args))]
        if n == "DIVIDE":
            return (v[2] if len(v) > 2 else None) if not v[1] else None if v[0] is None else number(v[0]) / number(v[1])
        if n == "PATHITEM":
            parts = v[0].split("|")
            return parts[v[1] - 1] if 0 < v[1] <= len(parts) else None
        simple = {"BLANK": lambda: None, "TRUE": lambda: True, "FALSE": lambda: False, "ISBLANK": lambda a: a is None,
                  "ROUND": lambda a, d: math.floor(number(a) * 10 ** d + 0.5) / 10 ** d if d else math.floor(number(a) + 0.5),
                  "MOD": lambda a, b: number(a) - b * math.floor(number(a) / b), "INT": lambda a: math.floor(number(a)), "DAY": lambda d: d.day, "LEN": lambda s: len(str(s or "")), "SQRT": math.sqrt,
                  "ABS": lambda a: None if a is None else abs(a), "COUNTROWS": lambda t: len(t) or None,
                  "MAX": lambda a, b: max(number(a), number(b)), "MIN": lambda a, b: min(number(a), number(b)),
                  "CONTAINSSTRING": lambda t, x: x.casefold() in t.casefold(), "FORMAT": fmt, "SIN": math.sin, "COS": math.cos, "SUBSTITUTE": lambda t, a, b: (t or "").replace(a, b)}
        if n not in simple:
            raise NameError(f"Function not simulated: {n}")
        return simple[n](*v)


def tables(model):
    """Expand each fact row with its related dimension rows, as the model relationships would. `model` has TABLES and RELATIONSHIPS."""
    out = {t: [{(t, c): v for (c, _), v in zip(cols, r)} for r in rows] for t, (cols, rows) in model.TABLES.items()}
    for many, one, key in model.RELATIONSHIPS:
        index = {r[(one, key)]: r for r in out[one]}
        assert len(index) == len(out[one]), f"{one}[{key}] must be unique"
        out[many] = [{**r, **index[r[(many, key)]]} for r in out[many]]
    return out
