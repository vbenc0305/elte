# Mock 2nd midterm 1: solution and grading checklist

All numbers below were verified with SymPy.

## Problem 1

(a) Metric $d^*(x, y) = |x - y|^{1/2}$.
- M1 (3 pts): $d^* \ge 0$ and $d^*(x, y) = 0 \iff |x - y| = 0 \iff x = y$.
- M2 (3 pts): $|x - y| = |y - x|$.
- M3 (8 pts): for $a, b \ge 0$ we have $\sqrt{a + b} \le \sqrt{a} + \sqrt{b}$ since squaring gives $a + b \le a + b + 2\sqrt{ab}$. With $a = |x - y|$, $b = |y - z|$ and $|x - z| \le a + b$ and monotonicity of $\sqrt{\cdot}$: $d^*(x, z) \le \sqrt{a + b} \le d^*(x, y) + d^*(y, z)$.

(b) (6 pts) Take $x = 0$, $y = \delta^2$. Then $d^* = \delta$ and $d = \delta^2$, so $d^*/d = 1/\delta \to \infty$ as $\delta \to 0$. No $M$ with $d^* \le M d$ exists.

## Problem 2

(a) (6 pts) N1: $\|A\|_{\Sigma} \ge 0$ and it is $0$ only if every $|a_{ij}| = 0$. N2: $\sum |\lambda a_{ij}| = |\lambda| \sum |a_{ij}|$. N3: entry-wise triangle inequality $|a_{ij} + b_{ij}| \le |a_{ij}| + |b_{ij}|$ and summing.

(b) (10 pts) The largest entry is one of the terms: $\|A\|_{\max} \le \|A\|_{\Sigma}$ (equality for $E_{11}$). The sum has $n^2$ terms each at most $\|A\|_{\max}$: $\|A\|_{\Sigma} \le n^2 \|A\|_{\max}$ (equality for the all-ones matrix). Best constants: $m = 1$ and $M = n^2$. Grading: 4 pts per inequality, 2 pts for showing the constants are attained.

(c) (4 pts) $\frac{1}{n^2} \|A\|_{\Sigma} \le \|A\|_{\max} \le 1 \cdot \|A\|_{\Sigma}$, so $m' = 1/n^2$, $M' = 1$.

## Problem 3

(a) (5 pts) $\langle A(\alpha x + \beta x'), y \rangle = \alpha \langle Ax, y \rangle + \beta \langle Ax', y \rangle$ by linearity of $A$ and of the standard inner product in the first slot; linearity in $y$ is immediate.

(b) (5 pts) $A = A^T$, so $\langle Ax, y \rangle = \langle x, A^T y \rangle = \langle x, Ay \rangle = \langle Ay, x \rangle$.

(c) (10 pts) $x^T A x = 3x_1^2 + 2x_1 x_2 + 2x_2^2 = 2 x_1^2 + (x_1 + x_2)^2 + x_2^2$ which is $0$ only for $x = 0$. Alternative: $a_{11} = 3 > 0$ and $\det A = 5 > 0$. Grading: 5 pts for a correct method, 5 pts for a clean conclusion including $x \ne 0 \Rightarrow x^T A x > 0$ and $x = 0 \Rightarrow 0$.

(d) $x^T A x$ for $x = (1, 1)^T$ equals $3 + 2 + 2 = 7$, so $\|x\|_A = \sqrt{7}$. For $B$ the vector $x = (1, -1)^T$ gives $x^T B x = 1 - 4 + 1 = -2 < 0$, so positive definiteness fails (eigenvalues $3$ and $-1$).

## Problem 4

(a) (12 pts) $A = a b^T$ with $a = (3, -1)^T$, $b = (1, -2)^T$. $A^T A = \begin{pmatrix} 10 & -20 \\ -20 & 40 \end{pmatrix}$ with eigenvalues $50$ and $0$. So $\sigma_1 = \sqrt{50} = 5\sqrt{2}$ (4 pts). $v_1 = \frac{1}{\sqrt{5}} (1, -2)^T$, $v_2 = \frac{1}{\sqrt{5}} (2, 1)^T$ (3 pts). $u_1 = A v_1 / \sigma_1 = \frac{1}{\sqrt{10}} (3, -1)^T$ and $u_2 = \frac{1}{\sqrt{10}} (1, 3)^T$ (3 pts). $\Sigma = \begin{pmatrix} 5\sqrt{2} & 0 \\ 0 & 0 \end{pmatrix}$ (2 pts). Signs of paired vectors are free.

(b) (5 pts) $A^{+} = V \Sigma^{+} U^T = \frac{1}{\sigma_1} v_1 u_1^T = \frac{1}{50} \begin{pmatrix} 3 & -1 \\ -6 & 2 \end{pmatrix}$. Check $A A^{+} A = A$.

(c) (3 pts) $x = A^{+} (6, -2)^T = \frac{1}{50} (20, -40)^T = (\frac25, -\frac45)^T$. Check: $b^T x = \frac25 + \frac85 = 2$ and $Ax = a \cdot 2 = (6, -2)^T$.

## Problem 5

(a) (10 pts) σ-algebra axioms (S1) $\Omega \in \mathcal{F}$, (S2) closed under complement, (S3) closed under countable union (4 pts). Probability measure: $P(\Omega) = 1$ and countable additivity for disjoint events (3 pts). Example $\{\emptyset, \{1,2\}, \{3,4\}, \Omega\}$, non-example $\{\emptyset, \{1\}, \Omega\}$ because $\{2,3,4\}$ is missing (3 pts).

(b) (10 pts) Total probability for a partition $B_i$: $P(A) = \sum_i P(A \mid B_i) P(B_i)$; Bayes: $P(B_j \mid A) = P(A \mid B_j) P(B_j) / P(A)$ (4 pts). $P(D) = 0.6 \cdot 0.02 + 0.4 \cdot 0.05 = 0.032$ (3 pts). $P(M_1 \mid D) = 0.012 / 0.032 = \frac38$ (3 pts).

## Self-scoring

Count your points. Below 70: redo the chapters of the lost problems before mock 2. At least 80 in two consecutive mocks means you are ready.
