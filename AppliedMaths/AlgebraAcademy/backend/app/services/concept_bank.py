"""Curated, standard linear-algebra knowledge used for *supplementary* material.

Everything here is clearly labelled in the UI as "Supplementary (not from your lecture)". It is used
(1) to add intuition / common mistakes / connections next to the lecturer's own definitions and
(2) as a bank of conceptual true/false statements. Only textbook-standard, verified facts belong here.
Lecture-specific definitions always come from the uploaded material, never from this file.
"""
from __future__ import annotations

# Keyword -> skill tag. Matching is case-insensitive on topic titles/lecture text (English + Hungarian).
TAG_KEYWORDS: list[tuple[str, str]] = [
    (r"characteristic|karakterisztikus", "eigen.char_poly"),
    (r"eigenvalue|sajátérték", "eigen.eigenvalues"),
    (r"eigenvector|sajátvektor", "eigen.eigenvector"),
    (r"eigenspace|multiplicity|sajátaltér|multiplicitás", "eigen.multiplicity"),
    (r"diagonali[sz]|diagonalizál", "eigen.diagonalizable"),
    (r"eigen|sajátérték|sajátvektor", "eigen"),
    (r"similar|hasonló", "similar"),
    (r"determinant|determináns", "det"),
    (r"inverse|inverz|invertible|invertálható", "inverse"),
    (r"\brank\b|nullity|rang\b|defektus", "rank"),
    (r"independen|függetlens", "indep"),
    (r"\bspan\b|generating|generátor|generated|kifeszít", "span"),
    (r"basis|bases|dimension|bázis|dimenzió", "basis"),
    (r"subspace|altér", "subspace"),
    (r"kernel|\brange\b|\bimage\b|linear transformation|linear map|lineáris leképezés|\bmag\b|\bkép\b", "linmap"),
    (r"change of basis|coordinate|koordináta|bázistranszformáció", "basis.coordinates"),
    (r"linear combination|lineáris kombináció", "lincomb"),
    (r"vector space|vektortér", "vspace"),
]

# Supplementary teaching text per tag family.
SUPPLEMENTS: dict[str, dict] = {
    "vspace": {
        "intuition": "A vector space is any collection of objects that can be added and scaled while behaving like arrows in the plane: no matter how you combine them with these two operations you never leave the collection, and the usual algebraic laws hold. The axioms are exactly the rules needed so that 'linear' reasoning works.",
        "mistakes": ["Checking only closure and forgetting that the zero vector and additive inverses must exist.", "Assuming that a set of 'vectors' with a different addition rule is automatically a vector space: the operations are part of the definition."],
        "connections": "Every later chapter takes place inside a vector space: independence, bases and linear maps are all statements about how vectors in a vector space combine."
    },
    "subspace": {
        "intuition": "A subspace is a vector space sitting inside a bigger one. To test it you do not recheck all axioms: it is enough that the set is non-empty (contains $0$) and closed under addition and scalar multiplication. Geometrically, in $\\mathbb R^3$ the subspaces are the origin, lines through the origin, planes through the origin and the whole space.",
        "mistakes": ["Forgetting that a subspace must contain $0$: a plane not passing through the origin is not a subspace.", "Testing closure with one example instead of with arbitrary vectors and scalars."],
        "connections": "Kernels, ranges, spans and eigenspaces are all subspaces; recognising this is how dimension arguments are built."
    },
    "lincomb": {
        "intuition": "A linear combination is a 'recipe': pick scalars, scale some vectors and add. Asking whether $b$ is a linear combination of $v_1,\\dots,v_k$ is the same as asking whether the system $x_1v_1+\\dots+x_kv_k=b$ has a solution.",
        "mistakes": ["Allowing the scalars to depend on the vectors in a hidden way; the coefficients are plain numbers.", "Treating the zero vector as not being a linear combination: take all coefficients $0$."],
        "connections": "Spans are sets of linear combinations; independence asks whether $0$ is a linear combination in only one way."
    },
    "indep": {
        "intuition": "Vectors are linearly independent when none of them is redundant: no vector can be built from the others. Equivalently the only way to combine them to get $0$ is with all coefficients $0$.",
        "mistakes": ["Pairwise non-parallel vectors are not necessarily independent (three vectors in a plane are always dependent).", "Looking only at one non-trivial relation: a single non-trivial relation is enough to show dependence, but to show independence you must exclude all of them."],
        "connections": "A basis is an independent generating system; the rank of a matrix is the maximal number of independent columns."
    },
    "span": {
        "intuition": "The span of some vectors is everything you can reach by combining them. It is always a subspace, the smallest one containing the vectors. A generating system may contain redundant vectors; a basis does not.",
        "mistakes": ["Confusing the span (a set of vectors) with the list of generators.", "Assuming more generators means a bigger span: redundant vectors add nothing."],
        "connections": "A basis is a generating system that is also independent; dimension counts the vectors in any basis."
    },
    "basis": {
        "intuition": "A basis is a coordinate system: every vector can be written in exactly one way as a combination of the basis vectors, and the coefficients are its coordinates. All bases of a space have the same number of elements — the dimension.",
        "mistakes": ["Choosing $n$ vectors in an $n$-dimensional space and assuming they form a basis without checking independence.", "Believing a basis is unique: only its size is."],
        "connections": "Matrices of linear maps depend on the chosen bases; change of basis relates different matrix representations of the same map."
    },
    "similar": {
        "intuition": "Two square matrices are similar when they describe the same linear map in different bases: $B=S^{-1}AS$ where the columns of $S$ are the new basis vectors written in the old basis. Similar matrices are therefore 'the same map seen from different coordinate systems', so everything that does not depend on the basis (determinant, trace, rank, eigenvalues) is shared.",
        "mistakes": ["Writing $B=SAS^{-1}$ or $B=S^{-1}AS^{-1}$: the factors $S^{-1}$ and $S$ must sit on opposite sides in this order (as in the lecture's convention).", "Believing that equal determinant and trace imply similarity: these are only necessary conditions ($I$ and $\\begin{pmatrix}1&1\\\\0&1\\end{pmatrix}$ are not similar).", "Assuming similar matrices share eigenvectors: they share eigenvalues, but the eigenvectors are transformed by $S$."],
        "connections": "A matrix is diagonalizable exactly when it is similar to a diagonal matrix; then $A^k=SD^kS^{-1}$ is easy to compute."
    },
    "linmap": {
        "intuition": "A linear map respects the structure of vector spaces: it sends sums to sums and scalar multiples to scalar multiples. The kernel records what the map collapses to $0$ (loss of information); the range records what it can reach. Rank–nullity says: dimension of the domain $=$ nullity $+$ rank.",
        "mistakes": ["Calling $x\\mapsto x+1$ linear: every linear map sends $0$ to $0$.", "Mixing up the kernel (a subspace of the domain) with the range (a subspace of the codomain)."],
        "connections": "A map is injective exactly when its kernel is $\\{0\\}$, and surjective exactly when its range is the whole codomain."
    },
    "rank": {
        "intuition": "The rank of a matrix is the number of independent columns (equivalently independent rows): the dimension of the information the matrix keeps. Row reduction does not change the rank, so you can read it off the echelon form as the number of pivots.",
        "mistakes": ["Counting non-zero rows before the matrix is fully in echelon form.", "Forgetting that rank is at most $\\min(m,n)$."],
        "connections": "Rank–nullity: $\\operatorname{rank}A+\\dim\\ker A=n$ for an $m\\times n$ matrix."
    },
    "det": {
        "intuition": "For a square matrix the determinant measures how the linear map scales (signed) volume. It is zero exactly when the map flattens space, i.e. when the matrix is singular. Row swaps flip the sign, scaling a row scales the determinant, adding a multiple of one row to another changes nothing.",
        "mistakes": ["Assuming $\\det(A+B)=\\det A+\\det B$; only the product rule $\\det(AB)=\\det A\\det B$ holds.", "Forgetting that $\\det(kA)=k^n\\det A$ for an $n\\times n$ matrix.", "Sign errors in cofactor expansion (checkerboard of signs)."],
        "connections": "$A$ is invertible exactly when $\\det A\\neq 0$; eigenvalues are the roots of $\\det(A-\\lambda I)$."
    },
    "inverse": {
        "intuition": "The inverse undoes what the matrix does. It exists only if no information is lost, i.e. $\\det A\\ne 0$, equivalently rank $n$. For $2\\times2$: swap the diagonal, negate the off-diagonal, divide by the determinant.",
        "mistakes": ["Writing $(AB)^{-1}=A^{-1}B^{-1}$: the order reverses, $(AB)^{-1}=B^{-1}A^{-1}$.", "Dividing by a matrix; there is no such operation, you multiply by the inverse on the correct side."],
        "connections": "Solving $Ax=b$ with invertible $A$ gives $x=A^{-1}b$; invertibility is equivalent to nonzero determinant and to $0$ not being an eigenvalue."
    },
    "eigen": {
        "intuition": "An eigenvector is a direction that the matrix only stretches (or flips) instead of rotating: $Av=\\lambda v$. The eigenvalue $\\lambda$ is the stretch factor. Eigenvectors turn a complicated map into independent one-dimensional scalings.",
        "mistakes": ["Allowing $v=0$: eigenvectors are non-zero by definition (eigenvalues may be $0$).", "Forgetting that every non-zero multiple of an eigenvector is also an eigenvector.", "Confusing algebraic multiplicity (root multiplicity in the characteristic polynomial) with geometric multiplicity (dimension of the eigenspace); always $1\\le g\\le a$."],
        "connections": "A matrix is diagonalizable exactly when it has $n$ independent eigenvectors, i.e. when for every eigenvalue the geometric multiplicity equals the algebraic one."
    },
}

# Conceptual true/false statements: (tag, statement, truth, justification, difficulty)
STATEMENTS: list[tuple[str, str, bool, str, str]] = [
    ("vspace", "Every vector space contains a zero vector.", True, "Axiom: there is an element $0$ with $v+0=v$ for all $v$. Equivalently $0\\cdot v=0$ lies in every vector space.", "beginner"),
    ("vspace", "The set of all polynomials of degree exactly $2$ is a vector space under the usual operations.", False, "It is not closed under addition: $(x^2)+(-x^2)=0$ has degree $0$ (and the zero polynomial is not in the set).", "intermediate"),
    ("vspace", "The set of all $2\\times 2$ real matrices is a vector space of dimension $4$ under matrix addition and scalar multiplication.", True, "The four matrix units $E_{11},E_{12},E_{21},E_{22}$ form a basis.", "beginner"),
    ("subspace", "The set $\\{(x,y)\\in\\mathbb R^2 : x+y=1\\}$ is a subspace of $\\mathbb R^2$.", False, "It does not contain $(0,0)$; a subspace must contain the zero vector.", "beginner"),
    ("subspace", "The set $\\{(x,y)\\in\\mathbb R^2 : xy=0\\}$ is a subspace of $\\mathbb R^2$.", False, "$(1,0)$ and $(0,1)$ are in the set but $(1,0)+(0,1)=(1,1)$ is not: not closed under addition.", "intermediate"),
    ("subspace", "The set $\\{(x,y,z)\\in\\mathbb R^3 : x+2y-z=0\\}$ is a subspace of $\\mathbb R^3$.", True, "It is the solution set of a homogeneous linear equation: contains $0$ and is closed under addition and scalar multiplication (it is a plane through the origin).", "beginner"),
    ("subspace", "The union of two subspaces of a vector space is always a subspace.", False, "The $x$-axis and the $y$-axis are subspaces of $\\mathbb R^2$ but $(1,0)+(0,1)=(1,1)$ lies in neither.", "advanced"),
    ("subspace", "The intersection of two subspaces of a vector space is always a subspace.", True, "$0$ lies in both, and sums and scalar multiples of vectors in both stay in both.", "intermediate"),
    ("lincomb", "The zero vector is a linear combination of any vectors $v_1,\\dots,v_k$.", True, "Choose all coefficients equal to $0$.", "beginner"),
    ("indep", "Any list of vectors that contains the zero vector is linearly dependent.", True, "$1\\cdot 0+0\\cdot v_2+\\dots=0$ is a non-trivial relation.", "beginner"),
    ("indep", "Three vectors in $\\mathbb R^2$ can be linearly independent.", False, "$\\dim\\mathbb R^2=2$, and an independent list has at most $\\dim V$ vectors.", "beginner"),
    ("indep", "If $v_1,v_2,v_3$ are pairwise non-parallel, they are linearly independent.", False, "Three pairwise non-parallel vectors in one plane are dependent, e.g. $(1,0),(0,1),(1,1)$.", "intermediate"),
    ("indep", "Two vectors are linearly dependent if and only if one is a scalar multiple of the other.", True, "$a v+b w=0$ with $(a,b)\\ne(0,0)$ lets you solve for one vector in terms of the other.", "intermediate"),
    ("span", "The span of a set of vectors is always a subspace.", True, "It contains $0$ and a sum or multiple of linear combinations is again a linear combination.", "beginner"),
    ("span", "Adding a vector to a generating system can never make its span smaller.", True, "The old combinations are still available, so the span can only stay equal or grow.", "intermediate"),
    ("basis", "All bases of a finite-dimensional vector space have the same number of elements.", True, "This common size is by definition the dimension.", "beginner"),
    ("basis", "Any $n$ vectors in an $n$-dimensional vector space form a basis.", False, "They must also be linearly independent (or span); e.g. $(1,0),(2,0)$ in $\\mathbb R^2$.", "intermediate"),
    ("basis", "In an $n$-dimensional space, $n$ linearly independent vectors always form a basis.", True, "An independent list of length $\\dim V$ must span $V$.", "intermediate"),
    ("basis", "The coordinates of a vector with respect to a fixed basis are unique.", True, "If two combinations gave the same vector, their difference would be a non-trivial relation among basis vectors.", "intermediate"),
    ("similar", "Every square matrix is similar to itself.", True, "$A=I^{-1}AI$.", "beginner"),
    ("similar", "Similar matrices have the same determinant.", True, "If $B=S^{-1}AS$ then $\\det B=\\det S^{-1}\\det A\\det S=\\det A$.", "beginner"),
    ("similar", "If $A$ and $B$ are similar, then $A=B$.", False, "$\\begin{pmatrix}2&1\\\\1&2\\end{pmatrix}$ is similar to $\\begin{pmatrix}3&0\\\\0&1\\end{pmatrix}$, but the two matrices are different.", "beginner"),
    ("similar", "If $A$ is similar to $B$, then $B$ is similar to $A$.", True, "From $B=S^{-1}AS$ we get $A=(S^{-1})^{-1}BS^{-1}$.", "intermediate"),
    ("similar", "Similar matrices have the same rank and the same trace.", True, "Rank, trace and determinant are invariants of similarity.", "intermediate"),
    ("similar", "Similar matrices have the same eigenvalues.", True, "$\\det(S^{-1}AS-\\lambda I)=\\det\\big(S^{-1}(A-\\lambda I)S\\big)=\\det(A-\\lambda I)$.", "intermediate"),
    ("similar", "Similar matrices always have the same eigenvectors.", False, "$v$ is an eigenvector of $B=S^{-1}AS$ iff $Sv$ is an eigenvector of $A$; the eigenvectors are transformed by $S$, not preserved.", "intermediate"),
    ("similar", "If $A$ and $B$ are similar and $A$ is invertible, then $B$ is invertible.", True, "$\\det B=\\det A\\ne0$.", "intermediate"),
    ("similar", "Two $2\\times2$ matrices with the same determinant and the same trace are always similar.", False, "$I_2$ and $\\begin{pmatrix}1&1\\\\0&1\\end{pmatrix}$ both have determinant $1$ and trace $2$, but $S^{-1}I_2S=I_2$ for every $S$, so $I_2$ is similar only to itself.", "advanced"),
    ("similar", "Two matrices with the same characteristic polynomial are always similar.", False, "$I_2$ and $\\begin{pmatrix}1&1\\\\0&1\\end{pmatrix}$ both have characteristic polynomial $(\\lambda-1)^2$, but they are not similar.", "advanced"),
    ("similar", "If $B=S^{-1}AS$, then $B^k=S^{-1}A^kS$ for every $k\\ge0$.", True, "In the product $(S^{-1}AS)\\cdots(S^{-1}AS)$ every inner $SS^{-1}$ equals $I$.", "advanced"),
    ("similar", "The only matrix similar to the identity matrix $I$ is $I$ itself.", True, "$S^{-1}IS=S^{-1}S=I$ for every invertible $S$.", "advanced"),
    ("linmap", "Every linear map $T$ satisfies $T(0)=0$.", True, "$T(0)=T(0\\cdot v)=0\\cdot T(v)=0$.", "beginner"),
    ("linmap", "The map $T:\\mathbb R\\to\\mathbb R$, $T(x)=x+1$ is linear.", False, "$T(0)=1\\ne 0$.", "beginner"),
    ("linmap", "A linear map is injective if and only if its kernel is $\\{0\\}$.", True, "$T(u)=T(v)\\iff u-v\\in\\ker T$.", "intermediate"),
    ("linmap", "For a linear map $T:V\\to W$ with $V$ finite-dimensional, $\\dim V=\\dim\\ker T+\\dim\\operatorname{im}T$.", True, "This is the rank–nullity theorem.", "intermediate"),
    ("linmap", "The kernel of a linear map $T:V\\to W$ is a subspace of $W$.", False, "It is a subspace of the domain $V$, the range is a subspace of $W$.", "intermediate"),
    ("rank", "The rank of a matrix equals the rank of its transpose.", True, "Row rank equals column rank.", "intermediate"),
    ("rank", "A $3\\times 5$ matrix can have rank $4$.", False, "$\\operatorname{rank}A\\le\\min(m,n)=3$.", "beginner"),
    ("det", "$\\det(A+B)=\\det A+\\det B$ for all square matrices of the same size.", False, "Take $A=B=I_2$: $\\det(2I)=4\\ne 2$.", "beginner"),
    ("det", "$\\det(AB)=\\det A\\cdot\\det B$ for square matrices of the same size.", True, "The determinant is multiplicative.", "beginner"),
    ("det", "Swapping two rows of a square matrix multiplies its determinant by $-1$.", True, "The determinant is alternating.", "beginner"),
    ("det", "A square matrix is invertible if and only if its determinant is non-zero.", True, "Standard characterisation of invertibility.", "beginner"),
    ("det", "For an $n\\times n$ matrix, $\\det(kA)=k\\det A$.", False, "Each of the $n$ rows is scaled by $k$, so $\\det(kA)=k^n\\det A$.", "intermediate"),
    ("inverse", "For invertible $A,B$ of the same size, $(AB)^{-1}=A^{-1}B^{-1}$.", False, "The correct formula is $(AB)^{-1}=B^{-1}A^{-1}$; the order reverses.", "intermediate"),
    ("inverse", "If $A$ is invertible then $(A^{-1})^{-1}=A$.", True, "$A^{-1}A=AA^{-1}=I$ also says that $A$ is the inverse of $A^{-1}$.", "beginner"),
    ("inverse", "A matrix with a zero row can be invertible.", False, "Its determinant is $0$ (rank $<n$).", "beginner"),

    ("eigen", "The zero vector can be an eigenvector.", False, "Eigenvectors are non-zero by definition (otherwise $A0=\\lambda0$ would make every $\\lambda$ an eigenvalue).", "beginner"),
    ("eigen", "$0$ can be an eigenvalue of a matrix.", True, "$0$ is an eigenvalue exactly when the matrix is singular ($Av=0$ for some $v\\ne0$).", "intermediate"),
    ("eigen", "A square matrix is invertible if and only if $0$ is not an eigenvalue.", True, "$0$ is an eigenvalue $\\iff\\det A=0\\iff A$ is singular.", "intermediate"),
    ("eigen", "Eigenvectors belonging to distinct eigenvalues are linearly independent.", True, "Standard theorem, proved by induction on the number of eigenvalues.", "intermediate"),
    ("eigen", "The geometric multiplicity of an eigenvalue can be larger than its algebraic multiplicity.", False, "Always $1\\le\\text{geometric}\\le\\text{algebraic}$.", "advanced"),
    ("eigen", "Every real square matrix has at least one real eigenvalue.", False, "A rotation of the plane by $90^\\circ$ has characteristic polynomial $\\lambda^2+1$, no real root.", "advanced"),
    ("eigen", "Every square matrix is diagonalizable over $\\mathbb R$.", False, "$\\begin{pmatrix}1&1\\\\0&1\\end{pmatrix}$ has only one independent eigenvector.", "advanced"),
    ("eigen", "If $v$ is an eigenvector of $A$, then so is $5v$.", True, "$A(5v)=5Av=5\\lambda v=\\lambda(5v)$ and $5v\\ne0$.", "beginner"),
]


def supplement_for(tags: list[str]) -> list[tuple[str, dict]]:
    """Return [(family, supplement)] for each distinct family among tags, in order."""
    seen: list[str] = []
    out = []
    for t in tags:
        fam = t.split(".")[0]
        if fam in SUPPLEMENTS and fam not in seen:
            seen.append(fam)
            out.append((fam, SUPPLEMENTS[fam]))
    return out


# Proof tasks with explicit rubrics: (family, prompt, criteria, model proof, difficulty).
# These are standard textbook results; the rubric makes self-assessment explicit and transparent.
PROOFS: list[tuple[str, str, list[str], str, str]] = [
    ("subspace",
     "Let $U$ and $W$ be subspaces of a vector space $V$. Prove that $U\\cap W$ is a subspace of $V$.",
     ["Shows that $0\\in U\\cap W$ (so the set is non-empty).",
      "Takes arbitrary $x,y\\in U\\cap W$ and shows $x+y\\in U\\cap W$, using closure of **both** $U$ and $W$.",
      "Takes arbitrary $x\\in U\\cap W$ and a scalar $\\lambda$ and shows $\\lambda x\\in U\\cap W$.",
      "Concludes with the subspace criterion."],
     "Since $U$ and $W$ are subspaces, $0\\in U$ and $0\\in W$, hence $0\\in U\\cap W$. Let $x,y\\in U\\cap W$. Then $x,y\\in U$ so $x+y\\in U$, and $x,y\\in W$ so $x+y\\in W$; thus $x+y\\in U\\cap W$. For a scalar $\\lambda$: $\\lambda x\\in U$ and $\\lambda x\\in W$, so $\\lambda x\\in U\\cap W$. By the subspace criterion $U\\cap W$ is a subspace.",
     "intermediate"),
    ("linmap",
     "Let $T:V\\to W$ be linear. Prove that $\\ker T$ is a subspace of $V$.",
     ["Shows $0\\in\\ker T$ using $T(0)=0$.",
      "Shows closure under addition: $T(x+y)=T(x)+T(y)=0$.",
      "Shows closure under scalar multiplication: $T(\\lambda x)=\\lambda T(x)=0$.",
      "States that $\\ker T\\subseteq V$ and applies the subspace criterion."],
     "$T(0)=T(0\\cdot 0)=0\\cdot T(0)=0$, so $0\\in\\ker T$. If $x,y\\in\\ker T$ then $T(x+y)=T(x)+T(y)=0+0=0$. If $x\\in\\ker T$ and $\\lambda$ is a scalar then $T(\\lambda x)=\\lambda T(x)=0$. Hence $\\ker T$ is a subspace of $V$.",
     "intermediate"),
    ("linmap",
     "Prove: a linear map $T:V\\to W$ is injective if and only if $\\ker T=\\{0\\}$.",
     ["Proves the direction injective $\\Rightarrow\\ker T=\\{0\\}$ (using $T(0)=0$).",
      "Proves the direction $\\ker T=\\{0\\}\\Rightarrow$ injective by considering $T(x)=T(y)$.",
      "Uses linearity to rewrite $T(x)-T(y)=T(x-y)$.",
      "Handles both directions explicitly."],
     "($\\Rightarrow$) If $T$ is injective and $x\\in\\ker T$ then $T(x)=0=T(0)$, so $x=0$. ($\\Leftarrow$) Suppose $\\ker T=\\{0\\}$ and $T(x)=T(y)$. Then $T(x-y)=T(x)-T(y)=0$, so $x-y\\in\\ker T=\\{0\\}$, i.e. $x=y$.",
     "advanced"),
    ("eigen",
     "Let $\\lambda$ be an eigenvalue of a square matrix $A$ with eigenvector $v$. Prove that $\\lambda^2$ is an eigenvalue of $A^2$.",
     ["Starts from $Av=\\lambda v$ with $v\\ne0$.",
      "Applies $A$ once more and uses linearity: $A^2v=A(\\lambda v)=\\lambda Av$.",
      "Substitutes $Av=\\lambda v$ again to get $A^2v=\\lambda^2v$.",
      "Notes that the same non-zero $v$ shows that $\\lambda^2$ is an eigenvalue."],
     "$A^2v=A(Av)=A(\\lambda v)=\\lambda(Av)=\\lambda(\\lambda v)=\\lambda^2v$ and $v\\ne0$, so $\\lambda^2$ is an eigenvalue of $A^2$ with eigenvector $v$.",
     "intermediate"),
    ("eigen",
     "Prove that eigenvectors $v_1,v_2$ belonging to two *distinct* eigenvalues $\\lambda_1\\ne\\lambda_2$ of $A$ are linearly independent.",
     ["Assumes $c_1v_1+c_2v_2=0$ and applies $A$ to it.",
      "Obtains a second relation $c_1\\lambda_1v_1+c_2\\lambda_2v_2=0$ and eliminates one term (e.g. subtract $\\lambda_1\\times$ the first).",
      "Derives $c_2(\\lambda_2-\\lambda_1)v_2=0$ and uses $v_2\\neq0$ and $\\lambda_1\\ne\\lambda_2$ to get $c_2=0$.",
      "Concludes $c_1=0$ as well (using $v_1\\ne0$)."],
     "Suppose $c_1v_1+c_2v_2=0$. Applying $A$ gives $c_1\\lambda_1v_1+c_2\\lambda_2v_2=0$. Subtracting $\\lambda_1$ times the first equation: $c_2(\\lambda_2-\\lambda_1)v_2=0$. Since $v_2\\ne0$ and $\\lambda_2\\ne\\lambda_1$, $c_2=0$. Then $c_1v_1=0$ and $v_1\\ne0$ give $c_1=0$. So only the trivial combination vanishes.",
     "advanced"),
    ("det",
     "Let $A$ be an invertible $n\\times n$ matrix. Prove that $\\det(A^{-1})=\\dfrac{1}{\\det A}$.",
     ["Starts from $AA^{-1}=I$.",
      "Applies the product rule $\\det(AB)=\\det A\\det B$.",
      "Uses $\\det I=1$.",
      "Divides, noting $\\det A\\neq0$ because $A$ is invertible."],
     "From $AA^{-1}=I$: $\\det A\\cdot\\det(A^{-1})=\\det I=1$. In particular $\\det A\\ne0$ and $\\det(A^{-1})=1/\\det A$.",
     "intermediate"),
    ("indep",
     "Prove: if $v_1,\\dots,v_k$ are linearly independent, then so is every sub-list $v_1,\\dots,v_m$ with $m\\le k$.",
     ["Assumes a relation $c_1v_1+\\dots+c_mv_m=0$ among the sub-list.",
      "Extends it to the full list by choosing $c_{m+1}=\\dots=c_k=0$.",
      "Applies independence of the whole list to conclude all $c_i=0$.",
      "States the conclusion for the sub-list."],
     "Suppose $c_1v_1+\\dots+c_mv_m=0$. Setting $c_{m+1}=\\dots=c_k=0$ gives $c_1v_1+\\dots+c_kv_k=0$. By independence all $c_i=0$, in particular $c_1=\\dots=c_m=0$.",
     "intermediate"),
    ("inverse",
     "Prove that if $A$ and $B$ are invertible $n\\times n$ matrices then $AB$ is invertible with $(AB)^{-1}=B^{-1}A^{-1}$.",
     ["Proposes the candidate $B^{-1}A^{-1}$ (with the order reversed).",
      "Computes $(AB)(B^{-1}A^{-1})=A(BB^{-1})A^{-1}=I$ using associativity.",
      "Computes $(B^{-1}A^{-1})(AB)=I$ as well.",
      "Concludes by the definition of the inverse."],
     "$(AB)(B^{-1}A^{-1})=A(BB^{-1})A^{-1}=AA^{-1}=I$ and $(B^{-1}A^{-1})(AB)=B^{-1}(A^{-1}A)B=B^{-1}B=I$. Hence $AB$ is invertible with inverse $B^{-1}A^{-1}$.",
     "intermediate"),
]

# Short, standard procedures shown on the chapter summary sheet (supplementary).
ALGORITHMS: dict[str, list[str]] = {
    "det": ["Cofactor expansion along a row/column with the most zeros; signs follow the checkerboard $(-1)^{i+j}$.",
            "Row reduction: track swaps (sign changes) and scalings; the determinant of a triangular matrix is the product of its diagonal."],
    "inverse": ["Gauss–Jordan: row-reduce $(A\\mid I)$ to $(I\\mid A^{-1})$; if a zero row appears, $A$ is not invertible.",
                "$2\\times2$: $\\begin{pmatrix}a&b\\\\c&d\\end{pmatrix}^{-1}=\\frac{1}{ad-bc}\\begin{pmatrix}d&-b\\\\-c&a\\end{pmatrix}$."],
    "rank": ["Row-reduce to echelon form; rank $=$ number of pivots; nullity $=n-\\operatorname{rank}$."],
    "indep": ["Put the vectors as columns of a matrix and row-reduce: independent $\\iff$ every column contains a pivot."],
    "span": ["$w\\in\\operatorname{span}(v_1,\\dots,v_k)$ $\\iff$ $(v_1\\cdots v_k\\mid w)$ is a consistent system."],
    "basis": ["Coordinates of $v$ in basis $\\mathcal B$: solve $Pc=v$ where the columns of $P$ are the basis vectors, $c=P^{-1}v$."],
    "similar": ["Matrix of $f$ in a new basis $B'$: $[f]_{B'}=S^{-1}[f]_BS$, where the columns of $S$ are the vectors of $B'$ in the old coordinates.",
                "To show $A\\not\\sim B$, find an invariant that differs: $\\det$, $\\operatorname{tr}$, $\\operatorname{rank}$ or the eigenvalues."],
    "linmap": ["Matrix of $T$: columns are $T(e_1),\\dots,T(e_n)$.", "Kernel: solve $Ax=0$. Image: span of the columns."],
    "eigen": ["Eigenvalues: solve $\\det(A-\\lambda I)=0$.", "Eigenvectors: for each eigenvalue solve $(A-\\lambda I)v=0$.",
              "Diagonalize: if there are $n$ independent eigenvectors put them in $P$; then $P^{-1}AP=D$."],
}
