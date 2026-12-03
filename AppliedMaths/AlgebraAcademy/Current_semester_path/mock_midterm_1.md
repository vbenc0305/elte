# Mock 2nd midterm 1 (same difficulty as the 2024 exam)

Time: 90 minutes, no notes. Each problem is worth 20% (100 points in total, 5 problems). Show all steps. Do this on paper, then check with `mock_midterm_1_solution.md`.

## Problem 1 (20 points): metric

On $\mathbb{R}$ let $d(x, y) = |x - y|$ and $d^*(x, y) = \sqrt{|x - y|}$.

(a) Show that $d^*$ is a metric on $\mathbb{R}$. (14 points)

(b) Show that $d^*$ and $d$ are **not** equivalent metrics. (6 points)

## Problem 2 (20 points): norms

On $\mathbb{R}^{n \times n}$ let $\|A\|_{\max} = \max_{i,j} |a_{ij}|$ and $\|A\|_{\Sigma} = \sum_{i,j} |a_{ij}|$.

(a) Show that $\|\cdot\|_{\Sigma}$ is a norm. (6 points)

(b) Show that $\|\cdot\|_{\Sigma}$ and $\|\cdot\|_{\max}$ are equivalent norms and find the best constants $m, M$ with $m \|A\|_{\max} \le \|A\|_{\Sigma} \le M \|A\|_{\max}$. (10 points)

(c) Write the equivalence in the symmetric form $m' \|A\|_{\Sigma} \le \|A\|_{\max} \le M' \|A\|_{\Sigma}$. (4 points)

## Problem 3 (20 points): inner product given by a matrix

For $A = \begin{pmatrix} 3 & 1 \\ 1 & 2 \end{pmatrix}$ define $\langle x, y \rangle_A = \langle Ax, y \rangle$ on $\mathbb{R}^2$.

(a) Show that $\langle \cdot, \cdot \rangle_A$ is bilinear. (5 points)

(b) Show that it is symmetric. (5 points)

(c) Show that it is positive definite, so it is an inner product. (10 points)

(d) Compute $\|(1, 1)^T\|_A$. Then show that for $B = \begin{pmatrix} 1 & 2 \\ 2 & 1 \end{pmatrix}$ the formula $\langle Bx, y \rangle$ is **not** an inner product. (bonus, 4 points; the problem is capped at 20)

## Problem 4 (20 points): SVD and pseudoinverse

Let $A = \begin{pmatrix} 3 & -6 \\ -1 & 2 \end{pmatrix}$.

(a) Find a singular value decomposition $A = U \Sigma V^T$. (12 points)

(b) Compute the pseudoinverse $A^{+}$. (5 points)

(c) Find the minimal norm least squares solution of $Ax = (6, -2)^T$. (3 points)

## Problem 5 (20 points): theory

(a) Define a σ-algebra and a probability space, with one example and one non-example of a σ-algebra on $\{1, 2, 3, 4\}$. (10 points)

(b) State the law of total probability and Bayes' theorem. A machine $M_1$ makes $60\%$ of the items with defect rate $2\%$, machine $M_2$ makes the other $40\%$ with defect rate $5\%$. An item is defective. What is the probability that it came from $M_1$? (10 points)
