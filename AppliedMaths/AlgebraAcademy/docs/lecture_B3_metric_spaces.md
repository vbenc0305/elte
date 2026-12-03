# B3: Metric spaces, equivalent metrics and Cauchy sequences

<!-- page 1 -->
## 1. Metric spaces: definition and examples

**Definition 1 (Metric).** Let $X$ be a set. A map $d : X \times X \to \mathbb{R}$ is a **metric** (distance) on $X$ if for all $x, y, z \in X$:
- (M1) *Positive definiteness:* $d(x, y) \ge 0$, and $d(x, y) = 0$ if and only if $x = y$.
- (M2) *Symmetry:* $d(x, y) = d(y, x)$.
- (M3) *Triangle inequality:* $d(x, z) \le d(x, y) + d(y, z)$.

The pair $(X, d)$ is a **metric space**.

**Example 1 (Standard examples).** On $\mathbb{R}$, $d(x, y) = |x - y|$. On $\mathbb{R}^n$ the Euclidean metric $d_2(x, y) = \|x - y\|_2$, the **taxicab (Manhattan) metric** $d_1(x, y) = \|x - y\|_1 = \sum_i |x_i - y_i|$ and $d_\infty(x, y) = \|x - y\|_\infty$. In $\mathbb{R}^2$ the points $(0, 0)$ and $(3, 4)$ have $d_2 = 5$, $d_1 = 7$ and $d_\infty = 4$.

**Example 2 (Norm-induced metric).** Every normed space is a metric space with $d(x, y) = \|x - y\|$: (M1) and (M2) follow from (N1) and (N2) with $\lambda = -1$, and $\|x - z\| = \|(x - y) + (y - z)\| \le \|x - y\| + \|y - z\|$ gives (M3).

**Example 3 (Discrete metric).** On any set $X$ define $d(x, y) = 0$ if $x = y$ and $d(x, y) = 1$ otherwise. (M1) and (M2) are clear. For (M3): if $x = z$ the left side is $0$; if $x \ne z$, then $y$ differs from $x$ or from $z$, so the right side is at least $1$.

**Example 4 (Hamming distance).** On the set of binary words of length $n$, $d_H(x, y)$ is the number of positions in which $x$ and $y$ differ. For $x = 10110$ and $y = 11100$ we get $d_H = 2$. (M3) holds because a position in which $x$ and $z$ differ must differ in $x$ and $y$ or in $y$ and $z$.

**Example 5 (Not metrics).** On $\mathbb{R}$ the function $d(x, y) = (x - y)^2$ satisfies (M1) and (M2) but not (M3): $d(0, 2) = 4 > 2 = d(0, 1) + d(1, 2)$. The function $d(x, y) = |x^2 - y^2|$ satisfies (M2) and (M3) but not (M1): $d(1, -1) = 0$ although $1 \ne -1$. The function $d(x, y) = x - y$ is not symmetric.

<!-- page 2 -->
## 2. Constructing new metrics: powers of a metric

**Lemma 1 (Subadditivity of concave powers).** For $a, b \ge 0$ and $0 < \alpha \le 1$ we have $(a + b)^\alpha \le a^\alpha + b^\alpha$.

**Proof.** If $a + b = 0$ there is nothing to show. Otherwise put $s = \frac{a}{a + b}$ and $t = \frac{b}{a + b}$, so $s, t \in [0, 1]$ and $s + t = 1$. Since $0 \le s \le 1$ and $\alpha \le 1$ we have $s \le s^\alpha$, and similarly $t \le t^\alpha$. Hence $1 = s + t \le s^\alpha + t^\alpha = \frac{a^\alpha + b^\alpha}{(a + b)^\alpha}$. $\blacksquare$

**Theorem 1 (Powers of a metric).** If $d$ is a metric on $X$ and $0 < \alpha \le 1$, then $d^* = d^\alpha$ is a metric on $X$.

**Proof.** (M1) and (M2) are inherited from $d$, because $t \mapsto t^\alpha$ is strictly increasing with value $0$ only at $0$. (M3): by monotonicity and Lemma 1, $d(x, z)^\alpha \le (d(x, y) + d(y, z))^\alpha \le d(x, y)^\alpha + d(y, z)^\alpha$. $\blacksquare$

**Example 6 (2024 midterm, Problem 1a).** On $X = \mathbb{R}$ with $d(x, y) = |x - y|$, the function $d^*(x, y) = |x - y|^{1/3}$ is a metric by Theorem 1 with $\alpha = \tfrac13$. A direct proof of (M3) is: $|x - z|^{1/3} \le (|x - y| + |y - z|)^{1/3} \le |x - y|^{1/3} + |y - z|^{1/3}$, using that the cube root is increasing and Lemma 1.

**Theorem 2 (Bounded versions of a metric).** If $d$ is a metric, then so are $\min(d, 1)$ and $\dfrac{d}{1 + d}$.

**Proof.** Both are of the form $\varphi \circ d$ with $\varphi$ increasing, $\varphi(0) = 0$, $\varphi(t) > 0$ for $t > 0$ and $\varphi(a + b) \le \varphi(a) + \varphi(b)$. For $\varphi(t) = \frac{t}{1 + t}$: $\frac{a + b}{1 + a + b} = \frac{a}{1 + a + b} + \frac{b}{1 + a + b} \le \frac{a}{1 + a} + \frac{b}{1 + b}$. For $\varphi(t) = \min(t, 1)$ the claim is checked by cases. $\blacksquare$

<!-- page 3 -->
## 3. Equivalent metrics

**Definition 2 (Equivalent metrics).** Two metrics $d$ and $d^*$ on the same set $X$ are **equivalent** if there are constants $0 < m \le M$ with
$$m \, d(x, y) \le d^*(x, y) \le M \, d(x, y) \qquad \text{for all } x, y \in X.$$
(As for norms, this is an equivalence relation: $\tfrac{1}{M} d^* \le d \le \tfrac1m d^*$.)

**Theorem 3 (Equivalent norms give equivalent metrics).** If $\|\cdot\|_a$ and $\|\cdot\|_b$ are equivalent norms, then $d_a(x, y) = \|x - y\|_a$ and $d_b(x, y) = \|x - y\|_b$ are equivalent metrics. In particular $d_2 \le d_1 \le \sqrt n \, d_2$ and $d_\infty \le d_2 \le \sqrt n \, d_\infty$ on $\mathbb{R}^n$.

**Proof.** Apply the norm inequalities to the vector $x - y$. $\blacksquare$

**Theorem 4 (Powers are not equivalent).** On $\mathbb{R}$ the metrics $d(x, y) = |x - y|$ and $d^*(x, y) = |x - y|^{1/3}$ are **not** equivalent.

**Proof.** Suppose $m \, d \le d^* \le M \, d$ with constants $0 < m \le M$. For $x \ne y$ divide by $|x - y|^{1/3}$ to get $m \, |x - y|^{2/3} \le 1 \le M \, |x - y|^{2/3}$. Fix $x$ and let $y \to x$. Then $|x - y|^{2/3} \to 0$, so the right inequality $1 \le M |x - y|^{2/3}$ fails for $y$ close to $x$. This contradiction shows that no such $M$ exists. $\blacksquare$

**Remark 1 (How to decide).** Look at the quotient $q(x, y) = d^*(x, y) / d(x, y)$. The metrics are equivalent iff $q$ is bounded above and bounded away from $0$ on $\{x \ne y\}$. If $q$ is unbounded, send $y \to x$ or $|x - y| \to \infty$, whichever makes $q$ unbounded, and use that sequence in the proof.

**Example 7 (Other pairs on $\mathbb{R}$).** For $d^* = \frac{d}{1 + d}$ the quotient is $\frac{1}{1 + |x - y|}$, bounded by $1$ but tending to $0$ as $|x - y| \to \infty$, so no $m > 0$ exists: not equivalent. For $d^* = |x - y|^2$ (not a metric) the quotient $|x - y|$ is unbounded. For the discrete metric the quotient is $1 / |x - y|$, unbounded as $y \to x$: not equivalent to $|x - y|$ on $\mathbb{R}$. If one only compares pairs with $1 \le |x - y| \le 2$, the quotient $|x - y|^{\alpha - 1}$ for $\alpha = \tfrac13$ lies between $2^{-2/3}$ and $1$, so on such a set the two metrics are equivalent.

<!-- page 4 -->
## 4. Cauchy sequences and complete metric spaces

**Definition 3 (Cauchy sequence, completeness).** A sequence $(x_k)$ in a metric space $(X, d)$ is a **Cauchy sequence** if for every $\varepsilon > 0$ there is $N$ such that $d(x_k, x_l) < \varepsilon$ for all $k, l \ge N$. It **converges** to $x \in X$ if $d(x_k, x) \to 0$. The space $(X, d)$ is **complete** if every Cauchy sequence converges to a point of $X$.

**Theorem 5 (Convergent implies Cauchy).** Every convergent sequence is a Cauchy sequence.

**Proof.** If $x_k \to x$, choose $N$ with $d(x_k, x) < \varepsilon / 2$ for $k \ge N$. For $k, l \ge N$ the triangle inequality gives $d(x_k, x_l) \le d(x_k, x) + d(x, x_l) < \varepsilon$. $\blacksquare$

**Example 8 (Complete and non-complete spaces).** $\mathbb{R}$ with $|x - y|$ and $\mathbb{R}^n$ with any of the metrics $d_1, d_2, d_\infty$ are complete. The set $\mathbb{Q}$ of rational numbers with $|x - y|$ is **not** complete: the decimal approximations $1, 1.4, 1.41, 1.414, \dots$ of $\sqrt 2$ form a Cauchy sequence in $\mathbb{Q}$ with no limit in $\mathbb{Q}$. The open interval $X = \{x : 0 < x < 1\}$ with $|x - y|$ is not complete: $x_k = \frac1k$ is Cauchy but its limit $0$ is not in $X$.

**Example 9 (Discrete metric).** In a discrete metric space a sequence is Cauchy iff it is eventually constant (take $\varepsilon = 1$). Hence every discrete metric space is complete.

**Theorem 6 (Equivalent metrics have the same Cauchy sequences).** If $d$ and $d^*$ are equivalent metrics, then a sequence is Cauchy for $d$ iff it is Cauchy for $d^*$, and $(X, d)$ is complete iff $(X, d^*)$ is complete.

**Proof.** From $m \, d \le d^* \le M \, d$: if $d(x_k, x_l) < \varepsilon / M$ then $d^*(x_k, x_l) < \varepsilon$, and conversely if $d^*(x_k, x_l) < m \varepsilon$ then $d(x_k, x_l) < \varepsilon$. The same holds for convergence. $\blacksquare$

**Definition 4 (Banach and Hilbert spaces).** A normed space that is complete for the metric $d(x, y) = \|x - y\|$ is a **Banach space**. An inner product space that is complete for the metric induced by its norm is a **Hilbert space**. Every finite-dimensional normed space is a Banach space. The space $C[0, 1]$ with the maximum norm is a Banach space, but with the inner product $\langle f, g \rangle = \int_0^1 f g$ it is **not** a Hilbert space (it is not complete). Its completion is the space $L^2[0, 1]$.

**Theorem 7 (Banach fixed-point theorem).** Let $(X, d)$ be a complete metric space and $T : X \to X$ a contraction, i.e. $d(Tx, Ty) \le c \, d(x, y)$ with a constant $0 \le c < 1$. Then $T$ has exactly one fixed point $x^*$, and for every $x_0$ the iteration $x_{k+1} = T x_k$ converges to $x^*$ with $d(x_k, x^*) \le \frac{c^k}{1 - c} d(x_1, x_0)$.
