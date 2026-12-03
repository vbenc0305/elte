# Mock 2nd midterm 2 (same difficulty as the 2024 exam)

Time: 90 minutes, no notes. Each problem is worth 20% (100 points in total, 5 problems). Show all steps. Do this on paper, then check with `mock_midterm_2_solution.md`.

## Problem 1 (20 points): metric

On $\mathbb{R}$ let $d(x, y) = |x - y|$ and $d^*(x, y) = \dfrac{|x - y|}{1 + |x - y|}$.

(a) Show that $d^*$ is a metric on $\mathbb{R}$. (14 points)

(b) Show that $d^*$ and $d$ are **not** equivalent metrics. (6 points)

## Problem 2 (20 points): matrix norms

On $\mathbb{R}^{n \times n}$ let $\|A\|_{\max} = \max_{i,j} |a_{ij}|$ and $\|A\|_{\infty} = \max_i \sum_j |a_{ij}|$ (maximal absolute row sum).

(a) Show that $\|\cdot\|_{\infty}$ is a norm. (6 points)

(b) Show that $\|A\|_{\max} \le \|A\|_{\infty} \le n \|A\|_{\max}$ and that both constants are attained. (10 points)

(c) Write the equivalence in the symmetric form for $\|A\|_{\max}$ in terms of $\|A\|_{\infty}$. (4 points)

## Problem 3 (20 points): inner product given by a matrix

Let $A = \begin{pmatrix} 5 & 2 \\ 2 & 1 \end{pmatrix}$ and $\langle x, y \rangle_A = \langle Ax, y \rangle$ on $\mathbb{R}^2$.

(a) Show bilinearity and symmetry. (8 points)

(b) Show positive definiteness. (7 points)

(c) Compute $\langle x, y \rangle_A$ for $x = (1, 2)^T$ and $y = (3, -1)^T$, and $\|x\|_A$. (2 points)

(d) For which real $k$ is $\begin{pmatrix} 1 & k \\ k & 4 \end{pmatrix}$ positive definite, so that $\langle Cx, y \rangle$ is an inner product? (3 points)

## Problem 4 (20 points): SVD and pseudoinverse

Let $A = \begin{pmatrix} 1 & 2 \\ 2 & 4 \\ 2 & 4 \end{pmatrix}$.

(a) Compute the singular values and a full SVD $A = U \Sigma V^T$ ($U$ is $3 \times 3$, $V$ is $2 \times 2$). (12 points)

(b) Compute $A^{+}$. (5 points)

(c) Find the minimal norm least squares solution of $Ax = (3, 6, 6)^T$. (3 points)

## Problem 5 (20 points): theory

(a) Define equivalent norms and prove that equivalence of norms is an equivalence relation (reflexive, symmetric, transitive). (10 points)

(b) A test detects a disease with probability $0.9$ for sick people and gives a false positive for $5\%$ of healthy people. $1\%$ of the population is sick. Given a positive test, what is the probability of being sick? (10 points)
