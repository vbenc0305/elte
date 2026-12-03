# Lecture 11a: Singular value decomposition and the Moore–Penrose pseudoinverse

<!-- page 1 -->
## 1. The singular value decomposition

**Definition 1 (Singular values).** Let $A \in \mathbb{R}^{m \times n}$. The matrix $A^T A$ is symmetric and positive semidefinite (B1, Theorem 4), so its eigenvalues are $\lambda_1 \ge \dots \ge \lambda_n \ge 0$. The numbers $\sigma_i = \sqrt{\lambda_i}$ are the **singular values** of $A$. The number $r$ of positive singular values equals $\operatorname{rank} A$.

**Theorem 1 (Singular value decomposition, SVD).** Every real $m \times n$ matrix $A$ of rank $r$ can be written as
$$A = U \Sigma V^T,$$
where $U \in \mathbb{R}^{m \times m}$ and $V \in \mathbb{R}^{n \times n}$ are orthogonal and $\Sigma \in \mathbb{R}^{m \times n}$ has $\sigma_1 \ge \dots \ge \sigma_r > 0$ on its diagonal and zeros elsewhere. The columns $v_i$ of $V$ are orthonormal eigenvectors of $A^T A$, and for $i \le r$ the columns of $U$ are $u_i = \frac{1}{\sigma_i} A v_i$. Equivalently $A v_i = \sigma_i u_i$, and $A = \sum_{i=1}^r \sigma_i \, u_i v_i^T$.

**Proof.** By the spectral theorem choose an orthonormal eigenbasis $v_1, \dots, v_n$ of $A^T A$ with $A^T A v_i = \sigma_i^2 v_i$. For $i, j \le r$ we get $\langle A v_i, A v_j \rangle = \langle A^T A v_i, v_j \rangle = \sigma_i^2 \delta_{ij}$. Hence $u_i = \frac{1}{\sigma_i} A v_i$ are orthonormal, and $\|A v_i\|^2 = \sigma_i^2$ shows that $A v_i = 0$ for $i > r$. Extend $u_1, \dots, u_r$ to an orthonormal basis $u_1, \dots, u_m$ of $\mathbb{R}^m$ (Gram–Schmidt). Then $A v_i = \sigma_i u_i$ for all $i$ (with $\sigma_i = 0$ for $i > r$), which says $A V = U \Sigma$, and $V^{-1} = V^T$. $\blacksquare$

**Algorithm (SVD by hand).**
- Step 1: compute $A^T A$ and its eigenvalues $\lambda_i$; the singular values are $\sigma_i = \sqrt{\lambda_i}$.
- Step 2: find orthonormal eigenvectors $v_i$ of $A^T A$; they form $V$.
- Step 3: for every $\sigma_i > 0$ put $u_i = \frac{1}{\sigma_i} A v_i$.
- Step 4: if $r < m$, complete $u_1, \dots, u_r$ to an orthonormal basis of $\mathbb{R}^m$; for $\sigma_i = 0$ the formula of Step 3 is meaningless, so there is a free choice.
- Step 5: write $\Sigma$ with the $\sigma_i$ on the diagonal and check $A = U \Sigma V^T$.

**Remark 1 (Facts about the SVD).** $\operatorname{rank} A$ is the number of positive singular values. $\|A\|_2 = \sigma_1$ and $\|A\|_F^2 = \sigma_1^2 + \dots + \sigma_r^2$. For square $A$, $|\det A| = \sigma_1 \cdots \sigma_n$. The singular values of $A$ and $A^T$ are the same. The columns $v_1, \dots, v_r$ span the row space, $v_{r+1}, \dots, v_n$ span $\ker A$, $u_1, \dots, u_r$ span the column space and $u_{r+1}, \dots, u_m$ span $\ker A^T$.

<!-- page 2 -->
## 2. Computing the SVD: worked examples and free choices

**Example 1 (2024 midterm, Problem 4: a rank-one matrix).** Find the SVD of $A = \begin{pmatrix} -4 & 6 \\ 2 & -3 \end{pmatrix}$. We have
$$A^T A = \begin{pmatrix} 20 & -30 \\ -30 & 45 \end{pmatrix}, \qquad \operatorname{tr} = 65, \quad \det = 0.$$
So the eigenvalues are $65$ and $0$, and $\Sigma = \begin{pmatrix} \sqrt{65} & 0 \\ 0 & 0 \end{pmatrix}$. For $\lambda = 65$: $(A^T A - 65 I) v = \begin{pmatrix} -45 & -30 \\ -30 & -20 \end{pmatrix} v = 0$ gives $v_1 = \tfrac{1}{\sqrt{13}} (-2, 3)$. For $\lambda = 0$: $v_2 = \tfrac{1}{\sqrt{13}} (3, 2)$. Then $A v_1 = \tfrac{1}{\sqrt{13}} (26, -13)$, so $u_1 = \tfrac{1}{\sqrt{65}} A v_1 = \tfrac{1}{\sqrt5} (2, -1)$. For $u_2$ the formula is meaningless; we are free to choose any unit vector orthogonal to $u_1$: $u_2 = \tfrac{1}{\sqrt5} (1, 2)$ or $u_2 = \tfrac{1}{\sqrt5} (-1, -2)$. Therefore
$$U = \tfrac{1}{\sqrt5} \begin{pmatrix} 2 & 1 \\ -1 & 2 \end{pmatrix}, \quad V = \tfrac{1}{\sqrt{13}} \begin{pmatrix} -2 & 3 \\ 3 & 2 \end{pmatrix}, \quad A = U \Sigma V^T = \sqrt{65} \, u_1 v_1^T.$$
Check: $\sqrt{65} \cdot \tfrac{1}{\sqrt5 \sqrt{13}} \begin{pmatrix} 2 \\ -1 \end{pmatrix} \begin{pmatrix} -2 & 3 \end{pmatrix} = \begin{pmatrix} -4 & 6 \\ 2 & -3 \end{pmatrix}$.

**Example 2 (A rank-two matrix).** Let $A = \begin{pmatrix} 3 & 0 \\ 4 & 5 \end{pmatrix}$. Then $A^T A = \begin{pmatrix} 25 & 20 \\ 20 & 25 \end{pmatrix}$ has the eigenvalues $45$ and $5$, so $\sigma_1 = 3\sqrt5$ and $\sigma_2 = \sqrt5$. The eigenvectors are $v_1 = \tfrac{1}{\sqrt2} (1, 1)$ and $v_2 = \tfrac{1}{\sqrt2} (1, -1)$. Then $A v_1 = \tfrac{1}{\sqrt2} (3, 9)$ gives $u_1 = \tfrac{1}{\sqrt{10}} (1, 3)$ and $A v_2 = \tfrac{1}{\sqrt2} (3, -1)$ gives $u_2 = \tfrac{1}{\sqrt{10}} (3, -1)$. Check: $\sigma_1 \sigma_2 = 15 = |\det A|$ and $\langle u_1, u_2 \rangle = 0$.

**Example 3 (A diagonal matrix).** For $A = \operatorname{diag}(3, -2)$ the singular values are $3$ and $2$ (the **absolute values** of the diagonal entries), with $V = I$ and $U = \operatorname{diag}(1, -1)$ (the sign has to go into $U$ or $V$, because $\Sigma$ has non-negative entries).

**Example 4 (A $3 \times 2$ rank-one matrix).** $A = \begin{pmatrix} 1 & 2 \\ 2 & 4 \\ 2 & 4 \end{pmatrix} = a b^T$ with $a = (1, 2, 2)^T$ and $b = (1, 2)^T$. Then $A^T A = \|a\|^2 b b^T = 9 \begin{pmatrix} 1 & 2 \\ 2 & 4 \end{pmatrix}$ has the eigenvalues $45$ and $0$, so $\sigma_1 = 3\sqrt5 = \|a\| \|b\|$. Further $v_1 = \tfrac{1}{\sqrt5} (1, 2)$ and $u_1 = \tfrac13 (1, 2, 2)$. The vectors $u_2, u_3$ can be **any** orthonormal basis of the plane orthogonal to $u_1$, for instance $u_2 = \tfrac{1}{\sqrt5} (2, -1, 0)$ and $u_3 = \tfrac{1}{3\sqrt5} (2, 4, -5)$.

**Remark 2 (Rank-one shortcut).** For $A = a b^T$ with $a \in \mathbb{R}^m$, $b \in \mathbb{R}^n$ non-zero: $\sigma_1 = \|a\| \|b\|$, $u_1 = a / \|a\|$, $v_1 = b / \|b\|$, and all other singular values are $0$. For the matrix of Example 1: $a = (2, -1)$, $b = (-2, 3)$, $\sigma_1 = \sqrt5 \sqrt{13} = \sqrt{65}$.

**Remark 3 (Non-uniqueness).** Singular values are unique. The vectors $v_i, u_i$ are unique only up to sign if the singular value is simple and positive, and the pair for $\sigma_i = 0$ can be any orthonormal completion. This is why the exam solution may differ from yours in $u_2$ and still both be correct.

<!-- page 3 -->
## 3. The Moore–Penrose pseudoinverse

**Definition 2 (Pseudoinverse).** Let $A = U \Sigma V^T$ be an SVD of $A \in \mathbb{R}^{m \times n}$. The **Moore–Penrose pseudoinverse** (generalized inverse) of $A$ is
$$A^+ = V \Sigma^+ U^T \in \mathbb{R}^{n \times m},$$
where $\Sigma^+ \in \mathbb{R}^{n \times m}$ is obtained by transposing $\Sigma$ and replacing every positive $\sigma_i$ by $\frac{1}{\sigma_i}$ (zeros stay zero).

**Theorem 2 (Penrose conditions).** $A^+$ is the unique matrix $X$ with
- (P1) $A X A = A$,
- (P2) $X A X = X$,
- (P3) $(A X)^T = A X$,
- (P4) $(X A)^T = X A$.

In particular $A^+$ does **not** depend on the free choices in the SVD, and $A A^+$ is the orthogonal projection onto the column space of $A$, $A^+ A$ the orthogonal projection onto the row space of $A$.

**Proof.** (Existence) With $A = U \Sigma V^T$ we have $A A^+ = U \Sigma \Sigma^+ U^T$ and $\Sigma \Sigma^+ = \operatorname{diag}(1, \dots, 1, 0, \dots, 0)$ with $r$ ones. This is a symmetric projection, which gives (P3), and $A A^+ A = U \Sigma \Sigma^+ \Sigma V^T = U \Sigma V^T = A$ gives (P1). (P2) and (P4) are analogous. (Uniqueness) is a standard but longer computation with (P1)–(P4) and is omitted here. $\blacksquare$

**Theorem 3 (Special cases).**
- If $A$ is square and invertible, then $A^+ = A^{-1}$.
- If $A$ has linearly independent columns (rank $n$), then $A^+ = (A^T A)^{-1} A^T$.
- If $A$ has linearly independent rows (rank $m$), then $A^+ = A^T (A A^T)^{-1}$.
- If $A$ has rank one, $A = \sigma_1 u_1 v_1^T$, then $A^+ = \frac{1}{\sigma_1} v_1 u_1^T = \frac{1}{\|A\|_F^2} A^T$.

**Example 5 (2024 midterm, Problem 4, pseudoinverse).** For $A = \begin{pmatrix} -4 & 6 \\ 2 & -3 \end{pmatrix}$ with the SVD of Example 1:
$$A^+ = V \Sigma^+ U^T = \tfrac{1}{\sqrt{65}} \, v_1 u_1^T = \tfrac{1}{\sqrt{65}} \cdot \tfrac{1}{\sqrt{13}\sqrt5} \begin{pmatrix} -2 \\ 3 \end{pmatrix} \begin{pmatrix} 2 & -1 \end{pmatrix} = \tfrac{1}{65} \begin{pmatrix} -4 & 2 \\ 6 & -3 \end{pmatrix}.$$
This agrees with the shortcut $A^+ = A^T / \|A\|_F^2 = \tfrac{1}{65} \begin{pmatrix} -4 & 2 \\ 6 & -3 \end{pmatrix}$ because $\|A\|_F^2 = 16 + 36 + 4 + 9 = 65$. The choice of $u_2$ ($(1, 2)/\sqrt5$ or $(-1, -2)/\sqrt5$) does not matter, since $u_2$ is multiplied by $\sigma_2^+ = 0$.

**Example 6 (A rank-two matrix).** For $A = \begin{pmatrix} 3 & 0 \\ 4 & 5 \end{pmatrix}$ (invertible, $\det = 15$): $A^+ = A^{-1} = \tfrac{1}{15} \begin{pmatrix} 5 & 0 \\ -4 & 3 \end{pmatrix}$.

**Example 7 (A $3 \times 2$ matrix of full column rank).** $A = \begin{pmatrix} 1 & 0 \\ 0 & 1 \\ 1 & 1 \end{pmatrix}$: $A^T A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$, $(A^T A)^{-1} = \tfrac13 \begin{pmatrix} 2 & -1 \\ -1 & 2 \end{pmatrix}$, so $A^+ = \tfrac13 \begin{pmatrix} 2 & -1 & 1 \\ -1 & 2 & 1 \end{pmatrix}$.
