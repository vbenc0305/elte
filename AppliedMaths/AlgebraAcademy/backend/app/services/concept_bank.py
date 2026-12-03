"""Curated, standard linear-algebra knowledge used for *supplementary* material.

Everything here is clearly labelled in the UI as "Supplementary (not from your lecture)". It is used
(1) to add intuition / common mistakes / connections next to the lecturer's own definitions and
(2) as a bank of conceptual true/false statements. Only textbook-standard, verified facts belong here.
Lecture-specific definitions always come from the uploaded material, never from this file.
"""
from __future__ import annotations

# Tag families of the midterm chapters (B1-B3, Lectures 10-11, P1): positive definite matrices, norms, metrics,
# Gram-Schmidt/QR, spectral decomposition, SVD/pseudoinverse, probability.
MIDTERM_FAMILIES = ("pd", "norm", "metric", "gs", "spec", "svd", "prob")

# Keyword -> skill tag. Matching is case-insensitive on topic titles/lecture text (English + Hungarian).
TAG_KEYWORDS: list[tuple[str, str]] = [
    (r"\bgram\b|normal equation|normálegyenlet", "inner.gram"),
    (r"containment|representation problem|tartalmazás|orthogonal decomposition|projection|best approximation", "inner.contain"),
    (r"pythagor|pitagorasz", "inner.pythagoras"),
    (r"\bangle\b|orthogon|cauchy|\bszög\b|ortogonál|merőleges", "inner.angle"),
    (r"\bnorm\b|parallelogram|polariz|indukált norma", "inner.norm"),
    (r"inner product|skaláris szorzat|euclidean space|unitary", "inner.def"),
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
    # Midterm topics (positive definite matrices, norms, metrics, Gram–Schmidt, SVD, probability). They take precedence over the
    # generic tags above (see content_builder._match) and are specific enough not to match the earlier chapters.
    (r"positive[ -]?(semi)?definite|semidefinite|sylvester|principal minor|definiteness", "pd.def"),
    (r"given by (a )?matri|(defined|induced) by (a )?matri|matrix inner product", "pd.inner"),
    (r"normed space|equivalent norms?|equivalence of norms|\bp-norms?\b|maximum norm|max norm", "norm.p"),
    (r"norm expansion", "norm.expand"),
    (r"operator norm|matrix norm|frobenius norm", "norm.matrix"),
    (r"\bmetrics?\b", "metric.def"),
    (r"powers of a metric|new metrics|bounded versions? of a metric", "metric.new"),
    (r"equivalent metrics?", "metric.equiv"),
    (r"cauchy sequence|complete metric|completeness|banach|hilbert", "metric.cauchy"),
    (r"gram[–-]schmidt|orthogonali[sz]ation", "gs.process"),
    (r"orthogonal matri(x|ces)", "gs.orth"),
    (r"\bqr\b", "gs.qr"),
    (r"spectral", "spec.decomp"),
    (r"singular value|\bsvd\b", "svd.decomp"),
    (r"pseudo-?inverse|moore|penrose", "svd.pinv"),
    (r"minimum[ -]norm|low-rank|eckart|principal component|\bpca\b", "svd.apply"),
    (r"iterative|neumann|jacobi", "svd.iter"),
    (r"σ-algebra|sigma-algebra|probability (space|measure)|sample space", "prob.space"),
    (r"conditional probab|multiplication rule", "prob.cond"),
    (r"bayes|total probability", "prob.bayes"),

]

# Supplementary teaching text per tag family.
SUPPLEMENTS: dict[str, dict] = {
    "inner": {
        "intuition": "An inner product measures how much two vectors point in the same direction: it generalises the dot product of $\\mathbb R^n$ to any vector space (functions, polynomials, matrices). From it you get lengths $\\|x\\|=\\sqrt{\\langle x,x\\rangle}$, angles $\\cos\\theta=\\frac{\\langle x,y\\rangle}{\\|x\\|\\|y\\|}$ and orthogonality $\\langle x,y\\rangle=0$. Because all of this is computed from numbers $\\langle\\cdot,\\cdot\\rangle$, questions such as 'is $v$ a combination of $u_1,\\dots,u_k$?' become small linear systems (the Gram matrix and the normal equations).",
        "mistakes": ["Forgetting positive definiteness: a symmetric bilinear form such as $x_1y_1-x_2y_2$ is not an inner product.", "Using $c_i=\\langle v,u_i\\rangle$ as coefficients when the $u_i$ are not orthonormal: in general you must solve $Gc=b$.", "Mixing up the order in the Gram matrix $g_{ij}=\\langle u_j,u_i\\rangle$ (it only matters for complex spaces, but be consistent).", "Believing that every norm comes from an inner product: only norms satisfying the parallelogram law do."],
        "connections": "A symmetric positive definite matrix $M$ defines the inner product $y^TMx$ on $\\mathbb R^n$; the Gram matrix of a basis is exactly this matrix. Least squares ($A^TAx=A^Tb$) is the normal-equation system for the standard inner product."
    },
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
    "pd": {
        "intuition": "A symmetric matrix $A$ is positive definite when the quadratic form $x^TAx$ is positive for every non-zero $x$: the 'bowl' $z=x^TAx$ opens upwards in every direction. This is exactly the condition under which $\\langle x,y\\rangle_A=\\langle Ax,y\\rangle$ is an inner product: bilinearity is automatic, symmetry means $A=A^T$ and positive definiteness is the only real test. For $2\\times2$ use $a>0$ and $\\det A>0$.",
        "mistakes": ["Checking only that the diagonal entries (or all entries) are positive: $\\begin{pmatrix}1&2\\\\2&1\\end{pmatrix}$ is not positive definite.", "Forgetting to check symmetry first: for a non-symmetric $A$ the form $\\langle Ax,y\\rangle$ is not an inner product, whatever the determinant is.", "Using $\\det A>0$ alone: $-I$ has determinant $1$ but is negative definite.", "Mixing up positive definite (all eigenvalues $>0$) with positive semidefinite (all $\\ge0$)."],
        "connections": "Gram matrices $B^TB$ are positive semidefinite, and positive definite exactly for independent columns. The matrix $A^TA$ in the SVD is positive semidefinite, which is why singular values are real."
    },
    "norm": {
        "intuition": "A norm assigns a length to every vector; the unit ball of $\\|\\cdot\\|_1$ is a diamond, of $\\|\\cdot\\|_2$ a disc and of $\\|\\cdot\\|_\\infty$ a square. Two norms are equivalent when one is squeezed between constant multiples of the other, i.e. when their unit balls fit inside each other after scaling. In finite dimension all norms are equivalent, so convergence does not depend on the norm used.",
        "mistakes": ["Writing $\\|\\lambda x\\|=\\lambda\\|x\\|$ instead of $|\\lambda|\\|x\\|$.", "Proving the triangle inequality only for examples instead of for arbitrary vectors.", "Mixing up which constant is $m$ and which is $M$; the direction of the inequality $m\\|x\\|_a\\le\\|x\\|_b\\le M\\|x\\|_a$ matters.", "Expanding $\\|x-y\\|^2$ as $\\|x\\|^2-\\|y\\|^2$ instead of $\\|x\\|^2-2\\langle x,y\\rangle+\\|y\\|^2$."],
        "connections": "A norm induces the metric $d(x,y)=\\|x-y\\|$; equivalent norms give equivalent metrics. Operator norms measure how much a matrix can stretch vectors and control the convergence of iterations."
    },
    "metric": {
        "intuition": "A metric is a notion of distance on any set: zero only between equal points, the same from both sides, and never shortened by a detour (triangle inequality). Metrics need no vector space structure, so they also measure distance between words, functions or sequences. Equivalent metrics describe the same notion of closeness up to constants; a power $d^{1/3}$ stretches small distances too much to be equivalent.",
        "mistakes": ["Verifying the triangle inequality for some numbers instead of proving it for all points.", "Believing every function of a metric is a metric: $d^2$ is not.", "Showing non-equivalence with a single pair of points; you need a sequence for which the quotient $d^*/d$ is unbounded or tends to $0$.", "Mixing up Cauchy and convergent: a Cauchy sequence converges only if the space is complete."],
        "connections": "Norms induce metrics, so everything here applies to $\\mathbb R^n$. Completeness is what makes Banach's fixed-point theorem and iterative methods work."
    },
    "gs": {
        "intuition": "Gram–Schmidt turns any independent list of vectors into an orthonormal list spanning the same nested subspaces, by subtracting from each new vector its projections onto the previous ones. The QR decomposition is the same process written as a matrix product: $Q$ stores the orthonormal vectors and $R$ stores the projection coefficients, so it is upper triangular. Orthogonal matrices preserve lengths and angles.",
        "mistakes": ["Subtracting $\\langle u_k,v_j\\rangle v_j$ without dividing by $\\langle v_j,v_j\\rangle$ when $v_j$ is not a unit vector.", "Projecting onto the original $u_j$ instead of the new orthogonal $v_j$.", "Forgetting to normalise at the end, so that $Q$ is not orthogonal.", "Calling a matrix with orthogonal but non-unit columns an orthogonal matrix."],
        "connections": "QR solves least squares problems without forming $A^TA$. For a symmetric matrix the eigenvectors can be chosen orthonormal by Gram–Schmidt inside each eigenspace."
    },
    "spec": {
        "intuition": "A real symmetric matrix has an orthonormal basis of eigenvectors, so it acts as independent stretches along perpendicular axes: $A=\\sum_i\\lambda_iq_iq_i^T$. Powers and functions of $A$ are then trivial to compute, and the sign pattern of the eigenvalues decides definiteness.",
        "mistakes": ["Using non-orthogonal eigenvectors (inside an eigenspace of dimension $\\ge2$ they must be orthogonalised).", "Forgetting to normalise, so that $Q^TQ\\ne I$.", "Applying the spectral theorem to a non-symmetric matrix."],
        "connections": "The SVD is the spectral decomposition of $A^TA$ and $AA^T$. Positive definiteness is the statement that all eigenvalues of a symmetric matrix are positive."
    },
    "svd": {
        "intuition": "Every matrix maps the unit sphere to an ellipsoid. The SVD $A=U\\Sigma V^T$ describes this: rotate with $V^T$, stretch along the axes by the singular values $\\sigma_i$, rotate with $U$. The pseudoinverse undoes the stretch on the directions that survive and sends the rest to $0$. Truncating small singular values gives the best low-rank approximation, and the first principal component of data is the direction with the largest singular value.",
        "mistakes": ["Taking eigenvalues of $A$ instead of $A^TA$ to get singular values.", "Forgetting the square root: $\\sigma_i=\\sqrt{\\lambda_i}$.", "Choosing $u_i$ and $v_i$ independently: $u_i=Av_i/\\sigma_i$ fixes $u_i$ once $v_i$ is chosen.", "Inverting the zero singular values when building $\\Sigma^+$: they stay $0$.", "Writing $A^+=A^T/\\sigma^2$ for a matrix that is not of rank $1$."],
        "connections": "$\\|A\\|_2=\\sigma_1$, $\\|A\\|_F^2=\\sum\\sigma_i^2$, $\\operatorname{rank}A$ = number of non-zero $\\sigma_i$. The pseudoinverse generalises $A^{-1}$ and gives $x^+=A^+b$, the minimum-norm least squares solution."
    },
    "prob": {
        "intuition": "A probability space consists of the possible outcomes $\\Omega$, the events that we are allowed to ask about (a σ-algebra $\\mathcal F$) and the probability $P$ of each event. The σ-algebra axioms say exactly that the events can be combined with 'not', 'or' and countable 'or' without leaving the family. Conditional probability restricts attention to an event $B$; the law of total probability splits $P(A)$ over a partition, and Bayes' theorem reverses a conditional probability.",
        "mistakes": ["Adding probabilities of events that are not disjoint.", "Forgetting the weights $P(B_i)$ in the law of total probability.", "Confusing $P(A\\mid B)$ with $P(B\\mid A)$ (the base-rate fallacy in medical tests).", "Treating disjoint events as independent: disjoint events of positive probability are never independent.", "Checking a σ-algebra only for unions but forgetting complements, or forgetting $\\Omega\\in\\mathcal F$."],
        "connections": "A partition of $\\Omega$ generates a σ-algebra with $2^k$ elements. The law of total probability is the probabilistic form of splitting a problem over cases."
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

    ("inner.def", "The form $\\langle x,y\\rangle=x_1y_1-x_2y_2$ is an inner product on $\\mathbb R^2$.", False, "Positive definiteness fails: $\\langle(1,1),(1,1)\\rangle=0$ although $(1,1)\\ne0$.", "beginner"),
    ("inner.def", "In every inner product space $\\langle x,0\\rangle=0$ for all $x$.", True, "By linearity $\\langle 0,y\\rangle=\\langle 0\\cdot 0,y\\rangle=0$, and conjugate symmetry gives $\\langle x,0\\rangle=0$.", "beginner"),
    ("inner.def", "$\\langle f,g\\rangle=\\int_0^1 f(t)g(t)\\,dt$ is an inner product on the space of continuous real functions on $[0,1]$.", True, "It is symmetric and bilinear, and $\\int_0^1 f^2=0$ forces the continuous function $f$ to be $0$.", "intermediate"),
    ("inner.def", "If $\\langle x,z\\rangle=\\langle y,z\\rangle$ for all $z$ in an inner product space, then $x=y$.", True, "Take $z=x-y$: $\\langle x-y,x-y\\rangle=0$, hence $x-y=0$.", "intermediate"),
    ("inner.def", "$\\langle A,B\\rangle=\\operatorname{tr}(AB)$ is an inner product on the real $2\\times2$ matrices.", False, "For $A=\\begin{pmatrix}0&1\\\\-1&0\\end{pmatrix}$ we get $\\operatorname{tr}(A^2)=-2<0$. The inner product is $\\operatorname{tr}(B^TA)$.", "advanced"),
    ("inner.def", "A symmetric matrix $M$ defines an inner product $y^TMx$ on $\\mathbb R^n$ if and only if all entries of $M$ are positive.", False, "The criterion is positive definiteness. $\\begin{pmatrix}2&-1\\\\-1&2\\end{pmatrix}$ is positive definite but has negative entries; $\\begin{pmatrix}1&2\\\\2&1\\end{pmatrix}$ has positive entries but is not positive definite.", "advanced"),
    ("inner.angle", "If $\\langle x,y\\rangle=0$ in an inner product space, then $x=0$ or $y=0$.", False, "In $\\mathbb R^2$ the non-zero vectors $(1,0)$ and $(0,1)$ are orthogonal.", "beginner"),
    ("inner.angle", "In a real inner product space the angle between $x\\ne0$ and $-x$ is $\\pi$.", True, "$\\cos\\theta=\\frac{\\langle x,-x\\rangle}{\\|x\\|\\|-x\\|}=-1$.", "beginner"),
    ("inner.angle", "Pairwise orthogonal non-zero vectors are linearly independent.", True, "If $\\sum c_jx_j=0$, taking the inner product with $x_i$ gives $c_i\\|x_i\\|^2=0$, so $c_i=0$.", "intermediate"),
    ("inner.angle", "$|\\langle x,y\\rangle|=\\|x\\|\\|y\\|$ holds if and only if $x$ and $y$ are linearly dependent.", True, "This is the equality case of the Cauchy–Schwarz inequality.", "intermediate"),
    ("inner.angle", "In a real inner product space, $\\|x+y\\|^2=\\|x\\|^2+\\|y\\|^2$ holds if and only if $x\\perp y$.", True, "$\\|x+y\\|^2=\\|x\\|^2+2\\langle x,y\\rangle+\\|y\\|^2$, so equality means $\\langle x,y\\rangle=0$.", "advanced"),
    ("inner.pythagoras", "In a real inner product space, $\\|x+y\\|^2=\\|x\\|^2+\\|y\\|^2$ holds if and only if $x\\perp y$.", True, "$\\|x+y\\|^2=\\|x\\|^2+2\\langle x,y\\rangle+\\|y\\|^2$, so equality means $\\langle x,y\\rangle=0$.", "beginner"),
    ("inner.pythagoras", "If $x_1,\\dots,x_k$ are pairwise orthogonal in an inner product space, then $\\|x_1+\\dots+x_k\\|^2=\\|x_1\\|^2+\\dots+\\|x_k\\|^2$.", True, "All mixed inner products $\\langle x_i,x_j\\rangle=0$ for $i\\ne j$, so only diagonal terms survive.", "intermediate"),
    ("inner.pythagoras", "In the complex inner product space $\\mathbb C$ with $\\langle x,y\\rangle=x\\overline{y}$, $\\|x+y\\|^2=\\|x\\|^2+\\|y\\|^2$ implies $x\\perp y$.", False, "For $x=1, y=i$: $\\|1+i\\|^2=2=1+1$, but $\\langle 1,i\\rangle=-i\\ne0$. The converse requires $\\operatorname{Re}\\langle x,y\\rangle=0$, not $\\langle x,y\\rangle=0$.", "advanced"),
    ("inner.norm", "The parallelogram law $\\|x+y\\|^2+\\|x-y\\|^2=2\\|x\\|^2+2\\|y\\|^2$ holds in every inner product space.", True, "Expand both squares with the inner product; the mixed terms cancel.", "beginner"),
    ("inner.norm", "The norm $\\|x\\|_1=|x_1|+|x_2|$ on $\\mathbb R^2$ is induced by an inner product.", False, "For $x=(1,0)$, $y=(0,1)$: $\\|x+y\\|_1^2+\\|x-y\\|_1^2=8\\ne4=2\\|x\\|_1^2+2\\|y\\|_1^2$; the parallelogram law fails.", "intermediate"),
    ("inner.norm", "Two different inner products on the same vector space can induce the same norm.", False, "The polarization identity recovers $\\langle x,y\\rangle$ from the norm.", "intermediate"),
    ("inner.norm", "The reverse triangle inequality $\\big|\\|x\\|-\\|y\\|\\big|\\le\\|x-y\\|$ holds for the norm induced by any inner product.", True, "It follows from the triangle inequality: $\\|x\\|\\le\\|x-y\\|+\\|y\\|$ and symmetrically.", "intermediate"),
    ("inner.norm", "If $\\|x+y\\|=\\|x\\|+\\|y\\|$ for non-zero vectors of a real inner product space, then $y$ is a positive multiple of $x$.", True, "Equality in the triangle inequality forces $\\langle x,y\\rangle=\\|x\\|\\|y\\|$, the equality case of Cauchy–Schwarz with positive sign.", "advanced"),
    ("inner.contain", "If $v\\in\\operatorname{span}(u_1,\\dots,u_k)$ and $v=\\sum_jc_ju_j$, then $Gc=b$ with $g_{ij}=\\langle u_j,u_i\\rangle$ and $b_i=\\langle v,u_i\\rangle$.", True, "Take the inner product of $v=\\sum_jc_ju_j$ with $u_i$.", "beginner"),
    ("inner.contain", "If $u_1,\\dots,u_k$ are orthonormal, the coefficients of $v\\in\\operatorname{span}(u_1,\\dots,u_k)$ are $c_i=\\langle v,u_i\\rangle$.", True, "For orthonormal vectors $G=I$, so $c=b$.", "beginner"),
    ("inner.contain", "If $v\\notin\\operatorname{span}(u_1,\\dots,u_k)$, then the normal equations $Gc=b$ have no solution.", False, "The normal equations are always solvable; the solution gives the vector of the span closest to $v$, and $\\|v\\|^2\\ne b^*c$ shows $v\\notin U$.", "intermediate"),
    ("inner.contain", "$v\\in\\operatorname{span}(u_1,\\dots,u_k)$ if and only if $\\|v\\|^2=b^*c$ for a solution $c$ of $Gc=b$.", True, "$\\|v-w\\|^2=\\|v\\|^2-b^*c$ for $w=\\sum_jc_ju_j$, and $v\\in U\\iff v=w$.", "advanced"),
    ("inner.gram", "A Gram matrix of real vectors is always symmetric.", True, "$g_{ij}=\\langle u_j,u_i\\rangle=\\langle u_i,u_j\\rangle=g_{ji}$.", "beginner"),
    ("inner.gram", "The Gram matrix of $u_1,\\dots,u_k$ is invertible if and only if the vectors are linearly independent.", True, "$c^*Gc=\\|\\sum_jc_ju_j\\|^2$, so $Gc=0$ exactly for coefficient vectors of linear relations.", "intermediate"),
    ("inner.gram", "A Gram matrix can have a negative determinant.", False, "It is positive semidefinite, so all its eigenvalues are $\\ge0$ and its determinant is $\\ge0$.", "intermediate"),
    ("inner.gram", "The Gram matrix of vectors is the identity matrix if and only if the vectors are orthonormal.", True, "$g_{ij}=\\delta_{ij}$ is exactly the definition of orthonormality.", "beginner"),
    ("inner.gram", "For a real $m\\times k$ matrix $A$ with linearly independent columns, $A^TA$ is invertible.", True, "$A^TA$ is the Gram matrix of the columns of $A$.", "intermediate"),
    ("inner.gram", "The least squares solution of $Ax=b$ satisfies $Ax=b$ exactly whenever the system is solvable.", True, "If $b\\in\\operatorname{im}A$, the closest vector of the image to $b$ is $b$ itself, and the residual is $0$.", "advanced"),

    # --- positive definite matrices and inner products given by matrices ---
    ("pd.def", r"A symmetric matrix is positive definite if and only if all its eigenvalues are positive.", True, r"Diagonalise $A=Q\Lambda Q^T$: $x^TAx=\sum_i\lambda_i y_i^2$ with $y=Q^Tx$, which is positive for all $x\ne0$ iff every $\lambda_i>0$.", "beginner"),
    ("pd.def", r"A symmetric matrix whose entries are all positive is positive definite.", False, r"$\begin{pmatrix}1&2\\2&1\end{pmatrix}$ has $\det=-3<0$; for $x=(1,-1)$ we get $x^TAx=-2<0$.", "intermediate"),
    ("pd.def", r"A symmetric matrix whose diagonal entries are all positive is positive definite.", False, r"$\begin{pmatrix}1&3\\3&1\end{pmatrix}$ has positive diagonal but $\det=-8<0$.", "intermediate"),
    ("pd.def", r"A positive definite matrix is invertible.", True, r"All eigenvalues are positive, so $\det A=\prod\lambda_i>0$.", "beginner"),
    ("pd.def", r"A symmetric matrix with eigenvalue $0$ can be positive definite.", False, r"If $Av=0$ with $v\ne0$ then $v^TAv=0$, contradicting $v^TAv>0$.", "beginner"),
    ("pd.def", r"For every real $m\times n$ matrix $B$ the matrix $B^TB$ is positive semidefinite.", True, r"$x^TB^TBx=\|Bx\|^2\ge0$.", "intermediate"),
    ("pd.def", r"For every real $m\times n$ matrix $B$ the matrix $B^TB$ is positive definite.", False, r"For $B=\begin{pmatrix}1&1\end{pmatrix}$ and $x=(1,-1)^T$ we get $x^TB^TBx=\|Bx\|^2=0$. It is positive definite iff the columns of $B$ are independent.", "intermediate"),
    ("pd.def", r"The matrix $\begin{pmatrix}2&-1\\-1&2\end{pmatrix}$ is positive definite.", True, r"$a=2>0$ and $\det=4-1=3>0$ (Sylvester).", "beginner"),
    ("pd.def", r"The sum of two positive definite matrices of the same size is positive definite.", True, r"$x^T(A+B)x=x^TAx+x^TBx>0$ for $x\ne0$.", "intermediate"),
    ("pd.def", r"If $A$ is positive definite, then $A^{-1}$ is positive definite.", True, r"$A^{-1}$ is symmetric with eigenvalues $1/\lambda_i>0$.", "advanced"),
    ("pd.def", r"The product of two symmetric positive definite matrices is always symmetric.", False, r"$AB$ is symmetric iff $AB=BA$. For $A=\begin{pmatrix}2&1\\1&1\end{pmatrix}$ and $B=\operatorname{diag}(1,2)$ we get $AB=\begin{pmatrix}2&2\\1&2\end{pmatrix}$.", "advanced"),
    ("pd.def", r"A symmetric matrix $\begin{pmatrix}a&b\\b&c\end{pmatrix}$ with $a>0$ and $ac-b^2>0$ is positive definite.", True, r"These are the leading principal minors; Sylvester's criterion.", "intermediate"),
    ("pd.inner", r"For $A=\begin{pmatrix}2&1\\1&3\end{pmatrix}$ the form $\langle x,y\rangle_A=\langle Ax,y\rangle$ is an inner product on $\mathbb R^2$.", True, r"$A$ is symmetric (symmetry), $\langle Ax,y\rangle$ is bilinear because $A$ is linear, and $a=2>0$, $\det A=5>0$ give positive definiteness.", "beginner"),
    ("pd.inner", r"For $A=\begin{pmatrix}1&2\\0&1\end{pmatrix}$ the form $\langle Ax,y\rangle$ is an inner product on $\mathbb R^2$.", False, r"$A$ is not symmetric: $\langle Ae_2,e_1\rangle=2$ but $\langle Ae_1,e_2\rangle=0$.", "beginner"),
    ("pd.inner", r"For $A=\begin{pmatrix}1&0\\0&-1\end{pmatrix}$ the form $\langle Ax,y\rangle$ is an inner product on $\mathbb R^2$.", False, r"$\langle Ae_2,e_2\rangle=-1<0$: positive definiteness fails.", "beginner"),
    ("pd.inner", r"If $\langle x,y\rangle_A=\langle Ax,y\rangle$ is an inner product on $\mathbb R^n$, then $A$ is symmetric.", True, r"Symmetry of the form gives $y^TAx=x^TAy=y^TA^Tx$ for all $x,y$, hence $A=A^T$.", "intermediate"),
    ("pd.inner", r"If $A$ is symmetric and $\det A>0$, then $\langle Ax,y\rangle$ is an inner product.", False, r"$A=-I_2$ has $\det A=1>0$ but $\langle -x,x\rangle<0$.", "intermediate"),
    ("pd.inner", r"The form $x_1y_1+2x_1y_2+2x_2y_1+x_2y_2$ is an inner product on $\mathbb R^2$.", False, r"For $x=y=(1,-1)$ it equals $1-2-2+1=-2<0$. Its matrix $\begin{pmatrix}1&2\\2&1\end{pmatrix}$ has $\det=-3$.", "intermediate"),
    ("pd.inner", r"For $A=I_n$ the form $\langle Ax,y\rangle$ is the standard dot product.", True, r"$\langle Ix,y\rangle=\langle x,y\rangle$.", "beginner"),

    # --- norms ---
    ("norm.p", r"$\|x\|_\infty\le\|x\|_2\le\|x\|_1$ holds for every $x\in\mathbb R^n$.", True, r"$\max_i x_i^2\le\sum x_i^2\le(\sum|x_i|)^2$.", "intermediate"),
    ("norm.p", r"$\|x\|_1\le\sqrt n\,\|x\|_2$ holds for every $x\in\mathbb R^n$.", True, r"Cauchy–Schwarz with the all-ones vector: $\sum|x_i|\le\sqrt n\sqrt{\sum x_i^2}$.", "intermediate"),
    ("norm.p", r"On a finite-dimensional vector space any two norms are equivalent.", True, r"This is the theorem on equivalence of norms in finite dimension.", "beginner"),
    ("norm.p", r"On $C[0,1]$ the maximum norm and the integral norm $\int_0^1|f|$ are equivalent.", False, r"For $f_n(x)=x^n$ the max norm is $1$ but $\int_0^1x^n\,dx=\frac1{n+1}\to0$, so no constant $m>0$ exists.", "advanced"),
    ("norm.p", r"If $m\|x\|_a\le\|x\|_b\le M\|x\|_a$ for all $x$, then $\frac1M\|x\|_b\le\|x\|_a\le\frac1m\|x\|_b$.", True, r"Divide the two inequalities by $M$ and by $m$ respectively: equivalence is symmetric.", "intermediate"),
    ("norm.p", r"A norm satisfies $\|\lambda x\|=\lambda\|x\|$ for every real $\lambda$.", False, r"The correct homogeneity is $\|\lambda x\|=|\lambda|\|x\|$; for $\lambda=-1$ the left side is non-negative.", "beginner"),
    ("norm.p", r"A function with $f(x)=0$ for some $x\ne0$ can still be a norm.", False, r"Positive definiteness of a norm: $\|x\|=0$ only for $x=0$. For example $f(x)=|x_1|$ on $\mathbb R^2$ is not a norm.", "beginner"),
    ("norm.p", r"In every normed space $\big|\|x\|-\|y\|\big|\le\|x-y\|$.", True, r"From $\|x\|\le\|x-y\|+\|y\|$ and the same with $x,y$ exchanged.", "intermediate"),
    ("norm.p", r"$\|A\|_{\max}=\max_{i,j}|a_{ij}|$ is a norm on the $n\times n$ real matrices.", True, r"Positivity, homogeneity and the triangle inequality hold entrywise.", "beginner"),
    ("norm.p", r"For $n\times n$ matrices $\|A\|_{\max}\le\|A\|_F\le n\|A\|_{\max}$.", True, r"$\|A\|_F^2=\sum a_{ij}^2$ contains the largest term $\|A\|_{\max}^2$ and has at most $n^2$ terms, each at most $\|A\|_{\max}^2$.", "intermediate"),
    ("norm.expand", r"In a real inner product space $\|x+y\|^2=\|x\|^2+2\langle x,y\rangle+\|y\|^2$.", True, r"Expand $\langle x+y,x+y\rangle$ using bilinearity and symmetry.", "beginner"),
    ("norm.expand", r"In a real inner product space $\|x-y\|^2=\|x\|^2-\|y\|^2$.", False, r"The correct expansion is $\|x\|^2-2\langle x,y\rangle+\|y\|^2$.", "beginner"),
    ("norm.expand", r"In an inner product space $\|\alpha x\|^2=\alpha\|x\|^2$ for every real $\alpha$.", False, r"$\|\alpha x\|^2=\alpha^2\|x\|^2$.", "beginner"),
    ("norm.expand", r"If $x\perp y$, $\|x\|=2$ and $\|y\|=3$, then $\|x+y\|^2=13$.", True, r"Pythagoras: $4+9=13$.", "intermediate"),
    ("norm.expand", r"$\|x+y\|^2=\|x\|^2+\|y\|^2$ holds for all vectors $x,y$ of an inner product space.", False, r"It holds iff $\langle x,y\rangle=0$; for $y=x\ne0$ the left side is $4\|x\|^2$.", "intermediate"),
    ("norm.expand", r"A norm that satisfies the parallelogram law is induced by an inner product.", True, r"Jordan–von Neumann: define $\langle x,y\rangle=\frac14(\|x+y\|^2-\|x-y\|^2)$.", "advanced"),
    ("norm.matrix", r"$\|A\|_\infty$ (induced by $\|\cdot\|_\infty$) is the maximal absolute row sum.", True, r"Standard formula for the operator norm induced by the maximum norm.", "beginner"),
    ("norm.matrix", r"$\|A\|_1$ (induced by $\|\cdot\|_1$) is the maximal absolute column sum.", True, r"Standard formula for the operator norm induced by the $1$-norm.", "beginner"),
    ("norm.matrix", r"For every operator norm $\|AB\|\le\|A\|\,\|B\|$.", True, r"$\|ABx\|\le\|A\|\|Bx\|\le\|A\|\|B\|\|x\|$.", "intermediate"),
    ("norm.matrix", r"The identity $I_n$ has $\|I_n\|=1$ in every operator norm.", True, r"$\|Ix\|=\|x\|$ for all $x$.", "intermediate"),
    ("norm.matrix", r"The Frobenius norm of the $n\times n$ identity matrix is $1$.", False, r"$\|I_n\|_F=\sqrt n$.", "beginner"),
    ("norm.matrix", r"For a symmetric matrix $A$ the spectral norm is $\|A\|_2=\max_i|\lambda_i|$.", True, r"$\|A\|_2=\sqrt{\lambda_{\max}(A^TA)}=\sqrt{\lambda_{\max}(A^2)}=\max|\lambda_i|$.", "intermediate"),
    ("norm.matrix", r"For every real square matrix $\|A\|_2$ equals its largest eigenvalue.", False, r"$A=\begin{pmatrix}0&1\\0&0\end{pmatrix}$ has only the eigenvalue $0$ but $\|A\|_2=1$ (it is $\sigma_1$, not an eigenvalue).", "intermediate"),
    ("norm.matrix", r"$\|A\|_2\le\|A\|_F$ for every real matrix $A$.", True, r"$\|A\|_2=\sigma_1\le\sqrt{\sigma_1^2+\dots+\sigma_r^2}=\|A\|_F$.", "intermediate"),

    # --- metric spaces ---
    ("metric.def", r"$d(x,y)=(x-y)^2$ is a metric on $\mathbb R$.", False, r"The triangle inequality fails: $d(0,2)=4>1+1=d(0,1)+d(1,2)$.", "beginner"),
    ("metric.def", r"$d(x,y)=|x-y|^{1/2}$ is a metric on $\mathbb R$.", True, r"Powers $d^\alpha$ with $0<\alpha\le1$ of a metric are metrics.", "intermediate"),
    ("metric.def", r"$d(x,y)=|x^2-y^2|$ is a metric on $\mathbb R$.", False, r"$d(1,-1)=0$ although $1\ne-1$: positive definiteness fails.", "beginner"),
    ("metric.def", r"$d(x,y)=|x-y|^3$ is a metric on $\mathbb R$.", False, r"$d(0,2)=8>2=d(0,1)+d(1,2)$.", "intermediate"),
    ("metric.def", r"The discrete metric ($d=0$ if $x=y$, $d=1$ otherwise) is a metric on every set.", True, r"Symmetry is clear; for the triangle inequality, if $x\ne z$ then $y$ differs from $x$ or from $z$, so the right side is at least $1$.", "beginner"),
    ("metric.def", r"Every normed space is a metric space with $d(x,y)=\|x-y\|$.", True, r"The norm axioms give positivity, symmetry ($\lambda=-1$) and the triangle inequality for $d$.", "beginner"),
    ("metric.def", r"$d(x,y)=x-y$ is a metric on $\mathbb R$.", False, r"It is not symmetric and takes negative values.", "beginner"),
    ("metric.def", r"Non-negativity $d(x,y)\ge0$ follows from the other metric axioms.", True, r"$0=d(x,x)\le d(x,y)+d(y,x)=2d(x,y)$.", "advanced"),
    ("metric.def", r"The Hamming distance is a metric on the binary words of a fixed length.", True, r"A position in which $x$ and $z$ differ must differ in $x,y$ or in $y,z$.", "intermediate"),
    ("metric.new", r"If $d$ is a metric, then $d^2$ is a metric.", False, r"For $d=|x-y|$ on $\mathbb R$: $d^2(0,2)=4>2=d^2(0,1)+d^2(1,2)$.", "intermediate"),
    ("metric.new", r"If $d$ is a metric, then $\frac{d}{1+d}$ is a metric.", True, r"$\varphi(t)=\frac t{1+t}$ is increasing, $\varphi(0)=0$ and subadditive.", "intermediate"),
    ("metric.new", r"If $d$ is a metric, then $\min(d,1)$ is a metric.", True, r"$t\mapsto\min(t,1)$ is increasing, vanishes only at $0$ and is subadditive.", "intermediate"),
    ("metric.new", r"If $d$ is a metric and $0<\alpha\le1$, then $d^\alpha$ is a metric.", True, r"Because $(a+b)^\alpha\le a^\alpha+b^\alpha$.", "beginner"),
    ("metric.new", r"If $d_1$ and $d_2$ are metrics on $X$, then $d_1+d_2$ is a metric on $X$.", True, r"All three axioms are preserved under addition.", "intermediate"),
    ("metric.new", r"If $d_1$ and $d_2$ are metrics on $X$, then $d_1-d_2$ is a metric on $X$.", False, r"It can take negative values (swap the roles of $d_1,d_2$).", "beginner"),
    ("metric.new", r"If $d$ is a metric, then $d^\alpha$ is a metric for every $\alpha>0$.", False, r"For $\alpha=2$ the triangle inequality fails for $d=|x-y|$.", "advanced"),
    ("metric.equiv", r"The metrics $|x-y|$ and $|x-y|^{1/3}$ on $\mathbb R$ are equivalent.", False, r"The quotient $|x-y|^{-2/3}$ is unbounded as $y\to x$.", "intermediate"),
    ("metric.equiv", r"The metrics $d(x,y)=|x-y|$ and $\frac{d}{1+d}$ on $\mathbb R$ are equivalent.", False, r"The quotient $\frac1{1+|x-y|}$ tends to $0$ as $|x-y|\to\infty$, so no lower constant $m>0$ exists.", "intermediate"),
    ("metric.equiv", r"If $d(x,y)\le1$ for all $x,y$, then $d$ and $\frac d{1+d}$ are equivalent.", True, r"The quotient $\frac1{1+d}$ lies between $\frac12$ and $1$.", "advanced"),
    ("metric.equiv", r"The metrics induced by $\|\cdot\|_1$ and $\|\cdot\|_\infty$ on $\mathbb R^n$ are equivalent.", True, r"$\|x\|_\infty\le\|x\|_1\le n\|x\|_\infty$.", "beginner"),
    ("metric.equiv", r"Equivalent metrics have the same Cauchy sequences.", True, r"$m\,d\le d^*\le M\,d$ transfers the Cauchy condition in both directions.", "intermediate"),
    ("metric.equiv", r"Equivalence of metrics on a set is an equivalence relation.", True, r"Reflexive with $m=M=1$, symmetric by taking reciprocals, transitive by multiplying the constants.", "intermediate"),
    ("metric.equiv", r"The discrete metric and the metric $|x-y|$ on $\mathbb R$ are equivalent.", False, r"The quotient $\frac{1}{|x-y|}$ is unbounded as $y\to x$.", "advanced"),
    ("metric.cauchy", r"Every convergent sequence in a metric space is a Cauchy sequence.", True, r"$d(x_k,x_l)\le d(x_k,x)+d(x,x_l)$.", "beginner"),
    ("metric.cauchy", r"Every Cauchy sequence in a metric space converges.", False, r"Only in complete spaces. In $\mathbb Q$ the decimal approximations of $\sqrt2$ are Cauchy without a limit in $\mathbb Q$.", "intermediate"),
    ("metric.cauchy", r"$\mathbb R$ with the metric $|x-y|$ is complete.", True, r"This is the completeness of the real numbers.", "beginner"),
    ("metric.cauchy", r"$\mathbb Q$ with the metric $|x-y|$ is complete.", False, r"Rational approximations of $\sqrt2$ form a Cauchy sequence that does not converge in $\mathbb Q$.", "beginner"),
    ("metric.cauchy", r"The positive real numbers with the metric $|x-y|$ form a complete metric space.", False, r"The sequence $\frac1k$ is Cauchy but its limit $0$ is not positive.", "intermediate"),
    ("metric.cauchy", r"Every finite-dimensional normed space is complete.", True, r"All norms are equivalent to the Euclidean one, and $\mathbb R^n$ is complete.", "intermediate"),
    ("metric.cauchy", r"Every Cauchy sequence is bounded.", True, r"For $\varepsilon=1$ all terms after $N$ lie within distance $1$ of $x_N$.", "advanced"),
    ("metric.cauchy", r"The sequence $x_k=\frac1k$ is a Cauchy sequence in $\mathbb R$.", True, r"It converges to $0$, hence it is Cauchy.", "beginner"),
    ("metric.cauchy", r"The sequence $x_k=(-1)^k$ is a Cauchy sequence in $\mathbb R$.", False, r"$|x_k-x_{k+1}|=2$ for every $k$.", "beginner"),
    ("metric.cauchy", r"A contraction on a complete metric space has exactly one fixed point (Banach).", True, r"This is the Banach fixed-point theorem.", "beginner"),

    # --- Gram-Schmidt, orthogonal matrices, QR ---
    ("gs.process", r"In the Gram–Schmidt process the first vector is $v_1=u_1$ (before normalising).", True, r"No earlier vector has to be subtracted.", "beginner"),
    ("gs.process", r"Gram–Schmidt applied to linearly independent $u_1,\dots,u_k$ gives orthogonal vectors with $\operatorname{span}(v_1,\dots,v_j)=\operatorname{span}(u_1,\dots,u_j)$ for every $j$.", True, r"Each $v_j$ is $u_j$ minus a combination of $v_1,\dots,v_{j-1}$.", "beginner"),
    ("gs.process", r"Applied to a linearly dependent list, Gram–Schmidt produces a zero vector.", True, r"When $u_j$ lies in the span of the earlier vectors, subtracting its projections leaves $0$.", "intermediate"),
    ("gs.process", r"The result of Gram–Schmidt does not depend on the order of the input vectors.", False, r"For $u_1=(1,0)$, $u_2=(1,1)$ we get $q_1=(1,0)$; in the other order $q_1=(1,1)/\sqrt2$.", "intermediate"),
    ("gs.process", r"If $v_1$ is a unit vector, then $v_2=u_2-\langle u_2,v_1\rangle v_1$ is orthogonal to $v_1$.", True, r"$\langle v_2,v_1\rangle=\langle u_2,v_1\rangle-\langle u_2,v_1\rangle\langle v_1,v_1\rangle=0$.", "intermediate"),
    ("gs.process", r"Gram–Schmidt works in every inner product space, for instance for polynomials with $\langle p,q\rangle=\int_0^1pq$.", True, r"Only the inner product axioms are used. For $1,x$ one gets $v_1=1$, $v_2=x-\frac12$.", "intermediate"),
    ("gs.orth", r"If $Q$ is orthogonal, then $\|Qx\|=\|x\|$ for all $x$.", True, r"$\|Qx\|^2=x^TQ^TQx=x^Tx$.", "beginner"),
    ("gs.orth", r"If $Q$ is orthogonal, then $\det Q=\pm1$.", True, r"$1=\det(Q^TQ)=(\det Q)^2$.", "beginner"),
    ("gs.orth", r"If $Q$ is orthogonal, then $Q^{-1}=Q^T$.", True, r"This is $Q^TQ=I$.", "beginner"),
    ("gs.orth", r"The sum of two orthogonal matrices is orthogonal.", False, r"$I+I=2I$ is not orthogonal.", "beginner"),
    ("gs.orth", r"The product of two orthogonal matrices is orthogonal.", True, r"$(QQ')^T(QQ')=Q'^TQ^TQQ'=I$.", "beginner"),
    ("gs.orth", r"All eigenvalues of a real orthogonal matrix are real.", False, r"A rotation by $90^\circ$ has the eigenvalues $\pm i$.", "intermediate"),
    ("gs.orth", r"Every real square matrix with determinant $1$ is orthogonal.", False, r"$\begin{pmatrix}1&1\\0&1\end{pmatrix}$ has $\det=1$ but its columns are not orthogonal.", "beginner"),
    ("gs.orth", r"A square matrix with pairwise orthogonal columns is orthogonal.", False, r"The columns must also have length $1$: $2I$ has orthogonal columns but $(2I)^T(2I)=4I$.", "beginner"),
    ("gs.qr", r"In $A=QR$ the matrix $R$ is upper triangular.", True, r"$a_j$ lies in the span of $q_1,\dots,q_j$, so $R_{ij}=0$ for $i>j$.", "beginner"),
    ("gs.qr", r"In the QR decomposition from Gram–Schmidt the diagonal entries of $R$ are positive.", True, r"$R_{jj}=\|v_j\|>0$ for independent columns.", "intermediate"),
    ("gs.qr", r"If $A$ has linearly independent columns, then $R$ in $A=QR$ is invertible.", True, r"Its diagonal entries are positive.", "intermediate"),
    ("gs.qr", r"If $A=QR$ with $Q^TQ=I$, then $A^TA=R^TR$.", True, r"$A^TA=R^TQ^TQR=R^TR$.", "intermediate"),
    ("gs.qr", r"If $A=QR$ has independent columns, the least squares problem $\min\|Ax-b\|$ is solved by $Rx=Q^Tb$.", True, r"The normal equations $R^TRx=R^TQ^Tb$ reduce to $Rx=Q^Tb$ since $R$ is invertible.", "advanced"),
    ("gs.qr", r"A QR decomposition exists only for square matrices.", False, r"For $A\in\mathbb R^{m\times n}$ with independent columns, $Q$ is $m\times n$ with orthonormal columns and $R$ is $n\times n$.", "beginner"),
    ("gs.qr", r"The entries of $R$ are $R_{ij}=\langle a_j,q_i\rangle$ for $i\le j$.", True, r"Expand $a_j=\sum_iR_{ij}q_i$ and take the inner product with $q_i$.", "intermediate"),

    # --- spectral decomposition ---
    ("spec.decomp", r"Every real symmetric matrix is orthogonally diagonalisable.", True, r"This is the spectral theorem.", "beginner"),
    ("spec.decomp", r"Eigenvectors of a real symmetric matrix belonging to distinct eigenvalues are orthogonal.", True, r"$\lambda\langle u,v\rangle=\langle Au,v\rangle=\langle u,Av\rangle=\mu\langle u,v\rangle$, and $\lambda\ne\mu$.", "beginner"),
    ("spec.decomp", r"Every diagonalisable real matrix is orthogonally diagonalisable.", False, r"$\begin{pmatrix}1&1\\0&2\end{pmatrix}$ has distinct eigenvalues but is not symmetric; its eigenvectors $(1,0)$ and $(1,1)$ are not orthogonal.", "intermediate"),
    ("spec.decomp", r"All eigenvalues of a real symmetric matrix are real.", True, r"Part of the spectral theorem.", "beginner"),
    ("spec.decomp", r"A symmetric matrix can be written as $A=\sum_i\lambda_iq_iq_i^T$ with orthonormal eigenvectors $q_i$.", True, r"This is $Q\Lambda Q^T$ written column by column.", "intermediate"),
    ("spec.decomp", r"For a symmetric matrix the rank equals the number of non-zero eigenvalues counted with multiplicity.", True, r"$\operatorname{rank}A=\operatorname{rank}\Lambda$.", "intermediate"),
    ("spec.decomp", r"For a symmetric matrix $\operatorname{tr}(A^k)=\sum_i\lambda_i^k$.", True, r"$A^k=Q\Lambda^kQ^T$ and the trace is invariant.", "intermediate"),
    ("spec.decomp", r"$\begin{pmatrix}0&1\\-1&0\end{pmatrix}$ is orthogonally diagonalisable over $\mathbb R$.", False, r"It is not symmetric and has no real eigenvalues.", "advanced"),
    ("spec.decomp", r"For a unit vector $q$ the matrix $qq^T$ is the orthogonal projection onto $\operatorname{span}(q)$.", True, r"$qq^Tx=\langle x,q\rangle q$.", "advanced"),

    # --- singular value decomposition and pseudoinverse ---
    ("svd.decomp", r"Every real matrix has a singular value decomposition.", True, r"Even non-square and singular matrices; $A^TA$ is always positive semidefinite.", "beginner"),
    ("svd.decomp", r"The singular values of $A$ are the square roots of the eigenvalues of $A^TA$.", True, r"This is the definition.", "beginner"),
    ("svd.decomp", r"A singular value can be negative.", False, r"$\sigma_i=\sqrt{\lambda_i}\ge0$.", "beginner"),
    ("svd.decomp", r"The rank of $A$ equals the number of non-zero singular values.", True, r"$\operatorname{rank}A=\operatorname{rank}A^TA$ and $\sigma_i>0$ iff $\lambda_i>0$.", "beginner"),
    ("svd.decomp", r"The matrices $U$ and $V$ of an SVD are unique.", False, r"The singular values are unique but the columns can change sign simultaneously, and for $A=I$ every orthogonal $U=V$ works.", "intermediate"),
    ("svd.decomp", r"$A$ and $A^T$ have the same non-zero singular values.", True, r"$AA^T$ and $A^TA$ have the same non-zero eigenvalues.", "intermediate"),
    ("svd.decomp", r"For a symmetric matrix the singular values are the absolute values of the eigenvalues.", True, r"$A^TA=A^2$ has the eigenvalues $\lambda_i^2$.", "intermediate"),
    ("svd.decomp", r"All singular values of an orthogonal matrix equal $1$.", True, r"$Q^TQ=I$ has all eigenvalues $1$.", "intermediate"),
    ("svd.decomp", r"The spectral norm $\|A\|_2$ equals the largest singular value $\sigma_1$.", True, r"$\|A\|_2=\sqrt{\lambda_{\max}(A^TA)}$.", "intermediate"),
    ("svd.decomp", r"$\|A\|_F^2=\sigma_1^2+\dots+\sigma_r^2$.", True, r"$\|A\|_F^2=\operatorname{tr}(A^TA)=\sum\lambda_i$.", "intermediate"),
    ("svd.decomp", r"For a square matrix $A$, $|\det A|$ equals the product of the singular values.", True, r"$\det(A^TA)=(\det A)^2=\prod\sigma_i^2$.", "advanced"),
    ("svd.pinv", r"Every real matrix has a Moore–Penrose pseudoinverse.", True, r"$A^+=V\Sigma^+U^T$ exists for every SVD.", "beginner"),
    ("svd.pinv", r"If $A$ is invertible, then $A^+=A^{-1}$.", True, r"$A^{-1}$ satisfies the four Penrose conditions, and $A^+$ is unique.", "beginner"),
    ("svd.pinv", r"$(A^+)^+=A$ for every real matrix $A$.", True, r"The Penrose conditions are symmetric in $A$ and $A^+$.", "intermediate"),
    ("svd.pinv", r"$AA^+=I$ for every real matrix $A$.", False, r"$AA^+$ is the orthogonal projection onto the image of $A$; for $A=\begin{pmatrix}1\\0\end{pmatrix}$ it is $\begin{pmatrix}1&0\\0&0\end{pmatrix}$.", "intermediate"),
    ("svd.pinv", r"If $A$ has linearly independent columns, then $A^+=(A^TA)^{-1}A^T$.", True, r"Then $A^TA$ is invertible and $(A^TA)^{-1}A^T$ satisfies the Penrose conditions.", "intermediate"),
    ("svd.pinv", r"For a rank-one matrix $A=ab^T$ we have $A^+=\dfrac{A^T}{\|a\|^2\|b\|^2}$.", True, r"$\sigma_1=\|a\|\|b\|$ and $A^+=\frac1{\sigma_1}v_1u_1^T=\frac{A^T}{\sigma_1^2}$.", "advanced"),
    ("svd.pinv", r"The non-zero singular values of $A^+$ are the reciprocals of the non-zero singular values of $A$.", True, r"$A^+=V\Sigma^+U^T$ and $\Sigma^+$ contains $1/\sigma_i$.", "advanced"),
    ("svd.pinv", r"The pseudoinverse $A^+$ is obtained by taking the reciprocal of every entry of $A$.", False, r"It is built from the SVD; for $\begin{pmatrix}1&1\\1&1\end{pmatrix}$ the entrywise reciprocal is not $A^+=\frac14A$.", "beginner"),
    ("svd.apply", r"$x^+=A^+b$ is the least squares solution of $Ax=b$ with the smallest Euclidean norm.", True, r"Among all minimisers of $\|Ax-b\|$ it is the one orthogonal to $\ker A$.", "beginner"),
    ("svd.apply", r"The truncated SVD $A_k=\sum_{i\le k}\sigma_iu_iv_i^T$ is a best rank-$k$ approximation in the Frobenius norm.", True, r"Eckart–Young theorem.", "intermediate"),
    ("svd.apply", r"The spectral-norm error of the best rank-$k$ approximation is $\sigma_{k+1}$.", True, r"$\|A-A_k\|_2=\sigma_{k+1}$.", "intermediate"),
    ("svd.apply", r"The first principal direction of centred data is an eigenvector of the covariance matrix for its largest eigenvalue.", True, r"It maximises the variance $\frac1N\|Xv\|^2$ over unit vectors.", "intermediate"),
    ("svd.apply", r"The covariance matrix $S=\frac1NX^TX$ is positive semidefinite.", True, r"$v^TSv=\frac1N\|Xv\|^2\ge0$.", "intermediate"),
    ("svd.apply", r"The fraction of variance explained by the first principal component is $\lambda_1/(\lambda_1+\dots+\lambda_d)$.", True, r"The total variance is $\operatorname{tr}S=\sum\lambda_i$.", "beginner"),
    ("svd.apply", r"If $A$ has linearly independent columns, the least squares problem $\min\|Ax-b\|$ has a unique solution.", True, r"$A^TA$ is invertible, so $x=(A^TA)^{-1}A^Tb=A^+b$.", "intermediate"),
    ("svd.iter", r"If $\|B\|<1$ for some operator norm, then $x_{k+1}=Bx_k+c$ converges for every starting vector.", True, r"$B$ is a contraction, so Banach's theorem applies; equivalently $I-B$ is invertible with Neumann series.", "intermediate"),
    ("svd.iter", r"If $\|B\|_\infty\ge1$, the iteration $x_{k+1}=Bx_k+c$ diverges.", False, r"A norm $\ge1$ is inconclusive: $B$ can still have spectral radius below $1$ (e.g. $\begin{pmatrix}0&2\\0&0\end{pmatrix}$ has $\|B\|_\infty=2$ but $B^2=0$).", "intermediate"),
    ("svd.iter", r"The iteration $x_{k+1}=Bx_k+c$ converges for every starting vector if and only if the spectral radius of $B$ is less than $1$.", True, r"Standard convergence criterion for linear iterations.", "advanced"),
    ("svd.iter", r"If $\|B\|<1$ in an operator norm, then $(I-B)^{-1}=\sum_{k\ge0}B^k$.", True, r"Neumann series.", "beginner"),
    ("svd.iter", r"The Jacobi method converges for every strictly diagonally dominant matrix.", True, r"Then $\|B\|_\infty<1$ for the Jacobi iteration matrix $B=-D^{-1}(L+U)$.", "intermediate"),

    # --- probability ---
    ("prob.space", r"Every σ-algebra contains the empty set.", True, r"$\emptyset=\Omega^c$.", "beginner"),
    ("prob.space", r"A σ-algebra is closed under taking complements.", True, r"This is axiom (S2).", "beginner"),
    ("prob.space", r"The collection $\{\emptyset,\{1\},\Omega\}$ is a σ-algebra on $\Omega=\{1,2,3\}$.", False, r"The complement $\{2,3\}$ of $\{1\}$ is missing.", "beginner"),
    ("prob.space", r"The power set of $\Omega$ is a σ-algebra.", True, r"All three axioms hold trivially.", "beginner"),
    ("prob.space", r"$P(A^c)=1-P(A)$ in every probability space.", True, r"$A$ and $A^c$ are disjoint with union $\Omega$.", "beginner"),
    ("prob.space", r"$P(A\cup B)=P(A)+P(B)$ for all events $A,B$.", False, r"Only for disjoint events; in general $P(A\cup B)=P(A)+P(B)-P(A\cap B)$.", "beginner"),
    ("prob.space", r"The σ-algebra generated by a partition of $\Omega$ into $3$ non-empty sets has $8$ elements.", True, r"Its elements are the $2^3$ unions of blocks.", "intermediate"),
    ("prob.space", r"The union of two σ-algebras on $\Omega$ is always a σ-algebra.", False, r"On $\Omega=\{1,2,3\}$ take $\{\emptyset,\{1\},\{2,3\},\Omega\}$ and $\{\emptyset,\{2\},\{1,3\},\Omega\}$: $\{1\}\cup\{2\}$ is in neither.", "advanced"),
    ("prob.space", r"The intersection of two σ-algebras on $\Omega$ is always a σ-algebra.", True, r"Each axiom holds in both, hence in the intersection.", "advanced"),
    ("prob.space", r"If $A\subseteq B$ then $P(A)\le P(B)$.", True, r"$P(B)=P(A)+P(B\setminus A)\ge P(A)$.", "beginner"),
    ("prob.cond", r"For $P(B)>0$ the conditional probability is $P(A\mid B)=\dfrac{P(A\cap B)}{P(B)}$.", True, r"This is the definition.", "beginner"),
    ("prob.cond", r"Two disjoint events with positive probability are independent.", False, r"$P(A\cap B)=0\ne P(A)P(B)$.", "beginner"),
    ("prob.cond", r"Events $A$ and $B$ are independent if and only if $P(A\cap B)=P(A)P(B)$.", True, r"This is the definition.", "beginner"),
    ("prob.cond", r"$P(A\mid B)=P(B\mid A)$ for all events of positive probability.", False, r"They differ unless $P(A)=P(B)$; Bayes' theorem relates them.", "beginner"),
    ("prob.cond", r"If $A$ and $B$ are independent, then $A$ and $B^c$ are independent.", True, r"$P(A\cap B^c)=P(A)-P(A)P(B)=P(A)P(B^c)$.", "advanced"),
    ("prob.cond", r"An event of probability $0$ is independent of every event.", True, r"$P(A\cap B)\le P(A)=0=P(A)P(B)$.", "advanced"),
    ("prob.cond", r"For a fair die the events $\{1,2,3,4\}$ and $\{2,4,6\}$ are independent.", True, r"$P(A\cap B)=\frac13=\frac23\cdot\frac12$.", "intermediate"),
    ("prob.cond", r"For a fair die the events $\{1,2\}$ and $\{2,3\}$ are independent.", False, r"$P(A\cap B)=\frac16\ne\frac19=P(A)P(B)$.", "intermediate"),
    ("prob.cond", r"$P(A\cap B)=P(A\mid B)P(B)$ whenever $P(B)>0$.", True, r"Multiplication rule.", "beginner"),
    ("prob.bayes", r"The law of total probability requires that the events $B_1,\dots,B_k$ form a partition of $\Omega$.", True, r"The sets $A\cap B_i$ must be disjoint with union $A$.", "beginner"),
    ("prob.bayes", r"$P(B\mid A)=\dfrac{P(A\mid B)P(B)}{P(A)}$ whenever $P(A)>0$.", True, r"Bayes' theorem.", "beginner"),
    ("prob.bayes", r"With prevalence $1\%$, sensitivity $95\%$ and false-positive rate $5\%$, a positive test means that the person is more likely sick than healthy.", False, r"$P(D\mid +)=\frac{0.0095}{0.059}=\frac{19}{118}\approx0.16<\frac12$.", "intermediate"),
    ("prob.bayes", r"For a partition $B_1,\dots,B_k$, $P(A)=\sum_iP(A\mid B_i)$.", False, r"The terms must be weighted: $P(A)=\sum_iP(A\mid B_i)P(B_i)$.", "beginner"),
    ("prob.bayes", r"If $B_1,\dots,B_k$ is a partition and $P(A)>0$, then $\sum_iP(B_i\mid A)=1$.", True, r"By Bayes' theorem the sum equals $\frac{\sum_iP(A\mid B_i)P(B_i)}{P(A)}=1$.", "intermediate"),
    ("prob.bayes", r"$P(A)=P(A\mid B)P(B)+P(A\mid B^c)P(B^c)$ for every event $B$ with $0<P(B)<1$.", True, r"Total probability for the partition $\{B,B^c\}$.", "beginner"),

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



# Short, standard procedures shown on the chapter summary sheet (supplementary).
ALGORITHMS: dict[str, list[str]] = {
    "inner": ["Gram matrix of $u_1,\\dots,u_k$: $g_{ij}=\\langle u_j,u_i\\rangle$; right-hand side $b_i=\\langle v,u_i\\rangle$; solve $Gc=b$.",
              "$v\\in\\operatorname{span}(u_1,\\dots,u_k)$ $\\iff$ $\\|v\\|^2=b^*c$; then $v=\\sum_jc_ju_j$, uniquely iff $\\det G\\ne0$.",
              "Angle: $\\cos\\theta=\\langle x,y\\rangle/(\\|x\\|\\|y\\|)$; parallelogram law and polarization connect norms and inner products."],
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
    "pd": ["Symmetric $2\\times2$ matrix $\\begin{pmatrix}a&b\\\\b&c\\end{pmatrix}$: positive definite $\\iff$ $a>0$ and $ac-b^2>0$.",
           "Symmetric $n\\times n$ matrix: positive definite $\\iff$ all leading principal minors are positive $\\iff$ all eigenvalues are positive.",
           "$\\langle x,y\\rangle_A=\\langle Ax,y\\rangle$ is an inner product $\\iff$ $A$ is symmetric and positive definite; check bilinearity, symmetry and definiteness separately."],
    "norm": ["Norm axioms: $\\|x\\|\\ge0$ with equality only for $x=0$, $\\|\\lambda x\\|=|\\lambda|\\|x\\|$, triangle inequality.",
             "Equivalence constants: find $m,M$ with $m\\|x\\|_a\\le\\|x\\|_b\\le M\\|x\\|_a$; the symmetric constants are $1/M$ and $1/m$.",
             "$\\|\\alpha x+\\beta y\\|^2=\\alpha^2\\|x\\|^2+2\\alpha\\beta\\langle x,y\\rangle+\\beta^2\\|y\\|^2$; $\\|A\\|_1$ = maximal column sum, $\\|A\\|_\\infty$ = maximal row sum."],
    "metric": ["Metric axioms: $d(x,y)=0\\iff x=y$, symmetry, triangle inequality. To refute a metric, name the failing axiom and give numbers.",
               "Powers: $d^\\alpha$ is a metric for $0<\\alpha\\le1$ (use $(a+b)^\\alpha\\le a^\\alpha+b^\\alpha$). Equivalence: study $q=d^*/d$; it must be bounded above and away from $0$.",
               "Cauchy: $d(x_k,x_l)<\\varepsilon$ for $k,l\\ge N$; a space is complete if every Cauchy sequence converges in it."],
    "gs": ["Gram–Schmidt: $v_k=u_k-\\sum_{j<k}\\frac{\\langle u_k,v_j\\rangle}{\\langle v_j,v_j\\rangle}v_j$, then normalise.",
           "QR: $A=QR$ with $Q$ the Gram–Schmidt vectors (normalised) and $R_{ij}=\\langle a_j,q_i\\rangle$ for $i\\le j$; $R$ is upper triangular with positive diagonal."],
    "spec": ["Symmetric $A$: eigenvalues are real, eigenvectors of distinct eigenvalues are orthogonal; $A=Q\\Lambda Q^T=\\sum_i\\lambda_iq_iq_i^T$."],
    "svd": ["SVD by hand: eigenvalues $\\lambda_i$ of $A^TA$, $\\sigma_i=\\sqrt{\\lambda_i}$, orthonormal eigenvectors $v_i$, then $u_i=Av_i/\\sigma_i$.",
            "Pseudoinverse: $A^+=V\\Sigma^+U^T$; for rank $1$, $A^+=A^T/\\|A\\|_F^2$. Minimum-norm least squares solution: $x^+=A^+b$.",
            "Best rank-$k$ approximation: truncate the SVD; the spectral-norm error is $\\sigma_{k+1}$.",
            "Iteration $x_{k+1}=Bx_k+c$ converges if $\\|B\\|<1$ in some operator norm; error bound $\\|x_k-x^*\\|\\le\\frac{\\|B\\|^k}{1-\\|B\\|}\\|x_1-x_0\\|$."],
    "prob": ["Probability space $(\\Omega,\\mathcal F,P)$: $\\mathcal F$ is a σ-algebra (contains $\\Omega$, closed under complements and countable unions), $P(\\Omega)=1$, $P$ is countably additive.",
             "Total probability: $P(A)=\\sum_iP(A\\mid B_i)P(B_i)$ for a partition $(B_i)$. Bayes: $P(B_j\\mid A)=\\frac{P(A\\mid B_j)P(B_j)}{P(A)}$."],

}
