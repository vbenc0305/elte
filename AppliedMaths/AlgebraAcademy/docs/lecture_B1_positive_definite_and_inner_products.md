# B1: Positive definite matrices and inner products given by matrices

<!-- page 1 -->
## 1. Positive definite and positive semidefinite matrices

Throughout, $A$ is a real symmetric $n \times n$ matrix, $\langle x, y \rangle = y^T x$ is the standard inner product on $\mathbb{R}^n$, and $q_A(x) = x^T A x = \langle Ax, x \rangle$ is the **quadratic form** of $A$.

**Definition 1 (Definiteness).** The symmetric matrix $A$ is called **positive definite** if $x^T A x > 0$ for every $x \ne 0$, and **positive semidefinite** if $x^T A x \ge 0$ for every $x$. It is **negative definite** (negative semidefinite) if $-A$ is positive definite (positive semidefinite), and **indefinite** if $x^T A x$ takes both positive and negative values.

**Example 1 (Diagonal matrices).** For $D = \operatorname{diag}(d_1, \dots, d_n)$ we have $x^T D x = d_1 x_1^2 + \dots + d_n x_n^2$. So $D$ is positive definite iff all $d_i > 0$, positive semidefinite iff all $d_i \ge 0$, and indefinite iff there are $d_i > 0$ and $d_j < 0$. In particular $\operatorname{diag}(3, -3)$ is indefinite.

**Example 2 (Entries do not decide).** The matrix $\begin{pmatrix} 1 & 2 \\ 2 & 1 \end{pmatrix}$ has only positive entries, but $x = (1, -1)^T$ gives $x^T A x = 1 - 4 + 1 = -2 < 0$. It is indefinite. On the other hand $\begin{pmatrix} 2 & -1 \\ -1 & 2 \end{pmatrix}$ has a negative entry and is positive definite, because $x^T A x = x_1^2 + x_2^2 + (x_1 - x_2)^2 > 0$ for $x \ne 0$.

**Example 3 (Semidefinite, not definite).** $A = \begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix}$ gives $x^T A x = (x_1 + x_2)^2 \ge 0$, with equality for $x = (1, -1)^T \ne 0$. So $A$ is positive semidefinite but not positive definite.

**Theorem 1 (Eigenvalue criterion).** A symmetric matrix $A$ is positive definite iff all its eigenvalues are positive, and positive semidefinite iff all its eigenvalues are non-negative.

**Proof.** By the spectral theorem for symmetric matrices (Lecture 10) there is an orthonormal basis $q_1, \dots, q_n$ of eigenvectors, $A q_i = \lambda_i q_i$. For $x = \sum_i c_i q_i$ we get $x^T A x = \sum_i \lambda_i c_i^2$. If all $\lambda_i > 0$, this is positive for $x \ne 0$. Conversely, $q_i^T A q_i = \lambda_i$. For a $2 \times 2$ matrix one can avoid the spectral theorem: the eigenvalues are real, $\lambda_1 \lambda_2 = \det A$ and $\lambda_1 + \lambda_2 = \operatorname{tr} A$, so both are positive iff $\det A > 0$ and $\operatorname{tr} A > 0$. $\blacksquare$

<!-- page 2 -->
## 2. Tests for positive definiteness

**Theorem 2 (Sylvester's criterion).** A symmetric matrix $A$ is positive definite iff all its **leading principal minors** are positive: $\Delta_k = \det (a_{ij})_{i,j \le k} > 0$ for $k = 1, \dots, n$. For $n = 2$: $A = \begin{pmatrix} a & b \\ b & c \end{pmatrix}$ is positive definite iff $a > 0$ and $ac - b^2 > 0$.

**Proof.** We prove the case $n = 2$ by completing the square. For $a \ne 0$,
$$x^T A x = a x_1^2 + 2 b x_1 x_2 + c x_2^2 = a \left( x_1 + \tfrac{b}{a} x_2 \right)^2 + \frac{ac - b^2}{a} x_2^2.$$
If $a > 0$ and $ac - b^2 > 0$, both terms are non-negative and they vanish together only for $x_2 = 0$ and then $x_1 = 0$. If $A$ is positive definite, then $a = e_1^T A e_1 > 0$, and the choice $x = (-b, a)^T$ gives $x^T A x = a (ac - b^2) > 0$. The general case is by induction on $n$ (Strang, Section 6.2). $\blacksquare$

**Remark 1 (Pitfalls).** (1) $a > 0$ and $c > 0$ are not enough: $\begin{pmatrix} 1 & 2 \\ 2 & 1 \end{pmatrix}$. (2) $\det A > 0$ is not enough: $-I_2$ has determinant $1$ but is negative definite. (3) For *semidefiniteness* it is not enough that the leading minors are $\ge 0$; all principal minors must be checked. (4) The criterion only applies to **symmetric** matrices.

**Example 4 (A $2 \times 2$ check).** $A = \begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}$: $\Delta_1 = 2 > 0$ and $\Delta_2 = 6 - 1 = 5 > 0$, so $A$ is positive definite. Alternatively $x^T A x = 2 x_1^2 + 2 x_1 x_2 + 3 x_2^2 = 2 \left( x_1 + \tfrac12 x_2 \right)^2 + \tfrac52 x_2^2 > 0$. Alternatively the eigenvalues are $\tfrac{5 \pm \sqrt 5}{2} > 0$.

**Example 5 (A $3 \times 3$ check).** $A = \begin{pmatrix} 2 & -1 & 0 \\ -1 & 2 & -1 \\ 0 & -1 & 2 \end{pmatrix}$ has $\Delta_1 = 2$, $\Delta_2 = 3$, $\Delta_3 = 4$, all positive, so $A$ is positive definite.

**Example 6 (A parameter).** For which $k$ is $A = \begin{pmatrix} 2 & k \\ k & 8 \end{pmatrix}$ positive definite? We need $2 > 0$ and $16 - k^2 > 0$, that is $-4 < k < 4$. For $k = \pm 4$ the matrix is positive semidefinite but not definite.

<!-- page 3 -->
## 3. Inner products given by a matrix: checking the axioms

**Theorem 3 (Inner products given by a matrix).** Let $A \in \mathbb{R}^{n \times n}$ and define $\langle x, y \rangle_A := \langle Ax, y \rangle = y^T A x$ on $\mathbb{R}^n$. Then $\langle \cdot, \cdot \rangle_A$ is an inner product if and only if $A$ is symmetric and positive definite.

**Proof.** *Bilinearity* holds for every $A$: $\langle A(\alpha x + \beta z), y \rangle = \alpha \langle Ax, y \rangle + \beta \langle Az, y \rangle$, and linearity in $y$ comes from the standard inner product. *Symmetry:* $\langle y, x \rangle_A = x^T A y = (x^T A y)^T = y^T A^T x$. So $\langle x, y \rangle_A = \langle y, x \rangle_A$ for all $x, y$ iff $y^T A x = y^T A^T x$ for all $x, y$, i.e. iff $A = A^T$ (take $x = e_j$, $y = e_i$). *Positive definiteness:* $\langle x, x \rangle_A = x^T A x$, which is positive for all $x \ne 0$ exactly when $A$ is positive definite. $\blacksquare$

**Remark 2 (How to write the check).** An exam solution has three parts: (1) bilinearity, (2) symmetry, i.e. $A = A^T$, (3) positive definiteness of $A$ with a test from Section 2. Each part must be proved, not only stated. Part (3) is the one that is most often forgotten.

**Example 7 (2024 midterm, Problem 3).** Let $A = \begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}$. Show that $\langle x, y \rangle_A = \langle Ax, y \rangle$ is an inner product on $\mathbb{R}^2$. *Bilinearity:* linearity in $x$ follows from linearity of $A$ and of the standard inner product, linearity in $y$ from the standard inner product. *Symmetry:* $A = A^T$, so $\langle x, y \rangle_A = \langle Ax, y \rangle = \langle x, A^T y \rangle = \langle x, Ay \rangle = \langle Ay, x \rangle = \langle y, x \rangle_A$. *Positive definiteness:* $\Delta_1 = 2 > 0$ and $\Delta_2 = \det A = 5 > 0$, so $A$ is positive definite, hence $\langle x, x \rangle_A = \langle Ax, x \rangle > 0$ for all $x \ne 0$. $\blacksquare$

**Example 8 (Failure of positive definiteness).** $\langle x, y \rangle = 3 x_1 y_1 - 3 x_2 y_2$ equals $\langle x, y \rangle_A$ with $A = \operatorname{diag}(3, -3)$. It is symmetric and bilinear, but $\langle e_2, e_2 \rangle = -3 < 0$, so it is **not** an inner product.

**Example 9 (Failure of symmetry).** For $A = \begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix}$ we get $\langle e_1, e_2 \rangle_A = e_2^T A e_1 = 0$ but $\langle e_2, e_1 \rangle_A = e_1^T A e_2 = 1$. The form is not symmetric, so it is not an inner product, although $x^T A x = x_1^2 + x_1 x_2 + x_2^2 > 0$ for $x \ne 0$.

**Example 10 (The Frobenius inner product).** On $M_{2 \times 2}(\mathbb{R})$ the formula $\langle A, B \rangle = \operatorname{tr}(B^T A) = \sum_{i,j} a_{ij} b_{ij}$ is an inner product. Be careful with the order: for $A = \begin{pmatrix} 0 & 1 \\ -1 & 0 \end{pmatrix}$ we have $\operatorname{tr}(A A) = -2 < 0$, so $\operatorname{tr}(AB)$ is not an inner product.

<!-- page 4 -->
## 4. Gram matrices and the matrices $A^T A$ are positive semidefinite

**Theorem 4 (Gram matrices are positive semidefinite).** For every real $m \times n$ matrix $B$, the matrix $B^T B$ is symmetric and positive semidefinite. It is positive definite if and only if the columns of $B$ are linearly independent (rank $B = n$).

**Proof.** $(B^T B)^T = B^T B$. For $x \in \mathbb{R}^n$: $x^T B^T B x = \langle Bx, Bx \rangle = \|Bx\|^2 \ge 0$, and $\|Bx\|^2 = 0$ iff $Bx = 0$. So $B^T B$ is positive definite iff $Bx = 0$ implies $x = 0$, i.e. iff the columns of $B$ are independent. $\blacksquare$

**Corollary 1.** All eigenvalues of $B^T B$ are non-negative, and $\operatorname{rank}(B^T B) = \operatorname{rank} B$. The Gram matrix $G$ with $g_{ij} = \langle u_j, u_i \rangle$ of vectors $u_1, \dots, u_k$ is positive semidefinite and it is positive definite iff the vectors are linearly independent. This is why $\det G \ge 0$ and why the normal equations $G c = b$ are uniquely solvable for independent vectors.

**Example 11 (Link to the SVD).** For $B = \begin{pmatrix} -4 & 6 \\ 2 & -3 \end{pmatrix}$ we get $B^T B = \begin{pmatrix} 20 & -30 \\ -30 & 45 \end{pmatrix}$. Here $\Delta_1 = 20 > 0$ and $\Delta_2 = 900 - 900 = 0$, so $B^T B$ is positive semidefinite but not definite. Its eigenvalues are $65$ and $0$, which are the squares of the singular values $\sqrt{65}$ and $0$ of $B$ (Lecture 11a).
