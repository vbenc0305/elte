"""Parametric exercise generators.

Every generator takes (rng, difficulty) and returns a fully specified question whose correct answer is
*computed with SymPy*, never typed in by hand. The same generator with a different seed yields a different
instance, and several generators exist per skill, so retakes are not just "same question, new numbers".

Registry: GENERATORS[skill_key] -> Generator(tags, difficulties, category, fn)
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable

import sympy as sp

from . import concept_bank
from . import mathcheck as mc
from .questions import make_question

LAM = sp.Symbol("lam")


@dataclass
class Generator:
    key: str
    tags: list[str]
    difficulties: tuple[str, ...]
    category: str
    fn: Callable[[random.Random, str], dict]


GENERATORS: dict[str, Generator] = {}


def register(key: str, tags: list[str], difficulties: tuple[str, ...], category: str = "computational"):
    def deco(fn):
        GENERATORS[key] = Generator(key, tags, difficulties, category, fn)
        return fn
    return deco


# --- helpers ----------------------------------------------------------------------------------

def T(x) -> str:
    return mc.tex(x)


def mtex(m: sp.Matrix) -> str:
    return mc.tex_matrix(m)


def vtex(v) -> str:
    return mc.tex_matrix(sp.Matrix(list(v)))


def mrows(m: sp.Matrix) -> list[list[str]]:
    return [[mc.text_value(m[i, j]) for j in range(m.cols)] for i in range(m.rows)]


def vlist(v) -> list[list[str]]:
    return [[mc.text_value(x)] for x in v]


def nz(rng: random.Random, lo: int, hi: int) -> int:
    v = 0
    while v == 0:
        v = rng.randint(lo, hi)
    return v


def rand_matrix(rng: random.Random, r: int, c: int, lo: int = -4, hi: int = 4) -> sp.Matrix:
    return sp.Matrix(r, c, lambda i, j: rng.randint(lo, hi))


def unimodular(rng: random.Random, n: int) -> sp.Matrix:
    """Integer matrix with det ±1 and small entries (so inverses stay integral)."""
    m = sp.eye(n)
    for _ in range(n + 2):
        i, j = rng.sample(range(n), 2)
        m[i, :] = m[i, :] + rng.choice([-2, -1, 1, 2]) * m[j, :]
    if rng.random() < 0.5:
        i, j = rng.sample(range(n), 2)
        m.row_swap(i, j)
    return m


def small(m: sp.Matrix, limit: int = 14) -> bool:
    return all(abs(x) <= limit for x in m)


def with_eigs(rng: random.Random, eigs: list[int]) -> tuple[sp.Matrix, sp.Matrix]:
    """Return (A, P) with A = P diag(eigs) P^-1, integer entries and eigenvector matrix P."""
    n = len(eigs)
    for _ in range(200):
        P = unimodular(rng, n)
        A = P * sp.diag(*eigs) * P.inv()
        if small(A) and small(P, 5):
            return A, P
    P = sp.eye(n)
    return sp.diag(*eigs), P


def distinct(rng: random.Random, n: int, lo: int = -4, hi: int = 5) -> list[int]:
    return rng.sample(range(lo, hi + 1), n)


def mc_question(rng, prompt, correct, wrong, *, explanation, hints, skill, difficulty, category="conceptual", meta=None):
    options = [correct] + [w for w in wrong if w != correct]
    rng.shuffle(options)
    return make_question(type="multiple_choice", prompt=prompt, choices=options, answer={"index": options.index(correct)},
                         explanation=explanation, hints=hints, skill=skill, difficulty=difficulty,
                         category=category, meta=meta or {})


def tf_question(prompt, value, *, explanation, hints, skill, difficulty, category="conceptual"):
    return make_question(type="true_false", prompt=prompt, answer={"value": bool(value)}, explanation=explanation,
                         hints=hints, skill=skill, difficulty=difficulty, category=category, meta={"justify": True})


def num_question(prompt, value, *, explanation, hints, skill, difficulty, category="computational"):
    return make_question(type="numeric", prompt=prompt, answer={"value": mc.text_value(value)}, explanation=explanation,
                         hints=hints, skill=skill, difficulty=difficulty, category=category)


def mat_question(prompt, m, *, explanation, hints, skill, difficulty, vector=False, mode="exact"):
    return make_question(type="vector" if vector else "matrix", prompt=prompt,
                         answer={"matrix": vlist(m) if vector else mrows(m), "mode": mode},
                         explanation=explanation, hints=hints, skill=skill, difficulty=difficulty)


def list_question(prompt, values, *, explanation, hints, skill, difficulty, multiset=True):
    return make_question(type="number_list", prompt=prompt, answer={"values": [mc.text_value(v) for v in values],
                                                                   "multiset": multiset},
                         explanation=explanation, hints=hints, skill=skill, difficulty=difficulty)


# =================================================================================================
# Determinants
# =================================================================================================

@register("det.2x2", ["det"], ("beginner",))
def det_2x2(rng, difficulty):
    A = rand_matrix(rng, 2, 2, -6, 6)
    d = A.det()
    return num_question(
        f"Compute the determinant of $$A={mtex(A)}.$$", d, skill="det.2x2", difficulty=difficulty,
        hints=["For a $2\\times2$ matrix $\\begin{pmatrix}a&b\\\\c&d\\end{pmatrix}$ the determinant is $ad-bc$.",
               f"Here $a={A[0,0]},\\ b={A[0,1]},\\ c={A[1,0]},\\ d={A[1,1]}$."],
        explanation=f"$\\det A = {A[0,0]}\\cdot{A[1,1]} - {A[0,1]}\\cdot{A[1,0]} = {d}$.")


@register("det.3x3", ["det"], ("intermediate",))
def det_3x3(rng, difficulty):
    A = rand_matrix(rng, 3, 3, -3, 4)
    d = A.det()
    r1 = A.row(0)
    minors = [A.minor_submatrix(0, j).det() for j in range(3)]
    return num_question(
        f"Compute $\\det A$ for $$A={mtex(A)}.$$", d, skill="det.3x3", difficulty=difficulty,
        hints=["Expand along the first row (cofactor expansion) with signs $+,-,+$.",
               "Alternatively use row operations to create zeros before expanding."],
        explanation=(f"Cofactor expansion along row 1: $\\det A={r1[0]}\\cdot({minors[0]})-({r1[1]})\\cdot({minors[1]})"
                     f"+({r1[2]})\\cdot({minors[2]})={d}$."))


@register("det.properties", ["det"], ("intermediate",), "conceptual")
def det_properties(rng, difficulty):
    n = rng.choice([2, 3, 4])
    d = nz(rng, -3, 4)
    k = rng.choice([2, 3, -1])
    variants = [
        (f"$A$ is an $n\\times n$ matrix with $n={n}$ and $\\det A={d}$. What is $\\det(A^T)$?", str(d), [str(-d), str(d * n), "0"],
         "The determinant is unchanged by transposition: $\\det A^T=\\det A$."),
        (f"$A$ is a $n\\times n$ matrix with $n={n}$ and $\\det A={d}$. What is $\\det({k}A)$?", str(k ** n * d),
         [str(k * d), str(d), str(k + d)], f"Each of the $n$ rows is multiplied by ${k}$, hence $\\det({k}A)={k}^{{{n}}}\\det A={k ** n * d}$."),
        (f"$A,B$ are $n\\times n$ matrices with $\\det A={d}$ and $\\det B=3$. What is $\\det(AB)$?", str(3 * d),
         [str(d + 3), str(d), str(3)], "The determinant is multiplicative: $\\det(AB)=\\det A\\cdot\\det B$."),
        (f"$A$ is an invertible matrix with $\\det A={d}$. What is $\\det(A^{{-1}})$?", str(sp.Rational(1, d)),
         [str(d), str(-d), "1"], "From $AA^{-1}=I$ we get $\\det A\\cdot\\det A^{-1}=1$."),
    ]
    prompt, correct, wrong, expl = rng.choice(variants)
    wrong = list(dict.fromkeys(w for w in wrong if w != correct))[:3]
    fmt = lambda s: f"${mc.tex(sp.Rational(s))}$"
    return mc_question(rng, prompt, fmt(correct), [fmt(w) for w in wrong], explanation=expl, skill="det.properties",
                       difficulty=difficulty, category="conceptual",
                       hints=["Recall the rules: transposition, product, scalar multiple and inverse."])


@register("det.param", ["det"], ("advanced",))
def det_param(rng, difficulty):
    r1, r2 = rng.sample(range(-4, 5), 2)
    k = sp.Symbol("k")
    a = rng.choice([1, -1])
    b = -r1 * r2 * a  # a*b = -r1*r2
    c = -(r1 + r2)
    A = sp.Matrix([[k, a], [b, k + c]])
    return list_question(
        f"For which values of $k$ is the matrix $$A={mc.tex_matrix(A)}$$ **not** invertible? Enter all values separated by commas.",
        sorted({r1, r2}), skill="det.param", difficulty=difficulty, multiset=False,
        hints=["A square matrix is invertible exactly when its determinant is non-zero.", "Compute $\\det A$ as a polynomial in $k$ and find its roots."],
        explanation=f"$\\det A=k(k+({c}))-({a})({b})={sp.latex(sp.expand(A.det()))}=(k-({r1}))(k-({r2}))$, so $A$ is singular for $k\\in\\{{{r1},{r2}\\}}$.")


@register("det.charpoly3", ["det", "eigen.char_poly"], ("advanced",))
def det_symbolic_3x3(rng, difficulty):
    A = rand_matrix(rng, 3, 3, -2, 3)
    p = sp.expand((A - LAM * sp.eye(3)).det())
    return make_question(
        type="expression", skill="det.charpoly3", difficulty=difficulty, category="computational",
        prompt=f"Compute $p(\\lambda)=\\det(A-\\lambda I)$ for $$A={mtex(A)}.$$ Write the polynomial in `lam`.",
        answer={"expr": mc.text_value(p)},
        hints=["Subtract $\\lambda$ from each diagonal entry, then expand the determinant.",
               "Check: the constant term of $p$ equals $\\det A$ and the coefficient of $\\lambda^2$ is $\\operatorname{tr}A$ (up to sign $-1$)."],
        explanation=f"$p(\\lambda)={sp.latex(p)}$. Sanity check: $p(0)=\\det A={A.det()}$.")


# =================================================================================================
# Inverses
# =================================================================================================

@register("inverse.2x2", ["inverse"], ("beginner",))
def inverse_2x2(rng, difficulty):
    while True:
        A = rand_matrix(rng, 2, 2, -4, 5)
        d = A.det()
        if d in (1, -1, 2, -2, 3, -3):
            break
    inv = A.inv()
    return mat_question(
        f"Find the inverse of $$A={mtex(A)}.$$ Enter fractions like `1/2` if needed.", inv, skill="inverse.2x2",
        difficulty=difficulty,
        hints=["For $\\begin{pmatrix}a&b\\\\c&d\\end{pmatrix}$ the inverse is $\\frac1{ad-bc}\\begin{pmatrix}d&-b\\\\-c&a\\end{pmatrix}$.",
               f"First compute $\\det A={d}$."],
        explanation=f"$\\det A={d}$, so $A^{{-1}}=\\frac{{1}}{{{d}}}{mtex(sp.Matrix([[A[1,1], -A[0,1]], [-A[1,0], A[0,0]]]))}={mtex(inv)}$.")


@register("inverse.invertible_tf", ["inverse", "det"], ("beginner",), "conceptual")
def inverse_tf(rng, difficulty):
    singular = rng.random() < 0.5
    if singular:
        a, b = rng.randint(1, 4), rng.randint(1, 4)
        k = rng.choice([2, 3, -1, -2])
        A = sp.Matrix([[a, b], [k * a, k * b]])
    else:
        while True:
            A = rand_matrix(rng, 2, 2, -4, 5)
            if A.det() != 0:
                break
    return tf_question(
        f"The matrix $$A={mtex(A)}$$ is invertible.", not singular, skill="inverse.invertible_tf", difficulty=difficulty,
        hints=["A square matrix is invertible if and only if its determinant is non-zero."],
        explanation=f"$\\det A={A.det()}$, so $A$ is {'not ' if singular else ''}invertible.")


@register("inverse.3x3", ["inverse"], ("advanced",))
def inverse_3x3(rng, difficulty):
    while True:
        A = unimodular(rng, 3)
        if small(A, 4) and small(A.inv(), 9) and A != sp.eye(3):
            break
    inv = A.inv()
    return mat_question(
        f"Compute $A^{{-1}}$ for $$A={mtex(A)}.$$", inv, skill="inverse.3x3", difficulty=difficulty,
        hints=["Row reduce the augmented matrix $(A\\mid I)$ until the left block is $I$.",
               f"Here $\\det A={A.det()}$, so the inverse has integer entries."],
        explanation=f"Gauss–Jordan elimination on $(A\\mid I)$ gives $A^{{-1}}={mtex(inv)}$. Verify with $AA^{{-1}}=I$.")


@register("inverse.solve", ["inverse"], ("intermediate",))
def inverse_solve(rng, difficulty):
    while True:
        A = unimodular(rng, 2)
        if A != sp.eye(2) and small(A, 5):
            break
    x = sp.Matrix([nz(rng, -3, 3), rng.randint(-3, 3)])
    b = A * x
    inv = A.inv()
    return mat_question(
        f"It is known that $$A^{{-1}}={mtex(inv)}.$$ Use this to solve $Ax=b$ for $$b={vtex(b)}.$$ Enter $x$ as a column vector.",
        x, vector=True, skill="inverse.solve", difficulty=difficulty,
        hints=["If $A$ is invertible, $Ax=b$ has the unique solution $x=A^{-1}b$.", "Multiply $A^{-1}$ by $b$."],
        explanation=f"$x=A^{{-1}}b={mtex(inv)}{vtex(b)}={vtex(x)}$.")


@register("inverse.param", ["inverse", "det"], ("advanced",))
def inverse_param(rng, difficulty):
    s, u, v = rng.choice([1, 2, 3]), rng.randint(1, 2), rng.randint(1, 3)
    a, b = s * u * u, s * v * v
    k = sp.Symbol("k")
    A = sp.Matrix([[a, k], [k, b]])
    root = sp.sqrt(a * b)
    return list_question(
        f"For which real $k$ is $$A={mc.tex_matrix(A)}$$ not invertible? List all such values.", [root, -root],
        skill="inverse.param", difficulty=difficulty, multiset=False,
        hints=["Singular $\\iff\\det A=0$.", "Solve $ab-k^2=0$ for $k$."],
        explanation=f"$\\det A={a}\\cdot{b}-k^2=0\\Rightarrow k=\\pm{T(root)}$.")


# =================================================================================================
# Rank and nullity
# =================================================================================================

def _dependent_rows(rng, rows, cols, rank):
    base = [sp.Matrix([[rng.randint(-3, 3) for _ in range(cols)]]) for _ in range(rank)]
    out = list(base)
    while len(out) < rows:
        coeffs = [rng.randint(-2, 2) for _ in range(rank)]
        out.append(sum((c * b for c, b in zip(coeffs, base)), sp.zeros(1, cols)))
    rng.shuffle(out)
    return sp.Matrix.vstack(*out)


@register("rank.compute", ["rank"], ("beginner", "intermediate"))
def rank_compute(rng, difficulty):
    rows, cols = (3, 3) if difficulty == "beginner" else (3, 4)
    for _ in range(100):
        r = rng.choice([1, 2, 2, 3]) if difficulty == "intermediate" else rng.choice([2, 2, 3])
        A = _dependent_rows(rng, rows, cols, min(r, cols))
        if A.rank() == r:
            break
    return num_question(
        f"Determine the rank of $$A={mtex(A)}.$$", A.rank(), skill="rank.compute", difficulty=difficulty,
        hints=["Row reduce $A$ to echelon form; the rank is the number of non-zero rows (pivots).",
               "Look for a row that is a linear combination of the others."],
        explanation=f"Row reduction gives echelon form {mtex(A.rref()[0])} (reduced), which has {A.rank()} pivot(s), so $\\operatorname{{rank}}A={A.rank()}$.")


@register("rank.nullity", ["rank", "linmap"], ("intermediate",))
def rank_nullity(rng, difficulty):
    A = _dependent_rows(rng, 3, 4, rng.choice([1, 2, 3]))
    nullity = A.cols - A.rank()
    return num_question(
        f"Let $A={mtex(A)}$. What is $\\dim\\ker A$ (the nullity of $A$)?", nullity, skill="rank.nullity", difficulty=difficulty,
        hints=["Use the rank–nullity theorem: $\\operatorname{rank}A+\\dim\\ker A=n$ (number of columns).", "Find the rank by row reduction first."],
        explanation=f"$\\operatorname{{rank}}A={A.rank()}$ and $A$ has $4$ columns, hence $\\dim\\ker A=4-{A.rank()}={nullity}$.")


@register("rank.bounds", ["rank"], ("beginner",), "conceptual")
def rank_bounds(rng, difficulty):
    m, n = rng.choice([(3, 5), (4, 2), (2, 6), (5, 3)])
    r = min(m, n) + rng.choice([1, 2])
    return tf_question(
        f"A ${m}\\times {n}$ matrix can have rank ${r}$.", False, skill="rank.bounds", difficulty=difficulty,
        hints=["The rank is the number of independent columns and also of independent rows."],
        explanation=f"$\\operatorname{{rank}}\\le\\min(m,n)=\\min({m},{n})={min(m, n)}<{r}$.")


# =================================================================================================
# Linear independence, linear combinations, spans
# =================================================================================================

@register("indep.three_vectors", ["indep"], ("intermediate",))
def indep_three(rng, difficulty):
    dependent = rng.random() < 0.5
    v1 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
    v2 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
    while v1.is_zero_matrix or sp.Matrix.hstack(v1, v2).rank() < 2:
        v1 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
        v2 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
    if dependent:
        a, b = nz(rng, -2, 2), nz(rng, -2, 2)
        v3 = a * v1 + b * v2
    else:
        v3 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
        while sp.Matrix.hstack(v1, v2, v3).det() == 0:
            v3 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
    M = sp.Matrix.hstack(v1, v2, v3)
    d = M.det()
    return tf_question(
        f"The vectors $${vtex(v1)},\\quad {vtex(v2)},\\quad {vtex(v3)}$$ are linearly independent in $\\mathbb R^3$.",
        d != 0, skill="indep.three_vectors", difficulty=difficulty,
        hints=["Put the vectors as columns of a $3\\times3$ matrix.", "They are independent exactly when this matrix has non-zero determinant (rank 3)."],
        explanation=f"The matrix with these columns has $\\det={d}$, hence the vectors are {'independent' if d != 0 else 'dependent'}.")


@register("indep.param", ["indep"], ("advanced",))
def indep_param(rng, difficulty):
    k = sp.Symbol("k")
    for _ in range(100):
        v1 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
        v2 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
        v3 = sp.Matrix([rng.randint(-2, 3), rng.randint(-2, 3), k])
        d = sp.expand(sp.Matrix.hstack(v1, v2, v3).det())
        sol = sp.solve(d, k)
        if len(sol) == 1 and d.coeff(k, 1) != 0:
            break
    val = sol[0]
    return num_question(
        f"For which value of $k$ are the vectors $${vtex(v1)},\\quad {vtex(v2)},\\quad {vtex(v3)}$$ linearly **dependent**?",
        val, skill="indep.param", difficulty=difficulty,
        hints=["Three vectors in $\\mathbb R^3$ are dependent exactly when the determinant of the matrix of columns is $0$.", "The determinant is linear in $k$; solve $\\det=0$."],
        explanation=f"$\\det={sp.latex(d)}=0\\Rightarrow k={T(val)}$.")


@register("lincomb.compute", ["lincomb"], ("beginner",))
def lincomb_compute(rng, difficulty):
    n = rng.choice([2, 3])
    vs = [sp.Matrix([rng.randint(-3, 4) for _ in range(n)]) for _ in range(3)]
    cs = [nz(rng, -3, 3) for _ in range(3)]
    w = sum((c * v for c, v in zip(cs, vs)), sp.zeros(n, 1))
    expr = " + ".join(f"({c}){vtex(v)}" for c, v in zip(cs, vs))
    return mat_question(f"Compute the linear combination $${expr}.$$", w, vector=True, skill="lincomb.compute",
                        difficulty=difficulty, hints=["Scale each vector first, then add component by component."],
                        explanation=f"The result is ${vtex(w)}$.")


@register("lincomb.express", ["lincomb", "indep"], ("intermediate",))
def lincomb_express(rng, difficulty):
    while True:
        v1 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
        v2 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
        if sp.Matrix.hstack(v1, v2).rank() == 2:
            break
    a, b = nz(rng, -3, 3), nz(rng, -3, 3)
    w = a * v1 + b * v2
    return mat_question(
        f"Write $w={vtex(w)}$ as a linear combination $w=\\alpha v_1+\\beta v_2$ of $v_1={vtex(v1)}$ and $v_2={vtex(v2)}$. Enter $(\\alpha,\\beta)$ as a vector.",
        sp.Matrix([a, b]), vector=True, skill="lincomb.express", difficulty=difficulty,
        hints=["Compare components: this gives a linear system for $\\alpha$ and $\\beta$.", "Use two of the three equations, then check the third."],
        explanation=f"$\\alpha={a},\\ \\beta={b}$ since ${a}{vtex(v1)}+({b}){vtex(v2)}={vtex(w)}$.")


@register("span.dimension", ["span", "basis"], ("intermediate",))
def span_dimension(rng, difficulty):
    n = rng.choice([3, 4])
    r = rng.choice([2, 3])
    A = _dependent_rows(rng, 4, n, r)
    vecs = ", ".join(f"{vtex(A.row(i).T)}" for i in range(4))
    return num_question(
        f"What is the dimension of the subspace of $\\mathbb R^{n}$ spanned by the vectors $${vecs}?$$", A.rank(),
        skill="span.dimension", difficulty=difficulty,
        hints=["The dimension of a span equals the rank of the matrix whose rows (or columns) are the vectors.", "Row reduce."],
        explanation=f"Stacking the vectors as rows gives a matrix of rank {A.rank()}, so the span has dimension {A.rank()}.")


@register("span.membership", ["span", "lincomb"], ("intermediate",))
def span_membership(rng, difficulty):
    member = rng.random() < 0.5
    while True:
        v1 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
        v2 = sp.Matrix([rng.randint(-2, 3) for _ in range(3)])
        if sp.Matrix.hstack(v1, v2).rank() == 2:
            break
    a, b = nz(rng, -2, 2), nz(rng, -2, 2)
    w = a * v1 + b * v2
    if not member:
        w = w + sp.Matrix(v1.cross(v2))  # push w out of the plane along a normal vector
    ins = sp.Matrix.hstack(v1, v2, w).rank() == 2
    return tf_question(
        f"The vector $w={vtex(w)}$ lies in $\\operatorname{{span}}\\{{v_1,v_2\\}}$ where $v_1={vtex(v1)}$, $v_2={vtex(v2)}$.", ins,
        skill="span.membership", difficulty=difficulty, category="computational",
        hints=["$w$ is in the span iff $\\alpha v_1+\\beta v_2=w$ has a solution.", "Equivalently the rank of $(v_1\\ v_2\\ w)$ equals the rank of $(v_1\\ v_2)$, i.e. $2$."],
        explanation=f"$\\operatorname{{rank}}(v_1\\ v_2\\ w)={sp.Matrix.hstack(v1, v2, w).rank()}$ compared to $\\operatorname{{rank}}(v_1\\ v_2)=2$, so $w$ is {'' if ins else 'not '}in the span.")


@register("basis.dim_solution_space", ["basis", "span", "rank"], ("advanced",))
def dim_solution_space(rng, difficulty):
    A = _dependent_rows(rng, 3, 5, rng.choice([2, 3]))
    return num_question(
        f"What is the dimension of the solution space $\\{{x\\in\\mathbb R^5 : Ax=0\\}}$ for $$A={mtex(A)}\\ ?$$", 5 - A.rank(),
        skill="basis.dim_solution_space", difficulty=difficulty,
        hints=["The solution space of $Ax=0$ is the kernel of $A$.", "Count free variables: $n-\\operatorname{rank}A$."],
        explanation=f"$\\operatorname{{rank}}A={A.rank()}$, so $\\dim\\ker A=5-{A.rank()}={5 - A.rank()}$.")


# =================================================================================================
# Subspaces and vector spaces
# =================================================================================================

@register("subspace.which", ["subspace", "vspace"], ("beginner", "intermediate"), "conceptual")
def subspace_which(rng, difficulty):
    a, b, c = nz(rng, -3, 3), nz(rng, -3, 3), nz(rng, 1, 4)
    good = [f"$\\{{(x,y,z)\\in\\mathbb R^3 : x+{a}y-{b}z=0\\}}$".replace("+-", "-").replace("--", "+"),
            f"$\\{{(x,y,z)\\in\\mathbb R^3 : z={b}x\\}}$"]
    bad = [(f"$\\{{(x,y,z)\\in\\mathbb R^3 : x+y+z={c}\\}}$", "does not contain the zero vector"),
           ("$\\{(x,y,z)\\in\\mathbb R^3 : x\\ge 0\\}$", "is not closed under multiplication by negative scalars"),
           ("$\\{(x,y,z)\\in\\mathbb R^3 : xy=0\\}$", "is not closed under addition"),
           (f"$\\{{(x,y,z)\\in\\mathbb R^3 : z=x^2\\}}$", "is not closed under addition or scalar multiplication")]
    chosen_good = rng.choice(good)
    chosen_bad = rng.sample(bad, 3)
    why = "; ".join(f"{s} {r}" for s, r in chosen_bad)
    return mc_question(rng, "Which of the following is a subspace of $\\mathbb R^3$?", chosen_good, [s for s, _ in chosen_bad],
                       explanation=f"The correct set is a solution set of a homogeneous linear equation, so it contains $0$ and is closed under both operations. The others fail: {why}.",
                       hints=["Check the three conditions: contains $0$, closed under addition, closed under scalar multiplication.",
                              "Test the zero vector first: it eliminates some candidates immediately."],
                       skill="subspace.which", difficulty=difficulty)


@register("subspace.tf", ["subspace"], ("intermediate",), "conceptual")
def subspace_tf(rng, difficulty):
    a = nz(rng, -3, 3)
    options = [
        (f"$W=\\{{(x,y)\\in\\mathbb R^2: y={a}x\\}}$ is a subspace of $\\mathbb R^2$.", True, "A line through the origin: $0\\in W$, and $(x,{a}x)+(x',{a}x')$, $\\lambda(x,{a}x)$ stay in $W$."),
        (f"$W=\\{{(x,y)\\in\\mathbb R^2: y={a}x+1\\}}$ is a subspace of $\\mathbb R^2$.", False, "$(0,0)$ does not satisfy $y=" + f"{a}x+1$, so $0\\notin W$."),
        ("$W=\\{(x,y)\\in\\mathbb R^2: y\\ge x\\}$ is a subspace of $\\mathbb R^2$.", False, "$(0,1)\\in W$ but $-1\\cdot(0,1)=(0,-1)\\notin W$."),
        (f"$W=\\{{(x,y)\\in\\mathbb R^2: x^2=y^2\\}}$ is a subspace of $\\mathbb R^2$.", False, "$(1,1),(1,-1)\\in W$ but their sum $(2,0)\\notin W$."),
    ]
    prompt, val, why = rng.choice(options)
    return tf_question(prompt, val, skill="subspace.tf", difficulty=difficulty,
                       hints=["Test $0$, then try to find vectors in the set whose sum or multiple leaves it."], explanation=why)


# =================================================================================================
# Linear maps
# =================================================================================================

def _formula(A: sp.Matrix) -> str:
    xs = sp.symbols("x y z")[:A.cols]
    parts = [sp.latex(sp.expand(sum(A[i, j] * xs[j] for j in range(A.cols)))) for i in range(A.rows)]
    return "(" + ",\\ ".join(parts) + ")"


@register("linmap.is_linear", ["linmap"], ("beginner",), "conceptual")
def linmap_is_linear(rng, difficulty):
    a, b, c = nz(rng, -3, 3), nz(rng, -3, 3), nz(rng, 1, 4)
    options = [
        (f"$T:\\mathbb R^2\\to\\mathbb R^2$, $T(x,y)=({a}x+{b}y,\\ x-y)$ is linear.", True, "Both components are linear combinations of $x,y$, so $T(u+v)=T(u)+T(v)$ and $T(\\lambda u)=\\lambda T(u)$."),
        (f"$T:\\mathbb R^2\\to\\mathbb R^2$, $T(x,y)=(x+{c},\\ y)$ is linear.", False, f"$T(0,0)=({c},0)\\ne 0$; a linear map sends $0$ to $0$."),
        ("$T:\\mathbb R^2\\to\\mathbb R^2$, $T(x,y)=(xy,\\ y)$ is linear.", False, "$T(2(1,1))=T(2,2)=(4,2)$ but $2T(1,1)=(2,2)$."),
        ("$T:\\mathbb R^2\\to\\mathbb R$, $T(x,y)=|x|+y$ is linear.", False, "$T(-1,0)=1\\ne -T(1,0)=-1$: homogeneity fails for $\\lambda=-1$."),
    ]
    prompt, val, why = rng.choice(options)
    return tf_question(prompt, val, skill="linmap.is_linear", difficulty=difficulty,
                       hints=["Check additivity and homogeneity, or look for a quick contradiction such as $T(0)\\neq0$."], explanation=why)


@register("linmap.matrix", ["linmap", "basis.coordinates"], ("intermediate",))
def linmap_matrix(rng, difficulty):
    A = rand_matrix(rng, rng.choice([2, 3]), 3, -3, 4)
    return mat_question(
        f"The linear map $T:\\mathbb R^3\\to\\mathbb R^{A.rows}$ is given by $T(x,y,z)={_formula(A)}$. Find its matrix with respect to the standard bases.",
        A, skill="linmap.matrix", difficulty=difficulty,
        hints=["The columns of the matrix are the images $T(e_1),T(e_2),T(e_3)$ of the standard basis vectors.", "Read off the coefficients of $x$, $y$, $z$ in each component."],
        explanation=f"The coefficient of $x$, $y$, $z$ in each row gives ${mtex(A)}$.")


@register("linmap.image", ["linmap"], ("beginner",))
def linmap_image(rng, difficulty):
    A = rand_matrix(rng, 2, 2, -3, 4)
    v = sp.Matrix([nz(rng, -3, 3), nz(rng, -3, 3)])
    return mat_question(
        f"Let $T:\\mathbb R^2\\to\\mathbb R^2$ have matrix $A={mtex(A)}$. Compute $T(v)$ for $v={vtex(v)}$.", A * v, vector=True,
        skill="linmap.image", difficulty=difficulty, hints=["$T(v)=Av$: multiply the matrix by the column vector."],
        explanation=f"$Av={mtex(A)}{vtex(v)}={vtex(A * v)}$.")


@register("linmap.kernel_dim", ["linmap", "rank"], ("intermediate",))
def linmap_kernel_dim(rng, difficulty):
    A = _dependent_rows(rng, 3, 3, rng.choice([1, 2]))
    ask_im = rng.random() < 0.5
    val = A.rank() if ask_im else 3 - A.rank()
    what = "\\dim\\operatorname{im}T" if ask_im else "\\dim\\ker T"
    return num_question(
        f"Let $T:\\mathbb R^3\\to\\mathbb R^3$, $T(x)=Ax$ with $$A={mtex(A)}.$$ Find ${what}$.", val, skill="linmap.kernel_dim", difficulty=difficulty,
        hints=["$\\dim\\operatorname{im}T=\\operatorname{rank}A$.", "Rank–nullity: $\\dim\\ker T+\\dim\\operatorname{im}T=\\dim\\mathbb R^3=3$."],
        explanation=f"$\\operatorname{{rank}}A={A.rank()}$, so $\\dim\\operatorname{{im}}T={A.rank()}$ and $\\dim\\ker T={3 - A.rank()}$.")


@register("linmap.kernel_vector", ["linmap"], ("advanced",))
def linmap_kernel_vector(rng, difficulty):
    for _ in range(200):
        A = rand_matrix(rng, 2, 3, -3, 3)
        if A.rank() == 2:
            break
    ns = A.nullspace()[0]
    den = sp.ilcm(*[sp.fraction(x)[1] for x in ns])
    ns = ns * den
    return mat_question(
        f"The linear map $T:\\mathbb R^3\\to\\mathbb R^2$ has matrix $$A={mtex(A)}.$$ Give a non-zero vector in $\\ker T$ (any non-zero multiple of the kernel generator is accepted).",
        ns, vector=True, mode="proportional", skill="linmap.kernel_vector", difficulty=difficulty,
        hints=["Solve $Ax=0$; since the rank is $2$ there is exactly one free variable.", "Set the free variable to $1$ and solve for the others."],
        explanation=f"Solving $Ax=0$ gives $\\ker T=\\operatorname{{span}}\\{{{vtex(ns)}\\}}$.")


@register("linmap.composition", ["linmap"], ("advanced",))
def linmap_composition(rng, difficulty):
    A = rand_matrix(rng, 2, 3, -2, 3)  # T: R^3 -> R^2
    B = rand_matrix(rng, 2, 2, -2, 3)  # S: R^2 -> R^2
    return mat_question(
        f"$T:\\mathbb R^3\\to\\mathbb R^2$ has matrix $A={mtex(A)}$ and $S:\\mathbb R^2\\to\\mathbb R^2$ has matrix $B={mtex(B)}$. Find the matrix of $S\\circ T$.",
        B * A, skill="linmap.composition", difficulty=difficulty,
        hints=["Composition of linear maps corresponds to matrix multiplication, with the map applied *first* on the right.", "The matrix is $BA$ (not $AB$, which is not even defined here)."],
        explanation=f"$[S\\circ T]=BA={mtex(B * A)}$.")


@register("linmap.injective", ["linmap"], ("advanced",), "conceptual")
def linmap_injective(rng, difficulty):
    n, m = rng.sample(range(2, 6), 2)
    if n > m:
        return tf_question(f"Every linear map $T:\\mathbb R^{n}\\to\\mathbb R^{m}$ is injective.", False, skill="linmap.injective",
                           difficulty=difficulty, hints=["Use rank–nullity."],
                           explanation=f"$\\dim\\ker T\\ge {n}-{m}>0$, so the kernel is non-trivial and $T$ is not injective.")
    return tf_question(f"Some linear map $T:\\mathbb R^{n}\\to\\mathbb R^{m}$ is surjective.", False, skill="linmap.injective",
                       difficulty=difficulty, hints=["The image has dimension at most $n$."],
                       explanation=f"$\\dim\\operatorname{{im}}T\\le {n}<{m}$, so the image cannot be all of $\\mathbb R^{m}$.")


# =================================================================================================
# Bases and coordinates
# =================================================================================================

def _basis_matrix(rng, n):
    while True:
        P = unimodular(rng, n)
        if P != sp.eye(n) and small(P, 4):
            return P


@register("basis.coordinates", ["basis.coordinates", "basis"], ("intermediate",))
def basis_coordinates(rng, difficulty):
    n = rng.choice([2, 3])
    P = _basis_matrix(rng, n)
    c = sp.Matrix([nz(rng, -3, 3) for _ in range(n)])
    v = P * c
    bs = ",\\ ".join(vtex(P[:, j]) for j in range(n))
    return mat_question(
        f"$\\mathcal B=\\left({bs}\\right)$ is a basis of $\\mathbb R^{n}$. Find the coordinate vector $[v]_{{\\mathcal B}}$ of $v={vtex(v)}$.",
        c, vector=True, skill="basis.coordinates", difficulty=difficulty,
        hints=["Solve $c_1b_1+\\dots+c_nb_n=v$.", "Equivalently $[v]_{\\mathcal B}=P^{-1}v$ where the columns of $P$ are the basis vectors."],
        explanation=f"$[v]_{{\\mathcal B}}={vtex(c)}$ because ${'+'.join(f'({c[j]})' + vtex(P[:, j]) for j in range(n))}={vtex(v)}$.")


@register("basis.from_coordinates", ["basis.coordinates", "basis"], ("beginner",))
def basis_from_coordinates(rng, difficulty):
    n = 2
    P = _basis_matrix(rng, n)
    c = sp.Matrix([nz(rng, -3, 3) for _ in range(n)])
    bs = ",\\ ".join(vtex(P[:, j]) for j in range(n))
    return mat_question(
        f"$\\mathcal B=\\left({bs}\\right)$ is a basis of $\\mathbb R^{2}$ and $[v]_{{\\mathcal B}}={vtex(c)}$. Find $v$ in standard coordinates.",
        P * c, vector=True, skill="basis.from_coordinates", difficulty=difficulty,
        hints=["Coordinates are the coefficients: $v=c_1b_1+c_2b_2$."], explanation=f"$v={c[0]}b_1+({c[1]})b_2={vtex(P * c)}$.")


@register("basis.change_matrix", ["basis.coordinates"], ("advanced",))
def basis_change_matrix(rng, difficulty):
    P = _basis_matrix(rng, 2)
    bs = ",\\ ".join(vtex(P[:, j]) for j in range(2))
    return mat_question(
        f"For the basis $\\mathcal B=\\left({bs}\\right)$ of $\\mathbb R^2$ find the matrix $Q$ with $[v]_{{\\mathcal B}}=Qv$ for every $v\\in\\mathbb R^2$ (standard coordinates).",
        P.inv(), skill="basis.change_matrix", difficulty=difficulty,
        hints=["The matrix $P$ with the basis vectors as columns satisfies $v=P[v]_{\\mathcal B}$.", "So $Q=P^{-1}$."],
        explanation=f"$P={mtex(P)}$ and $Q=P^{{-1}}={mtex(P.inv())}$.")


# =================================================================================================
# Eigenvalues and eigenvectors
# =================================================================================================

def with_matrix(rng, J: sp.Matrix):
    n = J.rows
    for _ in range(300):
        P = unimodular(rng, n)
        A = P * J * P.inv()
        if small(A, 12) and small(P, 4):
            return A, P
    return J, sp.eye(n)


@register("eigen.charpoly2", ["eigen.char_poly"], ("beginner",))
def eigen_charpoly2(rng, difficulty):
    A = rand_matrix(rng, 2, 2, -4, 5)
    p = sp.expand((A - LAM * sp.eye(2)).det())
    return make_question(
        type="expression", skill="eigen.charpoly2", difficulty=difficulty, category="computational",
        prompt=f"Compute the characteristic polynomial $p(\\lambda)=\\det(A-\\lambda I)$ of $$A={mtex(A)}.$$ Type it using `lam` for $\\lambda$.",
        answer={"expr": mc.text_value(p)},
        hints=["$A-\\lambda I$ subtracts $\\lambda$ from the diagonal entries.", "For $2\\times2$: $p(\\lambda)=\\lambda^2-\\operatorname{tr}(A)\\lambda+\\det A$."],
        explanation=f"$p(\\lambda)=({A[0,0]}-\\lambda)({A[1,1]}-\\lambda)-({A[0,1]})({A[1,0]})={sp.latex(p)}$.")


@register("eigen.charpoly_factored", ["eigen.char_poly", "eigen.eigenvalues"], ("intermediate",))
def eigen_charpoly_factored(rng, difficulty):
    eigs = distinct(rng, 2)
    A, _ = with_eigs(rng, eigs)
    p = sp.expand((A - LAM * sp.eye(2)).det())
    return make_question(
        type="expression", skill="eigen.charpoly_factored", difficulty=difficulty, category="computational",
        prompt=f"Find the characteristic polynomial of $$A={mtex(A)}$$ in factored form $(\\lambda-\\lambda_1)(\\lambda-\\lambda_2)$. Use `lam`.",
        answer={"expr": mc.text_value(sp.factor(p))},
        hints=["Compute $\\det(A-\\lambda I)=\\lambda^2-\\operatorname{tr}(A)\\lambda+\\det A$.", "Find its integer roots."],
        explanation=f"$p(\\lambda)={sp.latex(p)}={sp.latex(sp.factor(p))}$.")


@register("eigen.eigenvalues_2x2", ["eigen.eigenvalues"], ("beginner",))
def eigen_eigenvalues_2x2(rng, difficulty):
    eigs = distinct(rng, 2)
    A, _ = with_eigs(rng, eigs)
    return list_question(
        f"Find all eigenvalues of $$A={mtex(A)}.$$ Separate them by commas.", eigs, skill="eigen.eigenvalues_2x2", difficulty=difficulty,
        hints=["Solve $\\det(A-\\lambda I)=0$.", f"For $2\\times2$ matrices: $\\lambda^2-\\operatorname{{tr}}(A)\\lambda+\\det A=0$; here $\\operatorname{{tr}}A={A.trace()}$, $\\det A={A.det()}$."],
        explanation=f"$\\lambda^2-({A.trace()})\\lambda+({A.det()})=0$ has roots ${eigs[0]}$ and ${eigs[1]}$.")


@register("eigen.eigenvalues_triangular", ["eigen.eigenvalues"], ("beginner",))
def eigen_eigenvalues_triangular(rng, difficulty):
    d = [rng.randint(-3, 4) for _ in range(3)]
    A = sp.Matrix(3, 3, lambda i, j: d[i] if i == j else (rng.randint(-3, 4) if j > i else 0))
    if rng.random() < 0.5:
        A = A.T
    return list_question(
        f"Find all eigenvalues of $$A={mtex(A)}$$ listed with their algebraic multiplicity (repeat a value if it occurs more than once).", d,
        skill="eigen.eigenvalues_triangular", difficulty=difficulty,
        hints=["For a triangular matrix, $\\det(A-\\lambda I)$ is the product of the diagonal entries $a_{ii}-\\lambda$."],
        explanation=f"The matrix is triangular, so the eigenvalues are the diagonal entries: {', '.join(str(x) for x in d)}.")


@register("eigen.eigenvalues_3x3", ["eigen.eigenvalues"], ("advanced",))
def eigen_eigenvalues_3x3(rng, difficulty):
    eigs = distinct(rng, 3, -3, 4)
    A, _ = with_eigs(rng, eigs)
    return list_question(
        f"Find all eigenvalues of $$A={mtex(A)}.$$", eigs, skill="eigen.eigenvalues_3x3", difficulty=difficulty,
        hints=["Use $\\operatorname{tr}A=\\lambda_1+\\lambda_2+\\lambda_3$ and $\\det A=\\lambda_1\\lambda_2\\lambda_3$ to test candidates.",
               "Compute $p(\\lambda)=\\det(A-\\lambda I)$ and look for integer roots dividing the constant term."],
        explanation=f"$\\operatorname{{tr}}A={A.trace()}$, $\\det A={A.det()}$ and $p(\\lambda)={sp.latex(sp.factor((A - LAM * sp.eye(3)).det()))}$.")


@register("eigen.trace_det", ["eigen.eigenvalues"], ("intermediate",))
def eigen_trace_det(rng, difficulty):
    eigs = [rng.randint(-3, 4) for _ in range(3)]
    ask_det = rng.random() < 0.5
    val = sp.prod(eigs) if ask_det else sum(eigs)
    what = "\\det A" if ask_det else "\\operatorname{tr}A"
    return num_question(
        f"A $3\\times3$ matrix $A$ has eigenvalues ${eigs[0]},{eigs[1]},{eigs[2]}$ (with algebraic multiplicity). What is ${what}$?",
        val, skill="eigen.trace_det", difficulty=difficulty, category="conceptual",
        hints=["The determinant is the product and the trace is the sum of the eigenvalues, counted with algebraic multiplicity."],
        explanation=f"{'Product' if ask_det else 'Sum'} of the eigenvalues $={val}$.")


@register("eigen.polynomial_transform", ["eigen.eigenvalues"], ("intermediate",))
def eigen_polynomial_transform(rng, difficulty):
    lam = rng.randint(-3, 4)
    a, b = nz(rng, -3, 3), nz(rng, -3, 3)
    val = lam ** 2 + a * lam + b
    return num_question(
        f"$v$ is an eigenvector of $A$ with eigenvalue $\\lambda={lam}$. Then $v$ is also an eigenvector of $B=A^2+({a})A+({b})I$. What is the corresponding eigenvalue of $B$?",
        val, skill="eigen.polynomial_transform", difficulty=difficulty, category="conceptual",
        hints=["Apply $B$ to $v$ and use $Av=\\lambda v$ repeatedly: $A^2v=\\lambda^2v$."],
        explanation=f"$Bv=(\\lambda^2+({a})\\lambda+({b}))v$, so the eigenvalue is ${lam}^2+({a})({lam})+({b})={val}$.")


@register("eigen.eigenvector", ["eigen.eigenvector"], ("intermediate",))
def eigen_eigenvector(rng, difficulty):
    n = 2 if rng.random() < 0.6 else 3
    eigs = distinct(rng, n, -3, 4)
    A, P = with_eigs(rng, eigs)
    i = rng.randrange(n)
    lam = eigs[i]
    return mat_question(
        f"$A={mtex(A)}$ has the eigenvalue $\\lambda={lam}$. Find an eigenvector for $\\lambda={lam}$ (any non-zero multiple is accepted).",
        P[:, i], vector=True, mode="proportional", skill="eigen.eigenvector", difficulty=difficulty,
        hints=[f"Solve $(A-{lam}I)v=0$.", "Row reduce $A-\\lambda I$; it must have a non-trivial kernel."],
        explanation=f"$A-{lam}I={mtex(A - lam * sp.eye(n))}$ has kernel spanned by ${vtex(P[:, i])}$.")


@register("eigen.is_eigenvector", ["eigen.eigenvector"], ("beginner",))
def eigen_is_eigenvector(rng, difficulty):
    eigs = distinct(rng, 2, -3, 4)
    A, P = with_eigs(rng, eigs)
    good = rng.random() < 0.5
    v = P[:, 0] * rng.choice([1, 2, -1]) if good else P[:, 0] + P[:, 1]
    Av = A * v
    return tf_question(
        f"$v={vtex(v)}$ is an eigenvector of $A={mtex(A)}$.", good, skill="eigen.is_eigenvector", difficulty=difficulty, category="computational",
        hints=["Compute $Av$ and check whether it is a scalar multiple of $v$ (and $v\\ne0$)."],
        explanation=f"$Av={vtex(Av)}$, which is {'a multiple of $v$' if good else 'not a multiple of $v$'}.")


@register("eigen.multiplicities", ["eigen.multiplicity"], ("advanced",))
def eigen_multiplicities(rng, difficulty):
    lam, mu = rng.sample(range(-3, 4), 2)
    defective = rng.random() < 0.5
    J = sp.Matrix([[lam, 1, 0], [0, lam, 0], [0, 0, mu]]) if defective else sp.diag(lam, lam, mu)
    A, _ = with_matrix(rng, J)
    geo = 3 - (A - lam * sp.eye(3)).rank()
    return mat_question(
        f"For $$A={mtex(A)}$$ the number $\\lambda={lam}$ is an eigenvalue. Give its algebraic and geometric multiplicity as the vector $(a,\\,g)$.",
        sp.Matrix([2, geo]), vector=True, skill="eigen.multiplicities", difficulty=difficulty,
        hints=["The algebraic multiplicity is the multiplicity of $\\lambda$ as a root of $\\det(A-\\lambda I)$.",
               f"The geometric multiplicity is $\\dim\\ker(A-{lam}I)=3-\\operatorname{{rank}}(A-{lam}I)$."],
        explanation=f"$p(\\lambda)=-(\\lambda-{lam})^2(\\lambda-{mu})$ gives $a=2$. $\\operatorname{{rank}}(A-{lam}I)={(A - lam * sp.eye(3)).rank()}$, so $g={geo}$.")


@register("eigen.diagonalizable_tf", ["eigen.diagonalizable"], ("intermediate",))
def eigen_diagonalizable_tf(rng, difficulty):
    kind = rng.choice(["distinct", "defective", "scalar_repeat"])
    if kind == "distinct":
        A, _ = with_eigs(rng, distinct(rng, 3, -3, 4))
        diag, why = True, "It has three distinct eigenvalues, hence three independent eigenvectors."
    elif kind == "defective":
        lam, mu = rng.sample(range(-3, 4), 2)
        A, _ = with_matrix(rng, sp.Matrix([[lam, 1, 0], [0, lam, 0], [0, 0, mu]]))
        diag, why = False, f"$\\lambda={lam}$ has algebraic multiplicity $2$ but $\\operatorname{{rank}}(A-{lam}I)=2$, so geometric multiplicity $1<2$."
    else:
        lam, mu = rng.sample(range(-3, 4), 2)
        A, _ = with_matrix(rng, sp.diag(lam, lam, mu))
        diag, why = True, f"$\\lambda={lam}$ has algebraic and geometric multiplicity $2$, and $\\mu={mu}$ has $1$: the eigenspaces add up to dimension $3$."
    return tf_question(f"The matrix $$A={mtex(A)}$$ is diagonalizable over $\\mathbb R$.", diag, skill="eigen.diagonalizable_tf",
                       difficulty=difficulty, category="computational",
                       hints=["Find the eigenvalues, then compare algebraic and geometric multiplicities."], explanation=why)


@register("eigen.diagonal_form", ["eigen.diagonalizable"], ("advanced",))
def eigen_diagonal_form(rng, difficulty):
    eigs = distinct(rng, 2, -3, 4)
    A, P = with_eigs(rng, eigs)
    D = sp.diag(*eigs)
    return mat_question(
        f"The columns of $P={mtex(P)}$ are eigenvectors of $A={mtex(A)}$. Compute $D=P^{{-1}}AP$.", D, skill="eigen.diagonal_form",
        difficulty=difficulty, hints=["$D$ is diagonal; the $j$-th diagonal entry is the eigenvalue belonging to the $j$-th column of $P$.",
                                       "Compute $AP$ first: its $j$-th column is $\\lambda_j p_j$."],
        explanation=f"$AP=P D$ with $D={mtex(D)}$.")

# =================================================================================================
# Similarity of matrices
# =================================================================================================

@register("similar.invariant_value", ["similar"], ("beginner",))
def similar_invariant_value(rng, difficulty):
    A = rand_matrix(rng, 2, 2, -4, 5)
    what = rng.choice(["det", "trace", "rank"])
    val = {"det": A.det(), "trace": A.trace(), "rank": A.rank()}[what]
    tex_what = {"det": "\\det B", "trace": "\\operatorname{tr}B", "rank": "\\operatorname{rank}B"}[what]
    return num_question(
        f"The matrix $B$ is similar to $A={mtex(A)}$ (you are not given the matrix $S$ with $B=S^{{-1}}AS$). Find ${tex_what}$.",
        val, skill="similar.invariant_value", difficulty=difficulty, category="conceptual",
        hints=["Determinant, rank and trace are invariants of similarity: similar matrices have the same values.", "So compute the quantity for $A$."],
        explanation=f"Similar matrices have equal determinant, rank and trace, so ${tex_what}$ equals the same quantity of $A$, namely ${val}$.")


@register("similar.eigenvalues", ["similar", "eigen.eigenvalues"], ("beginner",))
def similar_eigenvalues(rng, difficulty):
    eigs = distinct(rng, 2)
    A, _ = with_eigs(rng, eigs)
    return list_question(
        f"The matrix $B$ is similar to $A={mtex(A)}$. Find all eigenvalues of $B$. Separate them by commas.", eigs,
        skill="similar.eigenvalues", difficulty=difficulty,
        hints=["Similar matrices have the same characteristic polynomial, hence the same eigenvalues.", "Find the eigenvalues of $A$."],
        explanation=f"$B$ and $A$ have the same characteristic polynomial $\\lambda^2-({A.trace()})\\lambda+({A.det()})$, whose roots are ${eigs[0]}$ and ${eigs[1]}$.")


@register("similar.conjugate", ["similar", "basis.coordinates"], ("intermediate",))
def similar_conjugate(rng, difficulty):
    for _ in range(100):
        A = rand_matrix(rng, 2, 2, -3, 4)
        S = _basis_matrix(rng, 2)
        B = S.inv() * A * S
        if small(B, 15) and B != A:
            break
    return mat_question(
        f"Let $A={mtex(A)}$ and $S={mtex(S)}$. Compute the similar matrix $B=S^{{-1}}AS$.", B,
        skill="similar.conjugate", difficulty=difficulty,
        hints=[f"First compute $S^{{-1}}={mtex(S.inv())}$.", "Multiply in the order $S^{-1}\\cdot A\\cdot S$; the order matters."],
        explanation=f"$S^{{-1}}={mtex(S.inv())}$, $AS={mtex(A * S)}$ and $S^{{-1}}AS={mtex(B)}$.")


@register("similar.tf", ["similar"], ("intermediate",), "conceptual")
def similar_tf(rng, difficulty):
    eigs = distinct(rng, 2, -3, 4)
    A, _ = with_eigs(rng, eigs)
    same = rng.random() < 0.5
    for _ in range(50):
        eigs2 = eigs if same else distinct(rng, 2, -3, 4)
        if same or set(eigs2) != set(eigs):
            B, _ = with_eigs(rng, eigs2)
            if B != A:
                break
    if same:
        why = (f"Both matrices have the distinct eigenvalues ${eigs[0]}$ and ${eigs[1]}$, so each is similar to $\\operatorname{{diag}}({eigs[0]},{eigs[1]})$; "
               "similarity is an equivalence relation, hence $A\\sim B$.")
    else:
        why = (f"$\\operatorname{{tr}}A={A.trace()}$, $\\det A={A.det()}$ but $\\operatorname{{tr}}B={B.trace()}$, $\\det B={B.det()}$. "
               "Similar matrices have equal trace and determinant, so $A\\not\\sim B$.")
    return tf_question(f"The matrices $A={mtex(A)}$ and $B={mtex(B)}$ are similar.", same, skill="similar.tf", difficulty=difficulty,
                       hints=["Compare invariants: trace, determinant, eigenvalues.", "If two $2\\times2$ matrices have the same distinct eigenvalues, both are similar to the same diagonal matrix."],
                       explanation=why)


@register("similar.power", ["similar", "eigen.diagonalizable"], ("advanced",))
def similar_power(rng, difficulty):
    l1, l2 = distinct(rng, 2, -2, 3)
    D = sp.diag(l1, l2)
    S = _basis_matrix(rng, 2)
    A = S * D * S.inv()
    k = rng.choice([3, 4])
    return mat_question(
        f"$D=S^{{-1}}AS$ with $D={mtex(D)}$ and $S={mtex(S)}$. Compute $A^{k}$.", A ** k,
        skill="similar.power", difficulty=difficulty,
        hints=["From $D=S^{-1}AS$ we get $A=SDS^{-1}$ and so $A^k=SD^kS^{-1}$.", "$D^k$ is the diagonal matrix of the $k$-th powers of the diagonal entries."],
        explanation=f"$A^{k}=SD^{k}S^{{-1}}={mtex(S)}{mtex(D ** k)}{mtex(S.inv())}={mtex(A ** k)}$.")




# =================================================================================================
# Inner product spaces: definition, norm and angle, containment/representation, Gram matrix
# =================================================================================================

_XS = sp.Symbol("x")
# integer vectors of R^3 with integer length (so cosines and norms stay rational)
_INT_NORM_VECS = [(1, 2, 2), (2, 3, 6), (1, 4, 8), (4, 4, 7), (0, 3, 4), (0, 0, 5), (2, -1, 2)]


def _ivec(rng, n=3, lo=-3, hi=4):
    return sp.Matrix([rng.randint(lo, hi) for _ in range(n)])


def _int_norm_vec(rng):
    base = list(rng.choice(_INT_NORM_VECS))
    rng.shuffle(base)
    return sp.Matrix([c * rng.choice([-1, 1]) for c in base])


def _indep_pair(rng, n=3, lo=-2, hi=3):
    while True:
        u1, u2 = _ivec(rng, n, lo, hi), _ivec(rng, n, lo, hi)
        if sp.Matrix.hstack(u1, u2).rank() == 2:
            return u1, u2


def _gram(us):
    return sp.Matrix(len(us), len(us), lambda i, j: us[j].dot(us[i]))


def _rhs(us, v):
    return sp.Matrix([v.dot(u) for u in us])


def _lin(a, b):
    """'2x-3y' style text for the vector a*x + b*y."""
    def c(k, s):
        return s if k == 1 else (f"-{s}" if k == -1 else f"{k}{s}")
    return f"{c(a, 'x')}{'+' if b > 0 else '-'}{c(abs(b), 'y')}"


# --- inner product axioms ---------------------------------------------------------------------

@register("inner.def.weighted", ["inner.def"], ("beginner",))
def inner_def_weighted(rng, difficulty):
    w = [rng.randint(1, 4) for _ in range(3)]
    x, y = _ivec(rng), _ivec(rng)
    val = sum(w[i] * x[i] * y[i] for i in range(3))
    form = " + ".join(f"{w[i] if w[i] != 1 else ''}x_{i + 1}y_{i + 1}" for i in range(3))
    parts = " + ".join(f"{w[i]}\\cdot({x[i]})({y[i]})" for i in range(3))
    return num_question(
        f"On $\\mathbb R^3$ let $\\langle x,y\\rangle={form}$ (a weighted inner product). Compute $\\langle x,y\\rangle$ for $x={vtex(x)}$ and $y={vtex(y)}$.",
        val, skill="inner.def.weighted", difficulty=difficulty,
        hints=["Multiply the coordinates pairwise and weight each product with its coefficient."],
        explanation=f"$\\langle x,y\\rangle={parts}={val}$.")


@register("inner.def.diagonal_tf", ["inner.def"], ("beginner",), "conceptual")
def inner_def_diagonal_tf(rng, difficulty):
    ok = rng.random() < 0.5
    while True:
        a, b = rng.randint(-3, 4), rng.randint(-3, 4)
        if (a > 0 and b > 0) == ok:
            break
    form = f"{a}x_1y_1+({b})x_2y_2"
    why = (f"The form is symmetric and bilinear. For $x=(x_1,x_2)$ we get $\\langle x,x\\rangle={a}x_1^2+({b})x_2^2$, which is positive for all $x\\ne0$ exactly when both coefficients are positive; here they are ${a}$ and ${b}$."
           if ok else
           f"For $x=(x_1,x_2)$ we get $\\langle x,x\\rangle={a}x_1^2+({b})x_2^2$. The coefficient ${a if a <= 0 else b}$ is not positive, so $\\langle e_{1 if a <= 0 else 2},e_{1 if a <= 0 else 2}\\rangle\\le0$ and positive definiteness fails.")
    return tf_question(f"$\\langle x,y\\rangle={form}$ is an inner product on $\\mathbb R^2$.", ok, skill="inner.def.diagonal_tf", difficulty=difficulty,
                       hints=["Symmetry and linearity are clear. Test positive definiteness on the vectors $e_1,e_2$."], explanation=why)


@register("inner.def.matrix_tf", ["inner.def"], ("intermediate",), "conceptual")
def inner_def_matrix_tf(rng, difficulty):
    ok = rng.random() < 0.5
    while True:
        a, b, c = rng.randint(1, 4), rng.randint(-3, 3), rng.randint(-1, 5)
        if (a * c - b * b > 0) == ok:
            break
    M = sp.Matrix([[a, b], [b, c]])
    why = (f"$M$ is symmetric with $a={a}>0$ and $\\det M={a * c - b * b}>0$, so it is positive definite and $y^TMx$ is an inner product."
           if ok else
           f"$M$ is symmetric but $\\det M={a * c - b * b}\\le0$ (with $a={a}>0$), so $M$ is not positive definite and positivity fails for some $x\\ne0$.")
    return tf_question(f"$\\langle x,y\\rangle=y^{{T}}Mx$ with $M={mtex(M)}$ is an inner product on $\\mathbb R^2$.", ok,
                       skill="inner.def.matrix_tf", difficulty=difficulty,
                       hints=["A symmetric $2\\times2$ matrix is positive definite iff $a>0$ and $\\det M>0$."], explanation=why)


@register("inner.def.frobenius", ["inner.def"], ("intermediate",))
def inner_def_frobenius(rng, difficulty):
    A, B = rand_matrix(rng, 2, 2, -3, 3), rand_matrix(rng, 2, 2, -3, 3)
    val = (B.T * A).trace()
    return num_question(
        f"On $M_{{2\\times2}}(\\mathbb R)$ the Frobenius inner product is $\\langle A,B\\rangle=\\operatorname{{tr}}(B^TA)$. Compute it for $A={mtex(A)}$, $B={mtex(B)}$.",
        val, skill="inner.def.frobenius", difficulty=difficulty,
        hints=["$\\operatorname{tr}(B^TA)=\\sum_{i,j}a_{ij}b_{ij}$: multiply entry by entry and add."],
        explanation=f"$B^TA={mtex(B.T * A)}$ with trace ${val}$.")


@register("inner.def.integral", ["inner.def"], ("intermediate", "advanced"))
def inner_def_integral(rng, difficulty):
    if difficulty == "intermediate":
        p = rng.randint(-3, 3) + rng.randint(1, 3) * _XS
        q = rng.randint(-3, 3) + rng.randint(1, 3) * _XS
    else:
        p = rng.randint(1, 3) * _XS ** 2 + rng.randint(-2, 2) * _XS + rng.randint(-2, 2)
        q = rng.randint(1, 3) * _XS + rng.randint(-2, 2)
    val = sp.integrate(sp.expand(p * q), (_XS, 0, 1))
    return num_question(
        f"On the polynomials let $\\langle p,q\\rangle=\\int_0^1p(x)q(x)\\,dx$. Compute $\\langle p,q\\rangle$ for $p={sp.latex(p)}$ and $q={sp.latex(q)}$.",
        val, skill="inner.def.integral", difficulty=difficulty,
        hints=["Multiply the polynomials, then integrate term by term: $\\int_0^1x^k\\,dx=\\frac1{k+1}$."],
        explanation=f"$pq={sp.latex(sp.expand(p * q))}$, and its integral over $[0,1]$ is ${T(val)}$.")


@register("inner.def.parameter", ["inner.def"], ("advanced",))
def inner_def_parameter(rng, difficulty):
    a, c = rng.randint(1, 5), rng.randint(1, 5)
    t = math.isqrt(a * c - 1)
    return num_question(
        f"For which largest integer $t$ is $\\langle x,y\\rangle={a}x_1y_1+t(x_1y_2+x_2y_1)+{c}x_2y_2$ an inner product on $\\mathbb R^2$?",
        t, skill="inner.def.parameter", difficulty=difficulty,
        hints=["Write the form as $y^TMx$ with $M=\\begin{pmatrix}a&t\\\\t&c\\end{pmatrix}$. Positive definite means $a>0$ and $\\det M>0$."],
        explanation=f"$M$ is positive definite iff ${a}\\cdot{c}-t^2>0$, i.e. $t^2<{a * c}$. The largest integer with this property is ${t}$.")


# --- norm, angle, orthogonality ---------------------------------------------------------------

@register("inner.angle.orthogonal_k", ["inner.angle"], ("beginner",))
def inner_angle_orthogonal_k(rng, difficulty):
    a, b, c, d = (rng.randint(-3, 3) for _ in range(4))
    e = rng.choice([1, -1, 2, -2])
    k = sp.Rational(-(a * c + b * d), e)
    x = f"\\begin{{pmatrix}}{a}\\\\{b}\\\\k\\end{{pmatrix}}"
    return num_question(
        f"In $\\mathbb R^3$ with the standard inner product, find $k$ such that $x={x}$ and $y={vtex(sp.Matrix([c, d, e]))}$ are orthogonal.",
        k, skill="inner.angle.orthogonal_k", difficulty=difficulty,
        hints=["Orthogonal means $\\langle x,y\\rangle=0$.", "Write $\\langle x,y\\rangle=0$ as a linear equation in $k$."],
        explanation=f"$\\langle x,y\\rangle={a * c}+({b * d})+{e}k=0$, so $k={T(k)}$.")


@register("inner.angle.cosine", ["inner.angle"], ("intermediate",))
def inner_angle_cosine(rng, difficulty):
    while True:
        x, y = _int_norm_vec(rng), _int_norm_vec(rng)
        nx, ny = sp.sqrt(x.dot(x)), sp.sqrt(y.dot(y))
        if abs(x.dot(y)) != nx * ny:
            break
    val = sp.Rational(x.dot(y)) / (nx * ny)
    return num_question(
        f"In $\\mathbb R^3$ with the standard inner product let $x={vtex(x)}$ and $y={vtex(y)}$. Find the cosine of the angle between $x$ and $y$.",
        val, skill="inner.angle.cosine", difficulty=difficulty,
        hints=["$\\cos\\theta=\\dfrac{\\langle x,y\\rangle}{\\|x\\|\\,\\|y\\|}$.", "Both lengths are integers here."],
        explanation=f"$\\langle x,y\\rangle={x.dot(y)}$, $\\|x\\|={nx}$, $\\|y\\|={ny}$, so $\\cos\\theta={T(val)}$.")


@register("inner.angle.pythagoras", ["inner.angle", "inner.pythagoras"], ("beginner", "intermediate"))
def inner_angle_pythagoras(rng, difficulty):
    a, b = rng.randint(1, 6), rng.randint(1, 6)
    al, be = rng.choice([1, 2, 3]) * rng.choice([-1, 1]), rng.choice([1, 2, 3]) * rng.choice([-1, 1])
    val = al ** 2 * a ** 2 + be ** 2 * b ** 2
    return num_question(
        f"In an inner product space $x\\perp y$, $\\|x\\|={a}$ and $\\|y\\|={b}$. Find $\\|{_lin(al, be)}\\|^2$.",
        val, skill="inner.angle.pythagoras", difficulty=difficulty,
        hints=["Expand $\\langle \\alpha x+\\beta y,\\alpha x+\\beta y\\rangle$; the mixed terms contain $\\langle x,y\\rangle=0$."],
        explanation=f"By Pythagoras, $\\|\\alpha x+\\beta y\\|^2=\\alpha^2\\|x\\|^2+\\beta^2\\|y\\|^2={al ** 2}\\cdot{a ** 2}+{be ** 2}\\cdot{b ** 2}={val}$.")


@register("inner.pythagoras.multi", ["inner.pythagoras"], ("intermediate", "advanced"))
def inner_pythagoras_multi(rng, difficulty):
    a, b, c = rng.randint(1, 5), rng.randint(1, 5), rng.randint(1, 5)
    al, be, ga = rng.choice([1, 2, 3]), rng.choice([1, 2, 3]), rng.choice([1, 2, 3])
    val = (al * a) ** 2 + (be * b) ** 2 + (ga * c) ** 2
    lin = _lin(al, be) + (f" + {ga}z" if ga > 1 else " + z")
    return num_question(
        f"In an inner product space let $x,y,z$ be pairwise orthogonal with $\\|x\\|={a}$, $\\|y\\|={b}$ and $\\|z\\|={c}$. Find $\\|{lin}\\|^2$.",
        val, skill="inner.pythagoras.multi", difficulty=difficulty,
        hints=["For pairwise orthogonal vectors, the squared norm of a sum is the sum of squared norms."],
        explanation=f"By Pythagoras for pairwise orthogonal vectors, $\\|{lin}\\|^2={al}^2\\|x\\|^2+{be}^2\\|y\\|^2+{ga}^2\\|z\\|^2={al**2}\\cdot{a**2}+{be**2}\\cdot{b**2}+{ga**2}\\cdot{c**2}={val}$.")


@register("inner.angle.projection", ["inner.angle"], ("advanced",))
def inner_angle_projection(rng, difficulty):
    while True:
        x, y = _ivec(rng), _ivec(rng)
        if y.dot(y) != 0 and x.dot(y) != 0:
            break
    t = sp.Rational(x.dot(y), y.dot(y))
    return num_question(
        f"In $\\mathbb R^3$ with the standard inner product let $x={vtex(x)}$ and $y={vtex(y)}$. Find the number $t$ for which $x-ty$ is orthogonal to $y$.",
        t, skill="inner.angle.projection", difficulty=difficulty,
        hints=["Require $\\langle x-ty,y\\rangle=0$ and use linearity in the first argument."],
        explanation=f"$\\langle x-ty,y\\rangle=\\langle x,y\\rangle-t\\langle y,y\\rangle={x.dot(y)}-{y.dot(y)}t=0$, so $t={T(t)}$.")


@register("inner.norm.length", ["inner.norm"], ("beginner",))
def inner_norm_length(rng, difficulty):
    x = _int_norm_vec(rng)
    n = sp.sqrt(x.dot(x))
    return num_question(
        f"Find the length $\\|x\\|$ of $x={vtex(x)}$ in $\\mathbb R^3$ with the standard inner product.", n,
        skill="inner.norm.length", difficulty=difficulty,
        hints=["$\\|x\\|=\\sqrt{\\langle x,x\\rangle}$."],
        explanation=f"$\\langle x,x\\rangle={x.dot(x)}$, so $\\|x\\|={n}$.")


def _norm_triple(rng):
    while True:
        p, q = rng.randint(1, 9), rng.randint(1, 9)
        r = rng.randint(-5, 5)
        if r * r < p * q:
            return p, q, r


@register("inner.norm.parallelogram", ["inner.norm"], ("intermediate",))
def inner_norm_parallelogram(rng, difficulty):
    p, q, r = _norm_triple(rng)
    s, d = p + q + 2 * r, p + q - 2 * r
    return num_question(
        f"In a real inner product space $\\|x\\|^2={p}$, $\\|y\\|^2={q}$ and $\\|x+y\\|^2={s}$. Find $\\|x-y\\|^2$.", d,
        skill="inner.norm.parallelogram", difficulty=difficulty,
        hints=["Use the parallelogram law $\\|x+y\\|^2+\\|x-y\\|^2=2\\|x\\|^2+2\\|y\\|^2$."],
        explanation=f"$\\|x-y\\|^2=2\\cdot{p}+2\\cdot{q}-{s}={d}$.")


@register("inner.norm.polarization", ["inner.norm"], ("intermediate",))
def inner_norm_polarization(rng, difficulty):
    p, q, r = _norm_triple(rng)
    s, d = p + q + 2 * r, p + q - 2 * r
    return num_question(
        f"In a real inner product space $\\|x+y\\|^2={s}$ and $\\|x-y\\|^2={d}$. Find $\\langle x,y\\rangle$.", r,
        skill="inner.norm.polarization", difficulty=difficulty,
        hints=["Use the polarization identity $\\langle x,y\\rangle=\\frac14\\big(\\|x+y\\|^2-\\|x-y\\|^2\\big)$."],
        explanation=f"$\\langle x,y\\rangle=\\frac14({s}-{d})={r}$.")


@register("inner.norm.not_induced", ["inner.norm"], ("beginner",), "conceptual")
def inner_norm_not_induced(rng, difficulty):
    a, b = rng.choice([(1, 2), (2, 3), (1, 3), (3, 5)])
    correct = rng.choice(["$\\|x\\|=|x_1|+|x_2|$", "$\\|x\\|=\\max(|x_1|,|x_2|)$"])
    wrong = ["$\\|x\\|=\\sqrt{x_1^2+x_2^2}$", f"$\\|x\\|=\\sqrt{{{a}x_1^2+{b}x_2^2}}$", f"$\\|x\\|=\\sqrt{{x_1^2+x_1x_2+x_2^2}}$"]
    why = ("For $x=(1,0)$, $y=(0,1)$: $\\|x+y\\|_1^2+\\|x-y\\|_1^2=4+4=8$ but $2\\|x\\|_1^2+2\\|y\\|_1^2=4$."
           if "|x_1|+|x_2|" in correct else
           "For $x=(1,0)$, $y=(0,1)$: $\\|x+y\\|_\\infty^2+\\|x-y\\|_\\infty^2=1+1=2$ but $2\\|x\\|_\\infty^2+2\\|y\\|_\\infty^2=4$.")
    return mc_question(rng, "Which of these norms on $\\mathbb R^2$ is **not** induced by any inner product?", correct, wrong,
                       explanation=why + " The parallelogram law fails, so the norm is not induced. The other three come from the inner products $y^TMx$ with $M$ positive definite.",
                       skill="inner.norm.not_induced", difficulty=difficulty,
                       hints=["A norm comes from an inner product iff it satisfies the parallelogram law.", "Test the parallelogram law on $e_1,e_2$."])


@register("inner.norm.combination", ["inner.norm"], ("advanced",))
def inner_norm_combination(rng, difficulty):
    p, q, r = _norm_triple(rng)
    al, be = rng.choice([1, 2, 3]) * rng.choice([-1, 1]), rng.choice([1, 2, 3]) * rng.choice([-1, 1])
    val = al ** 2 * p + 2 * al * be * r + be ** 2 * q
    return num_question(
        f"In a real inner product space $\\|x\\|^2={p}$, $\\|y\\|^2={q}$ and $\\langle x,y\\rangle={r}$. Find $\\|{_lin(al, be)}\\|^2$.", val,
        skill="inner.norm.combination", difficulty=difficulty,
        hints=["Expand $\\langle\\alpha x+\\beta y,\\alpha x+\\beta y\\rangle=\\alpha^2\\|x\\|^2+2\\alpha\\beta\\langle x,y\\rangle+\\beta^2\\|y\\|^2$ (real case)."],
        explanation=f"$\\|{_lin(al, be)}\\|^2={al ** 2}\\cdot{p}+2\\cdot({al})({be})\\cdot{r}+{be ** 2}\\cdot{q}={val}$.")


# --- containment and representation problem ----------------------------------------------------

@register("inner.contain.rhs", ["inner.contain"], ("beginner",))
def inner_contain_rhs(rng, difficulty):
    u1, u2 = _indep_pair(rng)
    v = _ivec(rng, 3, -3, 4)
    b = _rhs([u1, u2], v)
    return mat_question(
        f"In $\\mathbb R^3$ with the standard inner product let $u_1={vtex(u1)}$, $u_2={vtex(u2)}$ and $v={vtex(v)}$. "
        "Compute the right-hand side $b=(\\langle v,u_1\\rangle,\\langle v,u_2\\rangle)^T$ of the normal equations.", b, vector=True,
        skill="inner.contain.rhs", difficulty=difficulty,
        hints=["$b_i=\\langle v,u_i\\rangle$ is the ordinary dot product of $v$ and $u_i$."],
        explanation=f"$b={mtex(b)}$.")


@register("inner.contain.coefficients", ["inner.contain"], ("intermediate",))
def inner_contain_coefficients(rng, difficulty):
    u1, u2 = _indep_pair(rng)
    while True:
        c = sp.Matrix([rng.randint(-3, 3), rng.randint(-3, 3)])
        if c[0] != 0 or c[1] != 0:
            break
    v = c[0] * u1 + c[1] * u2
    G, b = _gram([u1, u2]), _rhs([u1, u2], v)
    return mat_question(
        f"In $\\mathbb R^3$ let $u_1={vtex(u1)}$, $u_2={vtex(u2)}$ and $v={vtex(v)}$, which lies in $\\operatorname{{span}}(u_1,u_2)$. "
        "Using the normal equations $Gc=b$, find the coefficient vector $c=(c_1,c_2)^T$ with $v=c_1u_1+c_2u_2$.", c, vector=True,
        skill="inner.contain.coefficients", difficulty=difficulty,
        hints=["$G=\\begin{pmatrix}\\langle u_1,u_1\\rangle&\\langle u_2,u_1\\rangle\\\\\\langle u_1,u_2\\rangle&\\langle u_2,u_2\\rangle\\end{pmatrix}$ and $b_i=\\langle v,u_i\\rangle$.",
               f"Here $G={mtex(G)}$ and $b={mtex(b)}$. Solve $Gc=b$."],
        explanation=f"$G={mtex(G)}$, $b={mtex(b)}$ and $c=G^{{-1}}b={mtex(c)}$.")


@register("inner.contain.decide", ["inner.contain"], ("intermediate",), "conceptual")
def inner_contain_decide(rng, difficulty):
    u1, u2 = _indep_pair(rng)
    inside = rng.random() < 0.5
    while True:
        if inside:
            v = rng.randint(-3, 3) * u1 + rng.randint(-3, 3) * u2
        else:
            v = _ivec(rng, 3, -3, 4)
        if sp.Matrix.hstack(u1, u2, v).rank() == (2 if inside else 3) and v.dot(v) != 0:
            break
    G, b = _gram([u1, u2]), _rhs([u1, u2], v)
    c = G.inv() * b
    bc, nv = (b.T * c)[0], v.dot(v)
    why = (f"$G={mtex(G)}$, $b={mtex(b)}$, $c={mtex(c)}$ and $b^Tc={T(bc)}$. Since $\\|v\\|^2={nv}$ "
           + ("equals $b^Tc$, $v\\in U$." if inside else "differs from $b^Tc$, $v\\notin U$."))
    return tf_question(f"In $\\mathbb R^3$ let $u_1={vtex(u1)}$, $u_2={vtex(u2)}$ and $v={vtex(v)}$. Then $v\\in\\operatorname{{span}}(u_1,u_2)$.",
                       inside, skill="inner.contain.decide", difficulty=difficulty,
                       hints=["Solve the normal equations $Gc=b$ and compare $\\|v\\|^2$ with $b^Tc$: $v\\in U$ iff they are equal."], explanation=why)


@register("inner.contain.parameter", ["inner.contain"], ("advanced",))
def inner_contain_parameter(rng, difficulty):
    while True:
        u1, u2 = _indep_pair(rng)
        if sp.Matrix([[u1[0], u2[0]], [u1[1], u2[1]]]).det() != 0:
            break
    c = sp.Matrix([rng.randint(-3, 3), rng.randint(-3, 3)])
    v = c[0] * u1 + c[1] * u2
    shown = f"\\begin{{pmatrix}}{v[0]}\\\\{v[1]}\\\\t\\end{{pmatrix}}"
    return num_question(
        f"In $\\mathbb R^3$ let $u_1={vtex(u1)}$ and $u_2={vtex(u2)}$. Find $t$ such that $v={shown}$ lies in $\\operatorname{{span}}(u_1,u_2)$.", v[2],
        skill="inner.contain.parameter", difficulty=difficulty,
        hints=["$v=c_1u_1+c_2u_2$: the first two coordinates determine $c_1,c_2$.", "Then read off the third coordinate."],
        explanation=f"The first two coordinates give $c=({c[0]},{c[1]})$, hence $t={c[0]}\\cdot{u1[2]}+({c[1]})\\cdot{u2[2]}={v[2]}$.")


# --- Gram matrix and normal equations -----------------------------------------------------------

@register("inner.gram.matrix", ["inner.gram"], ("beginner", "intermediate"))
def inner_gram_matrix(rng, difficulty):
    n = 2 if difficulty == "beginner" else 3
    us = [_ivec(rng, 3, -2, 3) for _ in range(n)]
    G = _gram(us)
    listing = ", ".join(f"u_{i + 1}={vtex(u)}" for i, u in enumerate(us))
    return mat_question(
        f"In $\\mathbb R^3$ with the standard inner product let ${listing}$. Compute the Gram matrix $G=(g_{{ij}})$, $g_{{ij}}=\\langle u_j,u_i\\rangle$.", G,
        skill="inner.gram.matrix", difficulty=difficulty,
        hints=["The diagonal entries are $\\|u_i\\|^2$; the matrix is symmetric.", "Each entry is a dot product of two of the vectors."],
        explanation=f"$G={mtex(G)}$.")


@register("inner.gram.determinant", ["inner.gram"], ("intermediate",))
def inner_gram_determinant(rng, difficulty):
    u1 = _ivec(rng, 3, -3, 3)
    u2 = rng.choice([-2, 2, 3]) * u1 if rng.random() < 0.25 else _ivec(rng, 3, -3, 3)
    G = _gram([u1, u2])
    return num_question(
        f"In $\\mathbb R^3$ let $u_1={vtex(u1)}$ and $u_2={vtex(u2)}$. Find $\\det G$ for the Gram matrix $G$ of $u_1,u_2$.", G.det(),
        skill="inner.gram.determinant", difficulty=difficulty,
        hints=["For two vectors $\\det G=\\|u_1\\|^2\\|u_2\\|^2-\\langle u_1,u_2\\rangle^2$.", "$\\det G=0$ exactly when the vectors are linearly dependent."],
        explanation=f"$G={mtex(G)}$, $\\det G={G.det()}$" + ("; the vectors are dependent." if G.det() == 0 else "."))


@register("inner.gram.normal_equations", ["inner.gram"], ("intermediate",))
def inner_gram_normal_equations(rng, difficulty):
    u1, u2 = _indep_pair(rng)
    v = _ivec(rng, 3, -3, 4)
    G, b = _gram([u1, u2]), _rhs([u1, u2], v)
    c = G.inv() * b
    return mat_question(
        f"In $\\mathbb R^3$ let $u_1={vtex(u1)}$, $u_2={vtex(u2)}$ and $v={vtex(v)}$. Solve the normal equations $Gc=b$ for $c=(c_1,c_2)^T$.", c, vector=True,
        skill="inner.gram.normal_equations", difficulty=difficulty,
        hints=[f"$G={mtex(G)}$ and $b={mtex(b)}$.", "Solve the $2\\times2$ system, e.g. with $c=G^{-1}b$."],
        explanation=f"$G={mtex(G)}$, $b={mtex(b)}$, $c=G^{{-1}}b={mtex(c)}$.")


@register("inner.gram.distance", ["inner.gram"], ("advanced",))
def inner_gram_distance(rng, difficulty):
    u1, u2 = _indep_pair(rng)
    v = _ivec(rng, 3, -3, 4)
    G, b = _gram([u1, u2]), _rhs([u1, u2], v)
    c = G.inv() * b
    d2 = v.dot(v) - (b.T * c)[0]
    return num_question(
        f"In $\\mathbb R^3$ let $u_1={vtex(u1)}$, $u_2={vtex(u2)}$ and $v={vtex(v)}$. Find the squared distance $\\min_{{u\\in U}}\\|v-u\\|^2$ of $v$ from $U=\\operatorname{{span}}(u_1,u_2)$.",
        d2, skill="inner.gram.distance", difficulty=difficulty,
        hints=["Solve $Gc=b$; then $\\|v-w\\|^2=\\|v\\|^2-b^Tc$ for the closest vector $w=c_1u_1+c_2u_2$."],
        explanation=f"$G={mtex(G)}$, $b={mtex(b)}$, $c={mtex(c)}$, so $\\|v\\|^2-b^Tc={v.dot(v)}-({T((b.T * c)[0])})={T(d2)}$.")


@register("inner.gram.least_squares", ["inner.gram"], ("advanced",))
def inner_gram_least_squares(rng, difficulty):
    n = rng.choice([3, 4])
    ts = sorted(rng.sample(range(-2, 5), n))
    ys = [rng.randint(-3, 5) for _ in range(n)]
    A = sp.Matrix(n, 2, lambda i, j: 1 if j == 0 else ts[i])
    y = sp.Matrix(ys)
    c = (A.T * A).inv() * (A.T * y)
    pts = ", ".join(f"({t},{v})" for t, v in zip(ts, ys))
    return mat_question(
        f"Fit a line $y=c_1+c_2t$ to the points ${pts}$ in the least squares sense. Give $(c_1,c_2)^T$.", c, vector=True,
        skill="inner.gram.least_squares", difficulty=difficulty,
        hints=["Let $A$ have the columns $(1,\\dots,1)^T$ and $(t_1,\\dots,t_n)^T$. The normal equations are $A^TAc=A^Ty$."],
        explanation=f"$A^TA={mtex(A.T * A)}$, $A^Ty={mtex(A.T * y)}$, so $c={mtex(c)}$.")


@register("inner.gram.monomials", ["inner.gram"], ("intermediate",))
def inner_gram_monomials(rng, difficulty):
    lo, hi = rng.choice([(0, 1), (-1, 1), (0, 2), (1, 2)])
    m, n = rng.randint(0, 2), rng.randint(0, 2)
    val = sp.integrate(_XS ** (m + n), (_XS, lo, hi))
    return num_question(
        f"On the polynomials let $\\langle p,q\\rangle=\\int_{{{lo}}}^{{{hi}}}p(x)q(x)\\,dx$. This is the entry $\\langle x^{m},x^{n}\\rangle$ of the Gram matrix of $1,x,x^2$. Compute it.",
        val, skill="inner.gram.monomials", difficulty=difficulty,
        hints=["$\\langle x^m,x^n\\rangle=\\int x^{m+n}\\,dx$."],
        explanation=f"$\\int_{{{lo}}}^{{{hi}}}x^{{{m + n}}}\\,dx={T(val)}$.")


# =================================================================================================
# Vector space axioms (curated, verified bank) and conceptual statements
# =================================================================================================

_AXIOM_BANK = [
    ("$\\mathbb R^2$ with the usual addition and the scalar multiplication $k\\cdot(x,y)=(kx,\\,0)$",
     "The rule $1\\cdot v=v$ fails.",
     ["Addition is not commutative.", "There is no zero vector.", "It is not closed under addition."],
     "$1\\cdot(x,y)=(x,0)\\ne(x,y)$ whenever $y\\neq 0$. All other axioms hold."),
    ("the set of positive real numbers with the usual addition and multiplication",
     "It is not closed under multiplication by negative scalars (and has no zero vector).",
     ["Addition is not associative.", "It is not closed under addition.", "Addition is not commutative."],
     "$(-1)\\cdot 3=-3$ is not positive; also $0$ is not positive."),
    ("the set of polynomials of degree exactly $2$ with the usual operations",
     "It is not closed under addition.",
     ["Scalar multiplication is not associative.", "Addition is not commutative.", "It does not contain any non-zero element."],
     "$(x^2+x)+(-x^2)=x$ has degree $1$."),
    ("$\\{(x,y)\\in\\mathbb R^2: x\\ge 0\\}$ with the usual operations",
     "It is not closed under scalar multiplication.",
     ["It is not closed under addition.", "It does not contain the zero vector.", "Addition is not commutative."],
     "$(-1)\\cdot(1,0)=(-1,0)$ has negative first coordinate."),
]


@register("vspace.why_not", ["vspace"], ("beginner", "intermediate"), "conceptual")
def vspace_why_not(rng, difficulty):
    desc, correct, wrong, expl = rng.choice(_AXIOM_BANK)
    return mc_question(rng, f"Consider {desc}. Which statement correctly explains why it is **not** a vector space?", correct, wrong,
                       explanation=expl, skill="vspace.why_not", difficulty=difficulty,
                       hints=["Test closure under both operations, the zero vector and the rule $1\\cdot v=v$ on concrete vectors."])


def _make_statement_gen(fam: str):
    items = [s for s in concept_bank.STATEMENTS if s[0] == fam]
    diffs = tuple(sorted({s[4] for s in items}, key=["beginner", "intermediate", "advanced"].index))

    def fn(rng, difficulty):
        pool = [s for s in items if s[4] == difficulty] or items
        _, stmt, truth, why, diff = rng.choice(pool)
        return tf_question(stmt, truth, skill=f"concept.{fam}", difficulty=difficulty,
                           hints=["Look for a counterexample, or recall the relevant definition/theorem."], explanation=why)
    return diffs, fn


for _fam in sorted({s[0] for s in concept_bank.STATEMENTS}):
    _diffs, _fn = _make_statement_gen(_fam)
    GENERATORS[f"concept.{_fam}"] = Generator(f"concept.{_fam}", [_fam], _diffs, "conceptual", _fn)


# =================================================================================================
# Guided (five-stage) exercises
# =================================================================================================

def _stage(rng, stage_no, label, prompt, correct, wrong, explanation, hint):
    q = mc_question(rng, prompt, correct, wrong, explanation=explanation, hints=[hint], skill="guided",
                    difficulty="beginner", category="conceptual", meta={"stage": label})
    return q


def _guided(prompt, steps, skill, difficulty, explanation):
    for i, s in enumerate(steps):
        s.setdefault("meta", {})["stage"] = ["Understand the problem", "Identify the concept", "Choose the method",
                                              "Perform the calculation", "Interpret the result"][i]
    return make_question(type="multi_step", prompt=prompt, steps=steps, skill=skill, difficulty=difficulty,
                         category="computational", explanation=explanation, hints=[])


def guided_det(rng):
    singular = rng.random() < 0.4
    while True:
        A = rand_matrix(rng, 3, 3, -3, 4)
        if singular:
            A[2, :] = A[0, :] * nz(rng, -2, 2) + A[1, :] * rng.randint(-2, 2)
        d = A.det()
        if (d == 0) == singular:
            break
    steps = [
        _stage(rng, 1, "u", "What are you being asked to decide?", "Whether $A$ has an inverse.",
               ["Whether $A$ is symmetric.", "The eigenvectors of $A$.", "The rank of a different matrix."],
               "The problem asks about invertibility.", "Read the last sentence of the problem."),
        _stage(rng, 2, "c", "Which quantity decides whether a square matrix is invertible?", "Its determinant.",
               ["Its trace.", "The sum of its entries.", "Its largest entry."],
               "$A$ is invertible iff $\\det A\\neq0$.", "Think of the characterisation $\\det A\\ne0$."),
        _stage(rng, 3, "m", "Which method computes a $3\\times3$ determinant correctly?", "Cofactor expansion along a row or column.",
               ["Multiply the diagonal entries (valid for all matrices).", "Add all entries.", "Transpose the matrix and take the trace."],
               "Cofactor expansion (or row reduction) works for every square matrix; the diagonal product only for triangular ones.", "Which method works for *every* square matrix?"),
        num_question(f"Compute $\\det A$ for $A={mtex(A)}$.", d, skill="guided", difficulty="beginner",
                     hints=["Expand along the first row: $a_{11}M_{11}-a_{12}M_{12}+a_{13}M_{13}$."],
                     explanation=f"$\\det A={d}$."),
        _stage(rng, 5, "i", f"You found $\\det A={d}$. What follows?",
               "$A$ is not invertible." if d == 0 else "$A$ is invertible.",
               ["$A$ is invertible." if d == 0 else "$A$ is not invertible.", "$A$ has no eigenvalues.", "$A$ is the zero matrix."],
               "A zero determinant means singular; non-zero means invertible.", "Use the criterion from step 2."),
    ]
    return _guided(f"**Guided problem.** Decide whether $$A={mtex(A)}$$ is invertible.", steps, "guided.det", "intermediate",
                   f"$\\det A={d}$, so $A$ is {'not ' if d == 0 else ''}invertible.")


def guided_inverse(rng):
    while True:
        A = rand_matrix(rng, 2, 2, -4, 5)
        if A.det() in (1, -1, 2, -2):
            break
    inv = A.inv()
    d = A.det()
    steps = [
        _stage(rng, 1, "u", "What object do you have to produce?", "A matrix $B$ with $AB=BA=I$.",
               ["A number $\\lambda$ with $Av=\\lambda v$.", "A vector in $\\ker A$.", "The rank of $A$."],
               "The inverse is defined by $AA^{-1}=A^{-1}A=I$.", "Look at the notation $A^{-1}$."),
        _stage(rng, 2, "c", "When does the inverse of a square matrix exist?", "Exactly when $\\det A\\neq0$.",
               ["Exactly when $\\det A=0$.", "Exactly when all entries are positive.", "Always."],
               "$A$ is invertible iff $\\det A\\ne 0$.", "Think about singular matrices."),
        _stage(rng, 3, "m", "Which formula gives the inverse of $\\begin{pmatrix}a&b\\\\c&d\\end{pmatrix}$?",
               "$\\frac1{ad-bc}\\begin{pmatrix}d&-b\\\\-c&a\\end{pmatrix}$",
               ["$\\frac1{ad-bc}\\begin{pmatrix}a&-b\\\\-c&d\\end{pmatrix}$", "$\\frac1{ad+bc}\\begin{pmatrix}d&b\\\\c&a\\end{pmatrix}$", "$\\begin{pmatrix}d&-c\\\\-b&a\\end{pmatrix}$"],
               "Swap the diagonal, negate the off-diagonal, divide by the determinant.", "Check it on the identity matrix."),
        mat_question(f"Compute $A^{{-1}}$ for $A={mtex(A)}$ (determinant ${d}$).", inv, skill="guided", difficulty="beginner",
                     hints=["Insert $a,b,c,d$ into the formula."], explanation=f"$A^{{-1}}={mtex(inv)}$."),
        _stage(rng, 5, "i", "How can you verify your answer?", "Multiply $A\\cdot A^{-1}$ and check that you get $I$.",
               ["Check that the trace is $1$.", "Check that $A^{-1}$ has positive entries.", "No check is possible."],
               "The defining property is $AA^{-1}=I$.", "Use the definition."),
    ]
    return _guided(f"**Guided problem.** Find the inverse of $$A={mtex(A)}.$$", steps, "guided.inverse", "beginner", f"$A^{{-1}}={mtex(inv)}$.")


def guided_eigen(rng):
    eigs = distinct(rng, 2)
    A, P = with_eigs(rng, eigs)
    steps = [
        _stage(rng, 1, "u", "What are eigenvalues of $A$?", "Numbers $\\lambda$ for which $Av=\\lambda v$ has a solution $v\\ne0$.",
               ["Numbers $\\lambda$ with $A=\\lambda I$.", "The entries on the diagonal of $A$ (always).", "Numbers $\\lambda$ with $\\det A=\\lambda$."],
               "That is the definition.", "Recall the definition $Av=\\lambda v$, $v\\neq0$."),
        _stage(rng, 2, "c", "Which condition characterises eigenvalues?", "$\\det(A-\\lambda I)=0$.",
               ["$\\det(A)=\\lambda$.", "$A-\\lambda I=0$.", "$\\operatorname{tr}(A)=\\lambda$."],
               "$(A-\\lambda I)v=0$ has a non-zero solution iff $A-\\lambda I$ is singular.", "A non-zero kernel means singular."),
        _stage(rng, 3, "m", "Which procedure finds the eigenvalues?", "Expand $\\det(A-\\lambda I)$ and solve the polynomial equation.",
               ["Row reduce $A$ and read off the pivots.", "Transpose $A$ and compare.", "Compute $A^2$."],
               "Characteristic polynomial, then its roots.", "Use the condition from step 2."),
        list_question(f"Find the eigenvalues of $A={mtex(A)}$.", eigs, skill="guided", difficulty="beginner",
                      hints=[f"$\\lambda^2-({A.trace()})\\lambda+({A.det()})=0$."], explanation=f"$\\lambda={eigs[0]},{eigs[1]}$."),
        _stage(rng, 5, "i", "What does it imply that the two eigenvalues are distinct?", "$A$ has two independent eigenvectors, hence is diagonalizable.",
               ["$A$ is not invertible.", "$A$ is not diagonalizable.", "$A$ is symmetric."],
               "Eigenvectors for distinct eigenvalues are independent; in $\\mathbb R^2$ two independent vectors form a basis.", "Think about independence of eigenvectors."),
    ]
    return _guided(f"**Guided problem.** Find the eigenvalues of $$A={mtex(A)}$$ and decide what they tell you.", steps, "guided.eigen", "beginner",
                   f"Eigenvalues ${eigs[0]}$ and ${eigs[1]}$; $A$ is diagonalizable.")


def guided_independence(rng):
    while True:
        v = [sp.Matrix([rng.randint(-2, 3) for _ in range(3)]) for _ in range(3)]
        M = sp.Matrix.hstack(*v)
        if rng.random() < 0.5 or M.det() == 0:
            break
    d = M.det()
    vs = ",\\quad ".join(vtex(x) for x in v)
    steps = [
        _stage(rng, 1, "u", "What do you have to decide?", "Whether any vector is a combination of the others.",
               ["Whether the vectors are orthogonal.", "Whether the vectors have equal length.", "Whether the vectors are eigenvectors."],
               "Independence = no redundancy.", "Read the question again."),
        _stage(rng, 2, "c", "Which statement is equivalent to linear independence of $v_1,v_2,v_3$?", "$c_1v_1+c_2v_2+c_3v_3=0$ only for $c_1=c_2=c_3=0$.",
               ["$c_1v_1+c_2v_2+c_3v_3=0$ for some $c_i$.", "All $v_i$ are non-zero.", "The $v_i$ are pairwise different."],
               "That is the definition.", "Recall the definition."),
        _stage(rng, 3, "m", "Three vectors in $\\mathbb R^3$: which test is efficient?", "Compute the determinant of the matrix with the vectors as columns.",
               ["Compare their first coordinates.", "Add them up.", "Compute their dot products only."],
               "Determinant non-zero iff independent (square case).", "Which test needs a single number?"),
        num_question(f"Compute the determinant of the matrix with columns ${vs}$.", d, skill="guided", difficulty="beginner",
                     hints=["Expand along a row or column with many zeros."], explanation=f"$\\det={d}$."),
        _stage(rng, 5, "i", f"With $\\det={d}$, the vectors are...", "linearly dependent." if d == 0 else "linearly independent.",
               ["linearly independent." if d == 0 else "linearly dependent.", "orthogonal.", "a basis of $\\mathbb R^2$."],
               "Zero determinant means dependent.", "Use step 3."),
    ]
    return _guided(f"**Guided problem.** Decide whether $${vs}$$ are linearly independent.", steps, "guided.independence", "intermediate",
                   f"$\\det={d}$: {'dependent' if d == 0 else 'independent'}.")


def guided_rank(rng):
    A = _dependent_rows(rng, 3, 4, rng.choice([2, 3]))
    r = A.rank()
    steps = [
        _stage(rng, 1, "u", "What do the rank and the nullity of a $3\\times 4$ matrix describe?", "Rank: dimension of the image. Nullity: dimension of the kernel.",
               ["Rank: number of zeros. Nullity: number of rows.", "Rank: determinant. Nullity: trace.", "They are the same number."],
               "Rank = $\\dim\\operatorname{im}$, nullity $=\\dim\\ker$.", "Think of the linear map $x\\mapsto Ax$."),
        _stage(rng, 2, "c", "Which theorem relates rank and nullity?", "Rank–nullity: $\\operatorname{rank}A+\\dim\\ker A=n$.",
               ["Cayley–Hamilton.", "Spectral theorem.", "Cramer's rule."], "That is the rank–nullity theorem.", "It involves the number of columns."),
        _stage(rng, 3, "m", "How do you find the rank?", "Row reduce and count the pivots.", ["Count the non-zero entries.", "Take the determinant.", "Add the diagonal."],
               "Pivots of the echelon form.", "Use Gaussian elimination."),
        num_question(f"Find the rank of $A={mtex(A)}$.", r, skill="guided", difficulty="beginner", hints=["Eliminate below the first pivot, then continue."],
                     explanation=f"$\\operatorname{{rank}}A={r}$."),
        num_question(f"Using rank–nullity, find $\\dim\\ker A$ ($A$ has 4 columns).", 4 - r, skill="guided", difficulty="beginner",
                     hints=["$\\dim\\ker A=4-\\operatorname{rank}A$."], explanation=f"$4-{r}={4 - r}$."),
    ]
    return _guided(f"**Guided problem.** Find the rank and the nullity of $$A={mtex(A)}.$$", steps, "guided.rank", "beginner",
                   f"rank ${r}$, nullity ${4 - r}$.")


def guided_inner_def(rng):
    want = rng.random() < 0.5
    while True:
        a, b, c = rng.randint(1, 4), rng.randint(-3, 3), rng.randint(-1, 5)
        d = a * c - b * b
        if (d > 0) == want and d != 0:
            break
    M = sp.Matrix([[a, b], [b, c]])
    steps = [
        _stage(rng, 1, "u", "What has to be true for $\\langle x,y\\rangle=y^TMx$ to be an inner product?",
               "It must be conjugate (here: ordinary) symmetric, linear in the first argument and positive definite.",
               ["It must only take integer values.", "It must satisfy $\\langle x,x\\rangle=1$ for every $x$.", "It only needs to be bilinear."],
               "These are the three axioms of the definition; positive definiteness is the only one that can fail for a symmetric $M$.", "Recall the axioms (IP1)–(IP3)."),
        _stage(rng, 2, "c", "For a symmetric matrix $M$, when is $y^TMx$ an inner product?",
               "Exactly when $M$ is positive definite: $x^TMx>0$ for all $x\\ne0$.",
               ["Exactly when all entries of $M$ are positive.", "Exactly when $\\det M=0$.", "Always, since $M$ is symmetric."],
               "Symmetry gives (IP1), bilinearity gives (IP2), and (IP3) is positive definiteness.", "Which axiom does the matrix have to satisfy?"),
        _stage(rng, 3, "m", "Which test decides positive definiteness of $\\begin{pmatrix}a&b\\\\b&c\\end{pmatrix}$?",
               "$a>0$ and $\\det M=ac-b^2>0$.",
               ["$a>0$ and $c>0$ is enough.", "$\\operatorname{tr}M>0$ is enough.", "$b>0$."],
               "Leading principal minors must be positive; $a>0,c>0$ alone is not enough (e.g. $a=c=1$, $b=2$).", "Think of the $2\\times2$ minors criterion."),
        num_question(f"Compute $\\det M$ for $M={mtex(M)}$.", d, skill="guided", difficulty="beginner",
                     hints=["$\\det M=ac-b^2$."], explanation=f"$\\det M={a}\\cdot{c}-({b})^2={d}$."),
        _stage(rng, 5, "i", f"With $a={a}$ and $\\det M={d}$, what follows?",
               "$M$ is positive definite, so $\\langle\\cdot,\\cdot\\rangle$ is an inner product." if want else "$M$ is not positive definite, so $\\langle\\cdot,\\cdot\\rangle$ is not an inner product.",
               ["$M$ is not positive definite, so $\\langle\\cdot,\\cdot\\rangle$ is not an inner product." if want else "$M$ is positive definite, so $\\langle\\cdot,\\cdot\\rangle$ is an inner product.",
                "$M$ is singular, so the form is an inner product.", "Nothing can be concluded from the determinant."],
               "Positive determinant together with $a>0$ means positive definite.", "Use the test from step 3."),
    ]
    return _guided(f"**Guided problem.** Decide whether $\\langle x,y\\rangle=y^TMx$ with $$M={mtex(M)}$$ is an inner product on $\\mathbb R^2$.",
                   steps, "guided.inner.def", "beginner", f"$\\det M={d}$: {'inner product' if want else 'not an inner product'}.")


def guided_inner_angle(rng):
    while True:
        x, y = _int_norm_vec(rng), _int_norm_vec(rng)
        nx, ny = sp.sqrt(x.dot(x)), sp.sqrt(y.dot(y))
        cosv = sp.Rational(x.dot(y)) / (nx * ny)
        if abs(cosv) != 1:
            break
    kind = "orthogonal" if cosv == 0 else ("acute" if cosv > 0 else "obtuse")
    labels = {"acute": "The angle is acute ($\\cos\\theta>0$).", "obtuse": "The angle is obtuse ($\\cos\\theta<0$).",
              "orthogonal": "The vectors are orthogonal ($\\cos\\theta=0$)."}
    steps = [
        _stage(rng, 1, "u", "What do you have to find?", "The angle $\\theta\\in[0,\\pi]$ between $x$ and $y$, here through $\\cos\\theta$.",
               ["The distance of $x$ from the origin only.", "The determinant of the matrix with columns $x,y$.", "A vector orthogonal to both."],
               "The angle between two vectors is defined through their inner product and lengths.", "Read the question again."),
        _stage(rng, 2, "c", "Which formula defines the angle in an inner product space?", "$\\cos\\theta=\\dfrac{\\langle x,y\\rangle}{\\|x\\|\\,\\|y\\|}$",
               ["$\\cos\\theta=\\langle x,y\\rangle$", "$\\cos\\theta=\\dfrac{\\|x\\|\\,\\|y\\|}{\\langle x,y\\rangle}$", "$\\sin\\theta=\\dfrac{\\langle x,y\\rangle}{\\|x\\|\\,\\|y\\|}$"],
               "That is Definition 3; the quotient lies in $[-1,1]$ by Cauchy–Schwarz.", "Think of the dot product formula."),
        _stage(rng, 3, "m", "Which numbers do you compute first?", "$\\langle x,y\\rangle$, $\\|x\\|=\\sqrt{\\langle x,x\\rangle}$ and $\\|y\\|=\\sqrt{\\langle y,y\\rangle}$.",
               ["Only $\\langle x,y\\rangle$.", "$\\det x$ and $\\det y$.", "$\\|x+y\\|$ and $\\|x-y\\|$ only."],
               "The formula needs one inner product and two lengths.", "Look at the numerator and the denominator."),
        num_question(f"Compute $\\cos\\theta$ for $x={vtex(x)}$, $y={vtex(y)}$ (standard inner product).", cosv, skill="guided", difficulty="beginner",
                     hints=["Both lengths are integers."],
                     explanation=f"$\\langle x,y\\rangle={x.dot(y)}$, $\\|x\\|={nx}$, $\\|y\\|={ny}$, so $\\cos\\theta={T(cosv)}$."),
        _stage(rng, 5, "i", f"With $\\cos\\theta={T(cosv)}$, what can you say about $x$ and $y$?", labels[kind],
               [labels[k] for k in labels if k != kind] + ["The vectors are linearly dependent."],
               "The sign of $\\cos\\theta$ decides: positive acute, negative obtuse, zero orthogonal.", "Think of the sign of the inner product."),
    ]
    return _guided(f"**Guided problem.** Find the angle between $$x={vtex(x)},\\quad y={vtex(y)}$$ in $\\mathbb R^3$ and describe the position of the vectors.",
                   steps, "guided.inner.angle", "beginner", f"$\\cos\\theta={T(cosv)}$.")


def guided_inner_norm(rng):
    p, q, r = _norm_triple(rng)
    s, d = p + q + 2 * r, p + q - 2 * r
    kind = "zero" if r == 0 else ("pos" if r > 0 else "neg")
    labels = {"pos": f"$\\langle x,y\\rangle={r}>0$: the angle between $x$ and $y$ is acute.",
              "neg": f"$\\langle x,y\\rangle={r}<0$: the angle between $x$ and $y$ is obtuse.",
              "zero": "$\\langle x,y\\rangle=0$: $x$ and $y$ are orthogonal."}
    steps = [
        _stage(rng, 1, "u", "What is given and what is asked?", "Three squared norms are given; $\\|y\\|^2$ and the position of $x,y$ are asked.",
               ["The vectors $x,y$ are given; their coordinates are asked.", "$\\langle x,y\\rangle$ is given; $\\|x\\|$ is asked.", "Nothing is given."],
               "You know $\\|x\\|^2$, $\\|x+y\\|^2$ and $\\|x-y\\|^2$.", "Reread the problem."),
        _stage(rng, 2, "c", "Which identity connects $\\|x+y\\|^2$, $\\|x-y\\|^2$, $\\|x\\|^2$ and $\\|y\\|^2$?",
               "The parallelogram law: $\\|x+y\\|^2+\\|x-y\\|^2=2\\|x\\|^2+2\\|y\\|^2$.",
               ["$\\|x+y\\|^2=\\|x\\|^2+\\|y\\|^2$ for all $x,y$.", "$\\|x+y\\|=\\|x\\|+\\|y\\|$ for all $x,y$.", "$\\langle x,y\\rangle=\\|x\\|\\|y\\|$ for all $x,y$."],
               "Expanding both squares, the mixed terms cancel.", "Think of Theorem 7 (2)."),
        _stage(rng, 3, "m", "Which identity then gives $\\langle x,y\\rangle$ from the norms?",
               "Polarization: $\\langle x,y\\rangle=\\frac14\\big(\\|x+y\\|^2-\\|x-y\\|^2\\big)$.",
               ["$\\langle x,y\\rangle=\\frac14\\big(\\|x+y\\|^2+\\|x-y\\|^2\\big)$.", "$\\langle x,y\\rangle=\\|x+y\\|\\,\\|x-y\\|$.", "$\\langle x,y\\rangle=\\|x\\|+\\|y\\|$."],
               "Subtracting the two expansions leaves $4\\langle x,y\\rangle$.", "The mixed terms have opposite signs in the two expansions."),
        num_question(f"Given $\\|x\\|^2={p}$, $\\|x+y\\|^2={s}$, $\\|x-y\\|^2={d}$ in a real inner product space, find $\\|y\\|^2$.", q,
                     skill="guided", difficulty="beginner", hints=["$\\|y\\|^2=\\frac{\\|x+y\\|^2+\\|x-y\\|^2}2-\\|x\\|^2$."],
                     explanation=f"$\\|y\\|^2=\\frac{{{s}+{d}}}2-{p}={q}$."),
        _stage(rng, 5, "i", "Compute $\\langle x,y\\rangle$ by polarization. What does it say about $x$ and $y$?", labels[kind],
               [labels[k] for k in labels if k != kind] + ["Nothing, since $\\|y\\|^2$ alone does not determine the angle."],
               f"$\\langle x,y\\rangle=\\frac14({s}-{d})={r}$.", "Use the identity from step 3."),
    ]
    return _guided("**Guided problem.** In a real inner product space $\\|x\\|^2=" + f"{p}$, $\\|x+y\\|^2={s}$ and $\\|x-y\\|^2={d}$. Find $\\|y\\|^2$ and decide whether the angle between $x$ and $y$ is acute, obtuse or right.",
                   steps, "guided.inner.norm", "beginner", f"$\\|y\\|^2={q}$ and $\\langle x,y\\rangle={r}$.")


def guided_inner_contain(rng):
    u1, u2 = _indep_pair(rng)
    inside = rng.random() < 0.5
    while True:
        v = rng.randint(-3, 3) * u1 + rng.randint(-3, 3) * u2 if inside else _ivec(rng, 3, -3, 4)
        if sp.Matrix.hstack(u1, u2, v).rank() == (2 if inside else 3):
            break
    G, b = _gram([u1, u2]), _rhs([u1, u2], v)
    c = G.inv() * b
    nv, bc = v.dot(v), (b.T * c)[0]
    yes = f"$\\|v\\|^2={nv}=b^Tc$, so $v\\in U$ and $v=c_1u_1+c_2u_2$."
    no = f"$\\|v\\|^2={nv}\\ne b^Tc={T(bc)}$, so $v\\notin U$; $c_1u_1+c_2u_2$ is only the closest vector of $U$ to $v$."
    steps = [
        _stage(rng, 1, "u", "What is asked?", "Whether $v$ is a linear combination of $u_1,u_2$ and, if so, with which coefficients.",
               ["Whether $u_1,u_2$ are orthogonal.", "The length of $v$.", "The angle between $u_1$ and $u_2$."],
               "Containment asks $v\\in U$; representation asks for the coefficients.", "Look at the question."),
        _stage(rng, 2, "c", "How does the inner product turn $v=c_1u_1+c_2u_2$ into a $2\\times2$ system?",
               "Take $\\langle\\cdot,u_i\\rangle$: $Gc=b$ with $g_{ij}=\\langle u_j,u_i\\rangle$, $b_i=\\langle v,u_i\\rangle$.",
               ["It gives $c_i=\\langle v,u_i\\rangle$ in every case.", "It gives $c=v/(u_1+u_2)$.", "It gives $Gc=v$ with $G=u_1u_2^T$."],
               "By linearity $\\langle v,u_i\\rangle=\\sum_jc_j\\langle u_j,u_i\\rangle$. The shortcut $c_i=\\langle v,u_i\\rangle$ needs orthonormal $u_i$.", "Apply $\\langle\\cdot,u_i\\rangle$ to both sides."),
        _stage(rng, 3, "m", "What do you compute?", "$G$ (all $\\langle u_j,u_i\\rangle$) and $b$ (all $\\langle v,u_i\\rangle$), then solve $Gc=b$.",
               ["Only $\\|v\\|$.", "The determinant of $v$.", "Only $\\langle u_1,u_2\\rangle$."],
               "These are exactly the data of the normal equations.", "Which numbers appear in $Gc=b$?"),
        mat_question(f"Here $u_1={vtex(u1)}$, $u_2={vtex(u2)}$, $v={vtex(v)}$ (so $G={mtex(G)}$, $b={mtex(b)}$). Solve $Gc=b$.", c, vector=True,
                     skill="guided", difficulty="beginner", hints=["Use $c=G^{-1}b$."], explanation=f"$c={mtex(c)}$."),
        _stage(rng, 5, "i", f"Compare $\\|v\\|^2={nv}$ with $b^Tc={T(bc)}$. What follows?", yes if inside else no,
               [no if inside else yes, "The normal equations are solvable, hence $v\\in U$ (always).", "Nothing, because $c$ is not unique."],
               "$\\|v-w\\|^2=\\|v\\|^2-b^Tc$ for $w=c_1u_1+c_2u_2$, and $v\\in U$ iff $v=w$. The normal equations are solvable even if $v\\notin U$.", "Use Theorem 10 (3)."),
    ]
    return _guided("**Guided problem.** In $\\mathbb R^3$ let " + f"$u_1={vtex(u1)}$, $u_2={vtex(u2)}$, $v={vtex(v)}$. Decide whether $v\\in\\operatorname{{span}}(u_1,u_2)$ and find the coefficients (or the best approximation).",
                   steps, "guided.inner.contain", "beginner", f"$c={mtex(c)}$; " + ("$v\\in U$." if inside else "$v\\notin U$."))


def guided_inner_gram(rng):
    n = 3
    ts = sorted(rng.sample(range(-2, 4), n))
    ys = [rng.randint(-3, 5) for _ in range(n)]
    A = sp.Matrix(n, 2, lambda i, j: 1 if j == 0 else ts[i])
    y = sp.Matrix(ys)
    G, b = A.T * A, A.T * y
    c = G.inv() * b
    err = y.dot(y) - (b.T * c)[0]
    pts = ", ".join(f"({t},{v})" for t, v in zip(ts, ys))
    steps = [
        _stage(rng, 1, "u", "What is the problem in terms of vectors?",
               "Find $c_1,c_2$ minimising $\\|y-c_1u_1-c_2u_2\\|$ with $u_1=(1,1,1)^T$ and $u_2=(t_1,t_2,t_3)^T$.",
               ["Find $c$ with $Ac=y$ exactly.", "Find the largest $c_i$.", "Find the angle between $u_1$ and $u_2$."],
               "Three points generally do not lie on a line, so the system $Ac=y$ is not solvable; we minimise the error.", "What does 'least squares' mean?"),
        _stage(rng, 2, "c", "Which system gives the minimiser?", "The normal equations $Gc=b$, i.e. $A^TAc=A^Ty$.",
               ["$Gc=0$.", "$c=A^Ty$.", "$A c=y$ solved exactly."],
               "The Gram matrix of the columns is $G=A^TA$ and $b=A^Ty$.", "Think of Corollary 1."),
        _stage(rng, 3, "m", "Why does its solution minimise the error?",
               "Because the residual $y-Ac$ is orthogonal to $u_1,u_2$, so by Pythagoras every other vector of $U$ is farther from $y$.",
               ["Because $G$ is the identity matrix.", "Because $b=0$.", "Because the residual is parallel to $Ac$."],
               "That is the proof of Theorem 11.", "Remember the Pythagoras argument."),
        mat_question(f"Fit $y=c_1+c_2t$ to the points ${pts}$ (here $G={mtex(G)}$, $b={mtex(b)}$). Solve $Gc=b$.", c, vector=True,
                     skill="guided", difficulty="beginner", hints=["Use $c=G^{-1}b$."], explanation=f"$c={mtex(c)}$."),
        num_question("What is the minimal squared error $\\|y-Ac\\|^2$? (Use $\\|y\\|^2-b^Tc$.)", err, skill="guided", difficulty="beginner",
                     hints=[f"$\\|y\\|^2={y.dot(y)}$ and $b^Tc={T((b.T * c)[0])}$."], explanation=f"$\\|y\\|^2-b^Tc={y.dot(y)}-({T((b.T * c)[0])})={T(err)}$."),
    ]
    return _guided(f"**Guided problem.** Find the least squares line $y=c_1+c_2t$ through the points ${pts}$.",
                   steps, "guided.inner.gram", "beginner", f"$c={mtex(c)}$, minimal squared error ${T(err)}$.")


def guided_inner_pythagoras(rng):
    a, b = rng.randint(2, 6), rng.randint(2, 6)
    al, be = rng.choice([1, 2, 3]) * rng.choice([-1, 1]), rng.choice([1, 2, 3]) * rng.choice([-1, 1])
    val = al ** 2 * a ** 2 + be ** 2 * b ** 2
    lin = _lin(al, be)
    steps = [
        _stage(rng, 1, "u", "What is given and what do you have to find?",
               f"Given $x\\perp y$, $\\|x\\|={a}$, $\\|y\\|={b}$; find the squared length $\\|{lin}\\|^2$.",
               ["The coordinates of $x$ and $y$.", "The determinant of $x$ and $y$.", "The angle between $x+y$ and $x-y$."],
               "We are given orthogonality and individual norms, and asked for the norm of a linear combination.", "Read the given assumptions."),
        _stage(rng, 2, "c", "Which property simplifies $\\|\\alpha x+\\beta y\\|^2$ when $x\\perp y$?",
               "The Pythagorean theorem: $\\|\\alpha x+\\beta y\\|^2=\\alpha^2\\|x\\|^2+\\beta^2\\|y\\|^2$ because $\\langle x,y\\rangle=0$.",
               ["The triangle inequality: $\\|\\alpha x+\\beta y\\| = |\\alpha|\\|x\\| + |\\beta|\\|y\\|$.",
                "The parallelogram law: $\\|x+y\\|^2+\\|x-y\\|^2 = 2\\|x\\|^2+2\\|y\\|^2$.",
                "Cauchy–Schwarz: $|\\langle x,y\\rangle| \\le \\|x\\|\\|y\\|$."],
               "In $\\|\\alpha x+\\beta y\\|^2=\\alpha^2\\|x\\|^2+2\\alpha\\beta\\langle x,y\\rangle+\\beta^2\\|y\\|^2$, the mixed term vanishes by orthogonality.",
               "Think of the expansion $\\langle \\alpha x+\\beta y,\\alpha x+\\beta y\\rangle$."),
        _stage(rng, 3, "m", "How is the value calculated from the given lengths?",
               f"Compute $({al})^2\\cdot{a}^2+({be})^2\\cdot{b}^2={al**2}\\cdot{a**2}+{be**2}\\cdot{b**2}$.",
               [f"Compute $({al}\\cdot{a}+{be}\\cdot{b})^2$.",
                f"Compute ${al}\\cdot{a}^2+{be}\\cdot{b}^2$.",
                f"Compute $\\sqrt{{{a}^2+{b}^2}}$."],
               "Square the scalar coefficients and the norms separately, then sum.", "Apply the formula from step 2."),
        num_question(f"In a real inner product space let $x\\perp y$, $\\|x\\|={a}$ and $\\|y\\|={b}$. Find $\\|{lin}\\|^2$.", val,
                     skill="guided", difficulty="beginner",
                     hints=[f"$\\|{lin}\\|^2={al**2}\\|x\\|^2+{be**2}\\|y\\|^2$."],
                     explanation=f"$\\|{lin}\\|^2={al**2}\\cdot{a**2}+{be**2}\\cdot{b**2}={al**2*a**2}+{be**2*b**2}={val}$."),
        _stage(rng, 5, "i", "Over $\\mathbb R$, if $\\|u+v\\|^2=\\|u\\|^2+\\|v\\|^2$ holds for two vectors, what does the converse of Pythagoras state?",
               "$u\\perp v$ (the vectors are orthogonal because $\\langle u,v\\rangle=0$).",
               ["The vectors $u$ and $v$ must be linearly dependent.",
                "At least one of $u$ or $v$ must be zero.",
                "Nothing, the converse fails in all real spaces."],
               "Over $\\mathbb R$, $\\|u+v\\|^2-\\|u\\|^2-\\|v\\|^2=2\\langle u,v\\rangle=0$, so $u\\perp v$. (Over $\\mathbb C$, only $\\operatorname{Re}\\langle u,v\\rangle=0$.)",
               "Recall Theorem 3 (Converse of Pythagoras)."),
    ]
    return _guided(f"**Guided problem.** In a real inner product space let $x\\perp y$, $\\|x\\|={a}$ and $\\|y\\|={b}$. Find $\\|{lin}\\|^2$ and interpret the Pythagorean relation.",
                   steps, "guided.inner.pythagoras", "beginner", f"$\\|{lin}\\|^2={val}$.")


GUIDED = {"det": guided_det, "inverse": guided_inverse, "eigen": guided_eigen, "indep": guided_independence, "rank": guided_rank,
          "inner.def": guided_inner_def, "inner.angle": guided_inner_angle, "inner.pythagoras": guided_inner_pythagoras, "inner.norm": guided_inner_norm,
          "inner.contain": guided_inner_contain, "inner.gram": guided_inner_gram}


# =================================================================================================
# Public API
# =================================================================================================

def tag_matches(topic_tag: str, gen_tag: str) -> bool:
    return topic_tag == gen_tag or gen_tag.startswith(topic_tag + ".")


def generators_for_tags(tags: list[str], difficulty: str | None = None, category: str | None = None,
                        exclude_category: str | None = None) -> list[Generator]:
    out = []
    for g in GENERATORS.values():
        if difficulty and difficulty not in g.difficulties:
            continue
        if category and g.category != category:
            continue
        if exclude_category and g.category == exclude_category:
            continue
        if any(tag_matches(t, gt) for t in tags for gt in g.tags):
            out.append(g)
    return out


def generate(key: str, difficulty: str, seed: int) -> dict:
    g = GENERATORS[key]
    if difficulty not in g.difficulties:
        difficulty = g.difficulties[0]
    q = g.fn(random.Random(seed), difficulty)
    q["meta"] = {**q.get("meta", {}), "generator": key, "seed": seed, "difficulty": difficulty}
    return q


def generate_for_tags(tags: list[str], difficulty: str, seed: int, avoid: set[str] | None = None,
                      category: str | None = None, tries: int = 25, exclude_category: str | None = None) -> dict | None:
    """Pick a generator for the tags/difficulty and instantiate it; skips fingerprints in `avoid`."""
    avoid = avoid or set()
    rng = random.Random(seed)
    pool = (generators_for_tags(tags, difficulty, category, exclude_category)
            or generators_for_tags(tags, None, category, exclude_category))
    if not pool:
        return None
    for _ in range(tries):
        g = rng.choice(pool)
        diff = difficulty if difficulty in g.difficulties else g.difficulties[0]
        q = generate(g.key, diff, rng.randrange(1, 10 ** 9))
        if q["fingerprint"] not in avoid:
            return q
    return None


def generate_guided(tags: list[str], seed: int) -> dict | None:
    for tag in tags:
        key = tag if tag in GUIDED else tag.split(".")[0]  # a full tag such as "inner.gram" wins over its family
        if key in GUIDED:
            q = GUIDED[key](random.Random(seed))
            q["meta"] = {**q.get("meta", {}), "generator": "guided." + key, "seed": seed}
            return q
    return None


def instantiate(meta: dict) -> dict | None:
    """Re-create a generated question from its stored generator key + seed."""
    key = meta.get("generator")
    if not key:
        return None
    if key.startswith("guided."):
        fam = key.split(".", 1)[1]
        q = GUIDED[fam](random.Random(meta["seed"]))
        q["meta"] = {**q.get("meta", {}), "generator": key, "seed": meta["seed"]}
        return q
    return generate(key, meta.get("difficulty", GENERATORS[key].difficulties[0]), meta["seed"])



from . import generators_midterm  # noqa: E402,F401
