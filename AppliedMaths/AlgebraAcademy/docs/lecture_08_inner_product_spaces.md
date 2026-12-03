# Lecture 8: Inner product spaces, induced norm, containment and representation problems

<!-- page 1 -->
## 1. Inner product spaces: definition and basic properties

Throughout, $F$ denotes $\mathbb{R}$ or $\mathbb{C}$, and $\overline{z}$ is the complex conjugate of $z$ (for $F = \mathbb{R}$ the conjugation does nothing). The inner product is linear in the first argument and conjugate-linear in the second.

**Definition 1 (Inner product, inner product space).** Let $V$ be a vector space over $F$. A map $\langle \cdot, \cdot \rangle : V \times V \to F$ is an **inner product** if for all $x, y, z \in V$ and $\alpha, \beta \in F$:
- (IP1) *Conjugate symmetry:* $\langle x, y \rangle = \overline{\langle y, x \rangle}$.
- (IP2) *Linearity in the first argument:* $\langle \alpha x + \beta y, z \rangle = \alpha \langle x, z \rangle + \beta \langle y, z \rangle$.
- (IP3) *Positive definiteness:* $\langle x, x \rangle > 0$ for $x \ne 0$.

A vector space together with an inner product is an **inner product space**. A real inner product space is also called a **Euclidean space**, a complex one a **unitary space**.

**Theorem 1 (Basic properties).** In an inner product space, for all $x, y, z \in V$ and $\alpha, \beta \in F$:
- (1) $\langle x, \alpha y + \beta z \rangle = \overline{\alpha} \langle x, y \rangle + \overline{\beta} \langle x, z \rangle$ (conjugate-linearity in the second argument).
- (2) $\langle 0, y \rangle = \langle y, 0 \rangle = 0$, and $\langle x, x \rangle = 0$ if and only if $x = 0$.
- (3) $\langle x, x \rangle$ is a real number.
- (4) If $\langle x, z \rangle = \langle y, z \rangle$ for all $z \in V$, then $x = y$.

**Proof.** (1) By (IP1) and (IP2), $\langle x, \alpha y + \beta z \rangle = \overline{\langle \alpha y + \beta z, x \rangle} = \overline{\alpha \langle y, x \rangle + \beta \langle z, x \rangle} = \overline{\alpha} \langle x, y \rangle + \overline{\beta} \langle x, z \rangle$. (2) By linearity $\langle 0, y \rangle = \langle 0 \cdot 0, y \rangle = 0 \cdot \langle 0, y \rangle = 0$, and $\langle y, 0 \rangle = \overline{\langle 0, y \rangle} = 0$. With (IP3) this gives $\langle x, x \rangle = 0 \iff x = 0$. (3) By (IP1), $\langle x, x \rangle = \overline{\langle x, x \rangle}$, so it is real. (4) Then $\langle x - y, z \rangle = 0$ for all $z$; choose $z = x - y$ to get $\langle x - y, x - y \rangle = 0$, hence $x = y$ by (2). $\blacksquare$

**Example 1 (Standard inner products).** On $\mathbb{R}^n$ the **standard inner product** is $\langle x, y \rangle = x_1 y_1 + \dots + x_n y_n = y^T x$. On $\mathbb{C}^n$ it is $\langle x, y \rangle = x_1 \overline{y_1} + \dots + x_n \overline{y_n} = y^* x$, where $y^* = \overline{y}^T$. Conjugate symmetry and positivity hold because $\langle x, x \rangle = \sum_i |x_i|^2$.

**Example 2 (Weighted inner product).** For fixed weights $w_1, \dots, w_n > 0$ the formula $\langle x, y \rangle_w = \sum_i w_i x_i \overline{y_i}$ is an inner product on $F^n$ which differs from the standard one. For $w = (1, 2)$ on $\mathbb{R}^2$: $\langle (1, 1), (1, -1) \rangle_w = 1 - 2 = -1 \ne 0$, although the vectors are orthogonal for the standard inner product.

**Example 3 (Matrices).** On $M_{m \times n}(\mathbb{C})$ the **Frobenius inner product** $\langle A, B \rangle = \operatorname{tr}(B^* A) = \sum_{i,j} a_{ij} \overline{b_{ij}}$ is an inner product, since $\langle A, A \rangle = \sum_{i,j} |a_{ij}|^2 > 0$ for $A \ne 0$.

**Example 4 (Functions and polynomials).** On the space $C[a, b]$ of continuous real functions, $\langle f, g \rangle = \int_a^b f(t) g(t)\, dt$ is an inner product: it is symmetric and linear, and $\langle f, f \rangle = \int_a^b f^2 = 0$ forces the continuous function $f$ to vanish identically. By restriction it is an inner product on the polynomials $\mathbb{R}[x]_{\le n}$. For $[a, b] = [0, 1]$ we get $\langle 1, 1 \rangle = 1$, $\langle x, 1 \rangle = \tfrac12$, $\langle x, x \rangle = \langle x^2, 1 \rangle = \tfrac13$.

**Example 5 (Not an inner product).** The form $\langle x, y \rangle = x_1 y_1 - x_2 y_2$ on $\mathbb{R}^2$ is symmetric and bilinear, but $\langle (1, 1), (1, 1) \rangle = 0$ with $(1, 1) \ne 0$, so (IP3) fails.

**Theorem 2 (Inner products on $\mathbb{R}^n$).** Every inner product on $\mathbb{R}^n$ has the form $\langle x, y \rangle = y^T M x$ with a symmetric positive definite matrix $M$, namely $M_{ij} = \langle e_j, e_i \rangle$. Conversely, each such $M$ defines an inner product.

**Proof.** Writing $x = \sum_j x_j e_j$ and $y = \sum_i y_i e_i$, bilinearity gives $\langle x, y \rangle = \sum_{i,j} y_i \langle e_j, e_i \rangle x_j = y^T M x$. Symmetry of the inner product means $M = M^T$, and (IP3) means $x^T M x > 0$ for $x \ne 0$, which is positive definiteness. The converse is checked axiom by axiom. $\blacksquare$

<!-- page 2 -->
## 2. Norm, angle and orthogonality

**Definition 2 (Length and orthogonality).** In an inner product space the **length** (norm) of $x$ is $\|x\| = \sqrt{\langle x, x \rangle}$. Vectors $x, y$ are **orthogonal**, written $x \perp y$, if $\langle x, y \rangle = 0$. A vector $x$ is a **unit vector** if $\|x\| = 1$. For subsets, $x \perp S$ means $x \perp s$ for every $s \in S$.

**Theorem 3 (Cauchy–Schwarz inequality).** For all $x, y \in V$
$$|\langle x, y \rangle| \le \|x\| \, \|y\|,$$
and equality holds if and only if $x$ and $y$ are linearly dependent.

**Proof.** If $y = 0$ both sides are $0$ and $x, y$ are dependent. Let $y \ne 0$ and put $z = x - \dfrac{\langle x, y \rangle}{\langle y, y \rangle}\, y$. Then $\langle z, y \rangle = \langle x, y \rangle - \dfrac{\langle x, y \rangle}{\langle y, y \rangle} \langle y, y \rangle = 0$, so $z \perp y$ and
$$0 \le \langle z, z \rangle = \langle z, x \rangle = \|x\|^2 - \frac{|\langle x, y \rangle|^2}{\|y\|^2}.$$
This is the inequality. Equality holds if and only if $z = 0$, that is, $x$ is a multiple of $y$. $\blacksquare$

**Definition 3 (Angle).** In a real inner product space the **angle** between non-zero vectors $x, y$ is the unique $\theta \in [0, \pi]$ with
$$\cos \theta = \frac{\langle x, y \rangle}{\|x\| \, \|y\|}.$$
By Theorem 3 the right-hand side lies in $[-1, 1]$, so the definition makes sense. Then $x \perp y$ if and only if $\theta = \pi/2$, and $\theta \in \{0, \pi\}$ if and only if $x, y$ are linearly dependent.

**Example 6.** In $\mathbb{R}^3$ with the standard inner product let $x = (1, 1, 0)$ and $y = (0, 1, 1)$. Then $\langle x, y \rangle = 1$ and $\|x\| = \|y\| = \sqrt2$, so $\cos \theta = \tfrac12$ and $\theta = \pi/3$.

**Example 7 (The angle depends on the inner product).** In $\mathbb{R}^2$ the vectors $(1, 1)$ and $(1, -1)$ are orthogonal for the standard inner product. For the weighted product $\langle x, y \rangle_w$ with $w = (1, 2)$ of Example 2 we get $\langle (1, 1), (1, -1) \rangle_w = -1$, $\|(1, 1)\|_w = \sqrt3$, $\|(1, -1)\|_w = \sqrt3$, so $\cos \theta = -\tfrac13$.

**Example 8 (Functions).** In $C[0, 1]$ with $\langle f, g \rangle = \int_0^1 fg$ the functions $f = 1$ and $g = x$ have $\langle f, g \rangle = \tfrac12$, $\|f\| = 1$, $\|g\| = \tfrac1{\sqrt3}$, hence $\cos \theta = \tfrac{\sqrt3}{2}$ and $\theta = \pi/6$. The functions $1$ and $2x - 1$ are orthogonal, since $\int_0^1 (2x - 1)\, dx = 0$.

**Remark 1.** For complex spaces $\langle x, y \rangle$ is complex, so one usually does not define an angle; orthogonality $\langle x, y \rangle = 0$ is still meaningful and is the important notion.

**Theorem 4 (Pythagoras).** If $x \perp y$, then $\|x + y\|^2 = \|x\|^2 + \|y\|^2$. More generally, for pairwise orthogonal $x_1, \dots, x_k$ we have $\|x_1 + \dots + x_k\|^2 = \|x_1\|^2 + \dots + \|x_k\|^2$.

**Proof.** $\|x + y\|^2 = \langle x + y, x + y \rangle = \|x\|^2 + \langle x, y \rangle + \langle y, x \rangle + \|y\|^2$, and the two mixed terms vanish. The general case follows by expanding $\langle \sum_i x_i, \sum_j x_j \rangle = \sum_{i,j} \langle x_i, x_j \rangle$, where only the terms $i = j$ survive. $\blacksquare$

**Theorem 5.** Pairwise orthogonal non-zero vectors $x_1, \dots, x_k$ are linearly independent.

**Proof.** If $\sum_j c_j x_j = 0$, take the inner product with $x_i$: $0 = \sum_j c_j \langle x_j, x_i \rangle = c_i \|x_i\|^2$, so $c_i = 0$. $\blacksquare$

<!-- page 3 -->
## 3. The induced norm and its properties

**Definition 4 (Norm).** Let $V$ be a vector space over $F$. A function $\|\cdot\| : V \to \mathbb{R}$ is a **norm** if for all $x, y \in V$ and $\alpha \in F$:
- (N1) $\|x\| \ge 0$, and $\|x\| = 0$ if and only if $x = 0$ (positivity);
- (N2) $\|\alpha x\| = |\alpha| \, \|x\|$ (homogeneity);
- (N3) $\|x + y\| \le \|x\| + \|y\|$ (triangle inequality).

**Theorem 6 (The induced norm is a norm).** In an inner product space the function $\|x\| = \sqrt{\langle x, x \rangle}$, called the **norm induced by the inner product**, satisfies (N1), (N2) and (N3).

**Proof.** (N1) follows from Theorem 1(2) and (IP3). (N2): $\|\alpha x\|^2 = \langle \alpha x, \alpha x \rangle = \alpha \overline{\alpha} \langle x, x \rangle = |\alpha|^2 \|x\|^2$. (N3): we expand
$$\|x + y\|^2 = \|x\|^2 + 2 \operatorname{Re} \langle x, y \rangle + \|y\|^2 \le \|x\|^2 + 2 |\langle x, y \rangle| + \|y\|^2 \le (\|x\| + \|y\|)^2,$$
where the last step is the Cauchy–Schwarz inequality (Theorem 3). Taking square roots gives the claim. $\blacksquare$

**Definition 5 (Distance).** The **distance** of $x, y \in V$ is $d(x, y) = \|x - y\|$. It is symmetric, $d(x, y) = 0$ if and only if $x = y$, and $d(x, z) \le d(x, y) + d(y, z)$ by (N3).

**Theorem 7 (Further properties of the induced norm).** For all $x, y \in V$:
- (1) *Reverse triangle inequality:* $\big| \|x\| - \|y\| \big| \le \|x - y\|$.
- (2) *Parallelogram law:* $\|x + y\|^2 + \|x - y\|^2 = 2 \|x\|^2 + 2 \|y\|^2$.
- (3) *Polarization identity.* If $F = \mathbb{R}$, then $\langle x, y \rangle = \tfrac14 \big( \|x + y\|^2 - \|x - y\|^2 \big)$. If $F = \mathbb{C}$, then $\langle x, y \rangle = \tfrac14 \sum_{k=0}^{3} i^k \|x + i^k y\|^2$.

**Proof.** (1) By (N3), $\|x\| = \|(x - y) + y\| \le \|x - y\| + \|y\|$ and symmetrically $\|y\| \le \|x - y\| + \|x\|$. (2) Expand both squares: $\|x \pm y\|^2 = \|x\|^2 \pm 2 \operatorname{Re} \langle x, y \rangle + \|y\|^2$ and add. (3) In the real case subtract the two expansions: $\|x + y\|^2 - \|x - y\|^2 = 4 \langle x, y \rangle$. In the complex case $\langle x, i^k y \rangle = i^{-k} \langle x, y \rangle$, so $\|x + i^k y\|^2 = \|x\|^2 + \|y\|^2 + 2 \operatorname{Re}(i^{-k} \langle x, y \rangle)$. Multiply by $i^k$ and sum over $k = 0, \dots, 3$: the first two terms cancel since $\sum_k i^k = 0$, and $i^k \cdot 2 \operatorname{Re}(i^{-k} z) = z + i^{2k} \overline{z}$ sums to $4z$ because $\sum_k i^{2k} = 0$. $\blacksquare$

**Remark 2 (Which norms are induced?).** By the polarization identity the norm determines the inner product, so there is at most one inner product inducing a given norm. The Jordan–von Neumann theorem states that a norm is induced by an inner product if and only if it satisfies the parallelogram law.

**Example 9 (A norm which is not induced).** On $\mathbb{R}^2$ the norm $\|x\|_1 = |x_1| + |x_2|$ satisfies (N1)–(N3). For $x = (1, 0)$ and $y = (0, 1)$ we have $\|x + y\|_1^2 + \|x - y\|_1^2 = 4 + 4 = 8$, but $2 \|x\|_1^2 + 2 \|y\|_1^2 = 4$. The parallelogram law fails, so $\|\cdot\|_1$ is not induced by any inner product. The same holds for the maximum norm $\|x\|_\infty = \max(|x_1|, |x_2|)$.

**Example 10 (Induced norms of Examples 1–4).** The standard inner product of $\mathbb{R}^n$ induces the Euclidean norm $\|x\| = \sqrt{x_1^2 + \dots + x_n^2}$. The Frobenius inner product induces $\|A\|_F = \sqrt{\sum_{i,j} |a_{ij}|^2}$. On $C[0, 1]$ the inner product $\int_0^1 fg$ induces $\|f\| = \big( \int_0^1 f^2 \big)^{1/2}$; in this norm $\|x\| = \tfrac1{\sqrt3}$ and Cauchy–Schwarz reads $\big( \int_0^1 fg \big)^2 \le \int_0^1 f^2 \cdot \int_0^1 g^2$.

**Remark 3 (Normalization).** For $x \ne 0$ the vector $x / \|x\|$ is a unit vector with the same direction, by (N2). It is used to build orthonormal systems, in which $\langle u_i, u_j \rangle = \delta_{ij}$.

<!-- page 4 -->
## 4. The containment problem and the representation problem

Let $V$ be an inner product space, $u_1, \dots, u_k \in V$ given vectors, $U = \operatorname{span}(u_1, \dots, u_k)$ and $v \in V$.

**Definition 6 (Containment and representation problem).**
- The **containment problem** asks whether $v \in U$, that is, whether $v$ is a linear combination of $u_1, \dots, u_k$.
- The **representation problem** asks for coefficients $c_1, \dots, c_k \in F$ with $v = c_1 u_1 + \dots + c_k u_k$, and whether they are unique.

In $F^n$ with the standard inner product the problems are solved by Gaussian elimination of the system $[u_1 | \dots | u_k]\, c = v$. In a general inner product space (functions, polynomials, matrices) there are no coordinates in general, and the inner product offers an alternative: it turns the question about vectors in $V$ into a $k \times k$ system of scalar equations.

**Idea.** If $v = \sum_j c_j u_j$, then taking the inner product with $u_i$ gives, for every $i = 1, \dots, k$,
$$\langle v, u_i \rangle = \sum_{j=1}^k c_j \langle u_j, u_i \rangle.$$
The unknowns are the coefficients $c_j$, and all other quantities are numbers computed from the inner product.

**Example 11 (Why inner products help).** Let $V = \mathbb{R}[x]_{\le 2}$ with $\langle p, q \rangle = \int_0^1 pq$, $u_1 = 1$, $u_2 = x$, $v = x^2$. To decide whether $x^2 \in \operatorname{span}(1, x)$ one can compare coefficients in this simple case, but the same method works for any inner product space and for any $v$: the numbers $\langle u_j, u_i \rangle$ and $\langle v, u_i \rangle$ are all that is needed. The computation is carried out in Example 15.

<!-- page 5 -->
## 5. The Gram matrix and the Gaussian normal equations

**Definition 7 (Gram matrix).** The **Gram matrix** of $u_1, \dots, u_k$ is the $k \times k$ matrix $G = (g_{ij})$ with $g_{ij} = \langle u_j, u_i \rangle$. For $v \in V$ put $b = (b_1, \dots, b_k)^T$ with $b_i = \langle v, u_i \rangle$. The linear system
$$G\, c = b$$
for the unknown $c = (c_1, \dots, c_k)^T$ is called the system of **Gaussian normal equations** of $v$ with respect to $u_1, \dots, u_k$.

**Theorem 8 (Properties of the Gram matrix).** Let $G$ be the Gram matrix of $u_1, \dots, u_k$ and let $T : F^k \to V$, $T(c) = \sum_j c_j u_j$. Then:
- (1) $G$ is Hermitian, $G^* = G$ (symmetric in the real case).
- (2) $c^* G c = \|T(c)\|^2 \ge 0$ for every $c \in F^k$, so $G$ is positive semidefinite.
- (3) $\ker G = \ker T$. In particular $G$ is invertible if and only if $u_1, \dots, u_k$ are linearly independent, and in this case $G$ is positive definite.
- (4) $\operatorname{rank} G = \dim U$.

**Proof.** (1) $\overline{g_{ji}} = \overline{\langle u_i, u_j \rangle} = \langle u_j, u_i \rangle = g_{ij}$. (2) By sesquilinearity
$$c^* G c = \sum_{i,j} \overline{c_i}\, c_j \langle u_j, u_i \rangle = \Big\langle \sum_j c_j u_j, \sum_i c_i u_i \Big\rangle = \|T(c)\|^2.$$
(3) If $T(c) = 0$, then $\langle T(c), u_i \rangle = \sum_j c_j \langle u_j, u_i \rangle = (Gc)_i = 0$ for all $i$, so $c \in \ker G$. Conversely, if $Gc = 0$, then $\|T(c)\|^2 = c^* G c = 0$, so $T(c) = 0$. Linear independence of the $u_j$ means $\ker T = \{0\}$, which is equivalent to invertibility of the square matrix $G$; then $c^* G c = \|T(c)\|^2 > 0$ for $c \ne 0$. (4) By the rank–nullity theorem $\operatorname{rank} G = k - \dim \ker G = k - \dim \ker T = \dim \operatorname{im} T = \dim U$. $\blacksquare$

**Theorem 9 (Gram matrix of an inner product in coordinates).** Let $B = (b_1, \dots, b_n)$ be a basis of a finite-dimensional inner product space $V$ and $G$ its Gram matrix. Then for all $x, y \in V$
$$\langle x, y \rangle = [y]_B^* \, G \, [x]_B.$$
In particular, for $F = \mathbb{R}$ this is the form of Theorem 2 with $M = G$. The basis $B$ is orthonormal if and only if $G = I$, and then $\langle x, y \rangle = [y]_B^* [x]_B$ is the standard inner product of the coordinate vectors.

**Proof.** With $x = \sum_j x_j b_j$ and $y = \sum_i y_i b_i$ we get $\langle x, y \rangle = \sum_{i,j} x_j \overline{y_i} \langle b_j, b_i \rangle = \sum_{i,j} \overline{y_i}\, g_{ij}\, x_j$. The statement about orthonormality is the definition $g_{ij} = \delta_{ij}$. $\blacksquare$

**Example 12 (Gram matrices).** In $\mathbb{R}^3$ with the standard inner product, $u_1 = (1, 1, 0)$, $u_2 = (0, 1, 1)$ have
$$G = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}, \qquad \det G = 3 > 0,$$
so the vectors are linearly independent. For $u_1 = (1, 1, 0)$, $u_2 = (2, 2, 0)$ we get $G = \begin{pmatrix} 2 & 4 \\ 4 & 8 \end{pmatrix}$ with $\det G = 0$, in accordance with $u_2 = 2 u_1$. For $k = 2$ the inequality $\det G = \|u_1\|^2 \|u_2\|^2 - |\langle u_1, u_2 \rangle|^2 \ge 0$ is exactly the Cauchy–Schwarz inequality.

**Example 13 (Orthonormal vectors).** If $u_1, \dots, u_k$ are orthonormal, then $G = I$ and the normal equations read $c_i = \langle v, u_i \rangle$. The coefficients are the inner products (Fourier coefficients), with no system to solve.

**Theorem 10 (Solving the containment and representation problems).** Let $G c = b$ be the normal equations of $v$ with respect to $u_1, \dots, u_k$ and $U = \operatorname{span}(u_1, \dots, u_k)$.
- (1) The system $Gc = b$ always has a solution. If $c$ is a solution and $w = \sum_j c_j u_j$, then $v - w \perp U$, and $w$ does not depend on the choice of the solution $c$.
- (2) $\|v - w\|^2 = \|v\|^2 - b^* c$.
- (3) **Containment criterion.** $v \in U$ if and only if $\|v\|^2 = b^* c$ for a (equivalently, every) solution $c$ of $Gc = b$. In this case $v = w$.
- (4) **Representation.** If $v \in U$, then the coefficient vectors with $v = \sum_j c_j u_j$ are exactly the solutions of $Gc = b$. They are unique if and only if $u_1, \dots, u_k$ are linearly independent, that is, $G$ is invertible; then $c = G^{-1} b$.

**Proof.** (1) Let $c' \in \ker G = \ker T$ (Theorem 8). Then $c'^* b = \sum_i \overline{c'_i} \langle v, u_i \rangle = \langle v, T(c') \rangle = 0$, so $b \perp \ker G$. Since $G$ is Hermitian, $\operatorname{im} G = (\ker G^*)^\perp = (\ker G)^\perp$, hence $b \in \operatorname{im} G$ and the system is solvable. If $Gc = b$, then $\langle v - w, u_i \rangle = b_i - \sum_j c_j \langle u_j, u_i \rangle = b_i - (Gc)_i = 0$ for all $i$, so $v - w \perp u_i$ for all $i$, hence $v - w \perp U$. Two solutions differ by an element of $\ker G = \ker T$, which gives the same $w$. (2) Since $v - w \perp w$, we get $\|v - w\|^2 = \langle v - w, v \rangle = \|v\|^2 - \langle w, v \rangle = \|v\|^2 - \sum_j c_j \overline{b_j} = \|v\|^2 - b^* c$, which is real. (3) $v \in U$ if and only if $v = w$: if $v \in U$, then $v - w \in U$ and $v - w \perp U$, so $\|v - w\|^2 = \langle v - w, v - w \rangle = 0$. Now use (2). (4) If $v = \sum_j c_j u_j$, then $Gc = b$ by the Idea above. Conversely every solution gives $w = v$ by (3). Uniqueness follows from $\ker G = \ker T$, which is trivial if and only if the $u_j$ are independent. $\blacksquare$

**Example 14 (Containment and representation in $\mathbb{R}^3$).** Let $u_1 = (1, 1, 0)$, $u_2 = (0, 1, 1)$ with $G = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$ as in Example 12.
- For $v = (1, 3, 2)$: $b = (\langle v, u_1 \rangle, \langle v, u_2 \rangle) = (4, 5)$. The system $2c_1 + c_2 = 4$, $c_1 + 2 c_2 = 5$ gives $c = (1, 2)$, and $b^* c = 4 + 10 = 14 = \|v\|^2$. So $v \in U$ and $v = u_1 + 2 u_2$.
- For $v = (1, 2, 3)$: $b = (3, 5)$, $c = G^{-1} b = \tfrac13 \begin{pmatrix} 2 & -1 \\ -1 & 2 \end{pmatrix} (3, 5)^T = (\tfrac13, \tfrac73)$, and $b^* c = 1 + \tfrac{35}{3} = \tfrac{38}{3} \ne 14 = \|v\|^2$. So $v \notin U$. Here $w = (\tfrac13, \tfrac83, \tfrac73)$, $v - w = \tfrac23 (1, -1, 1)$, which is orthogonal to $u_1$ and $u_2$, and $\|v - w\|^2 = 14 - \tfrac{38}{3} = \tfrac43$.

**Example 15 (Polynomials).** Let $V = \mathbb{R}[x]_{\le 2}$ with $\langle p, q \rangle = \int_0^1 pq\,dx$, $u_1 = 1$, $u_2 = x$, $v = x^2$. Then
$$G = \begin{pmatrix} 1 & \tfrac12 \\ \tfrac12 & \tfrac13 \end{pmatrix}, \qquad b = \begin{pmatrix} \langle x^2, 1 \rangle \\ \langle x^2, x \rangle \end{pmatrix} = \begin{pmatrix} \tfrac13 \\ \tfrac14 \end{pmatrix}.$$
Since $\det G = \tfrac1{12}$ and $G^{-1} = \begin{pmatrix} 4 & -6 \\ -6 & 12 \end{pmatrix}$, we get $c = G^{-1} b = (-\tfrac16, 1)$, $w = x - \tfrac16$, and $b^* c = -\tfrac1{18} + \tfrac14 = \tfrac7{36}$. As $\|x^2\|^2 = \tfrac15 \ne \tfrac7{36}$, the polynomial $x^2$ is not in $\operatorname{span}(1, x)$, and $\|v - w\|^2 = \tfrac15 - \tfrac7{36} = \tfrac1{180}$. Indeed $x^2 - x + \tfrac16 = \tfrac16 (6x^2 - 6x + 1)$ is orthogonal to $1$ and $x$.

**Theorem 11 (Best approximation and least squares).** Let $c$ solve the normal equations $Gc = b$ and $w = \sum_j c_j u_j$. Then $w$ is the unique vector of $U$ closest to $v$:
$$\|v - w\| \le \|v - u\| \quad \text{for all } u \in U,$$
with equality only for $u = w$. Thus the normal equations solve the problem $\min_{c} \big\| v - \sum_j c_j u_j \big\|$, and $\|v - w\|$ is the distance of $v$ from $U$.

**Proof.** For $u \in U$ we have $w - u \in U$, so $v - w \perp w - u$ by Theorem 10(1). Pythagoras (Theorem 4) gives $\|v - u\|^2 = \|(v - w) + (w - u)\|^2 = \|v - w\|^2 + \|w - u\|^2 \ge \|v - w\|^2$, with equality if and only if $u = w$. $\blacksquare$

**Corollary 1 (Least squares in $\mathbb{R}^m$).** Let $A \in \mathbb{R}^{m \times k}$ have the columns $u_1, \dots, u_k$ and let $v \in \mathbb{R}^m$ with the standard inner product. Then $G = A^T A$, $b = A^T v$, and the normal equations are
$$A^T A\, x = A^T v.$$
Their solutions are exactly the minimizers of $\|Ax - v\|$ (the **least squares solutions** of $Ax = v$). If $A$ has independent columns, the solution is unique, $x = (A^T A)^{-1} A^T v$. The system $Ax = v$ itself is solvable if and only if $\|v\|^2 = b^T x$, that is, if and only if the least squares residual is zero.

**Proof.** $g_{ij} = \langle u_j, u_i \rangle = u_i^T u_j = (A^T A)_{ij}$ and $b_i = u_i^T v = (A^T v)_i$. The rest is Theorems 10 and 11. $\blacksquare$

**Example 16 (Fitting a line).** Fit $y = c_1 + c_2 t$ to the data points $(0, 1), (1, 2), (2, 2)$ in the least squares sense. With $u_1 = (1, 1, 1)$, $u_2 = (0, 1, 2)$ and $v = (1, 2, 2)$:
$$G = \begin{pmatrix} 3 & 3 \\ 3 & 5 \end{pmatrix}, \qquad b = \begin{pmatrix} 5 \\ 6 \end{pmatrix}, \qquad c = G^{-1} b = \frac16 \begin{pmatrix} 5 & -3 \\ -3 & 3 \end{pmatrix} \begin{pmatrix} 5 \\ 6 \end{pmatrix} = \begin{pmatrix} \tfrac76 \\ \tfrac12 \end{pmatrix}.$$
The best line is $y = \tfrac76 + \tfrac12 t$, with fitted values $(\tfrac76, \tfrac53, \tfrac{13}6)$ and residual $v - w = (-\tfrac16, \tfrac13, -\tfrac16)$, which is orthogonal to both $u_1$ and $u_2$. The residual is not zero, so the three points do not lie on a line.

**Remark 4 (Summary of the method).** To decide whether $v \in \operatorname{span}(u_1, \dots, u_k)$ and to represent it: (1) compute the Gram matrix $G$ with $g_{ij} = \langle u_j, u_i \rangle$ and the vector $b$ with $b_i = \langle v, u_i \rangle$; (2) solve $Gc = b$ (Gaussian elimination); (3) compute $\|v\|^2 - b^* c$: if it is $0$, then $v \in U$ and $v = \sum_j c_j u_j$, otherwise $v \notin U$ and $\sum_j c_j u_j$ is the vector of $U$ nearest to $v$; (4) the representation is unique if and only if $\det G \ne 0$. If $u_1, \dots, u_k$ are orthonormal, then $G = I$ and $c_j = \langle v, u_j \rangle$.
