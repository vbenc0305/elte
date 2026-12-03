"""Generators for the midterm chapters: positive definite matrices and inner products given by matrices (pd), norms (norm),
metric spaces (metric), Gram-Schmidt / QR (gs), spectral decomposition (spec), SVD and pseudoinverse (svd) and
probability (prob).

Every generator is imported by `generators.py` (at its end) and uses the same registry, helpers and question builders.
All answers are computed with SymPy, never typed in by hand.
"""
from __future__ import annotations

import itertools
import math

import sympy as sp

from . import mathcheck as mc
from .generators import (GENERATORS, GUIDED, T, _guided, _int_norm_vec, _ivec, _lin, _norm_triple, _stage, list_question,
                         mat_question, mc_question, mtex, nz, num_question, rand_matrix, register, small, tf_question, vtex)

R = sp.Rational
_PYTH = [(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (8, 15, 17)]


def _orth2(rng, signs=False):
    """Orthogonal 2x2 matrix with rational entries (Pythagorean triple); optionally with a sign flip of a column."""
    p, q, h = rng.choice(_PYTH)
    U = sp.Matrix([[p, -q], [q, p]]) / h
    if signs and rng.random() < 0.5:
        U = U * sp.diag(1, -1)
    return U, h


def _signed_perm(rng):
    P = sp.eye(2)[:, rng.sample([0, 1], 2)]
    return P * sp.diag(rng.choice([1, -1]), rng.choice([1, -1]))


def _sym2(rng, kind):
    """Symmetric 2x2 integer matrix [[a,b],[b,c]] of the given definiteness kind."""
    for _ in range(2000):
        a, b, c = rng.randint(-4, 5), rng.randint(-4, 4), rng.randint(-4, 5)
        det = a * c - b * b
        if kind == "pd" and a > 0 and det > 0:
            return sp.Matrix([[a, b], [b, c]])
        if kind == "psd" and det == 0 and a >= 0 and c >= 0 and (a, b, c) != (0, 0, 0) and (b != 0 or rng.random() < 0.3):
            return sp.Matrix([[a, b], [b, c]])
        if kind == "neg" and a < 0 and det > 0:
            return sp.Matrix([[a, b], [b, c]])
        if kind == "indef" and det < 0:
            return sp.Matrix([[a, b], [b, c]])
    raise RuntimeError(kind)


# =================================================================================================
# Positive definite matrices and inner products given by matrices
# =================================================================================================

_PD_LABELS = {"pd": "positive definite", "psd": "positive semidefinite but not positive definite",
              "neg": "negative definite", "indef": "indefinite"}


@register("pd.def.classify", ["pd.def"], ("beginner", "intermediate"), "conceptual")
def pd_classify(rng, difficulty):
    kind = rng.choice(["pd", "indef", "neg"] if difficulty == "beginner" else ["pd", "psd", "neg", "indef"])
    A = _sym2(rng, kind)
    a, b, c = A[0, 0], A[0, 1], A[1, 1]
    ev = list(A.eigenvals().keys())
    why = (f"$a={a}$, $\\det A={a * c}-({b})^2={a * c - b * b}$. The eigenvalues are ${', '.join(T(e) for e in ev)}$"
           f" (trace ${a + c}$), so $A$ is {_PD_LABELS[kind]}.")
    wrong = [v for k, v in _PD_LABELS.items() if k != kind]
    return mc_question(rng, f"Classify the symmetric matrix $A={mtex(A)}$.", _PD_LABELS[kind], wrong, explanation=why,
                       skill="pd.def.classify", difficulty=difficulty,
                       hints=["For a symmetric $2\\times2$ matrix look at $\\det A$ and at the sign of $a$ (or the trace).",
                              "Positive definite: $a>0$ and $\\det A>0$. Negative definite: $a<0$ and $\\det A>0$. $\\det A<0$: indefinite."])


@register("pd.def.sylvester3", ["pd.def"], ("intermediate", "advanced"), "conceptual")
def pd_sylvester3(rng, difficulty):
    want = rng.random() < 0.5
    for _ in range(500):
        L = sp.eye(3)
        L[1, 0], L[2, 0], L[2, 1] = (rng.randint(-2, 2) for _ in range(3))
        d = [rng.randint(1, 4) for _ in range(3)]
        if not want:
            d[rng.randrange(3)] = rng.choice([-2, -1, 0])
        A = L * sp.diag(*d) * L.T
        if small(A, 12) and ((all(x > 0 for x in d)) == want):
            break
    minors = [A[:k, :k].det() for k in (1, 2, 3)]
    ok = all(m > 0 for m in minors)
    why = (f"The leading principal minors are $\\Delta_1={minors[0]}$, $\\Delta_2={minors[1]}$, $\\Delta_3={minors[2]}$. "
           + ("All are positive, so $A$ is positive definite (Sylvester)." if ok else "Not all are positive, so $A$ is not positive definite (Sylvester)."))
    return tf_question(f"The symmetric matrix $A={mtex(A)}$ is positive definite.", ok, skill="pd.def.sylvester3", difficulty=difficulty,
                       hints=["Compute $\\Delta_1=a_{11}$, $\\Delta_2$ (the upper left $2\\times2$ determinant) and $\\Delta_3=\\det A$."], explanation=why)


@register("pd.def.param_count", ["pd.def"], ("advanced",))
def pd_param_count(rng, difficulty):
    a, c = rng.randint(1, 6), rng.randint(2, 9)
    n = 2 * math.isqrt(a * c - 1) + 1
    return num_question(
        f"For how many integers $k$ is $A={mtex(sp.Matrix([[a, sp.Symbol('k')], [sp.Symbol('k'), c]]))}$ positive definite?", n,
        skill="pd.def.param_count", difficulty=difficulty,
        hints=["A symmetric $2\\times2$ matrix is positive definite iff $a>0$ and $\\det A>0$."],
        explanation=f"$a={a}>0$ and $\\det A={a * c}-k^2>0\\iff k^2<{a * c}$. The integers with $|k|\\le{math.isqrt(a * c - 1)}$ work: that is ${n}$ values.")


@register("pd.def.quadform", ["pd.def"], ("beginner",))
def pd_quadform(rng, difficulty):
    n = rng.choice([2, 3])
    A = sp.zeros(n, n)
    for i in range(n):
        for j in range(i, n):
            A[i, j] = A[j, i] = rng.randint(-3, 4)
    x = _ivec(rng, n, -3, 3)
    val = (x.T * A * x)[0]
    return num_question(f"Let $A={mtex(A)}$ and $x={vtex(x)}$. Compute the quadratic form $x^TAx$.", val, skill="pd.def.quadform",
                        difficulty=difficulty, hints=["First compute $Ax$, then take the dot product with $x$."],
                        explanation=f"$Ax={mtex(A * x)}$ and $x^TAx={val}$.")


@register("pd.def.gram_rank", ["pd.def"], ("intermediate",), "conceptual")
def pd_gram_rank(rng, difficulty):
    want = rng.random() < 0.5
    for _ in range(500):
        B = rand_matrix(rng, 3, 2, -3, 3)
        if not want:
            B[:, 1] = rng.choice([-2, -1, 0, 1, 2]) * B[:, 0]
        if (B.rank() == 2) == want and B.rank() > 0:
            break
    G = B.T * B
    why = (f"$B^TB={mtex(G)}$ is always positive semidefinite ($x^TB^TBx=\\|Bx\\|^2\\ge0$). The columns of $B$ are independent ($\\operatorname{{rank}}B=2$), "
           "so $Bx\\ne0$ for $x\\ne0$ and $B^TB$ is positive definite." if want else
           f"$B^TB={mtex(G)}$ is positive semidefinite, but the columns of $B$ are dependent, so some $x\\ne0$ has $Bx=0$ and $x^TB^TBx=0$: not positive definite.")
    return tf_question(f"For $B={mtex(B)}$ the matrix $B^TB$ is positive definite.", want, skill="pd.def.gram_rank", difficulty=difficulty,
                       hints=["$x^TB^TBx=\\|Bx\\|^2$. When is $Bx=0$ possible for $x\\ne0$?"], explanation=why)


def _ip_case(rng, kind):
    """Matrix A for the form <Ax,y>; kind is 'ok', 'nonsym' or 'notpd'."""
    for _ in range(2000):
        if kind == "ok":
            M = _sym2(rng, "pd")
            if rng.random() < 0.5:
                M = sp.Matrix([[2, 1], [1, 3]])
            return M
        if kind == "notpd":
            M = _sym2(rng, rng.choice(["indef", "indef", "neg", "psd"]))
            return M
        a, b, c, d = (rng.randint(-3, 4) for _ in range(4))
        M = sp.Matrix([[a, b], [c, d]])
        S = (M + M.T) / 2
        if b != c and S[0, 0] > 0 and S.det() > 0:
            return M
    raise RuntimeError(kind)


def _ip_explanation(A, kind):
    if kind == "ok":
        return (f"$A$ is symmetric (so $\\langle Ax,y\\rangle=\\langle x,Ay\\rangle$ is symmetric), the form is bilinear because $A$ is linear, and "
                f"$a={A[0, 0]}>0$, $\\det A={A.det()}>0$ give positive definiteness.")
    if kind == "nonsym":
        return (f"$A$ is not symmetric: $\\langle Ae_2,e_1\\rangle=a_{{12}}={A[0, 1]}$ but $\\langle Ae_1,e_2\\rangle=a_{{21}}={A[1, 0]}$. "
                "The symmetry axiom fails.")
    return (f"$A$ is symmetric but not positive definite ($a={A[0, 0]}$, $\\det A={A.det()}$), so $\\langle Ax,x\\rangle\\le0$ for some $x\\ne0$: "
            "positive definiteness fails.")


@register("pd.inner.check", ["pd.inner"], ("beginner", "intermediate"), "conceptual")
def pd_inner_check(rng, difficulty):
    kind = rng.choice(["ok", "nonsym", "notpd"])
    A = _ip_case(rng, kind)
    return tf_question(f"On $\\mathbb R^2$ let $\\langle x,y\\rangle_A=\\langle Ax,y\\rangle$ with $A={mtex(A)}$. This is an inner product.", kind == "ok",
                       skill="pd.inner.check", difficulty=difficulty,
                       hints=["Check the three axioms: bilinearity, symmetry (is $A=A^T$?) and positive definiteness ($a>0$, $\\det A>0$)."],
                       explanation=_ip_explanation(A, kind))


@register("pd.inner.which_axiom", ["pd.inner"], ("intermediate",), "conceptual")
def pd_inner_which(rng, difficulty):
    kind = rng.choice(["ok", "nonsym", "notpd"])
    A = _ip_case(rng, kind)
    labels = {"ok": "No axiom fails: it is an inner product.", "nonsym": "Symmetry fails.", "notpd": "Positive definiteness fails."}
    wrong = [v for k, v in labels.items() if k != kind] + ["Linearity in the first argument fails."]
    return mc_question(rng, f"For $A={mtex(A)}$ consider $\\langle x,y\\rangle_A=\\langle Ax,y\\rangle$ on $\\mathbb R^2$. Which statement is correct?",
                       labels[kind], wrong, explanation=_ip_explanation(A, kind), skill="pd.inner.which_axiom", difficulty=difficulty,
                       hints=["Linearity in $x$ is automatic because $x\\mapsto Ax$ is linear. Test symmetry first, then positivity."])


@register("pd.inner.value", ["pd.inner"], ("beginner",))
def pd_inner_value(rng, difficulty):
    A = _sym2(rng, "pd")
    x, y = _ivec(rng, 2, -3, 3), _ivec(rng, 2, -3, 3)
    val = (A * x).dot(y)
    return num_question(f"Let $\\langle x,y\\rangle_A=\\langle Ax,y\\rangle$ with $A={mtex(A)}$. Compute $\\langle x,y\\rangle_A$ for $x={vtex(x)}$, $y={vtex(y)}$.",
                        val, skill="pd.inner.value", difficulty=difficulty,
                        hints=["Compute $Ax$ first, then the standard dot product with $y$."], explanation=f"$Ax={mtex(A * x)}$ and $\\langle Ax,y\\rangle={val}$.")


@register("pd.inner.norm", ["pd.inner"], ("intermediate", "advanced"))
def pd_inner_norm(rng, difficulty):
    A = _sym2(rng, "pd")
    x = _ivec(rng, 2, -3, 3)
    while x.norm() == 0:
        x = _ivec(rng, 2, -3, 3)
    sq = (A * x).dot(x)
    if difficulty == "intermediate":
        return num_question(f"Let $\\langle x,y\\rangle_A=\\langle Ax,y\\rangle$ with $A={mtex(A)}$. Compute $\\|x\\|_A^2=\\langle x,x\\rangle_A$ for $x={vtex(x)}$.",
                            sq, skill="pd.inner.norm", difficulty=difficulty, hints=["$\\|x\\|_A^2=\\langle Ax,x\\rangle=x^TAx$."],
                            explanation=f"$Ax={mtex(A * x)}$, so $\\|x\\|_A^2={sq}$.")
    return num_question(f"Let $\\langle x,y\\rangle_A=\\langle Ax,y\\rangle$ with $A={mtex(A)}$. Find the length $\\|x\\|_A$ of $x={vtex(x)}$.",
                        sp.sqrt(sq), skill="pd.inner.norm", difficulty=difficulty, hints=["$\\|x\\|_A=\\sqrt{\\langle Ax,x\\rangle}$."],
                        explanation=f"$\\langle Ax,x\\rangle={sq}$, so $\\|x\\|_A=\\sqrt{{{sq}}}={T(sp.sqrt(sq))}$.")


@register("pd.inner.frobenius", ["pd.inner"], ("beginner", "intermediate"))
def pd_inner_frobenius(rng, difficulty):
    r, c = rng.choice([(2, 2), (2, 3), (3, 2)])
    A, B = rand_matrix(rng, r, c, -3, 3), rand_matrix(rng, r, c, -3, 3)
    val = (B.T * A).trace()
    return num_question(f"On real $\\mathbb R^{{{r}\\times{c}}}$ let $\\langle A,B\\rangle=\\operatorname{{tr}}(B^TA)$. Compute it for $A={mtex(A)}$, $B={mtex(B)}$.",
                        val, skill="pd.inner.frobenius", difficulty=difficulty,
                        hints=["$\\operatorname{tr}(B^TA)$ is the sum of the products of corresponding entries.", "Do not forget the transpose: $\\operatorname{tr}(BA)$ is a different number."],
                        explanation=f"$B^TA={mtex(B.T * A)}$ with trace ${val}$; equivalently $\\sum a_{{ij}}b_{{ij}}={val}$.")


# =================================================================================================
# Norms: p-norms, equivalence, matrix norms, expansion
# =================================================================================================

def _pnorm(x, p):
    if p == "inf":
        return max(abs(v) for v in x)
    if p == 1:
        return sum(abs(v) for v in x)
    return sp.sqrt(sum(v * v for v in x))


_P_TEX = {1: "1", 2: "2", "inf": "\\infty"}


@register("norm.p.values", ["norm.p"], ("beginner",))
def norm_values(rng, difficulty):
    x = _int_norm_vec(rng)
    p = rng.choice([1, 2, "inf"])
    v = _pnorm(x, p)
    return num_question(f"Compute $\\|x\\|_{{{_P_TEX[p]}}}$ for $x={vtex(x)}\\in\\mathbb R^3$.", v, skill="norm.p.values", difficulty=difficulty,
                        hints=["$\\|x\\|_1=\\sum|x_i|$, $\\|x\\|_2=\\sqrt{\\sum x_i^2}$, $\\|x\\|_\\infty=\\max|x_i|$."],
                        explanation=f"$\\|x\\|_{{{_P_TEX[p]}}}={T(v)}$.")


@register("norm.p.const", ["norm.p"], ("intermediate",))
def norm_const(rng, difficulty):
    n = rng.randint(2, 9)
    order = [1, 2, "inf"]
    p, q = rng.sample(order, 2)
    big, small_ = (p, q) if order.index(p) < order.index(q) else (q, p)
    M = {(1, 2): sp.sqrt(n), (2, "inf"): sp.sqrt(n), (1, "inf"): sp.Integer(n)}[(big, small_)] if (p, q) == (big, small_) else sp.Integer(1)
    why = (f"For $x=(1,\\dots,1)\\in\\mathbb R^{{{n}}}$ we get $\\|x\\|_{{{_P_TEX[p]}}}/\\|x\\|_{{{_P_TEX[q]}}}={T(M)}$, and the inequality "
           f"$\\|x\\|_{{{_P_TEX[p]}}}\\le{T(M)}\\|x\\|_{{{_P_TEX[q]}}}$ holds for all $x$ (Cauchy–Schwarz). "
           if M != 1 else
           f"The chain $\\|x\\|_\\infty\\le\\|x\\|_2\\le\\|x\\|_1$ shows $\\|x\\|_{{{_P_TEX[p]}}}\\le\\|x\\|_{{{_P_TEX[q]}}}$, and $x=e_1$ gives equality, so the best constant is $1$.")
    return num_question(f"Find the smallest constant $M$ such that $\\|x\\|_{{{_P_TEX[p]}}}\\le M\\|x\\|_{{{_P_TEX[q]}}}$ for all $x\\in\\mathbb R^{{{n}}}$.",
                        M, skill="norm.p.const", difficulty=difficulty,
                        hints=["Always $\\|x\\|_\\infty\\le\\|x\\|_2\\le\\|x\\|_1$. Test the vectors $e_1$ and $(1,\\dots,1)$."], explanation=why)


_MATNORMS = {"max": "\\|A\\|_{\\max}=\\max_{i,j}|a_{ij}|", "F": "\\|A\\|_F=\\sqrt{\\sum_{i,j}a_{ij}^2}", "sum": "\\|A\\|_{\\Sigma}=\\sum_{i,j}|a_{ij}|"}
_MATCONST = [("F", "max", lambda n: n, "$\\|A\\|_F^2\\le n^2\\|A\\|_{\\max}^2$, with equality for the all-ones matrix."),
             ("max", "F", lambda n: 1, "$\\max a_{ij}^2\\le\\sum a_{ij}^2$, with equality for $E_{11}$."),
             ("sum", "max", lambda n: n * n, "There are $n^2$ terms, each at most $\\|A\\|_{\\max}$; equality for the all-ones matrix."),
             ("max", "sum", lambda n: 1, "The largest term is at most the sum; equality for $E_{11}$."),
             ("sum", "F", lambda n: n, "Cauchy–Schwarz: $\\sum|a_{ij}|\\le\\sqrt{n^2}\\,\\|A\\|_F$; equality for the all-ones matrix."),
             ("F", "sum", lambda n: 1, "$\\sum a_{ij}^2\\le(\\sum|a_{ij}|)^2$; equality for $E_{11}$.")]
_MATLAB = {"max": "\\|A\\|_{\\max}", "F": "\\|A\\|_F", "sum": "\\|A\\|_{\\Sigma}"}


@register("norm.p.matrix_const", ["norm.p"], ("intermediate", "advanced"))
def norm_matrix_const(rng, difficulty):
    a, b, f, why = rng.choice(_MATCONST)
    n = rng.randint(2, 6)
    return num_question(
        f"On $\\mathbb R^{{{n}\\times{n}}}$ consider $\\|A\\|_{{\\max}}=\\max|a_{{ij}}|$, $\\|A\\|_F=\\sqrt{{\\sum a_{{ij}}^2}}$ and $\\|A\\|_{{\\Sigma}}=\\sum|a_{{ij}}|$. "
        f"Find the smallest constant $C$ with ${_MATLAB[a]}\\le C\\,{_MATLAB[b]}$ for all $A$.",
        f(n), skill="norm.p.matrix_const", difficulty=difficulty,
        hints=["Test $E_{11}$ (a single entry $1$) and the all-ones matrix."], explanation=why)


_NOT_NORMS = [("$f(x)=|x_1|$", "$f(0,1)=0$ although $(0,1)\\ne0$: positive definiteness fails."),
              ("$f(x)=x_1^2+x_2^2$", "$f(2x)=4f(x)\\ne2f(x)$: homogeneity fails."),
              ("$f(x)=\\min(|x_1|,|x_2|)$", "$f(1,0)=0$ although $(1,0)\\ne0$: positive definiteness fails."),
              ("$f(x)=x_1+x_2$", "$f(-1,0)=-1<0$: non-negativity fails."),
              ("$f(x)=\\sqrt{|x_1|}+\\sqrt{|x_2|}$", "$f(4x)=2f(x)\\ne4f(x)$: homogeneity fails.")]
_NORMS = ["$f(x)=|x_1|+|x_2|$", "$f(x)=\\max(|x_1|,|x_2|)$", "$f(x)=\\sqrt{x_1^2+x_2^2}$", "$f(x)=\\sqrt{x_1^2+4x_2^2}$", "$f(x)=2|x_1|+3|x_2|$"]


@register("norm.p.not_a_norm", ["norm.p"], ("beginner", "intermediate"), "conceptual")
def norm_not_a_norm(rng, difficulty):
    bad, why = rng.choice(_NOT_NORMS)
    return mc_question(rng, "Which of the following functions on $\\mathbb R^2$ is **not** a norm?", bad, rng.sample(_NORMS, 3),
                       explanation=why + " The other three are norms.", skill="norm.p.not_a_norm", difficulty=difficulty,
                       hints=["Test positive definiteness on $e_1,e_2$ and homogeneity on $f(2x)$."])


@register("norm.matrix.operator", ["norm.matrix"], ("beginner", "intermediate"))
def norm_operator(rng, difficulty):
    A = rand_matrix(rng, 3, 3, -4, 4)
    which = rng.choice([1, "inf"])
    if which == 1:
        sums = [sum(abs(A[i, j]) for i in range(3)) for j in range(3)]
        how, name = "columns", "maximal column sum"
    else:
        sums = [sum(abs(A[i, j]) for j in range(3)) for i in range(3)]
        how, name = "rows", "maximal row sum"
    val = max(sums)
    return num_question(f"Compute the operator norm $\\|A\\|_{{{_P_TEX[which]}}}$ of $A={mtex(A)}$.", val, skill="norm.matrix.operator", difficulty=difficulty,
                        hints=["$\\|A\\|_1$ is the maximal absolute column sum, $\\|A\\|_\\infty$ the maximal absolute row sum."],
                        explanation=f"The absolute {how} sums are ${', '.join(map(str, sums))}$; the {name} is ${val}$.")


@register("norm.matrix.spectral", ["norm.matrix"], ("intermediate", "advanced"))
def norm_spectral(rng, difficulty):
    if difficulty == "intermediate":
        while True:
            l1, l2 = rng.randint(-5, 5), rng.randint(-5, 5)
            if (l1 - l2) % 2 == 0 and l1 != l2 and (l1, l2) != (0, 0):
                break
        s, d = (l1 + l2) // 2, (l1 - l2) // 2
        A = sp.Matrix([[s, d], [d, s]])
        val = max(abs(l1), abs(l2))
        return num_question(f"The symmetric matrix $A={mtex(A)}$ has eigenvectors $(1,1)^T$ and $(1,-1)^T$. Compute the spectral norm $\\|A\\|_2$.",
                            val, skill="norm.matrix.spectral", difficulty=difficulty,
                            hints=["For a symmetric matrix $\\|A\\|_2=\\max_i|\\lambda_i|$."],
                            explanation=f"The eigenvalues are ${l1}$ and ${l2}$, so $\\|A\\|_2=\\max(|{l1}|,|{l2}|)={val}$.")
    a = sp.Matrix(rng.choice([(3, 4), (-4, 3), (5, 12), (6, 8), (1, 2), (2, 1)]))
    b = sp.Matrix([nz(rng, -3, 3), nz(rng, -3, 3)])
    A = a * b.T
    val = sp.sqrt(a.dot(a) * b.dot(b))
    return num_question(f"The matrix $A={mtex(A)}=ab^T$ has rank $1$. Compute the spectral norm $\\|A\\|_2$.", val, skill="norm.matrix.spectral",
                        difficulty=difficulty, hints=["$\\|A\\|_2=\\sigma_1$ and $A^TA=\\|a\\|^2bb^T$ has the single non-zero eigenvalue $\\|a\\|^2\\|b\\|^2$."],
                        explanation=f"$\\sigma_1=\\|a\\|\\|b\\|=\\sqrt{{{a.dot(a)}\\cdot{b.dot(b)}}}={T(val)}$.")


@register("norm.expand.chain", ["norm.expand"], ("intermediate", "advanced"))
def norm_expand_chain(rng, difficulty):
    p, q, r = _norm_triple(rng)
    s, d = p + q + 2 * r, p + q - 2 * r
    al, be = rng.choice([1, 2, 3]) * rng.choice([-1, 1]), rng.choice([1, 2, 3]) * rng.choice([-1, 1])
    val = al * al * p + 2 * al * be * r + be * be * q
    return num_question(
        f"In a real inner product space $\\|x\\|^2={p}$, $\\|x+y\\|^2={s}$ and $\\|x-y\\|^2={d}$. Find $\\|{_lin(al, be)}\\|^2$.", val,
        skill="norm.expand.chain", difficulty=difficulty,
        hints=["Polarization gives $\\langle x,y\\rangle=\\frac14(\\|x+y\\|^2-\\|x-y\\|^2)$; the parallelogram law gives $\\|y\\|^2$.",
               "Then expand $\\|\\alpha x+\\beta y\\|^2=\\alpha^2\\|x\\|^2+2\\alpha\\beta\\langle x,y\\rangle+\\beta^2\\|y\\|^2$."],
        explanation=f"$\\langle x,y\\rangle=\\frac{{{s}-{d}}}4={r}$, $\\|y\\|^2=\\frac{{{s}+{d}}}2-{p}={q}$, so "
                    f"$\\|{_lin(al, be)}\\|^2={al * al}\\cdot{p}+2({al})({be})\\cdot{r}+{be * be}\\cdot{q}={val}$.")


@register("norm.expand.lengths", ["norm.expand"], ("beginner", "intermediate"))
def norm_expand_lengths(rng, difficulty):
    a, b = rng.randint(1, 6), rng.randint(1, 6)
    r = rng.randint(-a * b + 1, a * b - 1)
    sign = rng.choice([1, -1])
    sq = a * a + b * b + 2 * sign * r
    which = "x+y" if sign == 1 else "x-y"
    return num_question(f"In a real inner product space $\\|x\\|={a}$, $\\|y\\|={b}$ and $\\langle x,y\\rangle={r}$. Find $\\|{which}\\|^2$.", sq,
                        skill="norm.expand.lengths", difficulty=difficulty,
                        hints=["$\\|x\\pm y\\|^2=\\|x\\|^2\\pm2\\langle x,y\\rangle+\\|y\\|^2$."],
                        explanation=f"$\\|{which}\\|^2={a * a}{'+' if sign == 1 else '-'}2\\cdot({r})+{b * b}={sq}$.")


# =================================================================================================
# Metric spaces
# =================================================================================================

_METRIC_CASES = [
    ("$d(x,y)=(x-y)^2$", "tri", "$d(0,2)=4>2=d(0,1)+d(1,2)$: the triangle inequality fails."),
    ("$d(x,y)=|x-y|^3$", "tri", "$d(0,2)=8>2=d(0,1)+d(1,2)$: the triangle inequality fails."),
    ("$d(x,y)=|x^2-y^2|$", "def", "$d(1,-1)=0$ although $1\\ne-1$: positive definiteness fails."),
    ("$d(x,y)=|x-y|+1$", "def", "$d(x,x)=1\\ne0$: positive definiteness fails."),
    ("$d(x,y)=|x-y|$ if $x\\le y$ and $d(x,y)=2|x-y|$ if $x>y$", "sym", "$d(0,1)=1\\ne2=d(1,0)$: symmetry fails."),
    ("$d(x,y)=|x-y|^{1/2}$", "ok", "It is a power $d^\\alpha$ with $\\alpha=\\frac12$ of the Euclidean metric, hence a metric."),
    ("$d(x,y)=\\dfrac{|x-y|}{1+|x-y|}$", "ok", "It is $\\varphi\\circ d$ with $\\varphi(t)=\\frac t{1+t}$ increasing and subadditive, hence a metric."),
    ("$d(x,y)=\\min(|x-y|,1)$", "ok", "It is $\\varphi\\circ d$ with $\\varphi(t)=\\min(t,1)$ increasing and subadditive, hence a metric."),
]
_METRIC_LABELS = {"tri": "The triangle inequality fails.", "def": "Positive definiteness fails.", "sym": "Symmetry fails.", "ok": "It is a metric."}


@register("metric.def.which_axiom", ["metric.def"], ("beginner", "intermediate"), "conceptual")
def metric_which_axiom(rng, difficulty):
    pool = [c for c in _METRIC_CASES if (c[1] == "ok") == (difficulty == "intermediate" and rng.random() < 0.4)] or _METRIC_CASES
    desc, kind, why = rng.choice(pool)
    wrong = [v for k, v in _METRIC_LABELS.items() if k != kind]
    return mc_question(rng, f"On $\\mathbb R$ consider {desc}. Which statement is correct?", _METRIC_LABELS[kind], wrong, explanation=why,
                       skill="metric.def.which_axiom", difficulty=difficulty,
                       hints=["Test the three axioms on small numbers: $d(x,x)$, $d(x,y)$ vs $d(y,x)$, and $d(x,z)$ vs $d(x,y)+d(y,z)$."])


@register("metric.def.triangle_gap", ["metric.def"], ("beginner",))
def metric_triangle_gap(rng, difficulty):
    p, m = rng.choice([2, 3]), rng.randint(1, 4)
    val = (2 * m) ** p - 2 * m ** p
    return num_question(f"Let $d(x,y)=|x-y|^{p}$ on $\\mathbb R$. Compute $d(0,{2 * m})-\\big(d(0,{m})+d({m},{2 * m})\\big)$. (A positive value violates the triangle inequality.)",
                        val, skill="metric.def.triangle_gap", difficulty=difficulty, hints=["Compute the three distances separately."],
                        explanation=f"$d(0,{2 * m})={(2 * m) ** p}$ and $d(0,{m})+d({m},{2 * m})=2\\cdot{m ** p}={2 * m ** p}$; the difference is ${val}>0$.")


@register("metric.def.distances", ["metric.def"], ("beginner",))
def metric_distances(rng, difficulty):
    kind = rng.choice(["taxi", "cheb", "hamming"])
    if kind == "hamming":
        n = 7
        x = "".join(rng.choice("01") for _ in range(n))
        y = "".join(rng.choice("01") for _ in range(n))
        val = sum(a != b for a, b in zip(x, y))
        return num_question(f"Compute the Hamming distance of the binary words $x={x}$ and $y={y}$.", val, skill="metric.def.distances", difficulty=difficulty,
                            hints=["Count the positions in which the words differ."], explanation=f"The words differ in ${val}$ positions.")
    x, y = _ivec(rng, 3, -4, 5), _ivec(rng, 3, -4, 5)
    diff = [abs(a - b) for a, b in zip(x, y)]
    val = sum(diff) if kind == "taxi" else max(diff)
    name = "taxicab distance $d_1$" if kind == "taxi" else "maximum distance $d_\\infty$"
    return num_question(f"Compute the {name} of $x={vtex(x)}$ and $y={vtex(y)}$ in $\\mathbb R^3$.", val, skill="metric.def.distances", difficulty=difficulty,
                        hints=["Take the absolute differences of the coordinates first."],
                        explanation=f"The absolute differences are ${', '.join(map(str, diff))}$; the {'sum' if kind == 'taxi' else 'maximum'} is ${val}$.")


_BAD_METRIC_FUNCS = [("$d^2$", "For $d=|x-y|$ on $\\mathbb R$: $d^2(0,2)=4>2=d^2(0,1)+d^2(1,2)$."),
                     ("$d^3$", "For $d=|x-y|$: $d^3(0,2)=8>2=d^3(0,1)+d^3(1,2)$."),
                     ("$e^d-1$", "For $d=|x-y|$: $e^2-1\\approx6.39>2(e-1)\\approx3.44$.")]
_GOOD_METRIC_FUNCS = ["$\\sqrt d$", "$d^{1/3}$", "$\\dfrac d{1+d}$", "$\\min(d,1)$", "$2d$"]


@register("metric.new.which_function", ["metric.new"], ("intermediate",), "conceptual")
def metric_new_which(rng, difficulty):
    bad, why = rng.choice(_BAD_METRIC_FUNCS)
    return mc_question(rng, "Let $d$ be a metric on a set $X$. Which of the following is **not** a metric for every choice of $d$?", bad,
                       rng.sample(_GOOD_METRIC_FUNCS, 3), explanation=why + " The other three are metrics for every metric $d$.",
                       skill="metric.new.which_function", difficulty=difficulty,
                       hints=["Powers $d^\\alpha$ with $0<\\alpha\\le1$ and the bounded versions $\\frac d{1+d}$, $\\min(d,1)$ stay metrics. Test the others on $d=|x-y|$."])


@register("metric.new.power_value", ["metric.new"], ("beginner",))
def metric_new_power_value(rng, difficulty):
    k = rng.choice([2, 3])
    t = rng.choice([1, 2, 3, 4]) if k == 3 else rng.choice([1, 2, 3, 4, 5])
    gap = t ** k
    x = rng.randint(-5, 5)
    y = x + rng.choice([-1, 1]) * gap
    val = t
    return num_question(f"On $\\mathbb R$ let $d^*(x,y)=|x-y|^{{1/{k}}}$. Compute $d^*({x},{y})$.", val, skill="metric.new.power_value", difficulty=difficulty,
                        hints=[f"$|x-y|={gap}$."], explanation=f"$|{x}-({y})|={gap}$ and ${gap}^{{1/{k}}}={t}$.")


_EQUIV_LABELS = ["Equivalent: the quotient $d^*/d$ is bounded above and bounded away from $0$.",
                 "Not equivalent: $d^*/d$ is unbounded as $y\\to x$.",
                 "Not equivalent: $d^*/d$ tends to $0$ as $|x-y|\\to\\infty$.",
                 "Not equivalent, because $d^*$ is not a metric."]


@register("metric.equiv.decide", ["metric.equiv"], ("intermediate",), "conceptual")
def metric_equiv_decide(rng, difficulty):
    cases = [
        ("$d(x,y)=|x-y|$ and $d^*(x,y)=|x-y|^{1/3}$ on $\\mathbb R$", 1, "$d^*/d=|x-y|^{-2/3}\\to\\infty$ as $y\\to x$, so no upper constant $M$ exists."),
        ("$d(x,y)=|x-y|$ and $d^*(x,y)=|x-y|^{1/2}$ on $\\mathbb R$", 1, "$d^*/d=|x-y|^{-1/2}\\to\\infty$ as $y\\to x$."),
        ("$d(x,y)=|x-y|$ and $d^*(x,y)=\\dfrac{|x-y|}{1+|x-y|}$ on $\\mathbb R$", 2, "$d^*/d=\\frac1{1+|x-y|}\\to0$ as $|x-y|\\to\\infty$, so no lower constant $m>0$ exists."),
        ("$d(x,y)=|x-y|$ and $d^*(x,y)=\\min(|x-y|,1)$ on $\\mathbb R$", 2, "$d^*/d=1/|x-y|\\to0$ as $|x-y|\\to\\infty$."),
        ("$d(x,y)=|x-y|$ and $d^*(x,y)=3|x-y|$ on $\\mathbb R$", 0, "$d^*/d=3$ is constant: $m=M=3$."),
        ("$d_1(x,y)=\\|x-y\\|_1$ and $d_\\infty(x,y)=\\|x-y\\|_\\infty$ on $\\mathbb R^2$", 0, "$d_\\infty\\le d_1\\le2d_\\infty$: $m=1$, $M=2$."),
        ("$d(x,y)=|x-y|$ and the discrete metric $d^*$ on $\\mathbb R$", 1, "$d^*/d=1/|x-y|\\to\\infty$ as $y\\to x$."),
        ("$d(x,y)=|x-y|$ and $d^*(x,y)=|x-y|^2$ on $\\mathbb R$", 3, "$d^*$ is not a metric: $d^*(0,2)=4>2=d^*(0,1)+d^*(1,2)$, so the question about equivalent metrics does not arise."),
    ]
    desc, idx, why = rng.choice(cases)
    return mc_question(rng, f"Consider {desc}. Which statement is correct?", _EQUIV_LABELS[idx], [l for i, l in enumerate(_EQUIV_LABELS) if i != idx],
                       explanation=why, skill="metric.equiv.decide", difficulty=difficulty,
                       hints=["Study the quotient $q=d^*/d$ for $y\\to x$ and for $|x-y|\\to\\infty$."])


@register("metric.equiv.constant", ["metric.equiv"], ("advanced",))
def metric_equiv_constant(rng, difficulty):
    k = rng.choice([2, 3])
    top = rng.choice([4, 9, 16]) if k == 2 else rng.choice([8, 27, 64])
    root = round(top ** (1 / k))
    m = R(1, root ** (k - 1))
    return num_question(
        f"For pairs with $1\\le|x-y|\\le{top}$ the metrics $d=|x-y|$ and $d^*=|x-y|^{{1/{k}}}$ satisfy $m\\,d\\le d^*\\le M\\,d$. Find the largest possible $m$.",
        m, skill="metric.equiv.constant", difficulty=difficulty,
        hints=[f"$d^*/d=t^{{{R(1, k) - 1}}}$ with $t=|x-y|$; this is decreasing in $t$."],
        explanation=f"The quotient $t^{{1/{k}-1}}$ is decreasing on $[1,{top}]$, so its minimum is at $t={top}$: $m={top}^{{1/{k}-1}}={T(m)}$ (and $M=1$).")


_CAUCHY_GOOD = [("$x_k=\\dfrac1k$", "It converges to $0$, hence it is Cauchy."), ("$x_k=1+\\dfrac1{k^2}$", "It converges to $1$."),
                ("$x_k=\\dfrac{(-1)^k}{k}$", "It converges to $0$."), ("$x_k=\\dfrac{2k+1}{k+3}$", "It converges to $2$.")]
_CAUCHY_BAD = [("$x_k=(-1)^k$", "$|x_k-x_{k+1}|=2$ for all $k$."), ("$x_k=k$", "$|x_k-x_{k+1}|=1$ for all $k$ (unbounded)."),
               ("$x_k=\\ln k$", "$|x_{2k}-x_k|=\\ln2$ for all $k$, although $|x_{k+1}-x_k|\\to0$."), ("$x_k=\\sqrt k$", "$|x_{4k}-x_k|=\\sqrt k\\to\\infty$.")]


@register("metric.cauchy.which_sequence", ["metric.cauchy"], ("beginner", "intermediate"), "conceptual")
def metric_cauchy_sequence(rng, difficulty):
    good, why = rng.choice(_CAUCHY_GOOD)
    bad = rng.sample(_CAUCHY_BAD, 3)
    return mc_question(rng, "Which of these sequences is a Cauchy sequence in $\\mathbb R$ with the metric $|x-y|$?", good, [b for b, _ in bad],
                       explanation=why + " The other sequences are not Cauchy: " + " ".join(f"{b}: {w}" for b, w in bad),
                       skill="metric.cauchy.which_sequence", difficulty=difficulty,
                       hints=["A sequence in $\\mathbb R$ is Cauchy iff it converges. Which of these converge?"])


_COMPLETE = [("$\\mathbb R$ with $|x-y|$", True, "The real numbers are complete."), ("$\\mathbb R^n$ with $\\|x-y\\|_2$", True, "All Cauchy sequences converge coordinatewise."),
             ("any finite-dimensional normed space", True, "All norms are equivalent to the Euclidean norm, and $\\mathbb R^n$ is complete."),
             ("$\\mathbb Q$ with $|x-y|$", False, "Rational approximations of $\\sqrt2$ are Cauchy but have no limit in $\\mathbb Q$."),
             ("the open interval $(0,1)$ with $|x-y|$", False, "The sequence $\\frac1{k+1}$ is Cauchy but its limit $0$ is not in the interval."),
             ("the positive reals with $|x-y|$", False, "The sequence $\\frac1k$ is Cauchy but its limit $0$ is not positive."),
             ("$C[0,1]$ with the inner product $\\int_0^1fg$", False, "It is not complete (continuous functions can converge in the $L^2$ sense to a discontinuous limit).")]


@register("metric.cauchy.complete", ["metric.cauchy"], ("intermediate",), "conceptual")
def metric_complete(rng, difficulty):
    desc, truth, why = rng.choice(_COMPLETE)
    return tf_question(f"{desc[0].upper() + desc[1:]} is a complete metric space.", truth, skill="metric.cauchy.complete", difficulty=difficulty,
                       hints=["Look for a Cauchy sequence whose limit lies outside the space."], explanation=why)


# =================================================================================================
# Gram-Schmidt, orthogonal matrices, QR
# =================================================================================================

def _gs(us, ip=lambda a, b: a.dot(b)):
    vs = []
    for u in us:
        v = u
        for w in vs:
            v = v - (ip(u, w) / ip(w, w)) * w
        vs.append(sp.simplify(v) if not isinstance(v, sp.MatrixBase) else v)
    return vs


def _indep_vectors(rng, k, n):
    for _ in range(500):
        us = [_ivec(rng, n, -2, 3) for _ in range(k)]
        if sp.Matrix.hstack(*us).rank() == k:
            return us
    raise RuntimeError


@register("gs.process.coefficient", ["gs.process"], ("beginner",))
def gs_coefficient(rng, difficulty):
    u1, u2 = _indep_vectors(rng, 2, 3)
    c = R(u2.dot(u1), u1.dot(u1))
    return num_question(f"Apply the Gram–Schmidt process to $u_1={vtex(u1)}$, $u_2={vtex(u2)}$ in $\\mathbb R^3$ ($v_1=u_1$). Find the number $c$ with $v_2=u_2-c\\,v_1$.",
                        c, skill="gs.process.coefficient", difficulty=difficulty, hints=["$c=\\dfrac{\\langle u_2,v_1\\rangle}{\\langle v_1,v_1\\rangle}$."],
                        explanation=f"$\\langle u_2,v_1\\rangle={u2.dot(u1)}$, $\\langle v_1,v_1\\rangle={u1.dot(u1)}$, so $c={T(c)}$.")


@register("gs.process.second_vector", ["gs.process"], ("beginner", "intermediate"))
def gs_second_vector(rng, difficulty):
    n = 2 if difficulty == "beginner" else 3
    u1, u2 = _indep_vectors(rng, 2, n)
    c = R(u2.dot(u1), u1.dot(u1))
    v2 = u2 - c * u1
    return mat_question(f"Apply the Gram–Schmidt process to $u_1={vtex(u1)}$, $u_2={vtex(u2)}$ (standard inner product, without normalising). Find $v_2$.", v2,
                        vector=True, skill="gs.process.second_vector", difficulty=difficulty,
                        hints=["$v_1=u_1$ and $v_2=u_2-\\frac{\\langle u_2,v_1\\rangle}{\\langle v_1,v_1\\rangle}v_1$."],
                        explanation=f"$c=\\frac{{{u2.dot(u1)}}}{{{u1.dot(u1)}}}={T(c)}$, so $v_2={vtex(u2)}-{T(c)}{vtex(u1)}={vtex(v2)}$.")


@register("gs.process.third_vector", ["gs.process"], ("advanced",))
def gs_third_vector(rng, difficulty):
    u1, u2, u3 = _indep_vectors(rng, 3, 3)
    v1, v2, v3 = _gs([u1, u2, u3])
    return mat_question(f"Apply the Gram–Schmidt process to $u_1={vtex(u1)}$, $u_2={vtex(u2)}$, $u_3={vtex(u3)}$ (standard inner product, without normalising). Find $v_3$.",
                        v3, vector=True, skill="gs.process.third_vector", difficulty=difficulty,
                        hints=["$v_3=u_3-\\frac{\\langle u_3,v_1\\rangle}{\\langle v_1,v_1\\rangle}v_1-\\frac{\\langle u_3,v_2\\rangle}{\\langle v_2,v_2\\rangle}v_2$ with the **orthogonal** $v_1,v_2$."],
                        explanation=f"$v_1={vtex(v1)}$, $v_2={vtex(v2)}$, hence $v_3={vtex(v3)}$.")


@register("gs.process.function_space", ["gs.process"], ("intermediate", "advanced"))
def gs_function(rng, difficulty):
    x = sp.Symbol("x")
    b = rng.choice([1, 1, 2, 3])

    def ip(f, g):
        return sp.integrate(sp.expand(f * g), (x, 0, b))

    if difficulty == "intermediate":
        k = rng.choice([1, 2, 3])
        v2 = x ** k - ip(x ** k, sp.Integer(1)) / ip(sp.Integer(1), sp.Integer(1))
        c = sp.simplify(x ** k - v2)
        return num_question(f"On the polynomials let $\\langle f,g\\rangle=\\int_0^{b}f(x)g(x)\\,dx$. Gram–Schmidt applied to $u_1=1$, $u_2=x^{k}$ gives $v_1=1$ and $v_2=x^{k}-c$. Find the constant $c$.",
                            c, skill="gs.process.function_space", difficulty=difficulty, hints=["$c=\\langle u_2,v_1\\rangle/\\langle v_1,v_1\\rangle$."],
                            explanation=f"$\\langle x^{k},1\\rangle={T(ip(x ** k, sp.Integer(1)))}$ and $\\langle1,1\\rangle={b}$, so $c={T(c)}$.")
    vs = _gs([sp.Integer(1), x, x ** 2], ip)
    v3 = sp.expand(vs[2])
    val = v3.subs(x, 0)
    return num_question(f"On the polynomials let $\\langle f,g\\rangle=\\int_0^{b}f(x)g(x)\\,dx$. Apply Gram–Schmidt (without normalising) to $1,x,x^2$ and find the value $v_3(0)$ of the third vector at $x=0$.",
                        val, skill="gs.process.function_space", difficulty=difficulty,
                        hints=["$v_1=1$, $v_2=x-\\frac b2$, then $v_3=x^2-\\frac{\\langle x^2,v_1\\rangle}{\\langle v_1,v_1\\rangle}v_1-\\frac{\\langle x^2,v_2\\rangle}{\\langle v_2,v_2\\rangle}v_2$."],
                        explanation=f"$v_2={sp.latex(sp.expand(vs[1]))}$ and $v_3={sp.latex(v3)}$, so $v_3(0)={T(val)}$.")


def _Qtex(Q):
    return mtex(Q)


@register("gs.orth.is_orthogonal", ["gs.orth"], ("beginner", "intermediate"), "conceptual")
def gs_is_orthogonal(rng, difficulty):
    p, q, h = rng.choice(_PYTH)
    Q = sp.Matrix([[p, -q], [q, p]]) / h
    kind = rng.choice(["ok", "scaled", "skew"])
    if kind == "ok":
        M, why = Q, f"$Q^TQ=I$: the columns have length $\\frac{{\\sqrt{{{p * p + q * q}}}}}{{{h}}}=1$ and are orthogonal."
    elif kind == "scaled":
        M, why = Q * h, f"The columns are orthogonal but have length ${h}\\ne1$, so $Q^TQ={h * h}I\\ne I$."
    else:
        M = sp.Matrix([[p, q], [q, p]]) / h
        why = f"The columns have length $\\frac{{\\sqrt{{{p * p + q * q}}}}}{{{h}}}=1$ but $\\langle c_1,c_2\\rangle=\\frac{{{2 * p * q}}}{{{h * h}}}\\ne0$, so they are not orthogonal."
    return tf_question(f"The matrix $Q={mtex(M)}$ is orthogonal.", kind == "ok", skill="gs.orth.is_orthogonal", difficulty=difficulty,
                       hints=["Orthogonal means $Q^TQ=I$: orthonormal columns."], explanation=why)


@register("gs.orth.inverse", ["gs.orth"], ("beginner", "intermediate"))
def gs_orth_inverse(rng, difficulty):
    Q, h = _orth2(rng, signs=True)
    return mat_question(f"The matrix $Q={mtex(Q)}$ is orthogonal. Find $Q^{{-1}}$.", Q.T, skill="gs.orth.inverse", difficulty=difficulty,
                        hints=["For an orthogonal matrix $Q^{-1}=Q^T$."], explanation=f"$Q^{{-1}}=Q^T={mtex(Q.T)}$.")


@register("gs.qr.entry", ["gs.qr"], ("beginner",))
def gs_qr_entry(rng, difficulty):
    a1 = _int_norm_vec(rng)
    a2 = _ivec(rng, 3, -3, 3)
    which = rng.choice(["r11", "r12"])
    n1 = sp.sqrt(a1.dot(a1))
    if which == "r11":
        val, txt = n1, "$r_{11}$"
        how = f"$r_{{11}}=\\|a_1\\|=\\sqrt{{{a1.dot(a1)}}}={T(n1)}$."
    else:
        val, txt = R(a2.dot(a1)) / n1, "$r_{12}$"
        how = f"$q_1=a_1/{T(n1)}$ and $r_{{12}}=\\langle a_2,q_1\\rangle=\\frac{{{a2.dot(a1)}}}{{{T(n1)}}}={T(val)}$."
    return num_question(f"The matrix $A=(a_1\\ a_2)$ with $a_1={vtex(a1)}$, $a_2={vtex(a2)}$ has the QR decomposition $A=QR$. Find {txt}.", val,
                        skill="gs.qr.entry", difficulty=difficulty, hints=["$r_{11}=\\|a_1\\|$ and $r_{12}=\\langle a_2,q_1\\rangle$."], explanation=how)


@register("gs.qr.R", ["gs.qr"], ("intermediate",))
def gs_qr_R(rng, difficulty):
    Q, h = _orth2(rng)
    ra, rb, rc = rng.randint(1, 3), rng.randint(-3, 3), rng.randint(1, 3)
    Rm = h * sp.Matrix([[ra, rb], [0, rc]])
    A = Q * Rm
    return mat_question(f"Find the upper triangular matrix $R$ of the QR decomposition $A=QR$ (with positive diagonal) of $A={mtex(A)}$.", Rm,
                        skill="gs.qr.R", difficulty=difficulty,
                        hints=["$q_1=a_1/\\|a_1\\|$, $r_{11}=\\|a_1\\|$, $r_{12}=\\langle a_2,q_1\\rangle$, $r_{22}=\\|a_2-r_{12}q_1\\|$."],
                        explanation=f"$Q={mtex(Q)}$ and $R=Q^TA={mtex(Rm)}$.")


@register("gs.qr.least_squares", ["gs.qr"], ("advanced",))
def gs_qr_least_squares(rng, difficulty):
    Q, h = _orth2(rng)
    Rm = sp.Matrix([[rng.randint(1, 3), rng.randint(-2, 2)], [0, rng.randint(1, 3)]])
    b = _ivec(rng, 2, -4, 5)
    x = Rm.inv() * (Q.T * b)
    if all(v == 0 for v in x):
        b = b + sp.Matrix([h, 0])
        x = Rm.inv() * (Q.T * b)
    A = Q * Rm
    return mat_question(f"Let $A=QR$ with $Q={mtex(Q)}$ and $R={mtex(Rm)}$ and let $b={vtex(b)}$. Solve $Ax=b$ using $Rx=Q^Tb$.", x, vector=True,
                        skill="gs.qr.least_squares", difficulty=difficulty, hints=["Compute $Q^Tb$, then solve the triangular system by back substitution."],
                        explanation=f"$Q^Tb={mtex(Q.T * b)}$, so $x={mtex(x)}$ (here $A={mtex(A)}$).")


# =================================================================================================
# Spectral decomposition
# =================================================================================================

def _sym_from_eigs(rng):
    """Integer symmetric 2x2 with eigenvalues l1 != l2 and orthogonal eigenvectors (1,1),(1,-1) or (1,2),(-2,1)."""
    for _ in range(2000):
        l1, l2 = rng.randint(-4, 6), rng.randint(-4, 6)
        if l1 == l2:
            continue
        q = rng.choice([(1, 1), (1, 2)])
        v = sp.Matrix(q)
        w = sp.Matrix([-q[1], q[0]])
        A = (l1 * v * v.T) / v.dot(v) + (l2 * w * w.T) / w.dot(w)
        if all(e.is_integer for e in A) and A[0, 1] != 0:
            return A, l1, l2, v, w
    raise RuntimeError


@register("spec.decomp.eigenvalues", ["spec.decomp"], ("beginner",))
def spec_eigenvalues(rng, difficulty):
    A, l1, l2, v, w = _sym_from_eigs(rng)
    return list_question(f"Find the eigenvalues of the symmetric matrix $A={mtex(A)}$ (list them separated by commas).", [l1, l2],
                         skill="spec.decomp.eigenvalues", difficulty=difficulty,
                         hints=["$\\operatorname{tr}A=\\lambda_1+\\lambda_2$ and $\\det A=\\lambda_1\\lambda_2$."],
                         explanation=f"$\\operatorname{{tr}}A={A.trace()}$, $\\det A={A.det()}$; the eigenvalues are ${l1}$ and ${l2}$ with orthogonal eigenvectors ${vtex(v)}$, ${vtex(w)}$.")


@register("spec.decomp.rank_one_term", ["spec.decomp"], ("intermediate",))
def spec_rank_one(rng, difficulty):
    q = sp.Matrix(rng.choice([(3, 4), (4, -3), (5, 12), (1, 1), (1, -1)]))
    lam = nz(rng, -4, 5)
    n2 = q.dot(q)
    term = lam * q * q.T / n2
    return mat_question(f"Let $q=\\dfrac{{1}}{{\\sqrt{{{n2}}}}}{vtex(q)}$ (a unit vector) and $\\lambda={lam}$. Compute the matrix $\\lambda\\,qq^T$ (one term of a spectral decomposition).",
                        term, skill="spec.decomp.rank_one_term", difficulty=difficulty, hints=["$qq^T=\\frac1{\\|v\\|^2}vv^T$ for $q=v/\\|v\\|$."],
                        explanation=f"$qq^T=\\frac1{{{n2}}}{mtex(q * q.T)}$, so $\\lambda qq^T={mtex(term)}$.")


@register("spec.decomp.power_trace", ["spec.decomp"], ("intermediate",))
def spec_power_trace(rng, difficulty):
    A, l1, l2, v, w = _sym_from_eigs(rng)
    k = rng.choice([2, 3, 4])
    val = l1 ** k + l2 ** k
    return num_question(f"Let $A={mtex(A)}$. Compute $\\operatorname{{tr}}(A^{k})$.", val, skill="spec.decomp.power_trace", difficulty=difficulty,
                        hints=["The eigenvalues of $A^k$ are $\\lambda_i^k$ and the trace is their sum."],
                        explanation=f"$A$ has the eigenvalues ${l1}$, ${l2}$, so $\\operatorname{{tr}}(A^{k})={l1}^{k}+({l2})^{k}={val}$.")


@register("spec.decomp.power", ["spec.decomp"], ("advanced",))
def spec_power(rng, difficulty):
    A, l1, l2, v, w = _sym_from_eigs(rng)
    k = rng.choice([2, 3])
    P = A ** k
    return mat_question(f"The symmetric matrix $A={mtex(A)}$ has the eigenvalues ${l1}$ and ${l2}$. Compute $A^{k}$.", P, skill="spec.decomp.power",
                        difficulty=difficulty, hints=["$A=Q\\Lambda Q^T$ gives $A^k=Q\\Lambda^kQ^T$; or multiply directly."],
                        explanation=f"$A^{k}={mtex(P)}$.")


@register("spec.decomp.orth_diagonalizable", ["spec.decomp"], ("beginner",), "conceptual")
def spec_orth_diag(rng, difficulty):
    sym = rng.random() < 0.5
    if sym:
        A = _sym2(rng, rng.choice(["pd", "indef"]))
    else:
        while True:
            l1, l2 = rng.sample(range(-3, 5), 2)
            B = sp.Matrix([[l1, rng.randint(1, 3)], [0, l2]])
            if B[0, 1] != 0:
                A = B
                break
    why = ("$A$ is symmetric, so by the spectral theorem it is orthogonally diagonalisable." if sym else
           f"$A$ is not symmetric. (It has the distinct eigenvalues ${A[0, 0]}$ and ${A[1, 1]}$, so it is diagonalisable, but a matrix is orthogonally diagonalisable iff it is symmetric.)")
    return tf_question(f"The matrix $A={mtex(A)}$ is orthogonally diagonalisable over $\\mathbb R$.", sym, skill="spec.decomp.orth_diagonalizable",
                       difficulty=difficulty, hints=["Spectral theorem: orthogonally diagonalisable $\\iff$ symmetric."], explanation=why)


# =================================================================================================
# SVD and pseudoinverse
# =================================================================================================

def _rank1(rng, rows=2):
    for _ in range(500):
        a = sp.Matrix([nz(rng, -4, 4) if rng.random() < 0.8 else 0 for _ in range(rows)])
        b = sp.Matrix([nz(rng, -4, 4), nz(rng, -4, 4)])
        if a.dot(a) > 0 and small(a * b.T, 12):
            return a, b
    raise RuntimeError


@register("svd.decomp.rank1_sigma", ["svd.decomp"], ("beginner",))
def svd_rank1_sigma(rng, difficulty):
    a, b = _rank1(rng, rng.choice([2, 2, 3]))
    A = a * b.T
    val = sp.sqrt(a.dot(a) * b.dot(b))
    return num_question(f"The matrix $A={mtex(A)}$ has rank $1$. Find its only non-zero singular value.", val, skill="svd.decomp.rank1_sigma", difficulty=difficulty,
                        hints=["Write $A=ab^T$. Then $A^TA=\\|a\\|^2bb^T$, whose non-zero eigenvalue is $\\|a\\|^2\\|b\\|^2$."],
                        explanation=f"$A=ab^T$ with $a={vtex(a)}$, $b={vtex(b)}$, with $\\|a\\|^2={a.dot(a)}$, $\\|b\\|^2={b.dot(b)}$, so $\\sigma_1=\\sqrt{{{a.dot(a) * b.dot(b)}}}={T(val)}$.")


@register("svd.decomp.eig_ata", ["svd.decomp"], ("intermediate",))
def svd_eig_ata(rng, difficulty):
    a, b = _rank1(rng, 2)
    A = a * b.T
    s2 = a.dot(a) * b.dot(b)
    return list_question(f"Find the eigenvalues of $A^TA$ for $A={mtex(A)}$ (list both, separated by commas).", [s2, 0], skill="svd.decomp.eig_ata",
                        difficulty=difficulty, hints=["$A^TA={0}$ is a $2\\times2$ matrix of rank $1$: one eigenvalue is $0$, the other is the trace.".format(
                            "\\|a\\|^2bb^T")], explanation=f"$A^TA={mtex(A.T * A)}$ has trace ${s2}$ and determinant $0$, so the eigenvalues are ${s2}$ and $0$.")


@register("svd.decomp.singular_vector", ["svd.decomp"], ("intermediate",))
def svd_singular_vector(rng, difficulty):
    a, b = _rank1(rng, rng.choice([2, 3]))
    A = a * b.T
    right = rng.random() < 0.5
    if right:
        txt, vec, expl = "a right singular vector $v_1$ (eigenvector of $A^TA$)", b, "$A^TA=\\|a\\|^2bb^T$ has the eigenvector $b$"
    else:
        txt, vec, expl = "a left singular vector $u_1$ (eigenvector of $AA^T$)", a, "$AA^T=\\|b\\|^2aa^T$ has the eigenvector $a$"
    return mat_question(f"The matrix $A={mtex(A)}$ has rank $1$. Find {txt} for the non-zero singular value (any non-zero multiple is accepted).", vec,
                        vector=True, mode="proportional", skill="svd.decomp.singular_vector", difficulty=difficulty,
                        hints=["Write $A=ab^T$ as an outer product of a column and a row."], explanation=f"{expl}; normalised it is ${T(1 / sp.sqrt(vec.dot(vec)))}{vtex(vec)}$.")


@register("svd.decomp.rank2", ["svd.decomp"], ("advanced",))
def svd_rank2(rng, difficulty):
    U, h = _orth2(rng)
    s1, s2 = sorted(rng.sample(range(1, 4), 2), reverse=True)
    Sg = sp.diag(h * s1, h * s2)
    Vt = _signed_perm(rng)
    A = U * Sg * Vt
    return list_question(f"Find the singular values of $A={mtex(A)}$ (list them separated by commas).", [h * s1, h * s2], skill="svd.decomp.rank2",
                         difficulty=difficulty, hints=["The singular values are the square roots of the eigenvalues of $A^TA$: use $\\operatorname{tr}(A^TA)=\\|A\\|_F^2$ and $\\det(A^TA)=(\\det A)^2$."],
                         explanation=f"$A^TA={mtex(A.T * A)}$ has trace ${(A.T * A).trace()}$ and determinant ${(A.det()) ** 2}$, so $\\sigma_1^2={(h * s1) ** 2}$, $\\sigma_2^2={(h * s2) ** 2}$.")


@register("svd.decomp.invariants", ["svd.decomp"], ("intermediate",))
def svd_invariants(rng, difficulty):
    s1, s2 = sorted(rng.sample(range(1, 9), 2), reverse=True)
    what = rng.choice(["F", "det", "two"])
    if what == "F":
        val, txt, how = sp.sqrt(s1 * s1 + s2 * s2), "$\\|A\\|_F$", f"$\\|A\\|_F^2=\\sigma_1^2+\\sigma_2^2={s1 * s1 + s2 * s2}$."
    elif what == "det":
        val, txt, how = s1 * s2, "$|\\det A|$", f"$|\\det A|=\\sigma_1\\sigma_2={s1 * s2}$."
    else:
        val, txt, how = s1, "$\\|A\\|_2$", "$\\|A\\|_2=\\sigma_1$, the largest singular value."
    return num_question(f"The $2\\times2$ matrix $A$ has the singular values ${s1}$ and ${s2}$. Find {txt}.", val, skill="svd.decomp.invariants", difficulty=difficulty,
                        hints=["$\\|A\\|_2=\\sigma_1$, $\\|A\\|_F^2=\\sum\\sigma_i^2$, $|\\det A|=\\prod\\sigma_i$."], explanation=how)


@register("svd.pinv.rank1", ["svd.pinv"], ("intermediate", "advanced"))
def svd_pinv_rank1(rng, difficulty):
    a, b = _rank1(rng, 2 if difficulty == "intermediate" else rng.choice([2, 3]))
    A = a * b.T
    s2 = a.dot(a) * b.dot(b)
    Ap = A.T / s2
    return mat_question(f"The matrix $A={mtex(A)}$ has rank $1$. Find its Moore–Penrose pseudoinverse $A^+$.", Ap, skill="svd.pinv.rank1", difficulty=difficulty,
                        hints=["$A=\\sigma_1u_1v_1^T$ gives $A^+=\\frac1{\\sigma_1}v_1u_1^T$.", "For a rank-one matrix $A^+=A^T/\\sigma_1^2=A^T/\\|A\\|_F^2$."],
                        explanation=f"$\\sigma_1^2=\\|a\\|^2\\|b\\|^2={s2}$, hence $A^+=\\frac1{{{s2}}}A^T={mtex(Ap)}$.")


@register("svd.pinv.invertible", ["svd.pinv"], ("beginner",))
def svd_pinv_invertible(rng, difficulty):
    while True:
        A = rand_matrix(rng, 2, 2, -3, 4)
        if A.det() != 0:
            break
    return mat_question(f"Find the pseudoinverse $A^+$ of the invertible matrix $A={mtex(A)}$.", A.inv(), skill="svd.pinv.invertible", difficulty=difficulty,
                        hints=["For an invertible matrix all singular values are positive and $A^+=A^{-1}$."],
                        explanation=f"$A$ is invertible ($\\det A={A.det()}$), so $A^+=A^{{-1}}={mtex(A.inv())}$.")


@register("svd.pinv.full_column", ["svd.pinv"], ("intermediate",))
def svd_pinv_full_column(rng, difficulty):
    while True:
        A = rand_matrix(rng, 3, 2, -2, 3)
        if A.rank() == 2:
            break
    Ap = (A.T * A).inv() * A.T
    return mat_question(f"The matrix $A={mtex(A)}$ has linearly independent columns. Find $A^+$.", Ap, skill="svd.pinv.full_column", difficulty=difficulty,
                        hints=["For independent columns $A^+=(A^TA)^{-1}A^T$."],
                        explanation=f"$A^TA={mtex(A.T * A)}$, so $A^+=(A^TA)^{{-1}}A^T={mtex(Ap)}$.")


@register("svd.pinv.diagonal", ["svd.pinv"], ("beginner",))
def svd_pinv_diagonal(rng, difficulty):
    s = [rng.randint(1, 4), rng.randint(1, 4)]
    if rng.random() < 0.5:
        S = sp.zeros(2, 3)
    else:
        S = sp.zeros(3, 2)
    S[0, 0], S[1, 1] = s
    if rng.random() < 0.5 and S.shape == (3, 2):
        S[1, 1] = 0
    Sp = sp.zeros(S.cols, S.rows)
    for i in range(min(S.shape)):
        if S[i, i] != 0:
            Sp[i, i] = 1 / S[i, i]
    return mat_question(f"Find the pseudoinverse $\\Sigma^+$ of $\\Sigma={mtex(S)}$.", Sp, skill="svd.pinv.diagonal", difficulty=difficulty,
                        hints=["Transpose the shape and invert the non-zero diagonal entries; zeros stay zero."],
                        explanation=f"$\\Sigma^+={mtex(Sp)}$.")


@register("svd.apply.min_norm", ["svd.apply"], ("advanced",))
def svd_min_norm(rng, difficulty):
    for _ in range(200):
        a, b = _rank1(rng, 2)
        rhs = _ivec(rng, 2, -4, 5)
        if a.dot(rhs) != 0:
            break
    A = a * b.T
    s2 = a.dot(a) * b.dot(b)
    x = A.T * rhs / s2
    return mat_question(f"Among all least squares solutions of $Ax=c$ with $A={mtex(A)}$ and $c={vtex(rhs)}$ find the one of minimal norm.", x, vector=True,
                        skill="svd.apply.min_norm", difficulty=difficulty, hints=["The minimum-norm least squares solution is $x^+=A^+c$.", "For rank one $A^+=A^T/\\sigma_1^2$."],
                        explanation=f"$A^+=\\frac1{{{s2}}}A^T$, so $x^+=A^+c={mtex(x)}$.")


@register("svd.apply.lowrank_error", ["svd.apply"], ("intermediate",))
def svd_lowrank_error(rng, difficulty):
    sig = sorted(rng.sample(range(1, 10), 3), reverse=True)
    k = rng.choice([1, 2])
    frob = rng.random() < 0.5
    rest = sig[k:]
    val = sp.sqrt(sum(s * s for s in rest)) if frob else sp.Integer(sig[k])
    txt = "Frobenius" if frob else "spectral"
    return num_question(f"A $3\\times3$ matrix $A$ has the singular values ${sig[0]},{sig[1]},{sig[2]}$. What is the {txt}-norm error $\\|A-A_{k}\\|$ of its best rank-${k}$ approximation $A_{k}$?",
                        val, skill="svd.apply.lowrank_error", difficulty=difficulty,
                        hints=["Eckart–Young: the best rank-$k$ approximation keeps $\\sigma_1,\\dots,\\sigma_k$. The error is built from the discarded singular values."],
                        explanation=("$\\|A-A_k\\|_F=\\sqrt{\\sum_{i>k}\\sigma_i^2}=" if frob else "$\\|A-A_k\\|_2=\\sigma_{k+1}=") + f"{T(val)}$.")


@register("svd.apply.pca", ["svd.apply"], ("advanced",))
def svd_pca(rng, difficulty):
    a = rng.randint(3, 9)
    b = nz(rng, -(a - 1), a - 1)
    S = sp.Matrix([[a, b], [b, a]])
    lam = sorted([a + abs(b), a - abs(b)], reverse=True)
    if rng.random() < 0.5:
        val = R(lam[0], lam[0] + lam[1])
        return num_question(f"The covariance matrix of centred data is $S={mtex(S)}$. What fraction of the total variance is explained by the first principal component?",
                            val, skill="svd.apply.pca", difficulty=difficulty, hints=["The variances along the principal directions are the eigenvalues of $S$; the total variance is $\\operatorname{tr}S$."],
                            explanation=f"The eigenvalues of $S$ are ${lam[0]}$ and ${lam[1]}$ (eigenvectors $(1,1)$, $(1,-1)$), so the fraction is $\\frac{{{lam[0]}}}{{{lam[0] + lam[1]}}}={T(val)}$.")
    d = sp.Matrix([1, 1]) if b > 0 else sp.Matrix([1, -1])
    return mat_question(f"The covariance matrix of centred data is $S={mtex(S)}$. Find the first principal direction (any non-zero multiple is accepted).", d,
                        vector=True, mode="proportional", skill="svd.apply.pca", difficulty=difficulty,
                        hints=["The first principal direction is the eigenvector of $S$ for the largest eigenvalue."],
                        explanation=f"The eigenvalues are ${a + abs(b)}$ for ${vtex(d)}$ and ${a - abs(b)}$ for the orthogonal direction.")


@register("svd.iter.norm_bound", ["svd.iter"], ("intermediate",))
def svd_iter_norm_bound(rng, difficulty):
    B = sp.Matrix([[R(rng.randint(-3, 3), 10), R(rng.randint(-3, 3), 10)], [R(rng.randint(-3, 3), 10), R(rng.randint(-3, 3), 10)]])
    which = rng.choice([1, "inf"])
    sums = [sum(abs(B[i, j]) for j in range(2)) for i in range(2)] if which == "inf" else [sum(abs(B[i, j]) for i in range(2)) for j in range(2)]
    val = max(sums)
    if val == 0:
        B[0, 0] = R(1, 5)
        val = max(R(1, 5), val)
    return num_question(f"Compute the operator norm $\\|B\\|_{{{_P_TEX[which]}}}$ of $B={mtex(B)}$. Does the iteration $x_{{k+1}}=Bx_k+c$ converge for every start (is it below $1$)?"
                        " Enter the norm.", val, skill="svd.iter.norm_bound", difficulty=difficulty,
                        hints=["$\\|B\\|_\\infty$ is the maximal absolute row sum, $\\|B\\|_1$ the maximal absolute column sum."],
                        explanation=f"The absolute {'row' if which == 'inf' else 'column'} sums are ${', '.join(T(s) for s in sums)}$; the maximum is ${T(val)}<1$, so the iteration converges.")


@register("svd.iter.error_bound", ["svd.iter"], ("advanced",))
def svd_iter_error_bound(rng, difficulty):
    c = R(rng.choice([1, 1, 2, 3]), rng.choice([2, 3, 4, 5]))
    if c >= 1:
        c = R(1, 2)
    k = rng.randint(2, 4)
    delta = rng.randint(1, 6)
    val = c ** k / (1 - c) * delta
    return num_question(f"Let $\\|B\\|={T(c)}<1$ and $\\|x_1-x_0\\|={delta}$ for the iteration $x_{{k+1}}=Bx_k+c_0$ with fixed point $x^*$. "
                        f"Use $\\|x_k-x^*\\|\\le\\dfrac{{\\|B\\|^k}}{{1-\\|B\\|}}\\|x_1-x_0\\|$ to bound the error for $k={k}$.", val, skill="svd.iter.error_bound",
                        difficulty=difficulty, hints=["Substitute the three numbers into the bound."],
                        explanation=f"$\\dfrac{{({T(c)})^{{{k}}}}}{{1-{T(c)}}}\\cdot{delta}={T(val)}$.")


@register("svd.iter.jacobi", ["svd.iter"], ("intermediate",))
def svd_iter_jacobi(rng, difficulty):
    while True:
        A = sp.Matrix([[rng.randint(3, 6), rng.randint(-2, 2)], [rng.randint(-2, 2), rng.randint(3, 6)]])
        if abs(A[0, 1]) < A[0, 0] and abs(A[1, 0]) < A[1, 1] and A[0, 1] != 0 and A[1, 0] != 0:
            break
    rhs = _ivec(rng, 2, -6, 8)
    x = sp.zeros(2, 1)
    xs = [x]
    for _ in range(2):
        x = sp.Matrix([(rhs[i] - sum(A[i, j] * x[j] for j in range(2) if j != i)) / A[i, i] for i in range(2)])
        xs.append(x)
    if all(v == 0 for v in xs[2]):
        rhs = rhs + sp.Matrix([A[0, 0], 0])
        return svd_iter_jacobi(rng, difficulty)
    return mat_question(f"Perform two Jacobi iterations for $Ax=b$ with $A={mtex(A)}$, $b={vtex(rhs)}$ starting at $x_0=(0,0)^T$. Find $x_2$.", xs[2], vector=True,
                        skill="svd.iter.jacobi", difficulty=difficulty,
                        hints=["Jacobi: $x^{(k+1)}_i=\\big(b_i-\\sum_{j\\ne i}a_{ij}x^{(k)}_j\\big)/a_{ii}$, using only the old vector."],
                        explanation=f"$x_1={mtex(xs[1])}$ and $x_2={mtex(xs[2])}$.")


# =================================================================================================
# Probability
# =================================================================================================

def _fmt_set(s):
    return "\\emptyset" if not s else "\\{" + ",".join(str(i) for i in sorted(s)) + "\\}"


def _collection_tex(F):
    return ",\\ ".join(_fmt_set(s) for s in sorted(F, key=lambda s: (len(s), sorted(s))))


def _sigma_status(F, omega):
    F = set(F)
    comp = all(frozenset(omega - s) in F for s in F)
    union = all((a | b) in F for a in F for b in F)
    has_omega = frozenset(omega) in F
    return has_omega, comp, union


def _unions(blocks):
    out = set()
    for r in range(len(blocks) + 1):
        for c in itertools.combinations(blocks, r):
            out.add(frozenset().union(*c) if c else frozenset())
    return out


def _random_partition(rng, omega, k):
    while True:
        assign = {x: rng.randrange(k) for x in omega}
        if len(set(assign.values())) == k:
            return [frozenset(x for x in omega if assign[x] == i) for i in range(k)]


def _sigma_case(rng, want):
    omega = frozenset(range(1, 5))
    for _ in range(500):
        if want == "sigma":
            F = _unions(_random_partition(rng, omega, rng.choice([2, 3])))
        elif want == "complement":
            base = _unions(_random_partition(rng, omega, rng.choice([2, 3])))
            F = base - {rng.choice([s for s in base if s and s != omega])}
        else:
            A = frozenset(rng.sample(sorted(omega), 2))
            C = frozenset(rng.sample(sorted(omega), 2))
            if len(A & C) != 1:
                continue
            F = {frozenset(), omega, A, omega - A, C, omega - C}
        has_omega, comp, union = _sigma_status(F, omega)
        status = "sigma" if (has_omega and comp and union) else ("complement" if has_omega and not comp and union else
                                                                 ("union" if has_omega and comp and not union else None))
        if status == want:
            return omega, F
    raise RuntimeError(want)


_SIGMA_WHY = {"sigma": "It contains $\\Omega$, is closed under complements and under unions, so it is a σ-algebra.",
              "complement": "Some set has no complement in the collection, so closure under complements fails.",
              "union": "The union of two sets of the collection is missing, so closure under unions fails."}


@register("prob.space.sigma_check", ["prob.space"], ("beginner", "intermediate"), "conceptual")
def prob_sigma_check(rng, difficulty):
    want = rng.choice(["sigma", "complement", "union"])
    omega, F = _sigma_case(rng, want)
    if want == "complement":
        miss = next(s for s in F if frozenset(omega - s) not in F)
        why = f"The complement ${_fmt_set(omega - miss)}$ of ${_fmt_set(miss)}$ is not in the collection: closure under complements fails."
    elif want == "union":
        a, b = next((a, b) for a in F for b in F if (a | b) not in F)
        why = f"${_fmt_set(a)}\\cup{_fmt_set(b)}={_fmt_set(a | b)}$ is not in the collection: closure under unions fails."
    else:
        why = _SIGMA_WHY[want]
    return tf_question(f"On $\\Omega=\\{{1,2,3,4\\}}$ the collection $\\mathcal F=\\{{{_collection_tex(F)}\\}}$ is a σ-algebra.", want == "sigma",
                       skill="prob.space.sigma_check", difficulty=difficulty,
                       hints=["Check $\\Omega\\in\\mathcal F$, closure under complements and closure under unions of two sets."], explanation=why)


@register("prob.space.sigma_axiom", ["prob.space"], ("intermediate",), "conceptual")
def prob_sigma_axiom(rng, difficulty):
    want = rng.choice(["sigma", "complement", "union"])
    omega, F = _sigma_case(rng, want)
    labels = {"sigma": "It is a σ-algebra.", "complement": "It is not closed under complements.", "union": "It is not closed under unions."}
    return mc_question(rng, f"On $\\Omega=\\{{1,2,3,4\\}}$ let $\\mathcal F=\\{{{_collection_tex(F)}\\}}$. Which statement is correct?", labels[want],
                       [v for k, v in labels.items() if k != want], explanation=_SIGMA_WHY[want], skill="prob.space.sigma_axiom", difficulty=difficulty,
                       hints=["Take the complement of every set and the union of every pair, and see whether the result is in $\\mathcal F$."])


@register("prob.space.generated_count", ["prob.space"], ("beginner", "advanced"))
def prob_generated_count(rng, difficulty):
    if difficulty == "beginner":
        n = rng.randint(4, 7)
        k = rng.randint(2, 4)
        blocks = _random_partition(rng, frozenset(range(1, n + 1)), k)
        txt = ", ".join(_fmt_set(b) for b in sorted(blocks, key=sorted))
        return num_question(f"The set $\\Omega=\\{{1,\\dots,{n}\\}}$ is partitioned into ${txt}$. How many elements does the σ-algebra generated by the partition have?",
                            2 ** k, skill="prob.space.generated_count", difficulty=difficulty,
                            hints=["Its elements are exactly the unions of blocks (including the empty union)."], explanation=f"There are $k={k}$ blocks, hence $2^{k}={2 ** k}$ sets.")
    n = rng.randint(5, 7)
    omega = frozenset(range(1, n + 1))
    while True:
        A = frozenset(rng.sample(sorted(omega), rng.randint(1, n - 1)))
        B = frozenset(rng.sample(sorted(omega), rng.randint(1, n - 1)))
        atoms = [s for s in (A & B, A - B, B - A, omega - (A | B)) if s]
        if A != B and len(atoms) >= 3:
            break
    return num_question(f"On $\\Omega=\\{{1,\\dots,{n}\\}}$ let $A={_fmt_set(A)}$ and $B={_fmt_set(B)}$. How many elements does the smallest σ-algebra containing $A$ and $B$ have?",
                        2 ** len(atoms), skill="prob.space.generated_count", difficulty=difficulty,
                        hints=["Split $\\Omega$ into the non-empty cells $A\\cap B$, $A\\setminus B$, $B\\setminus A$, $(A\\cup B)^c$; the σ-algebra is generated by this partition."],
                        explanation=f"The non-empty cells are {', '.join('$' + _fmt_set(s) + '$' for s in atoms)}: ${len(atoms)}$ cells, so $2^{len(atoms)}={2 ** len(atoms)}$ sets.")


@register("prob.space.inclusion_exclusion", ["prob.space"], ("beginner",))
def prob_inclusion_exclusion(rng, difficulty):
    pa, pb = R(rng.randint(2, 8), 10), R(rng.randint(2, 8), 10)
    lo = max(0, pa + pb - 1)
    hi = min(pa, pb)
    pab = R(rng.randint(int(lo * 20) + 1, int(hi * 20) - 1 if hi * 20 - 1 > lo * 20 + 1 else int(lo * 20) + 1), 20) if hi > lo else lo
    pab = max(lo, min(pab, hi))
    what = rng.choice(["union", "neither"])
    if what == "union":
        val, txt = pa + pb - pab, "$P(A\\cup B)$"
    else:
        val, txt = 1 - (pa + pb - pab), "$P(A^c\\cap B^c)$"
    return num_question(f"In a probability space $P(A)={T(pa)}$, $P(B)={T(pb)}$ and $P(A\\cap B)={T(pab)}$. Find {txt}.", val, skill="prob.space.inclusion_exclusion",
                        difficulty=difficulty, hints=["$P(A\\cup B)=P(A)+P(B)-P(A\\cap B)$ and $P(E^c)=1-P(E)$."],
                        explanation=f"$P(A\\cup B)={T(pa)}+{T(pb)}-{T(pab)}={T(pa + pb - pab)}$" + ("." if what == "union" else f", so $P(A^c\\cap B^c)=1-{T(pa + pb - pab)}={T(val)}$."))


_DICE = [("the sum is $8$", lambda a, b: a + b == 8), ("the sum is at least $10$", lambda a, b: a + b >= 10),
         ("the first die shows $6$", lambda a, b: a == 6), ("both dice are even", lambda a, b: a % 2 == 0 and b % 2 == 0),
         ("the dice show different numbers", lambda a, b: a != b), ("the larger number is $5$", lambda a, b: max(a, b) == 5),
         ("at least one die shows $6$", lambda a, b: 6 in (a, b)), ("the sum is even", lambda a, b: (a + b) % 2 == 0),
         ("the sum is at most $5$", lambda a, b: a + b <= 5), ("the first die is odd", lambda a, b: a % 2 == 1)]
_OUTCOMES = [(a, b) for a in range(1, 7) for b in range(1, 7)]


def _count(*preds):
    return sum(all(p(a, b) for p in preds) for a, b in _OUTCOMES)


@register("prob.cond.dice", ["prob.cond"], ("beginner", "intermediate"))
def prob_cond_dice(rng, difficulty):
    while True:
        (na, fa), (nb, fb) = rng.sample(_DICE, 2)
        if _count(fa, fb) > 0 and _count(fb) > 0 and _count(fa, fb) < _count(fb):
            break
    val = R(_count(fa, fb), _count(fb))
    return num_question(f"Two fair dice are rolled. Let $A$: {na}, and $B$: {nb}. Find $P(A\\mid B)$.", val, skill="prob.cond.dice", difficulty=difficulty,
                        hints=["$P(A\\mid B)=\\dfrac{P(A\\cap B)}{P(B)}=\\dfrac{|A\\cap B|}{|B|}$ for equally likely outcomes."],
                        explanation=f"$|A\\cap B|={_count(fa, fb)}$ and $|B|={_count(fb)}$ among the $36$ outcomes, so $P(A\\mid B)={T(val)}$.")


@register("prob.cond.independent", ["prob.cond"], ("intermediate",), "conceptual")
def prob_cond_independent(rng, difficulty):
    want = rng.random() < 0.5
    pairs = []
    for (na, fa), (nb, fb) in itertools.combinations(_DICE, 2):
        ca, cb, cab = _count(fa), _count(fb), _count(fa, fb)
        if ca and cb and (cab * 36 == ca * cb) == want:
            pairs.append((na, nb, ca, cb, cab))
    na, nb, ca, cb, cab = rng.choice(pairs)
    why = (f"$P(A)=\\frac{{{ca}}}{{36}}$, $P(B)=\\frac{{{cb}}}{{36}}$ and $P(A\\cap B)=\\frac{{{cab}}}{{36}}$; "
           + (f"$P(A)P(B)=\\frac{{{ca * cb}}}{{1296}}=\\frac{{{cab}}}{{36}}$, so they are independent." if want else
              f"$P(A)P(B)=\\frac{{{ca * cb}}}{{1296}}\\ne\\frac{{{cab}}}{{36}}$, so they are not independent."))
    return tf_question(f"Two fair dice are rolled. The events $A$: {na}, and $B$: {nb}, are independent.", want, skill="prob.cond.independent", difficulty=difficulty,
                       hints=["Compare $P(A\\cap B)$ with $P(A)P(B)$ by counting outcomes."], explanation=why)


def _pct(x):
    return f"{T(x * 100)}\\%"


@register("prob.bayes.total", ["prob.bayes"], ("intermediate",))
def prob_total(rng, difficulty):
    share = rng.choice([(50, 30, 20), (40, 35, 25), (60, 30, 10), (45, 35, 20)])
    rate = rng.choice([(1, 2, 3), (2, 3, 5), (1, 4, 5), (2, 1, 4)])
    shares, rates = [R(s, 100) for s in share], [R(r, 100) for r in rate]
    val = sum(s * r for s, r in zip(shares, rates))
    rows = "; ".join(f"machine {i + 1} makes ${s}\\%$ of the items, of which ${r}\\%$ are defective" for i, (s, r) in enumerate(zip(share, rate)))
    return num_question(f"A factory has three machines: {rows}. An item is chosen at random. What is the probability that it is defective?", val,
                        skill="prob.bayes.total", difficulty=difficulty, hints=["Law of total probability: $P(D)=\\sum_iP(D\\mid M_i)P(M_i)$."],
                        explanation="$P(D)=" + "+".join(f"{T(r)}\\cdot{T(s)}" for s, r in zip(shares, rates)) + f"={T(val)}$.")


@register("prob.bayes.reverse", ["prob.bayes"], ("advanced",))
def prob_bayes_reverse(rng, difficulty):
    if rng.random() < 0.5:
        pv, se, fp = R(rng.choice([1, 2, 5]), 100), R(rng.choice([90, 95, 99]), 100), R(rng.choice([2, 5, 10]), 100)
        pos = se * pv + fp * (1 - pv)
        val = se * pv / pos
        return num_question(f"A disease has prevalence ${_pct(pv)}$. A test is positive for ${_pct(se)}$ of the sick and for ${_pct(fp)}$ of the healthy. "
                            "A person tests positive. What is the probability that the person is sick?", val, skill="prob.bayes.reverse", difficulty=difficulty,
                            hints=["First compute $P(+)$ by the law of total probability, then use Bayes' theorem."],
                            explanation=f"$P(+)={T(se)}\\cdot{T(pv)}+{T(fp)}\\cdot{T(1 - pv)}={T(pos)}$ and $P(D\\mid+)=\\frac{{{T(se * pv)}}}{{{T(pos)}}}={T(val)}$.")
    share = rng.choice([(50, 30, 20), (40, 35, 25), (60, 30, 10)])
    rate = rng.choice([(1, 2, 3), (2, 3, 5), (1, 4, 5)])
    shares, rates = [R(s, 100) for s in share], [R(r, 100) for r in rate]
    pd_ = sum(s * r for s, r in zip(shares, rates))
    j = rng.randrange(3)
    val = shares[j] * rates[j] / pd_
    rows = "; ".join(f"machine {i + 1} makes ${s}\\%$ of the items, of which ${r}\\%$ are defective" for i, (s, r) in enumerate(zip(share, rate)))
    return num_question(f"A factory has three machines: {rows}. A randomly chosen item is defective. What is the probability that it was made by machine {j + 1}?", val,
                        skill="prob.bayes.reverse", difficulty=difficulty, hints=["Bayes: $P(M_j\\mid D)=\\dfrac{P(D\\mid M_j)P(M_j)}{P(D)}$."],
                        explanation=f"$P(D)={T(pd_)}$ and $P(M_{j + 1}\\mid D)=\\frac{{{T(rates[j])}\\cdot{T(shares[j])}}}{{{T(pd_)}}}={T(val)}$.")


@register("prob.bayes.urns", ["prob.bayes"], ("beginner", "intermediate"))
def prob_urns(rng, difficulty):
    r1, b1 = rng.randint(1, 5), rng.randint(1, 5)
    r2, b2 = rng.randint(1, 5), rng.randint(1, 5)
    w = R(rng.choice([1, 1, 2, 3]), rng.choice([2, 3, 4, 5]))
    if w >= 1:
        w = R(1, 2)
    p1, p2 = R(r1, r1 + b1), R(r2, r2 + b2)
    total = w * p1 + (1 - w) * p2
    if difficulty == "beginner":
        return num_question(f"Urn 1 holds {r1} red and {b1} blue balls, urn 2 holds {r2} red and {b2} blue balls. Urn 1 is chosen with probability ${T(w)}$, urn 2 otherwise, and one ball is drawn. "
                            "Find the probability that it is red.", total, skill="prob.bayes.urns", difficulty=difficulty,
                            hints=["Law of total probability over the two urns."], explanation=f"$P(\\text{{red}})={T(w)}\\cdot{T(p1)}+{T(1 - w)}\\cdot{T(p2)}={T(total)}$.")
    val = w * p1 / total
    return num_question(f"Urn 1 holds {r1} red and {b1} blue balls, urn 2 holds {r2} red and {b2} blue balls. Urn 1 is chosen with probability ${T(w)}$, urn 2 otherwise, and one ball is drawn. "
                        "The ball is red. Find the probability that it came from urn 1.", val, skill="prob.bayes.urns", difficulty=difficulty,
                        hints=["Bayes: $P(U_1\\mid\\text{red})=P(\\text{red}\\mid U_1)P(U_1)/P(\\text{red})$."],
                        explanation=f"$P(\\text{{red}})={T(total)}$, so $P(U_1\\mid\\text{{red}})=\\frac{{{T(p1)}\\cdot{T(w)}}}{{{T(total)}}}={T(val)}$.")


# =================================================================================================
# Guided (five-stage) exercises
# =================================================================================================

def _g5(rng, prompt, stages, calc, final, skill, explanation):
    steps = [_stage(rng, i + 1, "x", *s) for i, s in enumerate(stages)]
    steps.append(calc)
    steps.append(_stage(rng, 5, "i", *final))
    return _guided(prompt, steps, skill, "beginner", explanation)


def guided_pd(rng):
    kind = rng.choice(["ok", "nonsym", "notpd"])
    A = _ip_case(rng, kind)
    calc = (num_question(f"Compute $a_{{12}}-a_{{21}}$ for $A={mtex(A)}$.", A[0, 1] - A[1, 0], skill="guided", difficulty="beginner",
                         hints=["Read the two off-diagonal entries."], explanation=f"$a_{{12}}-a_{{21}}={A[0, 1] - A[1, 0]}$.")
            if kind == "nonsym" else
            num_question(f"Compute $\\det A$ for $A={mtex(A)}$.", A.det(), skill="guided", difficulty="beginner", hints=["$\\det A=ad-bc$."],
                         explanation=f"$\\det A={A.det()}$."))
    final = {"ok": "$A$ is symmetric with $a>0$ and $\\det A>0$: it is an inner product.",
             "nonsym": "$A\\ne A^T$: the symmetry axiom fails, so it is not an inner product.",
             "notpd": "$A$ is symmetric, but $a\\le0$ or $\\det A\\le0$: positive definiteness fails, so it is not an inner product."}
    return _g5(
        rng, f"**Guided problem.** Decide whether $\\langle x,y\\rangle_A=\\langle Ax,y\\rangle$ with $$A={mtex(A)}$$ is an inner product on $\\mathbb R^2$.",
        [("What has to be checked?", "Bilinearity, symmetry and positive definiteness of $\\langle Ax,y\\rangle$.",
          ["Only that $\\det A\\ne0$.", "Only that all entries of $A$ are positive.", "Only that $A$ is invertible."],
          "These are the three inner product axioms.", "Recall the definition of an inner product."),
         ("Which conditions on $A$ make $\\langle Ax,y\\rangle$ an inner product?", "$A$ symmetric and positive definite.",
          ["$A$ invertible.", "$A$ with positive entries.", "$A$ with $\\det A=1$."],
          "Bilinearity is automatic; symmetry means $A=A^T$ and positivity means $x^TAx>0$.", "Which axiom does $A$ control?"),
         ("In which order and how do you test a $2\\times2$ matrix?", "First $A=A^T$; then $a>0$ and $\\det A>0$.",
          ["Only $\\operatorname{tr}A>0$.", "Only $a>0$ and $d>0$.", "Only $\\det A>0$."],
          "Sylvester's criterion applies to symmetric matrices only.", "Symmetry first.")],
        calc, (f"With $A={mtex(A)}$ what follows?", final[kind], [v for k, v in final.items() if k != kind], _ip_explanation(A, kind),
               "Use the test from step 3."),
        "guided.pd", _ip_explanation(A, kind))


def guided_svd(rng):
    a, b = _rank1(rng, 2)
    A = a * b.T
    s2 = a.dot(a) * b.dot(b)
    Ap = A.T / s2
    fmt = lambda M: f"${mtex(M)}$"
    wrong = [fmt(A / s2), fmt(A.T), fmt(-Ap)]
    calc = num_question(f"For $A={mtex(A)}=ab^T$ with $a={vtex(a)}$, $b={vtex(b)}$ compute $\\sigma_1^2=\\|a\\|^2\\|b\\|^2$.", s2, skill="guided", difficulty="beginner",
                        hints=["Compute the two squared lengths and multiply."], explanation=f"$\\|a\\|^2={a.dot(a)}$, $\\|b\\|^2={b.dot(b)}$, so $\\sigma_1^2={s2}$.")
    return _g5(
        rng, f"**Guided problem.** Find the Moore–Penrose pseudoinverse of $$A={mtex(A)}.$$",
        [("What kind of matrix is $A$?", "A rank-one matrix: both rows are multiples of each other, so $A=ab^T$.",
          ["An invertible matrix.", "A symmetric positive definite matrix.", "An orthogonal matrix."],
          "$\\det A=0$ and $A\\ne0$, so the rank is $1$ and $A=ab^T$ for a column $a$ and a row $b^T$.", "Compare the rows or compute $\\det A$."),
         ("What does the SVD of $A=ab^T$ look like?", "One singular value $\\sigma_1=\\|a\\|\\|b\\|$ with $u_1=a/\\|a\\|$ and $v_1=b/\\|b\\|$.",
          ["Two equal singular values.", "$\\sigma_1=\\|a\\|+\\|b\\|$.", "The singular values are the entries of $A$."],
          "$A=\\|a\\|\\|b\\|\\,u_1v_1^T$ is already an SVD with a single term.", "Normalise $a$ and $b$."),
         ("How do you get $A^+$?", "$A^+=\\frac1{\\sigma_1}v_1u_1^T=A^T/\\sigma_1^2$.",
          ["$A^+=A^{-1}$.", "$A^+=A^T/\\sigma_1$.", "$A^+=\\sigma_1A^T$."],
          "Invert the non-zero singular value and swap the roles of $u$ and $v$.", "Remember $\\Sigma^+$.")],
        calc, ("Which matrix is $A^+$?", f"$A^+=\\dfrac1{{{s2}}}A^T={fmt(Ap)}$", wrong, f"$A^+=\\frac1{{{s2}}}A^T={mtex(Ap)}$.", "Apply the formula from step 3."),
        "guided.svd", f"$A^+={mtex(Ap)}$.")


def guided_metric(rng):
    k = rng.choice([2, 3])
    t = rng.choice([2, 3, 4]) if k == 3 else rng.choice([2, 3, 4, 5])
    gap = R(1, t ** k)
    q = t ** (k - 1)
    calc = num_question(f"Let $d(x,y)=|x-y|$ and $d^*(x,y)=|x-y|^{{1/{k}}}$. For $|x-y|=\\frac1{{{t ** k}}}$ compute the quotient $d^*(x,y)/d(x,y)$.", q,
                        skill="guided", difficulty="beginner", hints=[f"$d^*=\\left(\\frac1{{{t ** k}}}\\right)^{{1/{k}}}=\\frac1{{{t}}}$."],
                        explanation=f"$d^*=\\frac1{{{t}}}$ and $d=\\frac1{{{t ** k}}}$, so the quotient is ${q}$.")
    return _g5(
        rng, f"**Guided problem.** Show that $d(x,y)=|x-y|$ and $d^*(x,y)=|x-y|^{{1/{k}}}$ are **not** equivalent metrics on $\\mathbb R$.",
        [("What does equivalence of $d$ and $d^*$ mean?", "There are constants $0<m\\le M$ with $m\\,d\\le d^*\\le M\\,d$ for all $x,y$.",
          ["$d=d^*$ for all $x,y$.", "$d^*\\le d$ for all $x,y$.", "Both are metrics."],
          "Equivalent means that the two inequalities hold with fixed constants.", "Recall Definition 2."),
         ("What do you have to find to disprove equivalence?", "Pairs $(x,y)$ for which $d^*/d$ is unbounded above or tends to $0$.",
          ["Pairs with $d(x,y)=0$.", "A pair violating the triangle inequality.", "A single pair with $d^*\\ne d$."],
          "If $d^*/d$ is not bounded, no constants $m,M$ can exist.", "Look at the quotient."),
         ("Which limit should you try?", "$|x-y|\\to0$ (close points), because $d^*$ is a root and roots are large near $0$.",
          ["$|x-y|\\to\\infty$.", "$x\\to0$ with $y$ fixed.", "There is no useful limit."],
          "For a root of order $<1$ the quotient $|x-y|^{1/k-1}$ blows up as $|x-y|\\to0$.", "Roots of small numbers are relatively large.")],
        calc, ("What does the quotient tell you?", "$d^*/d=|x-y|^{1/%d-1}\\to\\infty$ as $y\\to x$, so no constant $M$ exists: not equivalent." % k,
               ["$d^*/d$ is bounded, so they are equivalent.", "$d^*/d\\to0$ as $y\\to x$, so no $m>0$ exists.", "The quotient is constant."],
               "As the points get close the quotient grows beyond every bound.", "Follow the numbers from step 4."),
        "guided.metric", "The quotient is unbounded as $y\\to x$.")


def guided_norm(rng):
    n = rng.randint(2, 9)
    p, q = rng.choice([(1, 2), (2, "inf"), (1, "inf")])
    M = {(1, 2): sp.sqrt(n), (2, "inf"): sp.sqrt(n), (1, "inf"): sp.Integer(n)}[(p, q)]
    one = sp.Matrix([1] * n)
    calc = num_question(f"For $x=(1,\\dots,1)\\in\\mathbb R^{{{n}}}$ compute $\\|x\\|_{{{_P_TEX[p]}}}/\\|x\\|_{{{_P_TEX[q]}}}$.", M, skill="guided", difficulty="beginner",
                        hints=[f"$\\|x\\|_1={n}$, $\\|x\\|_2=\\sqrt{{{n}}}$, $\\|x\\|_\\infty=1$."], explanation=f"The quotient is ${T(M)}$.")
    return _g5(
        rng, f"**Guided problem.** Find the smallest constant $M$ with $\\|x\\|_{{{_P_TEX[p]}}}\\le M\\|x\\|_{{{_P_TEX[q]}}}$ for all $x\\in\\mathbb R^{{{n}}}$.",
        [("What is asked?", "The best constant in a norm inequality, i.e. the largest possible value of $\\|x\\|_%s/\\|x\\|_%s$." % (_P_TEX[p], _P_TEX[q]),
          ["Whether the norms are equal.", "The angle between two vectors.", "A vector of minimal norm."],
          "The smallest valid $M$ is the supremum of the quotient over $x\\ne0$.", "Read the question again."),
         ("Which general facts do you know?", "$\\|x\\|_\\infty\\le\\|x\\|_2\\le\\|x\\|_1$, and each bound can be reversed with a factor depending on $n$.",
          ["$\\|x\\|_1\\le\\|x\\|_\\infty$ for all $x$.", "All $p$-norms coincide.", "$\\|x\\|_2\\le\\|x\\|_\\infty$ for all $x$."],
          "The unit balls are nested: diamond inside disc inside square.", "Think of the unit balls."),
         ("How do you find the extremal vector?", "Try $e_1$ and $(1,\\dots,1)$; the quotient is largest for the vector with all entries equal in modulus.",
          ["Try $x=0$.", "Try only $e_1$.", "Differentiate $\\|x\\|_1$."],
          "Cauchy–Schwarz is sharp exactly for such constant vectors.", "Which vector makes the inequality sharp?")],
        calc, (f"Hence the best constant is", f"$M={T(M)}$, attained for $x=(1,\\dots,1)$.",
               [f"$M={T(M + 1)}$.", f"$M={T(1)}$ for every pair of norms.", f"$M={T(M * 2)}$."],
               "The inequality holds with $M$ by Cauchy–Schwarz and equality is attained.", "Use the value from step 4."),
        "guided.norm", f"$M={T(M)}$.")


def guided_prob(rng):
    pv, se, fp = R(rng.choice([1, 2, 5]), 100), R(rng.choice([90, 95, 99]), 100), R(rng.choice([2, 5, 10]), 100)
    pos = se * pv + fp * (1 - pv)
    val = se * pv / pos
    calc = num_question(f"Compute $P(+)=P(+\\mid D)P(D)+P(+\\mid D^c)P(D^c)$ with $P(D)={T(pv)}$, $P(+\\mid D)={T(se)}$, $P(+\\mid D^c)={T(fp)}$.", pos,
                        skill="guided", difficulty="beginner", hints=["Multiply and add."], explanation=f"$P(+)={T(se * pv)}+{T(fp * (1 - pv))}={T(pos)}$.")
    return _g5(
        rng, f"**Guided problem.** A disease has prevalence ${_pct(pv)}$; the test is positive for ${_pct(se)}$ of the sick and for ${_pct(fp)}$ of the healthy. "
             "What is the probability of being sick after a positive test?",
        [("What is asked?", "$P(D\\mid+)$, the probability of disease given a positive test.", ["$P(+\\mid D)$.", "$P(D)$.", "$P(+)$."],
          "The condition is the test result, not the disease.", "Which event is given?"),
         ("Which events form a partition?", "$D$ and $D^c$ (sick and healthy).", ["$+$ and $-$.", "$D$ and $+$.", "$D$ and $D$."],
          "The partition must split $\\Omega$ into disjoint events covering everything.", "Every person is sick or healthy."),
         ("Which formula do you need?", "Bayes: $P(D\\mid+)=\\dfrac{P(+\\mid D)P(D)}{P(+)}$ with $P(+)$ from total probability.",
          ["$P(D\\mid+)=P(+\\mid D)$.", "$P(D\\mid+)=P(D)+P(+)$.", "$P(D\\mid+)=P(+\\mid D)P(+)$."],
          "Bayes' theorem reverses the conditioning.", "Definition of conditional probability.")],
        calc, ("What is $P(D\\mid+)$?", f"$P(D\\mid+)=\\dfrac{{{T(se * pv)}}}{{{T(pos)}}}={T(val)}$.",
               [f"$P(D\\mid+)={T(se)}$.", f"$P(D\\mid+)={T(pv)}$.", f"$P(D\\mid+)={T(pos)}$."],
               f"$P(D\\mid+)=\\frac{{{T(se * pv)}}}{{{T(pos)}}}={T(val)}$.", "Divide the numerator by $P(+)$."),
        "guided.prob", f"$P(D\\mid+)={T(val)}$.")


def guided_gs(rng):
    u1, u2 = _indep_vectors(rng, 2, 3)
    c = R(u2.dot(u1), u1.dot(u1))
    v2 = u2 - c * u1
    wrong = [vtex(u2 - u1), vtex(u2), vtex(u2 + c * u1)]
    calc = num_question(f"Compute $c=\\dfrac{{\\langle u_2,v_1\\rangle}}{{\\langle v_1,v_1\\rangle}}$ for $u_1=v_1={vtex(u1)}$, $u_2={vtex(u2)}$.", c, skill="guided",
                        difficulty="beginner", hints=["Both inner products are dot products."], explanation=f"$c=\\frac{{{u2.dot(u1)}}}{{{u1.dot(u1)}}}={T(c)}$.")
    return _g5(
        rng, f"**Guided problem.** Apply one step of the Gram–Schmidt process to $u_1={vtex(u1)}$, $u_2={vtex(u2)}$ and find $v_2$ (without normalising).",
        [("What should $v_2$ satisfy?", "$v_2\\perp v_1$ and $\\operatorname{span}(v_1,v_2)=\\operatorname{span}(u_1,u_2)$.",
          ["$v_2=u_2$.", "$v_2$ is a unit vector parallel to $u_1$.", "$v_2=u_1+u_2$."],
          "Gram–Schmidt produces orthogonal vectors spanning the same subspaces.", "Orthogonality and span are the goals."),
         ("What do you remove from $u_2$?", "Its component (projection) along $v_1$.", ["Its component along $e_1$.", "Its length.", "The whole of $u_1$."],
          "The remainder after subtracting the projection is orthogonal to $v_1$.", "Think of a perpendicular."),
         ("Which formula gives $v_2$?", "$v_2=u_2-\\dfrac{\\langle u_2,v_1\\rangle}{\\langle v_1,v_1\\rangle}v_1$.",
          ["$v_2=u_2-\\langle u_2,v_1\\rangle v_1$ always.", "$v_2=u_2/\\|u_2\\|$.", "$v_2=u_2+u_1$."],
          "The division is needed because $v_1$ is not a unit vector.", "Projection formula.")],
        calc, ("Which vector is $v_2$?", f"$v_2={vtex(v2)}$", [f"$v_2={w}$" for w in wrong], f"$v_2={vtex(u2)}-{T(c)}{vtex(u1)}={vtex(v2)}$.",
               "Subtract $c\\,v_1$ from $u_2$."),
        "guided.gs", f"$v_2={vtex(v2)}$.")


GUIDED.update({"pd": guided_pd, "svd": guided_svd, "metric": guided_metric, "norm": guided_norm, "prob": guided_prob, "gs": guided_gs})
