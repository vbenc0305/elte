# Lecture 9: Orthogonality, orthogonal systems, orthogonal decomposition and its consequences

<!-- page 1 -->
## 1. Orthogonality of vectors and subspaces

Throughout, $V$ is an inner product space over $F = \mathbb{R}$ or $\mathbb{C}$ with the inner product $\langle \cdot, \cdot \rangle$ (linear in the first argument, conjugate-linear in the second) and the induced norm $\|x\| = \sqrt{\langle x, x \rangle}$.

**Definition 1 (Orthogonality).**
- Vectors $x, y \in V$ are **orthogonal**, written $x \perp y$, if $\langle x, y \rangle = 0$.
- A vector $x$ is **orthogonal to a set** $S \subseteq V$, written $x \perp S$, if $x \perp s$ for every $s \in S$.
- Two sets $S, T \subseteq V$ are **orthogonal**, written $S \perp T$, if $s \perp t$ for all $s \in S$, $t \in T$.
- For a subspace $U \le V$ the **orthogonal complement** is $U^\perp = \{ x \in V : x \perp U \}$.

**Theorem 1 (Basic properties of orthogonality).** For all $x, y, z, u_1, \dots, u_k \in V$ and $\alpha, \beta \in F$:
- (1) $x \perp y$ if and only if $y \perp x$.
- (2) $0 \perp x$ for every $x$; and $x \perp x$ if and only if $x = 0$. In particular, the only vector orthogonal to all of $V$ is $0$.
- (3) If $x \perp y$ and $x \perp z$, then $x \perp (\alpha y + \beta z)$.
- (4) $x \perp \operatorname{span}(u_1, \dots, u_k)$ if and only if $x \perp u_i$ for every $i = 1, \dots, k$.
- (5) $U^\perp$ is a subspace of $V$, and $U \cap U^\perp = \{0\}$.
- (6) If $U \subseteq W$ are subspaces, then $W^\perp \subseteq U^\perp$.

**Proof.** (1) $\langle y, x \rangle = \overline{\langle x, y \rangle}$, and a number is zero if and only if its conjugate is. (2) $\langle 0, x \rangle = 0$, and $\langle x, x \rangle = 0$ if and only if $x = 0$ by positive definiteness. If $x \perp V$, then $x \perp x$, so $x = 0$. (3) $\langle x, \alpha y + \beta z \rangle = \overline{\alpha} \langle x, y \rangle + \overline{\beta} \langle x, z \rangle = 0$. (4) "$\Rightarrow$" is trivial since $u_i \in \operatorname{span}(u_1, \dots, u_k)$. "$\Leftarrow$": by (3) $x$ is orthogonal to every linear combination of the $u_i$. (5) By (3), $U^\perp$ is closed under linear combinations, and $0 \in U^\perp$ by (2). If $x \in U \cap U^\perp$, then $x \perp x$, so $x = 0$. (6) If $x \perp W$, then in particular $x \perp U$. $\blacksquare$

**Remark 1 (How to test $x \perp U$).** By Theorem 1(4) it is enough to check orthogonality to a **spanning set** of $U$, for instance to a basis. This turns the condition on infinitely many vectors into finitely many equations $\langle x, u_i \rangle = 0$.

**Example 1 (Orthogonal complement in $\mathbb{R}^3$).** Let $U = \operatorname{span}(u_1, u_2)$ with $u_1 = (1, 1, 0)$, $u_2 = (0, 1, 1)$ and the standard inner product. Then $x \in U^\perp$ if and only if $x_1 + x_2 = 0$ and $x_2 + x_3 = 0$, so $U^\perp = \operatorname{span}\big( (1, -1, 1) \big)$. Here $\dim U + \dim U^\perp = 3$.

**Example 2 (Kernel and image).** Let $A \in \mathbb{R}^{m \times n}$ with the rows $r_1, \dots, r_m$ and the standard inner product. Then $Ax = 0$ means $\langle x, r_i \rangle = 0$ for all $i$, that is, $x \perp \operatorname{span}(r_1, \dots, r_m)$. Hence $\ker A = (\text{row space of } A)^\perp$. Applied to $A^T$ this gives $(\operatorname{im} A)^\perp = \ker A^T$.

**Example 3 (Functions and polynomials).** In $C[0, 1]$ with $\langle f, g \rangle = \int_0^1 fg$ the functions $1$ and $2x - 1$ are orthogonal. In $C[-1, 1]$ with $\langle f, g \rangle = \int_{-1}^1 fg$ every even function is orthogonal to every odd function, because the product is odd and the interval is symmetric. For instance $x \perp x^2$ and $x \perp 1$, but $1 \not\perp x^2$ since $\langle 1, x^2 \rangle = \tfrac23$.

**Example 4 (Matrices).** On $M_n(\mathbb{R})$ with the Frobenius inner product $\langle A, B \rangle = \operatorname{tr}(B^T A)$, every symmetric matrix $S$ is orthogonal to every skew-symmetric matrix $K$: $\operatorname{tr}(K^T S) = -\operatorname{tr}(KS)$ and $\operatorname{tr}(KS) = \operatorname{tr}\big((KS)^T\big) = \operatorname{tr}(S^T K^T) = -\operatorname{tr}(SK) = -\operatorname{tr}(KS)$, so $\operatorname{tr}(KS) = 0$.

**Example 5 (Orthogonality depends on the inner product).** The vectors $(1, 1)$ and $(1, -1)$ are orthogonal for the standard inner product on $\mathbb{R}^2$, but not for the weighted one $\langle x, y \rangle_w = x_1 y_1 + 2 x_2 y_2$, which gives $-1$.

<!-- page 2 -->
## 2. The Pythagorean theorem

**Theorem 2 (Pythagoras).** If $x \perp y$, then
$$\|x + y\|^2 = \|x\|^2 + \|y\|^2.$$
More generally, if $x_1, \dots, x_k$ are pairwise orthogonal, then $\|x_1 + \dots + x_k\|^2 = \|x_1\|^2 + \dots + \|x_k\|^2$.

**Proof.** $\|x + y\|^2 = \langle x + y, x + y \rangle = \|x\|^2 + \langle x, y \rangle + \langle y, x \rangle + \|y\|^2 = \|x\|^2 + 2 \operatorname{Re} \langle x, y \rangle + \|y\|^2$, and the mixed terms vanish for $x \perp y$. For $k$ vectors, $\big\| \sum_i x_i \big\|^2 = \sum_{i,j} \langle x_i, x_j \rangle$ and only the terms with $i = j$ survive. $\blacksquare$

**Theorem 3 (Converse of Pythagoras).** If $F = \mathbb{R}$, then $\|x + y\|^2 = \|x\|^2 + \|y\|^2$ holds if and only if $x \perp y$. If $F = \mathbb{C}$, the equality holds if and only if $\operatorname{Re} \langle x, y \rangle = 0$, which is weaker than $x \perp y$.

**Proof.** By the expansion in Theorem 2, $\|x + y\|^2 - \|x\|^2 - \|y\|^2 = 2 \operatorname{Re} \langle x, y \rangle$. For real spaces $\operatorname{Re} \langle x, y \rangle = \langle x, y \rangle$. $\blacksquare$

**Example 6 (The converse fails over $\mathbb{C}$).** In $\mathbb{C}$ with $\langle x, y \rangle = x \overline{y}$ take $x = 1$ and $y = i$. Then $\|x + y\|^2 = |1 + i|^2 = 2 = \|x\|^2 + \|y\|^2$, but $\langle x, y \rangle = \overline{i} = -i \ne 0$, so $x \not\perp y$.

**Example 7 (Right triangle).** In $\mathbb{R}^3$ let $x = (1, 2, 2)$ and $y = (2, 1, -2)$. Then $\langle x, y \rangle = 2 + 2 - 4 = 0$, $\|x\|^2 = \|y\|^2 = 9$ and $x + y = (3, 3, 0)$ with $\|x + y\|^2 = 18 = 9 + 9$.

**Remark 2 (Orthogonal sum).** If $u \in U$ and $z \in U^\perp$, then $u \perp z$, so $\|u + z\|^2 = \|u\|^2 + \|z\|^2$. This special case of the Pythagorean theorem is the key tool for the orthogonal decomposition in Section 4.

<!-- page 3 -->
## 3. Orthogonal and orthonormal systems

**Definition 2 (Orthogonal and orthonormal system).** A finite sequence $u_1, \dots, u_k \in V$ is an **orthogonal system** if all $u_i \ne 0$ and $\langle u_i, u_j \rangle = 0$ for $i \ne j$. It is an **orthonormal system** if moreover $\|u_i\| = 1$ for all $i$, that is,
$$\langle u_i, u_j \rangle = \delta_{ij} = \begin{cases} 1 & i = j, \\ 0 & i \ne j. \end{cases}$$
An orthogonal (orthonormal) system which is a basis of a subspace $U$ is an **orthogonal (orthonormal) basis** of $U$.

**Remark 3 (Normalization).** If $u_1, \dots, u_k$ is an orthogonal system, then $u_1 / \|u_1\|, \dots, u_k / \|u_k\|$ is an orthonormal system with the same span, since $\|u / \|u\|\| = 1$ and scaling preserves orthogonality.

**Theorem 4 (Independence).** Every orthogonal system is linearly independent.

**Proof.** If $\sum_j c_j u_j = 0$, take the inner product with $u_i$: $0 = \sum_j c_j \langle u_j, u_i \rangle = c_i \|u_i\|^2$, so $c_i = 0$ because $u_i \ne 0$. $\blacksquare$

**Corollary 1.** An orthogonal system of $k$ vectors in an $n$-dimensional space has $k \le n$, and an orthogonal system of $n$ vectors is an orthogonal basis of $V$.

**Example 8 (Standard examples).**
- The standard basis $e_1, \dots, e_n$ of $F^n$ is orthonormal.
- In $\mathbb{R}^3$ the vectors $(1, 1, 0)$, $(1, -1, 0)$, $(0, 0, 1)$ are an orthogonal basis, with squared norms $2, 2, 1$. Normalizing gives the orthonormal basis $\tfrac1{\sqrt2}(1, 1, 0)$, $\tfrac1{\sqrt2}(1, -1, 0)$, $(0, 0, 1)$.
- In $C[-\pi, \pi]$ with $\langle f, g \rangle = \int_{-\pi}^{\pi} fg$ the functions $1, \cos t, \sin t$ are an orthogonal system with $\|1\|^2 = 2\pi$, $\|\cos\|^2 = \|\sin\|^2 = \pi$ (the full trigonometric system $1, \cos kt, \sin kt$ is orthogonal as well).
- In $\mathbb{R}[x]_{\le 2}$ with $\langle p, q \rangle = \int_{-1}^{1} pq$ the polynomials $1, x, x^2 - \tfrac13$ are an orthogonal basis, with squared norms $2, \tfrac23, \tfrac8{45}$.
- A square matrix $Q \in \mathbb{R}^{n \times n}$ has orthonormal columns if and only if $Q^T Q = I$, because $Q^T Q$ is the Gram matrix of the columns.

### Solution of the Gaussian normal equations in orthogonal systems

Recall (Lecture 8) that for $u_1, \dots, u_k$ and $v \in V$ the **Gaussian normal equations** are $Gc = b$ with $g_{ij} = \langle u_j, u_i \rangle$ and $b_i = \langle v, u_i \rangle$, and that they are always solvable, with $w = \sum_j c_j u_j$ independent of the solution, $v - w \perp U$ and $\|v - w\|^2 = \|v\|^2 - b^* c$.

**Theorem 5 (Normal equations for orthogonal systems).** Let $u_1, \dots, u_k$ be an orthogonal system, $U = \operatorname{span}(u_1, \dots, u_k)$ and $v \in V$. Then:
- (1) The Gram matrix is diagonal, $G = \operatorname{diag}(\|u_1\|^2, \dots, \|u_k\|^2)$, and the normal equations have the unique solution
$$c_j = \frac{\langle v, u_j \rangle}{\langle u_j, u_j \rangle} = \frac{\langle v, u_j \rangle}{\|u_j\|^2}, \qquad j = 1, \dots, k.$$
- (2) The vector $w = \sum_{j=1}^k \dfrac{\langle v, u_j \rangle}{\|u_j\|^2}\, u_j$ satisfies $v - w \perp U$.
- (3) $\|w\|^2 = \sum_{j=1}^k \dfrac{|\langle v, u_j \rangle|^2}{\|u_j\|^2}$ and $\|v - w\|^2 = \|v\|^2 - \sum_{j=1}^k \dfrac{|\langle v, u_j \rangle|^2}{\|u_j\|^2}$.
- (4) **Containment and representation.** $v \in U$ if and only if $\|v\|^2 = \sum_j \dfrac{|\langle v, u_j \rangle|^2}{\|u_j\|^2}$, and then $v = w$, that is, the coefficients of $v$ are exactly the numbers $c_j$ above.

If the system is **orthonormal**, then $G = I$ and the formulas simplify to $c_j = \langle v, u_j \rangle$, $w = \sum_j \langle v, u_j \rangle u_j$, $\|w\|^2 = \sum_j |\langle v, u_j \rangle|^2$.

**Proof.** (1) $g_{ij} = \langle u_j, u_i \rangle = 0$ for $i \ne j$ and $g_{jj} = \|u_j\|^2 > 0$. The equation $Gc = b$ reads $\|u_j\|^2 c_j = \langle v, u_j \rangle$ for each $j$, which gives the stated unique solution. (2) is the general fact $v - w \perp U$ (Lecture 8, Theorem 10), or directly: $\langle v - w, u_i \rangle = \langle v, u_i \rangle - c_i \|u_i\|^2 = 0$. (3) The summands $c_j u_j$ are pairwise orthogonal, so by Pythagoras $\|w\|^2 = \sum_j |c_j|^2 \|u_j\|^2 = \sum_j |\langle v, u_j \rangle|^2 / \|u_j\|^2$. Since $w \in U$ and $v - w \perp U$, Pythagoras again gives $\|v\|^2 = \|w\|^2 + \|v - w\|^2$. (4) $v \in U$ if and only if $v = w$ (Lecture 8, Theorem 10(3)), which by (3) holds if and only if $\|v - w\|^2 = 0$. $\blacksquare$

**Example 9 (Coefficients without solving a system).** In $\mathbb{R}^3$ let $u_1 = (1, 1, 0)$, $u_2 = (1, -1, 0)$, $u_3 = (0, 0, 1)$ and $v = (3, 1, 2)$. Then $\langle v, u_1 \rangle = 4$, $\langle v, u_2 \rangle = 2$, $\langle v, u_3 \rangle = 2$ and $\|u_1\|^2 = \|u_2\|^2 = 2$, $\|u_3\|^2 = 1$, so
$$c = (2, 1, 2), \qquad 2 u_1 + u_2 + 2 u_3 = (3, 1, 2) = v.$$
Check: $\sum_j |\langle v, u_j \rangle|^2 / \|u_j\|^2 = 8 + 2 + 4 = 14 = \|v\|^2$, so $v \in U = \mathbb{R}^3$, as it must be.

**Example 10 (Fourier coefficients).** In $C[-\pi, \pi]$ with $\langle f, g \rangle = \int_{-\pi}^{\pi} fg$ let $f(t) = t$ and the orthogonal system $1, \cos t, \sin t$. Since $t$ is odd, $\langle f, 1 \rangle = \langle f, \cos \rangle = 0$, and $\langle f, \sin \rangle = \int_{-\pi}^{\pi} t \sin t\, dt = \big[ -t \cos t + \sin t \big]_{-\pi}^{\pi} = 2\pi$. Hence $c = (0, 0, 2\pi / \pi) = (0, 0, 2)$ and the best approximation of $t$ in $\operatorname{span}(1, \cos t, \sin t)$ is $w = 2 \sin t$, with
$$\|f - w\|^2 = \|f\|^2 - \frac{(2\pi)^2}{\pi} = \frac{2\pi^3}{3} - 4\pi \approx 8.10.$$

**Theorem 6 (Coordinates in an orthonormal basis; Parseval's identity).** Let $B = (u_1, \dots, u_n)$ be an orthonormal basis of a finite-dimensional space $V$. Then for all $x, y \in V$
$$x = \sum_{j=1}^n \langle x, u_j \rangle u_j, \qquad \langle x, y \rangle = \sum_{j=1}^n \langle x, u_j \rangle \overline{\langle y, u_j \rangle}, \qquad \|x\|^2 = \sum_{j=1}^n |\langle x, u_j \rangle|^2.$$
Thus the coordinate map $x \mapsto [x]_B$ preserves the inner product: $\langle x, y \rangle = [y]_B^* [x]_B$.

**Proof.** The first formula is Theorem 5(4) with $U = V$ and $G = I$. Insert it into $\langle x, y \rangle$ and use $\langle u_i, u_j \rangle = \delta_{ij}$. The last identity is the case $y = x$. $\blacksquare$

<!-- page 4 -->
## 4. Orthogonal decomposition of a vector with respect to a subspace

**Theorem 7 (Orthogonal decomposition).** Let $U$ be a finite-dimensional subspace of $V$ (the space $V$ itself may be infinite-dimensional). Then every $v \in V$ can be written in exactly one way as
$$v = u + z, \qquad u \in U, \quad z \in U^\perp.$$
If $u_1, \dots, u_k$ is an orthogonal basis of $U$, then $u = \sum_{j=1}^k \dfrac{\langle v, u_j \rangle}{\|u_j\|^2} u_j$. Moreover $\|v\|^2 = \|u\|^2 + \|z\|^2$.

**Proof.** *Existence.* Let $u_1, \dots, u_k$ be any basis of $U$ (for $U = \{0\}$ take $u = 0$, $z = v$). The normal equations of $v$ with respect to it are solvable, and $u = \sum_j c_j u_j \in U$ satisfies $v - u \perp U$ (Lecture 8, Theorem 10(1)). Put $z = v - u \in U^\perp$. *Uniqueness.* If $u + z = u' + z'$ with $u, u' \in U$ and $z, z' \in U^\perp$, then $u - u' = z' - z \in U \cap U^\perp = \{0\}$ (Theorem 1(5)). *Formula.* For an orthogonal basis the solution of the normal equations is given by Theorem 5. *Norms.* Remark 2. $\blacksquare$

**Definition 3 (Orthogonal projection).** In the situation of Theorem 7 the component $u$ is the **orthogonal projection** of $v$ onto $U$, written $u = P_U v$. The component $z = v - P_U v$ is the projection of $v$ onto $U^\perp$ in the sense below, and $\|z\|$ is the **distance** of $v$ from $U$.

**Theorem 8 (Properties of the orthogonal projection).** Let $U$ be a finite-dimensional subspace of $V$.
- (1) $P_U : V \to U$ is a linear map, and $P_U(P_U v) = P_U v$.
- (2) $P_U v = v$ if and only if $v \in U$, and $P_U v = 0$ if and only if $v \in U^\perp$.
- (3) **Best approximation.** $\|v - P_U v\| \le \|v - u\|$ for every $u \in U$, with equality only for $u = P_U v$. Hence $\operatorname{dist}(v, U) = \|v - P_U v\|$.
- (4) $\|P_U v\| \le \|v\|$, with equality if and only if $v \in U$.
- (5) If $V$ is finite-dimensional, then $V = U \oplus U^\perp$, $\dim U + \dim U^\perp = \dim V$, $P_{U^\perp} = I - P_U$ and $(U^\perp)^\perp = U$.

**Proof.** (1) If $v = u + z$ and $v' = u' + z'$ are decompositions, then $\alpha v + \beta v' = (\alpha u + \beta u') + (\alpha z + \beta z')$ is a decomposition of the same type, so by uniqueness $P_U(\alpha v + \beta v') = \alpha u + \beta u'$. For $v \in U$ the decomposition is $v = v + 0$, hence $P_U(P_U v) = P_U v$. (2) If $v \in U$, then $v = v + 0$. If $v \in U^\perp$, then $v = 0 + v$. The converses read off the decomposition. (3) For $u \in U$ the vector $P_U v - u$ lies in $U$ and $v - P_U v \perp U$, so by Pythagoras $\|v - u\|^2 = \|v - P_U v\|^2 + \|P_U v - u\|^2 \ge \|v - P_U v\|^2$, with equality if and only if $u = P_U v$. (4) $\|v\|^2 = \|P_U v\|^2 + \|z\|^2 \ge \|P_U v\|^2$, with equality if and only if $z = 0$, that is, $v \in U$. (5) Existence and uniqueness of the decomposition give $V = U \oplus U^\perp$, and dimensions add. Next, $U \subseteq (U^\perp)^\perp$ because every $u \in U$ is orthogonal to $U^\perp$. Conversely, let $x \in (U^\perp)^\perp$ and $x = u + z$. Then $z = x - u \in U^\perp$ and $x \perp z$, $u \perp z$, so $\langle z, z \rangle = \langle x, z \rangle - \langle u, z \rangle = 0$, hence $z = 0$ and $x = u \in U$. Finally, $v = z + u$ with $z \in U^\perp$ and $u \in U = (U^\perp)^\perp$ is the decomposition of $v$ with respect to $U^\perp$, so $P_{U^\perp} v = z = v - P_U v$. $\blacksquare$

**Corollary 2 (Matrix of the projection in $F^n$).** Let $A \in F^{n \times k}$ have linearly independent columns spanning $U$. With the standard inner product the Gram matrix of the columns is $A^* A$ and $b = A^* v$, so
$$P_U v = A (A^* A)^{-1} A^* v, \qquad P_U = A (A^* A)^{-1} A^*.$$
If the columns of $A$ are orthonormal, then $A^* A = I$ and $P_U = A A^*$.

**Example 11 (Projection in $\mathbb{R}^3$).** Let $U = \operatorname{span}\big( (1, 1, 0), (0, 1, 1) \big)$ and $v = (1, 2, 3)$ (Example 1 and Lecture 8, Example 14). The normal equations give $c = (\tfrac13, \tfrac73)$, so
$$P_U v = \big(\tfrac13, \tfrac83, \tfrac73\big), \qquad z = v - P_U v = \tfrac23 (1, -1, 1) \in U^\perp.$$
Check with the other component: $n = (1, -1, 1)$ spans $U^\perp$ and $P_{U^\perp} v = \dfrac{\langle v, n \rangle}{\|n\|^2} n = \dfrac{2}{3} n$, in agreement with $P_{U^\perp} = I - P_U$. Norms: $\|v\|^2 = 14 = \tfrac{38}3 + \tfrac43 = \|P_U v\|^2 + \|z\|^2$.

**Example 12 (Polynomials).** In $\mathbb{R}[x]_{\le 2}$ with $\langle p, q \rangle = \int_{-1}^{1} pq$ project $v = x^2$ onto $U = \operatorname{span}(1, x)$. The system $1, x$ is orthogonal with $\|1\|^2 = 2$, $\|x\|^2 = \tfrac23$, and $\langle x^2, 1 \rangle = \tfrac23$, $\langle x^2, x \rangle = 0$. So $P_U x^2 = \tfrac{2/3}{2} \cdot 1 + 0 \cdot x = \tfrac13$ and $z = x^2 - \tfrac13 \in U^\perp$, which is the third element of the orthogonal basis in Example 8. The distance is $\|z\|^2 = \tfrac8{45}$.

**Example 13 (Symmetric and skew-symmetric matrices).** In $M_n(\mathbb{R})$ with the Frobenius inner product let $U$ be the subspace of symmetric matrices. By Example 4 the skew-symmetric matrices lie in $U^\perp$, and every $A$ decomposes as
$$A = \underbrace{\tfrac12 (A + A^T)}_{\in U} + \underbrace{\tfrac12 (A - A^T)}_{\text{skew-symmetric}}.$$
By uniqueness (Theorem 7) this is *the* orthogonal decomposition, so $U^\perp$ is exactly the space of skew-symmetric matrices and $\|A\|_F^2 = \|\tfrac12 (A + A^T)\|_F^2 + \|\tfrac12 (A - A^T)\|_F^2$.

<!-- page 5 -->
## 5. Consequences of the orthogonal decomposition

**Theorem 9 (Bessel's inequality).** Let $u_1, \dots, u_k$ be an orthogonal system in $V$ and $v \in V$. Then
$$\sum_{j=1}^k \frac{|\langle v, u_j \rangle|^2}{\|u_j\|^2} \le \|v\|^2,$$
and equality holds if and only if $v \in \operatorname{span}(u_1, \dots, u_k)$. For an orthonormal system this reads $\sum_j |\langle v, u_j \rangle|^2 \le \|v\|^2$.

**Proof.** The left-hand side is $\|P_U v\|^2$ by Theorem 5(3), and $\|P_U v\|^2 \le \|v\|^2$ with equality if and only if $v \in U$ by Theorem 8(4). $\blacksquare$

**Remark 4 (Relationships between norms).** For a finite-dimensional subspace $U$ and $v \in V$ the decomposition $v = P_U v + z$ gives the following relations.
- $\|v\|^2 = \|P_U v\|^2 + \|v - P_U v\|^2$ (Pythagoras), hence $\|P_U v\| \le \|v\|$ and $\operatorname{dist}(v, U) \le \|v\|$.
- $\|v - P_U v\| = \min_{u \in U} \|v - u\|$ (best approximation, Theorem 8(3)).
- $\|v\|^2 = \sum_j |\langle v, u_j \rangle|^2$ for an orthonormal basis $u_1, \dots, u_n$ of $V$ (Parseval, Theorem 6).
- For $u \in U$: $\|v - u\|^2 = \|v - P_U v\|^2 + \|P_U v - u\|^2$.

**Theorem 10 (Cauchy–Schwarz inequality, via projection).** For all $x, y \in V$
$$|\langle x, y \rangle| \le \|x\| \, \|y\|,$$
with equality if and only if $x, y$ are linearly dependent.

**Proof.** If $y = 0$, both sides vanish and $x, y$ are dependent. Let $y \ne 0$ and $U = \operatorname{span}(y)$. The system $y$ is orthogonal, so $P_U x = \dfrac{\langle x, y \rangle}{\|y\|^2} y$ and $\|P_U x\|^2 = \dfrac{|\langle x, y \rangle|^2}{\|y\|^2}$. By Theorem 8(4), $\dfrac{|\langle x, y \rangle|^2}{\|y\|^2} \le \|x\|^2$, which is the inequality, and equality holds if and only if $x \in U = \operatorname{span}(y)$. $\blacksquare$

**Theorem 11 (Triangle inequality).** For all $x, y \in V$
$$\|x + y\| \le \|x\| + \|y\|.$$
Equality holds if and only if one of the vectors is a non-negative multiple of the other.

**Proof.** Expanding, $\|x + y\|^2 = \|x\|^2 + 2 \operatorname{Re} \langle x, y \rangle + \|y\|^2 \le \|x\|^2 + 2 |\langle x, y \rangle| + \|y\|^2 \le (\|x\| + \|y\|)^2$, by Cauchy–Schwarz. For the equality case assume $x \ne 0$. Equality forces $\operatorname{Re} \langle x, y \rangle = \|x\| \|y\|$, which is only possible if $\langle x, y \rangle = \|x\| \|y\|$ and the Cauchy–Schwarz inequality is an equality. Then $y = \lambda x$ and $\langle x, y \rangle = \overline{\lambda} \|x\|^2 = |\lambda| \|x\|^2$ gives $\overline{\lambda} = |\lambda|$, that is, $\lambda \ge 0$. The converse is a direct check. $\blacksquare$

**Example 14 (Bessel and the triangle inequality in numbers).** In $\mathbb{R}^3$ let $u_1 = (1, 1, 0)$, $u_2 = (1, -1, 0)$ and $v = (3, 1, 2)$. Then $\langle v, u_1 \rangle = 4$, $\langle v, u_2 \rangle = 2$ and $\tfrac{16}{2} + \tfrac{4}{2} = 10 \le 14 = \|v\|^2$, with the missing $4 = \|v - P_U v\|^2$, where $P_U v = (3, 1, 0)$ and $v - P_U v = (0, 0, 2)$. For $x = (1, 0, 0)$ and $y = (1, 1, 0)$: $\|x + y\| = \sqrt5 \approx 2.236 < 1 + \sqrt2 \approx 2.414$, while for $y' = 2x$ we get $\|x + y'\| = 3 = \|x\| + \|y'\|$.

**Remark 5 (Summary of the method).** To decompose $v$ with respect to $U = \operatorname{span}(u_1, \dots, u_k)$: (1) if $u_1, \dots, u_k$ are orthogonal, compute $c_j = \langle v, u_j \rangle / \|u_j\|^2$, $P_U v = \sum_j c_j u_j$ and $z = v - P_U v$; (2) otherwise solve the normal equations $Gc = b$ (Lecture 8); (3) check $z \perp u_i$ for all $i$; (4) $\|v\|^2 = \|P_U v\|^2 + \|z\|^2$, $\operatorname{dist}(v, U) = \|z\|$, and $v \in U$ if and only if $z = 0$.
