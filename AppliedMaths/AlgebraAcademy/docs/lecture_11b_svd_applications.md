# Lecture 11b: Applications of the SVD: robust solutions, low-rank approximation, iterative methods and PCA

<!-- page 1 -->
## 1. Least squares and minimum-norm solutions (robust solutions of linear systems)

**Theorem 1 (Least squares via the pseudoinverse).** Let $A \in \mathbb{R}^{m \times n}$ and $b \in \mathbb{R}^m$. Among all minimizers of $\|Ax - b\|_2$ (the solutions of the normal equations $A^T A x = A^T b$) the vector
$$x^+ = A^+ b$$
is the unique one of **smallest norm**. If $A$ has linearly independent columns, the minimizer is unique and equals $(A^T A)^{-1} A^T b$. If $Ax = b$ is solvable, $x^+$ is its solution of smallest norm.

**Proof.** The vector $A A^+ b$ is the orthogonal projection of $b$ onto the column space of $A$ (Lecture 11a, Theorem 2), so $A x^+$ is the point of the column space closest to $b$, and $x^+$ is a least squares solution. Every other minimizer is $x^+ + z$ with $z \in \ker A$. Since $x^+ = A^+ b$ lies in the row space of $A$, which is orthogonal to $\ker A$, Pythagoras gives $\|x^+ + z\|^2 = \|x^+\|^2 + \|z\|^2 \ge \|x^+\|^2$. $\blacksquare$

**Example 1 (A rank-deficient system).** Let $A = \begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix}$ and $b = (1, 3)^T$. Here $A = a b_0^T$ with $a = b_0 = (1, 1)$, so $\|A\|_F^2 = 4$ and $A^+ = \tfrac14 A^T = \tfrac14 \begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix}$. Then $x^+ = A^+ b = (1, 1)^T$. The normal equations $A^T A x = A^T b$ read $2 x_1 + 2 x_2 = 4$, with infinitely many solutions $x_1 + x_2 = 2$. The one of smallest norm is $(1, 1)$.

**Remark 1 (Robustness and condition number).** For invertible $A$ the **condition number** is $\kappa(A) = \sigma_1 / \sigma_n$. A tiny singular value makes $x = A^{-1} b$ extremely sensitive to errors in $b$. A **robust** solution replaces $A^{-1}$ by the truncated pseudoinverse $A_k^+$ that ignores all singular values below a threshold. In the exam-style rank-deficient case this is exactly the Moore–Penrose solution.

<!-- page 2 -->
## 2. Low-rank approximation and rank-1 methods

**Theorem 2 (Eckart–Young).** Let $A = \sum_{i=1}^r \sigma_i u_i v_i^T$ be the SVD and $A_k = \sum_{i=1}^k \sigma_i u_i v_i^T$ for $k < r$. Then $A_k$ has rank $k$ and is a best rank-$k$ approximation of $A$ in the spectral norm and in the Frobenius norm:
$$\|A - A_k\|_2 = \sigma_{k+1}, \qquad \|A - A_k\|_F = \sqrt{\sigma_{k+1}^2 + \dots + \sigma_r^2},$$
and no matrix of rank at most $k$ has a smaller error in either norm.

**Proof (of the error formulas).** $A - A_k = \sum_{i > k} \sigma_i u_i v_i^T$ has the singular values $\sigma_{k+1}, \dots, \sigma_r$. The spectral norm is the largest singular value and the Frobenius norm is the root of the sum of squares. Optimality is Strang, Section 6.3 / Eckart–Young. $\blacksquare$

**Example 2 (Best rank-1 approximation).** For $A = \begin{pmatrix} 3 & 0 \\ 4 & 5 \end{pmatrix}$ we have $\sigma_1 = 3\sqrt5$, $u_1 = \tfrac{1}{\sqrt{10}} (1, 3)$, $v_1 = \tfrac{1}{\sqrt2} (1, 1)$. Therefore
$$A_1 = \sigma_1 u_1 v_1^T = \tfrac{3\sqrt5}{\sqrt{20}} \begin{pmatrix} 1 \\ 3 \end{pmatrix} \begin{pmatrix} 1 & 1 \end{pmatrix} = \tfrac32 \begin{pmatrix} 1 & 1 \\ 3 & 3 \end{pmatrix}.$$
The error matrix $A - A_1 = \begin{pmatrix} \tfrac32 & -\tfrac32 \\ -\tfrac12 & \tfrac12 \end{pmatrix}$ has rank one, with $\|A - A_1\|_2 = \|A - A_1\|_F = \sigma_2 = \sqrt5$.

**Remark 2 (Rank-1 methods).** A rank-one matrix $u v^T$ needs only $m + n$ numbers instead of $mn$. It is applied to a vector in $O(m + n)$ operations: $(u v^T) x = u \, (v^T x)$. Low-rank approximation is used for image compression, recommender systems and denoising.

<!-- page 3 -->
## 3. Iterative solution of linear systems

**Theorem 3 (Neumann series and convergence of iterations).** Let $B \in \mathbb{R}^{n \times n}$ with an operator norm $\|B\| < 1$ (for instance $\|B\|_1$, $\|B\|_\infty$ or $\|B\|_2$). Then $I - B$ is invertible, $(I - B)^{-1} = \sum_{k=0}^\infty B^k$, and for every starting vector $x_0$ the iteration $x_{k+1} = B x_k + c$ converges to the unique solution $x^*$ of $x = B x + c$, with
$$\|x_k - x^*\| \le \|B\|^k \, \|x_0 - x^*\|.$$

**Proof.** The map $T(x) = Bx + c$ satisfies $\|Tx - Ty\| = \|B(x - y)\| \le \|B\| \, \|x - y\|$, so it is a contraction on the complete space $\mathbb{R}^n$ and the Banach fixed-point theorem (B3, Theorem 7) applies. The error satisfies $x_{k+1} - x^* = B (x_k - x^*)$, which gives the stated estimate. $\blacksquare$

**Example 3 (Jacobi iteration).** To solve $A x = b$ with $A = \begin{pmatrix} 4 & 1 \\ 1 & 3 \end{pmatrix}$ split $A = D + R$ with $D = \operatorname{diag}(4, 3)$. The **Jacobi iteration** is $x_{k+1} = D^{-1} (b - R x_k)$, i.e. $B = -D^{-1} R = \begin{pmatrix} 0 & -\tfrac14 \\ -\tfrac13 & 0 \end{pmatrix}$. Since $\|B\|_\infty = \tfrac13 < 1$, the iteration converges for every $b$ and every $x_0$. For $b = (1, 2)^T$ and $x_0 = 0$ we get $x_1 = D^{-1} b = \left( \tfrac14, \tfrac23 \right)$ and $x_2 = \left( \tfrac14 - \tfrac14 \cdot \tfrac23, \ \tfrac23 - \tfrac13 \cdot \tfrac14 \right) = \left( \tfrac{1}{12}, \tfrac{7}{12} \right)$, approaching the exact solution $x^* = \left( \tfrac1{11}, \tfrac7{11} \right)$.

**Remark 3 (Diagonal dominance).** If $A$ is strictly diagonally dominant ($|a_{ii}| > \sum_{j \ne i} |a_{ij}|$), then $\|B\|_\infty < 1$ for the Jacobi matrix and the iteration converges.

<!-- page 4 -->
## 4. Principal component analysis (PCA)

**Definition 1 (Covariance matrix of centered data).** Let $x_1, \dots, x_N \in \mathbb{R}^d$ be observations with mean $0$ (center the data first by subtracting the mean) and let $X \in \mathbb{R}^{N \times d}$ have the rows $x_i^T$. The **covariance matrix** is $S = \frac1N X^T X = \frac1N \sum_i x_i x_i^T$ (many texts divide by $N - 1$; this only rescales $S$). It is symmetric and positive semidefinite.

**Theorem 4 (PCA via the SVD).** Let $X = U \Sigma V^T$ be an SVD of the centered data matrix. Then the columns $v_1, \dots, v_d$ of $V$ are orthonormal eigenvectors of $S$, the **principal directions**, and the variance of the data along $v_i$ is $\lambda_i = \sigma_i^2 / N$. The first principal direction $v_1$ maximizes the variance $\frac1N \|X v\|^2$ over unit vectors $v$. The fraction of the total variance explained by the first $k$ components is $\frac{\lambda_1 + \dots + \lambda_k}{\lambda_1 + \dots + \lambda_d}$ and $\lambda_1 + \dots + \lambda_d = \operatorname{tr} S$. Projecting the data onto $v_1, \dots, v_k$ gives the best rank-$k$ approximation $X_k$ of $X$ (Theorem 2).

**Proof.** $S = \frac1N V \Sigma^T \Sigma V^T$, so $S v_i = \frac{\sigma_i^2}{N} v_i$. For a unit vector $v = \sum c_i v_i$ the variance is $\frac1N \|X v\|^2 = \sum_i \lambda_i c_i^2 \le \lambda_1$ with equality for $v = v_1$. $\blacksquare$

**Example 4 (Two-dimensional data).** The four centered points $\pm (3, 3)$ and $\pm (1, -1)$ give $X^T X = 2 \begin{pmatrix} 9 & 9 \\ 9 & 9 \end{pmatrix} + 2 \begin{pmatrix} 1 & -1 \\ -1 & 1 \end{pmatrix} = \begin{pmatrix} 20 & 16 \\ 16 & 20 \end{pmatrix}$, so $S = \begin{pmatrix} 5 & 4 \\ 4 & 5 \end{pmatrix}$ with the eigenvalues $9$ and $1$. The first principal direction is $v_1 = \tfrac{1}{\sqrt2} (1, 1)$ with variance $9$, and it explains $\tfrac{9}{10} = 90\%$ of the total variance $\operatorname{tr} S = 10$.
