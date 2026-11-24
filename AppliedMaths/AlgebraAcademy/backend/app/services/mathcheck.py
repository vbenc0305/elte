"""Safe mathematical input parsing and equivalence checking, built on SymPy.

Student input is *never* passed to eval/parse_expr directly. Text is tokenised against a strict
whitelist, translated into explicit SymPy constructor calls and only then evaluated with an empty
builtins namespace. Answers are compared mathematically (exact arithmetic first, numeric sampling as a
fallback), never by string equality.
"""
from __future__ import annotations

import random
import re
from dataclasses import dataclass

import sympy as sp

MAX_LEN = 240
MAX_POW_LITERAL = 200
MAX_MATRIX_ENTRIES = 100

FUNCTIONS = {
    "sqrt": sp.sqrt, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "exp": sp.exp,
    "ln": sp.log, "log": sp.log, "abs": sp.Abs,
}
CONSTANTS = {"pi": sp.pi}

_NORMALISE = {
    "−": "-", "–": "-", "×": "*", "·": "*", "⋅": "*", "÷": "/", "√": "sqrt", "π": "pi", "λ": "lam",
    "²": "^2", "³": "^3", "⁻¹": "^(-1)", "\u00a0": " ",
}
_TOKEN = re.compile(r"\s*(?:(\d+\.\d+|\.\d+|\d+)|([A-Za-z_][A-Za-z_0-9]*)|(\*\*|[-+*/^(),]))")


class MathParseError(ValueError):
    """Raised when the student's text cannot be interpreted as mathematics."""


@dataclass
class ParsedNumber:
    value: sp.Expr
    decimals: int | None  # number of decimals if the student typed a decimal, else None


def _normalise(text: str) -> str:
    text = text.replace("lambda", "lam")
    for k, v in _NORMALISE.items():
        text = text.replace(k, v)
    return text.strip()


def _to_code(text: str) -> tuple[str, set[str]]:
    """Tokenise `text` and return (python_code, symbol_names)."""
    text = _normalise(text)
    if not text:
        raise MathParseError("The answer is empty.")
    if len(text) > MAX_LEN:
        raise MathParseError("The answer is too long.")
    if "=" in text:
        raise MathParseError("Please enter an expression without '=' (just the right-hand side).")
    if re.search(r"\^\s*[\w.]+\s*\^", text) or re.search(r"\^\s*\([^)]*\^", text):
        raise MathParseError("Towers of exponents such as a^b^c are not supported; add parentheses or simplify.")
    for m in re.finditer(r"\^\s*\(?\s*-?\s*(\d+)", text):
        if int(m.group(1)) > MAX_POW_LITERAL:
            raise MathParseError("That exponent is too large to evaluate.")
    pos, tokens = 0, []  # tokens: (kind, text)
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m or m.end() == pos:
            bad = text[pos:].lstrip()[:1]
            raise MathParseError(f"I could not read the character '{bad}' in your answer.")
        pos = m.end()
        num, ident, op = m.groups()
        if num is not None:
            if len(num) > 15:
                raise MathParseError("That number has too many digits.")
            tokens.append(("num", num))
        elif ident is not None:
            low = ident
            if low in FUNCTIONS:
                tokens.append(("func", low))
            elif low in CONSTANTS:
                tokens.append(("const", low))
            elif re.fullmatch(r"[A-Za-z](_?\d{1,2})?", low) or low == "lam":
                tokens.append(("sym", low))
            elif re.fullmatch(r"[A-Za-z]+", low):  # xy -> x*y
                for ch in low:
                    tokens.append(("sym", ch))
            else:
                raise MathParseError(f"I do not recognise '{ident}'.")
        else:
            tokens.append(("op", "**" if op == "^" else op))
    # implicit multiplication
    out: list[tuple[str, str]] = []
    for tok in tokens:
        if out:
            pk, pt = out[-1]
            left_val = pk in ("num", "sym", "const") or (pk == "op" and pt == ")")
            right_val = tok[0] in ("num", "sym", "const", "func") or (tok[0] == "op" and tok[1] == "(")
            if left_val and right_val:
                out.append(("op", "*"))
        out.append(tok)
    symbols: set[str] = set()
    code: list[str] = []
    for kind, t in out:
        if kind == "num":
            code.append(f"Rational('{t}')" if "." in t else f"Integer({t})")
        elif kind == "sym":
            symbols.add(t)
            code.append(f"Symbol('{t}')")
        elif kind == "const":
            code.append(t)
        elif kind == "func":
            code.append(f"F_{t}")
        else:
            code.append(t)
    return " ".join(code), symbols


_NAMESPACE = {"Integer": sp.Integer, "Rational": sp.Rational, "Symbol": sp.Symbol,
              **{f"F_{k}": v for k, v in FUNCTIONS.items()}, **CONSTANTS}


def parse_expression(text: str) -> sp.Expr:
    """Parse a student expression such as '2x^2 - 3/4*x + 1' into an exact SymPy expression."""
    code, _ = _to_code(text)
    try:
        value = eval(code, {"__builtins__": {}}, dict(_NAMESPACE))  # noqa: S307 - whitelisted tokens only
    except ZeroDivisionError as exc:
        raise MathParseError("Division by zero in your answer.") from exc
    except Exception as exc:  # syntax errors etc.
        raise MathParseError("I could not understand the structure of your answer (check brackets and operators).") from exc
    if not isinstance(value, sp.Basic):
        value = sp.sympify(value)
    return value


def parse_number(text: str) -> ParsedNumber:
    value = parse_expression(text)
    if value.free_symbols:
        raise MathParseError("A number is expected here, but your answer contains variables.")
    decimals = None
    m = re.fullmatch(r"\s*[-+]?\s*\d*\.(\d+)\s*", _normalise(text))
    if m:
        decimals = len(m.group(1))
    return ParsedNumber(value=value, decimals=decimals)


# --- comparison --------------------------------------------------------------------------

def _numeric_equal(a: sp.Expr, b: sp.Expr, tol: float = 1e-9) -> bool:
    try:
        return abs(complex(sp.N(a - b, 30))) <= tol
    except (TypeError, ValueError):
        return False


def numbers_equal(student: ParsedNumber, expected: sp.Expr, tol: float = 1e-6) -> bool:
    """Exact comparison first. Decimals typed with >= 3 digits may be rounded to that many digits;
    otherwise only a tiny relative tolerance applies."""
    if sp.simplify(student.value - expected) == 0:
        return True
    if student.decimals is not None and student.decimals >= 3:
        allowance = max(tol, 0.5 * 10 ** (-student.decimals) + 1e-12)
    else:
        allowance = tol * max(1.0, abs(float(sp.N(expected)))) if expected.is_real else tol
    return _numeric_equal(student.value, expected, allowance)


def expressions_equal(a: sp.Expr, b: sp.Expr) -> bool:
    """True if a and b are the same function: symbolic simplification, then numeric sampling."""
    diff = sp.expand(a - b)
    if diff == 0:
        return True
    try:
        if sp.simplify(diff) == 0:
            return True
    except Exception:  # simplification can fail on exotic input; fall through to sampling
        pass
    syms = sorted(a.free_symbols | b.free_symbols, key=str)
    if not syms:
        return _numeric_equal(a, b)
    rng = random.Random(20240601)
    checked = 0
    for _ in range(12):
        subs = {s: sp.Rational(rng.randint(-17, 17), rng.randint(1, 6)) + sp.Rational(1, 7) for s in syms}
        try:
            va, vb = complex(sp.N(a.subs(subs), 25)), complex(sp.N(b.subs(subs), 25))
        except (TypeError, ValueError, ZeroDivisionError):
            continue
        if any(x != x or abs(x) == float("inf") for x in (va, vb)):
            continue
        checked += 1
        if abs(va - vb) > 1e-8 * max(1.0, abs(va), abs(vb)):
            return False
    return checked >= 4


# --- matrices and lists -------------------------------------------------------------------

def _split_entries(row: str) -> list[str]:
    row = row.strip().strip("()").strip()
    if not row:
        return []
    parts = re.split(r"\s*,\s*", row) if "," in row else row.split()
    return [p for p in parts if p != ""]


def parse_matrix(value: str | list, allow_symbols: bool = False) -> sp.Matrix:
    """Accept '1 2\\n3 4', '1,2;3,4', '[[1,2],[3,4]]', '(1,2,3)' or a list of lists of strings."""
    if isinstance(value, list):
        rows = [[str(c) for c in (r if isinstance(r, list) else [r])] for r in value]
    else:
        text = _normalise(str(value))
        inner = re.findall(r"\[([^\[\]]*)\]", text)
        if inner and "[" in text and text.count("[") > 1:
            raw_rows = inner
        elif ";" in text:
            raw_rows = [r for r in text.strip("[]").split(";") if r.strip()]
        elif "\n" in text.strip():
            raw_rows = [r for r in text.strip().splitlines() if r.strip()]
        else:
            raw_rows = [text.strip().strip("[]")]
        rows = [_split_entries(r) for r in raw_rows]
    rows = [r for r in rows if r]
    if not rows:
        raise MathParseError("The matrix is empty.")
    width = len(rows[0])
    if any(len(r) != width for r in rows):
        raise MathParseError("All rows of the matrix must have the same number of entries.")
    if width * len(rows) > MAX_MATRIX_ENTRIES:
        raise MathParseError("The matrix is too large.")
    entries = []
    for r in rows:
        line = []
        for c in r:
            e = parse_expression(c)
            if e.free_symbols and not allow_symbols:
                raise MathParseError("Matrix entries must be numbers.")
            line.append(e)
        entries.append(line)
    return sp.Matrix(entries)


def matrices_equal(a: sp.Matrix, b: sp.Matrix, mode: str = "exact") -> tuple[bool, str]:
    """Return (equal, reason). mode 'exact' compares dimensions and entries, 'proportional' accepts
    non-zero scalar multiples (for eigenvectors)."""
    if mode == "proportional":
        va, vb = list(a), list(b)
        if len(va) != len(vb):
            return False, f"Expected {len(vb)} components, got {len(va)}."
        if all(x == 0 for x in va):
            return False, "The zero vector is never an eigenvector."
        stacked = sp.Matrix([va, vb])
        return (stacked.rank() == 1 and any(x != 0 for x in vb)), "The vector is not a scalar multiple of the expected one."
    if a.shape != b.shape:
        return False, f"Dimension mismatch: expected {b.rows}×{b.cols}, got {a.rows}×{a.cols}."
    for i in range(a.rows):
        for j in range(a.cols):
            if not expressions_equal(a[i, j], b[i, j]):
                return False, f"Entry ({i + 1},{j + 1}) is not correct."
    return True, ""


def parse_number_list(text: str | list) -> list[sp.Expr]:
    if isinstance(text, list):
        items = [str(t) for t in text]
    else:
        cleaned = _normalise(str(text)).strip().strip("{}[]()")
        items = [i for i in re.split(r"[,;]|\s{2,}|\n", cleaned) if i.strip()]
        if len(items) == 1 and " " in items[0].strip() and not re.search(r"[-+*/^]\s", items[0]):
            items = items[0].split()
    values = []
    for it in items:
        it = re.sub(r"^\s*[A-Za-z_]\w*(_\d+)?\s*=\s*", "", it)
        n = parse_number(it).value
        values.append(n)
    if not values:
        raise MathParseError("Please list at least one value.")
    return values


def multisets_equal(a: list[sp.Expr], b: list[sp.Expr]) -> bool:
    if len(a) != len(b):
        return False
    remaining = list(b)
    for x in a:
        for i, y in enumerate(remaining):
            if sp.simplify(x - y) == 0:
                remaining.pop(i)
                break
        else:
            return False
    return True


def sets_equal(a: list[sp.Expr], b: list[sp.Expr]) -> bool:
    """Compare as sets (repeated values ignored)."""
    def uniq(xs):
        out: list[sp.Expr] = []
        for x in xs:
            if not any(sp.simplify(x - y) == 0 for y in out):
                out.append(x)
        return out
    return multisets_equal(uniq(a), uniq(b))


# --- formatting (used when generating questions) -----------------------------------------

def tex(value) -> str:
    """LaTeX for a sympy value with fractions as \\frac."""
    return sp.latex(sp.nsimplify(value) if isinstance(value, (int, float)) else value)


def tex_matrix(m: sp.Matrix) -> str:
    rows = [" & ".join(tex(m[i, j]) for j in range(m.cols)) for i in range(m.rows)]
    return r"\begin{pmatrix}" + r" \\ ".join(rows) + r"\end{pmatrix}"


def text_value(value) -> str:
    """Plain-text form of a number that parse_expression can read back (e.g. '3/2', 'sqrt(2)')."""
    s = str(sp.nsimplify(value) if isinstance(value, (int, float)) else value)
    return s.replace("**", "^")
