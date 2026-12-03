# M: Midterm review: metrics, norms, inner products, SVD and probability

<!-- page 1 -->
## 1. Metrics and equivalent metrics: the exam recipe

**Definition 1 (Metric).** A function $d : X \times X \to \mathbb{R}$ is a **metric** if for all $x, y, z \in X$:
- (M1) $d(x, y) \ge 0$ and $d(x, y) = 0$ if and only if $x = y$.
- (M2) $d(x, y) = d(y, x)$.
- (M3) $d(x, z) \le d(x, y) + d(y, z)$.

**Definition 2 (Equivalent metrics).** Two metrics $d_1, d_2$ on $X$ are **equivalent** if there are constants $0 < m \le M$ such that $m\, d_1(x, y) \le d_2(x, y) \le M\, d_1(x, y)$ for all $x, y \in X$. The constants must not depend on $x$ and $y$.

**Theorem 1 (Powers of metrics).** If $d$ is a metric and $0 < \alpha \le 1$, then $d^{\alpha}$ is a metric. Also $d/(1 + d)$ is a metric. These two constructions are the ones used in the exam.

**Proof.** (M1) and (M2) are inherited. For (M3) with $\alpha$: for $a, b \ge 0$ we have $(a + b)^{\alpha} \le a^{\alpha} + b^{\alpha}$ because $t \mapsto t^{\alpha}$ is increasing and concave with value $0$ at $0$. Hence $d(x, z)^{\alpha} \le (d(x, y) + d(y, z))^{\alpha} \le d(x, y)^{\alpha} + d(y, z)^{\alpha}$. For $d/(1 + d)$ use that $t \mapsto t/(1 + t)$ is increasing, so $\frac{d(x,z)}{1 + d(x,z)} \le \frac{d(x,y) + d(y,z)}{1 + d(x,y) + d(y,z)}$, and the right side is at most $\frac{d(x,y)}{1 + d(x,y)} + \frac{d(y,z)}{1 + d(y,z)}$. $\blacksquare$

**Example 1 (The metric $|x - y|^{1/3}$).** On $\mathbb{R}$ the function $d^*(x, y) = |x - y|^{1/3}$ is a metric by Theorem 1 with $\alpha = 1/3$. It is **not equivalent** to $d(x, y) = |x - y|$: if there were a constant $M$ with $d^* \le M d$, then $|x - y|^{1/3} \le M |x - y|$, that is $|x - y|^{-2/3} \le M$ for all $x \ne y$. This fails for $|x - y| \to 0$. Write this argument with an explicit sequence, for example $x = 0$ and $y = \delta^3$ with $\delta \to 0$, where $d^*/d = \delta^{-2}$ is unbounded.

**Remark 1 (How to prove the metric property in the exam).** Do three separate steps and name them: M1 (non-negative and zero only on the diagonal), M2 (symmetric), M3 (triangle inequality, the longest step). Then, for non-equivalence, give one explicit family of points on which the ratio of the two metrics is unbounded.

<!-- page 2 -->
## 2. Norms, equivalent norms and matrix norms: the exam recipe

**Definition 3 (Norm).** A function $\|\cdot\| : V \to \mathbb{R}$ is a **norm** if for all $x, y \in V$ and scalars $\lambda$:
- (N1) $\|x\| \ge 0$ and $\|x\| = 0$ if and only if $x = 0$.
- (N2) $\|\lambda x\| = |\lambda| \, \|x\|$.
- (N3) $\|x + y\| \le \|x\| + \|y\|$.

**Definition 4 (Equivalent norms).** Two norms are **equivalent** if there are constants $0 < m \le M$ with $m \|x\|_a \le \|x\|_b \le M \|x\|_a$ for all $x$. Equivalence of norms is an equivalence relation: it is reflexive ($m = M = 1$), symmetric (use $1/M$ and $1/m$) and transitive (multiply the constants).

**Theorem 2 (Finite dimension).** On a finite dimensional vector space all norms are equivalent.

**Example 2 (Maximum entry norm and Frobenius norm).** On $\mathbb{R}^{n \times n}$ let $\|A\|_{\max} = \max_{i,j} |a_{ij}|$ and $\|A\|_F = \sqrt{\sum_{i,j} a_{ij}^2}$. Then
$$\|A\|_{\max} \le \|A\|_F \le n \, \|A\|_{\max}.$$
The left inequality holds because the largest square is one of the terms of the sum, with equality for $A = E_{11}$. The right inequality holds because the sum has $n^2$ terms, each at most $\|A\|_{\max}^2$, with equality for the all-ones matrix. So the best constants are $m = 1$ and $M = n$. In the symmetric form $\frac{1}{n} \|A\|_F \le \|A\|_{\max} \le 1 \cdot \|A\|_F$.

**Definition 5 (Operator norm).** For a norm $\|\cdot\|$ on $\mathbb{R}^n$ the **operator norm** of a matrix is $\|A\| = \max_{\|x\| = 1} \|Ax\|$. The operator norm induced by the Euclidean norm is the **spectral norm** $\|A\|_2 = \sigma_1(A)$, the largest singular value. For a symmetric matrix $\|A\|_2 = \max_i |\lambda_i|$.

**Theorem 3 (Sum norms).** The operator norm induced by the $\infty$-norm is the maximal absolute row sum $\max_i \sum_j |a_{ij}|$. The operator norm induced by the $1$-norm is the maximal absolute column sum.

**Remark 2 (How to prove the norm property in the exam).** Check N1, N2, N3 separately. For a maximum or a sum of absolute values the triangle inequality follows from the scalar triangle inequality entry by entry. To show equivalence give both inequalities with explicit constants and say when each is attained.

**Theorem 4 (Parallelogram law and norm expansion).** In an inner product space $\|x \pm y\|^2 = \|x\|^2 \pm 2 \langle x, y \rangle + \|y\|^2$ and $\|x + y\|^2 + \|x - y\|^2 = 2\|x\|^2 + 2\|y\|^2$. A norm comes from an inner product if and only if it satisfies the parallelogram law.

<!-- page 3 -->
## 3. Inner products given by matrices (positive definite): the exam recipe

**Definition 6 (Positive definite matrix).** A real symmetric matrix $A$ is **positive definite** if $x^T A x > 0$ for all $x \ne 0$. It is positive definite if and only if all its eigenvalues are positive. For a symmetric $2 \times 2$ matrix this is the same as $a_{11} > 0$ and $\det A > 0$.

**Theorem 5 (Inner products given by a matrix).** For a real $n \times n$ matrix $A$ the formula $\langle x, y \rangle_A = \langle Ax, y \rangle = y^T A x$ is an inner product on $\mathbb{R}^n$ if and only if $A$ is symmetric and positive definite.

**Proof.** Bilinearity holds for every $A$ since $x \mapsto Ax$ is linear and the standard inner product is bilinear. Symmetry $\langle Ax, y \rangle = \langle Ay, x \rangle = \langle x, Ay \rangle$ for all $x, y$ is equivalent to $A = A^T$. Definiteness is $x^T A x > 0$ for $x \ne 0$, which is positive definiteness. $\blacksquare$

**Example 3 (A positive definite matrix).** Let $A = \begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}$. It is symmetric. Moreover $x^T A x = 2x_1^2 + 2x_1 x_2 + 3x_2^2 = (x_1 + x_2)^2 + x_1^2 + 2x_2^2$, which is zero only for $x_1 = x_2 = 0$. Equivalently $a_{11} = 2 > 0$ and $\det A = 5 > 0$. So $\langle x, y \rangle_A$ is an inner product. The grading of the exam splits exactly like this: bilinearity, symmetry, and definiteness (the longest part).

**Example 4 (A matrix that fails).** Let $B = \begin{pmatrix} 1 & 2 \\ 2 & 1 \end{pmatrix}$. It is symmetric but $x = (1, -1)^T$ gives $x^T B x = 1 - 4 + 1 = -2 < 0$. So $\langle x, y \rangle_B$ is not an inner product: positive definiteness fails. Equivalent view: the eigenvalues of $B$ are $3$ and $-1$.

**Remark 3 (Common mistake).** Do not stop after checking symmetry. A formula such as $3x_1 y_1 - 3x_2 y_2$ is bilinear and symmetric but not definite, because $x = (0, 1)^T$ gives a negative value. Always test definiteness with an explicit vector or with eigenvalues.

<!-- page 4 -->
## 4. Gram–Schmidt and QR decomposition: the exam recipe

**Definition 7 (Gram–Schmidt process).** Given linearly independent $a_1, \dots, a_k$ define $u_1 = a_1$ and $u_j = a_j - \sum_{i < j} \frac{\langle a_j, u_i \rangle}{\langle u_i, u_i \rangle} u_i$, then $q_j = u_j / \|u_j\|$. The vectors $q_1, \dots, q_k$ are orthonormal and $\operatorname{span}(q_1, \dots, q_j) = \operatorname{span}(a_1, \dots, a_j)$ for every $j$.

**Theorem 6 (QR decomposition).** If $A$ has linearly independent columns, then $A = QR$ where $Q$ has orthonormal columns $q_j$ and $R$ is upper triangular with $r_{ij} = \langle a_j, q_i \rangle$ for $i \le j$ and $r_{jj} = \|u_j\| > 0$. The least squares solution of $Ax = b$ solves $Rx = Q^T b$.

**Example 5 (A $3 \times 2$ matrix).** Let $a_1 = (1, 1, 0)^T$ and $a_2 = (1, 0, 1)^T$. Then $q_1 = \frac{1}{\sqrt{2}} (1, 1, 0)^T$ and $\langle a_2, q_1 \rangle = \frac{1}{\sqrt{2}}$. We get $u_2 = a_2 - \frac12 (1, 1, 0)^T = (\frac12, -\frac12, 1)^T$ with $\|u_2\|^2 = \frac32$, so $q_2 = \frac{1}{\sqrt{6}} (1, -1, 2)^T$. Hence $R = \begin{pmatrix} \sqrt{2} & \frac{1}{\sqrt{2}} \\ 0 & \frac{\sqrt{6}}{2} \end{pmatrix}$.

**Theorem 7 (Orthogonal matrices).** For a square matrix $Q$ the following are equivalent: $Q^T Q = I$, the columns are orthonormal, $Q^{-1} = Q^T$, and $\|Qx\| = \|x\|$ for all $x$.

**Theorem 8 (Spectral decomposition).** A real symmetric matrix $A$ has an orthonormal basis of eigenvectors $q_i$ and real eigenvalues $\lambda_i$ with $A = \sum_i \lambda_i q_i q_i^T = Q \Lambda Q^T$.

<!-- page 5 -->
## 5. Singular value decomposition and the pseudoinverse: the exam recipe

**Definition 8 (Singular value decomposition).** Every real $m \times n$ matrix of rank $r$ can be written $A = U \Sigma V^T$ with $U, V$ orthogonal, and $\Sigma$ the $m \times n$ diagonal matrix of the singular values $\sigma_1 \ge \dots \ge \sigma_r > 0$. The $\sigma_i^2$ are the non-zero eigenvalues of $A^T A$, the columns of $V$ are orthonormal eigenvectors of $A^T A$, and $u_i = A v_i / \sigma_i$ for $i \le r$.

**Definition 9 (Moore–Penrose pseudoinverse).** For $A = U \Sigma V^T$ the **pseudoinverse** is $A^{+} = V \Sigma^{+} U^T$, where $\Sigma^{+}$ is obtained from $\Sigma$ by transposing and inverting the non-zero entries. The vector $x = A^{+} b$ is the least squares solution of $Ax = b$ of minimal norm. The matrix $A A^{+}$ is the orthogonal projection onto $\operatorname{im} A$ and $A^{+} A$ is the orthogonal projection onto the row space.

**Theorem 9 (Rank one matrices).** If $A = a b^T$ with $a, b \ne 0$, then $A$ has exactly one non-zero singular value $\sigma_1 = \|a\| \, \|b\|$, with $u_1 = a / \|a\|$ and $v_1 = b / \|b\|$, and $A^{+} = \frac{1}{\|a\|^2 \|b\|^2} \, b \, a^T = \frac{1}{\sigma_1^2} A^T$.

**Example 6 (A rank one matrix).** Let $A = \begin{pmatrix} 2 & 4 \\ 1 & 2 \end{pmatrix} = a b^T$ with $a = (2, 1)^T$ and $b = (1, 2)^T$. Then $\|a\|^2 = \|b\|^2 = 5$, so $\sigma_1 = 5$ and $A^{+} = \frac{1}{25} \begin{pmatrix} 2 & 1 \\ 4 & 2 \end{pmatrix}$. Check: $A A^T A = a (b^T b)(a^T a) b^T = 25 A$, so $A A^{+} A = \frac{1}{25} A A^T A = A$.

**Theorem 10 (Exam checklist for the SVD).** Compute $A^T A$, its eigenvalues and orthonormal eigenvectors; take square roots of the non-zero eigenvalues; compute $u_i = A v_i / \sigma_i$; assemble $U \Sigma V^T$; build $A^{+} = V \Sigma^{+} U^T$; finally verify $A A^{+} A = A$.

<!-- page 6 -->
## 6. Probability spaces, conditional probability and Bayes: the exam recipe

**Definition 10 (Probability space).** A probability space is a triple $(\Omega, \mathcal{F}, P)$, where $\mathcal{F}$ is a σ-algebra on $\Omega$ (contains $\Omega$, closed under complements and countable unions) and $P : \mathcal{F} \to [0, 1]$ satisfies $P(\Omega) = 1$ and countable additivity on pairwise disjoint events.

**Definition 11 (Conditional probability).** For $P(B) > 0$ define $P(A \mid B) = \frac{P(A \cap B)}{P(B)}$. Events $A, B$ are independent if $P(A \cap B) = P(A) P(B)$.

**Theorem 11 (Law of total probability and Bayes).** If $B_1, \dots, B_k$ is a partition of $\Omega$ into events of positive probability, then for every event $A$
$$P(A) = \sum_{i=1}^{k} P(A \mid B_i) P(B_i), \qquad P(B_j \mid A) = \frac{P(A \mid B_j) P(B_j)}{\sum_{i} P(A \mid B_i) P(B_i)}.$$

**Example 7 (Two machines).** Machine $M_1$ makes $60\%$ of the items with defect rate $2\%$, machine $M_2$ makes $40\%$ with defect rate $5\%$. Then $P(D) = 0.6 \cdot 0.02 + 0.4 \cdot 0.05 = 0.032$ and $P(M_1 \mid D) = \frac{0.012}{0.032} = \frac{3}{8}$.

**Remark 4 (How to write the theory question).** State the three axioms of the σ-algebra and the two axioms of the probability measure, then give a tiny example and a tiny non-example. For Bayes, first name the partition, then write the total probability, then divide.
