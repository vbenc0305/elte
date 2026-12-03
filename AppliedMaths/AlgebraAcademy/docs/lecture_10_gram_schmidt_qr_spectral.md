# Lecture 10: The Gram–Schmidt process, QR decomposition and spectral decomposition

<!-- page 1 -->
## 1. The Gram–Schmidt process

Throughout, $V$ is a real inner product space with inner product $\langle \cdot, \cdot \rangle$ and induced norm $\|x\| = \sqrt{\langle x, x \rangle}$.

**Theorem 1 (Gram–Schmidt orthogonalization).** Let $u_1, \dots, u_k \in V$ be linearly independent. Define recursively
$$w_1 = u_1, \qquad w_j = u_j - \sum_{i=1}^{j-1} \frac{\langle u_j, w_i \rangle}{\langle w_i, w_i \rangle} \, w_i \quad (j = 2, \dots, k).$$
Then $w_1, \dots, w_k$ are non-zero and pairwise orthogonal, and $\operatorname{span}(w_1, \dots, w_j) = \operatorname{span}(u_1, \dots, u_j)$ for every $j$. Putting $q_j = w_j / \|w_j\|$ gives an orthonormal basis $q_1, \dots, q_k$ of $\operatorname{span}(u_1, \dots, u_k)$.

**Proof.** Induction on $j$. For $j = 1$ there is nothing to show. Assume $w_1, \dots, w_{j-1}$ are non-zero, pairwise orthogonal with the same span as $u_1, \dots, u_{j-1}$. Then $w_j$ is $u_j$ minus its orthogonal projection onto $\operatorname{span}(w_1, \dots, w_{j-1})$. For $l < j$: $\langle w_j, w_l \rangle = \langle u_j, w_l \rangle - \frac{\langle u_j, w_l \rangle}{\langle w_l, w_l \rangle} \langle w_l, w_l \rangle = 0$, because the other $w_i$ are orthogonal to $w_l$. If $w_j$ were $0$, then $u_j \in \operatorname{span}(w_1, \dots, w_{j-1}) = \operatorname{span}(u_1, \dots, u_{j-1})$, contradicting independence. Finally $w_j$ and $u_j$ differ by an element of $\operatorname{span}(w_1, \dots, w_{j-1})$, so the spans agree. $\blacksquare$

**Remark 1 (Dependent generating vectors).** If $u_1, \dots, u_k$ are only a generating system, run the same recursion and **discard** every $u_j$ for which $w_j = 0$ (it lies in the span of the earlier vectors). The remaining non-zero $w_j$ form an orthogonal basis of $\operatorname{span}(u_1, \dots, u_k)$.

**Example 1 (Three vectors in $\mathbb{R}^3$).** Take $u_1 = (1, 1, 0)$, $u_2 = (1, 0, 1)$, $u_3 = (0, 1, 1)$. Then $w_1 = (1, 1, 0)$. Since $\langle u_2, w_1 \rangle = 1$ and $\langle w_1, w_1 \rangle = 2$ we get $w_2 = u_2 - \tfrac12 w_1 = \left( \tfrac12, -\tfrac12, 1 \right)$. For $u_3$: $\langle u_3, w_1 \rangle = 1$, $\langle u_3, w_2 \rangle = \tfrac12$, $\langle w_2, w_2 \rangle = \tfrac32$, so $w_3 = u_3 - \tfrac12 w_1 - \tfrac13 w_2 = \left( -\tfrac23, \tfrac23, \tfrac23 \right)$. One checks $\langle w_3, w_1 \rangle = 0$ and $\langle w_3, w_2 \rangle = 0$.

**Example 2 (Dependent generators).** Let $u_1 = (1, 2, 2)$, $u_2 = (2, 4, 4)$, $u_3 = (1, 0, 0)$. Then $w_1 = u_1$. Since $\langle u_2, w_1 \rangle = 18$ and $\langle w_1, w_1 \rangle = 9$, we get $w_2 = u_2 - 2 w_1 = 0$, so $u_2$ is discarded. For $u_3$: $w_3 = u_3 - \tfrac19 w_1 = \left( \tfrac89, -\tfrac29, -\tfrac29 \right)$. The orthogonal basis of the span is $w_1, w_3$ and the span has dimension $2$.

**Example 3 (Function space).** In $C[-1, 1]$ with $\langle f, g \rangle = \int_{-1}^{1} f g \, dt$ apply the process to $1, t, t^2$. $w_1 = 1$. Since $\langle t, 1 \rangle = 0$ we get $w_2 = t$. Since $\langle t^2, 1 \rangle = \tfrac23$, $\langle 1, 1 \rangle = 2$ and $\langle t^2, t \rangle = 0$, we get $w_3 = t^2 - \tfrac13$. On $[0, 1]$ the same recursion gives $1$, $t - \tfrac12$.

<!-- page 2 -->
## 2. Orthogonal matrices

**Definition 1 (Orthogonal matrix).** A real square matrix $Q$ is **orthogonal** if $Q^T Q = I$, i.e. if its columns form an orthonormal basis of $\mathbb{R}^n$.

**Theorem 2 (Properties of orthogonal matrices).** Let $Q$, $Q'$ be orthogonal $n \times n$ matrices. Then:
- (1) $Q$ is invertible with $Q^{-1} = Q^T$, and $Q Q^T = I$, so the rows are orthonormal as well.
- (2) $\langle Qx, Qy \rangle = \langle x, y \rangle$ and $\|Qx\| = \|x\|$ for all $x, y$: orthogonal matrices preserve lengths and angles.
- (3) $\det Q = \pm 1$ and every real eigenvalue of $Q$ is $\pm 1$.
- (4) $Q Q'$ and $Q^T$ are orthogonal.

**Proof.** (1) $Q^T Q = I$ gives $Q^{-1} = Q^T$. (2) $\langle Qx, Qy \rangle = y^T Q^T Q x = y^T x$. (3) $1 = \det(Q^T Q) = (\det Q)^2$; if $Qv = \lambda v$ with $v \ne 0$ then $\|v\| = \|Qv\| = |\lambda| \|v\|$. (4) $(QQ')^T (QQ') = Q'^T Q^T Q Q' = I$. $\blacksquare$

**Example 4 (Rotations and reflections).** In $\mathbb{R}^2$ the matrices $\begin{pmatrix} \cos\theta & -\sin\theta \\ \sin\theta & \cos\theta \end{pmatrix}$ (determinant $+1$) and $\begin{pmatrix} \cos\theta & \sin\theta \\ \sin\theta & -\cos\theta \end{pmatrix}$ (determinant $-1$) are orthogonal. A matrix with rational entries is $Q = \tfrac15 \begin{pmatrix} 3 & -4 \\ 4 & 3 \end{pmatrix}$. It maps $x = (5, 0)$ to $(3, 4)$ and $\|Qx\| = 5 = \|x\|$.

<!-- page 3 -->
## 3. QR decomposition

**Theorem 3 (QR decomposition).** Let $A \in \mathbb{R}^{m \times n}$ have linearly independent columns $a_1, \dots, a_n$. Then $A = QR$, where $Q \in \mathbb{R}^{m \times n}$ has orthonormal columns $q_1, \dots, q_n$ (the Gram–Schmidt vectors of $a_1, \dots, a_n$) and $R \in \mathbb{R}^{n \times n}$ is upper triangular with
$$r_{ij} = \langle a_j, q_i \rangle \ (i \le j), \qquad r_{jj} = \|w_j\| > 0.$$
Moreover $A^T A = R^T R$.

**Proof.** By Theorem 1, $\operatorname{span}(a_1, \dots, a_j) = \operatorname{span}(q_1, \dots, q_j)$, so $a_j = \sum_{i \le j} \langle a_j, q_i \rangle q_i$, and the coefficient of $q_j$ is $\langle a_j, q_j \rangle = \|w_j\|$ since $a_j = w_j + (\text{combination of } q_1, \dots, q_{j-1})$. In matrix form this is $A = QR$. Then $A^T A = R^T Q^T Q R = R^T R$. $\blacksquare$

**Example 5 (A $2 \times 2$ matrix).** $A = \begin{pmatrix} 3 & -1 \\ 4 & 7 \end{pmatrix}$. The first column has length $5$, so $r_{11} = 5$ and $q_1 = \tfrac15 (3, 4)$. Then $r_{12} = \langle a_2, q_1 \rangle = \tfrac15 (-3 + 28) = 5$ and $w_2 = a_2 - 5 q_1 = (-4, 3)$ with $\|w_2\| = 5 = r_{22}$, $q_2 = \tfrac15 (-4, 3)$. Hence
$$A = \tfrac15 \begin{pmatrix} 3 & -4 \\ 4 & 3 \end{pmatrix} \begin{pmatrix} 5 & 5 \\ 0 & 5 \end{pmatrix}.$$

**Example 6 (A $3 \times 2$ matrix).** For $a_1 = (1, 1, 0)$, $a_2 = (1, 0, 1)$ (the first two vectors of Example 1) we get $r_{11} = \sqrt 2$, $r_{12} = \tfrac{1}{\sqrt 2}$ and $w_2 = \left( \tfrac12, -\tfrac12, 1 \right)$ with $r_{22} = \|w_2\| = \sqrt{3/2} = \tfrac{\sqrt 6}{2}$. So $R = \begin{pmatrix} \sqrt2 & \tfrac{1}{\sqrt2} \\ 0 & \tfrac{\sqrt6}{2} \end{pmatrix}$. Check: $R^T R = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix} = A^T A$.

**Remark 2 (Use of QR).** The least squares problem $\min \|Ax - b\|$ with $A = QR$ reduces to the triangular system $R x = Q^T b$, which avoids forming $A^T A$. Also $|\det A| = \prod_j r_{jj}$ for square $A$.

<!-- page 4 -->
## 4. Spectral decomposition of symmetric matrices

**Theorem 4 (Spectral theorem for real symmetric matrices).** Let $A \in \mathbb{R}^{n \times n}$ be symmetric. Then:
- (1) all eigenvalues of $A$ are real;
- (2) eigenvectors belonging to different eigenvalues are orthogonal;
- (3) there is an orthogonal matrix $Q$ and a diagonal matrix $\Lambda = \operatorname{diag}(\lambda_1, \dots, \lambda_n)$ with $A = Q \Lambda Q^T$; the columns $q_i$ of $Q$ are orthonormal eigenvectors. Equivalently $A = \sum_{i=1}^n \lambda_i \, q_i q_i^T$ (**spectral decomposition**), a sum of $\lambda_i$ times the orthogonal projections $q_i q_i^T$ onto the eigendirections.

**Proof.** (2) If $Av = \lambda v$ and $Aw = \mu w$ with $\lambda \ne \mu$, then $\lambda \langle v, w \rangle = \langle Av, w \rangle = \langle v, Aw \rangle = \mu \langle v, w \rangle$, so $\langle v, w \rangle = 0$. (1) For a complex eigenpair $Av = \lambda v$, $v \ne 0$: $\lambda \, \overline{v}^T v = \overline{v}^T A v = \overline{(A v)}^T v = \overline{\lambda} \, \overline{v}^T v$ because $A$ is real and symmetric, so $\lambda = \overline{\lambda}$. (3) is proved by induction: take a unit eigenvector $q_1$; the orthogonal complement $q_1^\perp$ is invariant under $A$ (since $\langle Ax, q_1 \rangle = \langle x, A q_1 \rangle = \lambda_1 \langle x, q_1 \rangle = 0$), and $A$ restricted to it is symmetric. $\blacksquare$

**Algorithm (Orthogonal diagonalization).** (1) Compute the eigenvalues from $\det(A - \lambda I) = 0$. (2) For each eigenvalue find a basis of the eigenspace. (3) If an eigenvalue has multiplicity $> 1$, orthogonalize the basis of its eigenspace by Gram–Schmidt. (4) Normalize all vectors and put them as columns of $Q$.

**Example 7 (A $2 \times 2$ matrix).** $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$ has the eigenvalues $3$ and $1$ with the eigenvectors $q_1 = \tfrac{1}{\sqrt2}(1, 1)$ and $q_2 = \tfrac{1}{\sqrt2}(1, -1)$. Then
$$A = 3 \, q_1 q_1^T + 1 \cdot q_2 q_2^T = \tfrac32 \begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix} + \tfrac12 \begin{pmatrix} 1 & -1 \\ -1 & 1 \end{pmatrix}.$$

**Example 8 (A repeated eigenvalue).** $A = \begin{pmatrix} 2 & 0 & 0 \\ 0 & 3 & 1 \\ 0 & 1 & 3 \end{pmatrix}$ has the eigenvalues $2, 2, 4$. The eigenspace of $4$ is spanned by $\tfrac{1}{\sqrt2}(0, 1, 1)$. The eigenspace of $2$ is spanned by $(1, 0, 0)$ and $(0, 1, -1)$, which are already orthogonal.

**Corollary 1 (Consequences).** For symmetric $A = Q \Lambda Q^T$: $A^k = Q \Lambda^k Q^T$ and $f(A) = Q f(\Lambda) Q^T$; $\operatorname{tr} A = \sum \lambda_i$ and $\det A = \prod \lambda_i$; $A$ is positive (semi)definite iff all $\lambda_i > 0$ ($\ge 0$) (B1, Theorem 1); and the spectral norm is $\|A\|_2 = \max_i |\lambda_i|$.

**Example 9 (Powers).** For $A$ from Example 7, $A^3 = 27 \, q_1 q_1^T + q_2 q_2^T = \begin{pmatrix} 14 & 13 \\ 13 & 14 \end{pmatrix}$.
