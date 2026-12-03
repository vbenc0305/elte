# B2: Normed spaces, equivalent norms and matrix norms

<!-- page 1 -->
## 1. Norms and normed spaces

**Definition 1 (Norm).** Let $V$ be a real or complex vector space. A map $\|\cdot\| : V \to \mathbb{R}$ is a **norm** if for all $x, y \in V$ and all scalars $\lambda$:
- (N1) *Positive definiteness:* $\|x\| \ge 0$, and $\|x\| = 0$ if and only if $x = 0$.
- (N2) *Homogeneity:* $\|\lambda x\| = |\lambda| \, \|x\|$.
- (N3) *Triangle inequality:* $\|x + y\| \le \|x\| + \|y\|$.

A vector space with a norm is a **normed (vector) space**.

**Example 1 (The $p$-norms on $\mathbb{R}^n$).** The three standard norms are $\|x\|_1 = \sum_i |x_i|$, $\|x\|_2 = \sqrt{\sum_i x_i^2}$ and $\|x\|_\infty = \max_i |x_i|$. More generally $\|x\|_p = \left( \sum_i |x_i|^p \right)^{1/p}$ for $p \ge 1$. For $p < 1$ the triangle inequality fails: with $p = \tfrac12$, $x = e_1$, $y = e_2$ we get $\|x + y\| = 4 > 2 = \|x\| + \|y\|$.

**Example 2 (Matrix spaces).** On $V = \mathbb{R}^{n \times n}$ the **Frobenius norm** is $\|A\|_F = \sqrt{\sum_{i,j} a_{ij}^2}$ (it is the norm of the Frobenius inner product $\operatorname{tr}(B^T A)$), and the **max norm** is $\|A\|_{\max} = \max_{i,j} |a_{ij}|$.

**Example 3 (Not a norm).** $f(x) = |x_1|$ on $\mathbb{R}^2$ fails (N1), since $f(0, 1) = 0$. $f(x) = x_1^2 + x_2^2$ fails (N2), since $f(2x) = 4 f(x)$. $f(x) = |x_1| + |x_2| - 1$ is not even non-negative.

**Theorem 1 (The max norm is a norm).** $\|A\|_{\max} = \max_{i,j} |a_{ij}|$ is a norm on $\mathbb{R}^{n \times n}$.

**Proof.** (N1) $\|A\|_{\max} \ge 0$ as a maximum of absolute values, and it is $0$ iff every entry is $0$, i.e. $A = 0$. (N2) $\max_{i,j} |\lambda a_{ij}| = |\lambda| \max_{i,j} |a_{ij}|$. (N3) For every pair $(i, j)$ we have $|a_{ij} + b_{ij}| \le |a_{ij}| + |b_{ij}| \le \|A\|_{\max} + \|B\|_{\max}$. Taking the maximum over $(i, j)$ gives $\|A + B\|_{\max} \le \|A\|_{\max} + \|B\|_{\max}$. $\blacksquare$

**Theorem 2 (Reverse triangle inequality).** In a normed space $\big| \|x\| - \|y\| \big| \le \|x - y\|$ for all $x, y$.

**Proof.** $\|x\| = \|(x - y) + y\| \le \|x - y\| + \|y\|$, so $\|x\| - \|y\| \le \|x - y\|$. Exchanging $x$ and $y$ gives $\|y\| - \|x\| \le \|y - x\| = \|x - y\|$. $\blacksquare$

<!-- page 2 -->
## 2. Equivalent norms

**Definition 2 (Equivalent norms).** Two norms $\|\cdot\|_a$ and $\|\cdot\|_b$ on the same vector space $V$ are **equivalent** if there are constants $0 < m \le M$ such that
$$m \, \|x\|_a \le \|x\|_b \le M \, \|x\|_a \quad \text{for all } x \in V.$$

**Theorem 3 (Equivalence is an equivalence relation).** Equivalence of norms is reflexive, symmetric and transitive. In particular, if $m \|x\|_a \le \|x\|_b \le M \|x\|_a$ then
$$\tfrac{1}{M} \|x\|_b \le \|x\|_a \le \tfrac{1}{m} \|x\|_b.$$

**Proof.** Reflexive: $m = M = 1$. Symmetric: divide $m \|x\|_a \le \|x\|_b$ by $m$ and $\|x\|_b \le M \|x\|_a$ by $M$; this gives the displayed inequality with the new constants $m^* = 1/M$ and $M^* = 1/m$. Transitive: if $m_1 \|x\|_a \le \|x\|_b \le M_1 \|x\|_a$ and $m_2 \|x\|_b \le \|x\|_c \le M_2 \|x\|_b$, then $m_1 m_2 \|x\|_a \le \|x\|_c \le M_1 M_2 \|x\|_a$. $\blacksquare$

**Theorem 4 (Comparing the standard norms on $\mathbb{R}^n$).** For all $x \in \mathbb{R}^n$
$$\|x\|_\infty \le \|x\|_2 \le \|x\|_1 \le \sqrt{n} \, \|x\|_2 \qquad \text{and} \qquad \|x\|_2 \le \sqrt{n} \, \|x\|_\infty, \quad \|x\|_1 \le n \, \|x\|_\infty.$$
The constants $1$, $\sqrt n$ and $n$ cannot be improved.

**Proof.** Let $|x_k| = \|x\|_\infty$. Then $\|x\|_\infty^2 = x_k^2 \le \sum_i x_i^2 = \|x\|_2^2$. Next, $\|x\|_1^2 = \sum_{i,j} |x_i||x_j| \ge \sum_i x_i^2 = \|x\|_2^2$. By Cauchy–Schwarz $\|x\|_1 = \langle |x|, \mathbf{1} \rangle \le \|x\|_2 \sqrt{n}$. Finally $\|x\|_2^2 = \sum_i x_i^2 \le n \|x\|_\infty^2$ and $\|x\|_1 \le n \|x\|_\infty$. Sharpness: $x = e_1$ for the constant $1$, and $x = (1, \dots, 1)$ for $\sqrt n$ and $n$. $\blacksquare$

**Theorem 5 (Finite dimension).** On a finite-dimensional vector space all norms are equivalent. (This is false in infinite dimensions: on $C[0,1]$ the maximum norm and the integral norm $\int_0^1 |f|$ are not equivalent.)

**Example 4 (2024 midterm, Problem 2).** On $V = \mathbb{R}^{n \times n}$ show that $\|\cdot\|_{\max}$ and $\|\cdot\|_F$ are equivalent. Choose an entry with $|a_{i_0 j_0}| = \|A\|_{\max}$. Then
$$\|A\|_{\max} = \sqrt{a_{i_0 j_0}^2} \le \sqrt{\textstyle\sum_{i,j} a_{ij}^2} = \|A\|_F \le \sqrt{\textstyle\sum_{i,j} a_{i_0 j_0}^2} = \sqrt{n^2 a_{i_0 j_0}^2} = n \, \|A\|_{\max}.$$
So $m = 1$ and $M = n$ work. By Theorem 3 the symmetric version holds with $m^* = 1/M = 1/n$ and $M^* = 1/m = 1$:
$$\tfrac1n \|A\|_F \le \|A\|_{\max} \le 1 \cdot \|A\|_F. \qquad \blacksquare$$

**Example 5 (Entry sums).** On $\mathbb{R}^{n \times n}$ let $\|A\|_\Sigma = \sum_{i,j} |a_{ij}|$. This is a norm (the $1$-norm of the vector of entries). It satisfies $\|A\|_{\max} \le \|A\|_\Sigma \le n^2 \|A\|_{\max}$, so it is equivalent to the max norm with $m = 1$, $M = n^2$, and $\tfrac{1}{n^2} \|A\|_\Sigma \le \|A\|_{\max} \le \|A\|_\Sigma$.

<!-- page 3 -->
## 3. Norm expansion, the parallelogram law and polarization

**Theorem 6 (Norm expansion).** If $\|x\|^2 = \langle x, x \rangle$ comes from a real inner product, then for all real numbers $\alpha, \beta$
$$\|\alpha x + \beta y\|^2 = \alpha^2 \|x\|^2 + 2 \alpha \beta \langle x, y \rangle + \beta^2 \|y\|^2.$$

**Proof.** Expand $\langle \alpha x + \beta y, \alpha x + \beta y \rangle$ by bilinearity and use $\langle x, y \rangle = \langle y, x \rangle$. $\blacksquare$

**Theorem 7 (Parallelogram law and polarization).** For a norm induced by a real inner product
$$\|x + y\|^2 + \|x - y\|^2 = 2 \|x\|^2 + 2 \|y\|^2, \qquad \langle x, y \rangle = \tfrac14 \left( \|x + y\|^2 - \|x - y\|^2 \right).$$
A norm on a real vector space is induced by an inner product if and only if it satisfies the parallelogram law.

**Proof.** Theorem 6 with $(\alpha, \beta) = (1, 1)$ and $(1, -1)$ gives $\|x \pm y\|^2 = \|x\|^2 \pm 2 \langle x, y \rangle + \|y\|^2$. Adding gives the parallelogram law, subtracting gives polarization. The converse is the Jordan–von Neumann theorem. $\blacksquare$

**Example 6 (Numbers).** Let $\|x\|^2 = 6$, $\|y\|^2 = 5$ and $\|x + y\|^2 = 1$ in a real inner product space. Then $1 = 6 + 2 \langle x, y \rangle + 5$ gives $\langle x, y \rangle = -5$, so $\|x - y\|^2 = 6 - 2 \cdot (-5) + 5 = 21$. With $\langle x, y \rangle = 4$ instead, $\|-3x - 2y\|^2 = 9 \cdot 6 + 2 \cdot 6 \cdot 4 + 4 \cdot 5 = 54 + 48 + 20 = 122$. Watch the signs: $\alpha = -3$ and $\beta = -2$ give the cross term $2 \alpha \beta \langle x, y \rangle = +12 \langle x, y \rangle$.

**Example 7 (A norm that is not induced).** For $\|\cdot\|_1$ on $\mathbb{R}^2$ take $x = e_1$, $y = e_2$: $\|x + y\|_1^2 + \|x - y\|_1^2 = 4 + 4 = 8$ but $2 \|x\|_1^2 + 2 \|y\|_1^2 = 4$. The parallelogram law fails, so there is no inner product with $\|x\|^2 = \langle x, x \rangle$. The same example works for $\|\cdot\|_\infty$.

<!-- page 4 -->
## 4. Operator norms and matrix norms

**Definition 3 (Operator norm).** For a norm $\|\cdot\|$ on $\mathbb{R}^n$ the **induced operator norm** of $A \in \mathbb{R}^{n \times n}$ is
$$\|A\| = \sup_{x \ne 0} \frac{\|Ax\|}{\|x\|} = \max_{\|x\| = 1} \|Ax\|.$$
It is a norm on $\mathbb{R}^{n \times n}$ with $\|Ax\| \le \|A\| \, \|x\|$ and $\|AB\| \le \|A\| \, \|B\|$.

**Theorem 8 (Formulas for the standard operator norms).**
- $\|A\|_1 = \max_j \sum_i |a_{ij}|$ (largest absolute column sum).
- $\|A\|_\infty = \max_i \sum_j |a_{ij}|$ (largest absolute row sum).
- $\|A\|_2 = \sqrt{\lambda_{\max}(A^T A)}$, the largest singular value $\sigma_1$ of $A$ (the **spectral norm**). For a symmetric matrix this is the largest $|\lambda|$.

**Proof.** For $\|\cdot\|_\infty$: $|(Ax)_i| \le \sum_j |a_{ij}| \, |x_j| \le \|x\|_\infty \sum_j |a_{ij}|$, and equality is attained for $x_j = \operatorname{sign}(a_{i_0 j})$ in the row $i_0$ with the largest sum. The case $\|\cdot\|_1$ is analogous with columns. For $\|\cdot\|_2$: $\|Ax\|_2^2 = x^T A^T A x$, whose maximum over unit vectors is the largest eigenvalue of the symmetric matrix $A^T A$ (Lecture 10, Rayleigh quotient). $\blacksquare$

**Theorem 9 (Comparison).** $\|A\|_2 \le \|A\|_F \le \sqrt{n} \, \|A\|_2$, and $\|A\|_{\max} \le \|A\|_2$.

**Example 8 (Numbers).** For $A = \begin{pmatrix} 1 & -2 \\ 3 & 4 \end{pmatrix}$: the absolute column sums are $4$ and $6$, so $\|A\|_1 = 6$. The absolute row sums are $3$ and $7$, so $\|A\|_\infty = 7$. $\|A\|_F = \sqrt{1 + 4 + 9 + 16} = \sqrt{30}$.

**Example 9 (Spectral norm).** For $A = \begin{pmatrix} -4 & 6 \\ 2 & -3 \end{pmatrix}$ the matrix $A^T A = \begin{pmatrix} 20 & -30 \\ -30 & 45 \end{pmatrix}$ has the eigenvalues $65$ and $0$, so $\|A\|_2 = \sqrt{65}$. Here $\|A\|_F = \sqrt{16 + 36 + 4 + 9} = \sqrt{65}$ as well, because $A$ has rank $1$. For a rank-one matrix $A = u v^T$ one always has $\|A\|_2 = \|A\|_F = \|u\|_2 \, \|v\|_2$.
