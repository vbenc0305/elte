# Mock 2nd midterm 2: solution and grading checklist

All numbers below were verified with SymPy.

## Problem 1

(a) Metric $d^* = d / (1 + d)$.
- M1 (3 pts): $d^* \ge 0$ and $d^* = 0 \iff |x - y| = 0$.
- M2 (3 pts): symmetric since $|x - y| = |y - x|$.
- M3 (8 pts): $t \mapsto t / (1 + t)$ is increasing, so with $a = |x - y|$, $b = |y - z|$ and $|x - z| \le a + b$: $d^*(x, z) \le \frac{a + b}{1 + a + b} = \frac{a}{1 + a + b} + \frac{b}{1 + a + b} \le \frac{a}{1 + a} + \frac{b}{1 + b} = d^*(x, y) + d^*(y, z)$.

(b) (6 pts) The inequality $d^* \le d$ holds, but there is no $m > 0$ with $m d \le d^*$: for $x = 0$, $y = t$ we get $d^* / d = 1 / (1 + t) \to 0$ as $t \to \infty$.

## Problem 2

(a) (6 pts) N1: non-negative, and zero only if every row sum of absolute values is zero, so $A = 0$. N2: $\max_i \sum_j |\lambda a_{ij}| = |\lambda| \|A\|_{\infty}$. N3: $\sum_j |a_{ij} + b_{ij}| \le \sum_j |a_{ij}| + \sum_j |b_{ij}| \le \|A\|_{\infty} + \|B\|_{\infty}$ for every $i$, then take the maximum over $i$.

(b) (10 pts) The largest entry lies in some row, so its absolute value is at most that row sum: $\|A\|_{\max} \le \|A\|_{\infty}$ (equality for $E_{11}$). Each row sum has $n$ terms, each at most $\|A\|_{\max}$: $\|A\|_{\infty} \le n \|A\|_{\max}$ (equality for the all-ones matrix). 4 pts per inequality, 2 pts for attainment.

(c) (4 pts) $\frac{1}{n} \|A\|_{\infty} \le \|A\|_{\max} \le 1 \cdot \|A\|_{\infty}$.

## Problem 3

(a) (8 pts) Bilinearity (4 pts) from linearity of $x \mapsto Ax$ and bilinearity of the standard inner product. Symmetry (4 pts): $A = A^T$, so $\langle Ax, y \rangle = \langle x, Ay \rangle = \langle Ay, x \rangle$.

(b) (7 pts) $x^T A x = 5x_1^2 + 4x_1 x_2 + x_2^2 = (2x_1 + x_2)^2 + x_1^2$. It is zero only if $x_1 = 0$ and $2x_1 + x_2 = 0$, so $x = 0$. Alternative: $a_{11} = 5 > 0$ and $\det A = 5 - 4 = 1 > 0$ (eigenvalues $3 \pm 2\sqrt{2}$, both positive).

(c) (2 pts) $Ax = (9, 4)^T$, so $\langle x, y \rangle_A = 27 - 4 = 23$. Also $x^T A x = 17$ and $\|x\|_A = \sqrt{17}$.

(d) (3 pts) $C$ is symmetric. It is positive definite iff $1 > 0$ and $\det C = 4 - k^2 > 0$, that is $|k| < 2$.

## Problem 4

(a) (12 pts) $A = a b^T$ with $a = (1, 2, 2)^T$, $b = (1, 2)^T$. $A^T A = \begin{pmatrix} 9 & 18 \\ 18 & 36 \end{pmatrix}$ has eigenvalues $45$ and $0$, so $\sigma_1 = 3\sqrt{5}$ (4 pts). $v_1 = \frac{1}{\sqrt{5}} (1, 2)^T$, $v_2 = \frac{1}{\sqrt{5}} (2, -1)^T$ (2 pts). $u_1 = A v_1 / \sigma_1 = \frac13 (1, 2, 2)^T$ (2 pts). Complete $u_1$ to an orthonormal basis of $\mathbb{R}^3$, for example $u_2 = \frac{1}{\sqrt{2}} (0, 1, -1)^T$ and $u_3 = \frac{1}{3\sqrt{2}} (-4, 1, 1)^T$ (3 pts). $\Sigma = \begin{pmatrix} 3\sqrt{5} & 0 \\ 0 & 0 \\ 0 & 0 \end{pmatrix}$ (1 pt). The choice of $u_2, u_3$ is free.

(b) (5 pts) $A^{+} = \frac{1}{\sigma_1} v_1 u_1^T = \frac{1}{45} \begin{pmatrix} 1 & 2 & 2 \\ 2 & 4 & 4 \end{pmatrix} = \frac{1}{45} A^T$.

(c) (3 pts) $x = A^{+} (3, 6, 6)^T = \frac{1}{45} (27, 54)^T = (\frac35, \frac65)^T$. Check: $b^T x = 3$ and $Ax = 3 a = (3, 6, 6)^T$.

## Problem 5

(a) (10 pts) Definition (3 pts): $\|\cdot\|_a \sim \|\cdot\|_b$ if $m \|x\|_a \le \|x\|_b \le M \|x\|_a$ for some $0 < m \le M$ and all $x$. Reflexive with $m = M = 1$ (2 pts). Symmetric: dividing gives $\frac{1}{M} \|x\|_b \le \|x\|_a \le \frac{1}{m} \|x\|_b$ (2 pts). Transitive: from $m_1 \|x\|_a \le \|x\|_b \le M_1 \|x\|_a$ and $m_2 \|x\|_b \le \|x\|_c \le M_2 \|x\|_b$ get $m_1 m_2 \|x\|_a \le \|x\|_c \le M_1 M_2 \|x\|_a$ (3 pts).

(b) (10 pts) Partition: sick $S$, healthy $H$ (2 pts). $P(+) = 0.9 \cdot 0.01 + 0.05 \cdot 0.99 = 0.009 + 0.0495 = 0.0585$ (4 pts). $P(S \mid +) = 0.009 / 0.0585 = \frac{2}{13} \approx 0.154$ (4 pts).

## Self-scoring

Below 70: redo the chapters of the lost problems. At least 80 in two consecutive mocks means you are ready.
