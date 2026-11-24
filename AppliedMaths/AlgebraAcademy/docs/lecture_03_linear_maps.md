# Lecture 3: Linear maps, kernel and image, rank-nullity theorem

<!-- page 1 -->
## 1. Linear maps between vector spaces

**Definition 1 (Linear map).** Let $V$ and $W$ be vector spaces over the same field $F$. A function $f : V \to W$ is a **linear map** (linear transformation, homomorphism) if for all $u, v \in V$ and $a \in F$:
- $f(u + v) = f(u) + f(v)$ (additivity),
- $f(au) = a f(u)$ (homogeneity).

Equivalently, $f(au + bv) = a f(u) + b f(v)$ for all $u, v \in V$ and $a, b \in F$. The set of all linear maps $V \to W$ is denoted by $\operatorname{Hom}(V, W)$.

**Theorem 1.** If $f : V \to W$ is linear, then $f(0) = 0$, $f(-v) = -f(v)$, and $f(a_1 v_1 + \dots + a_k v_k) = a_1 f(v_1) + \dots + a_k f(v_k)$ for all $v_i \in V$ and $a_i \in F$.

**Proof.** We have $f(0) = f(0 \cdot 0) = 0 \cdot f(0) = 0$, and $f(-v) = f((-1)v) = (-1) f(v) = -f(v)$. The last identity follows from additivity and homogeneity by induction on $k$. $\blacksquare$

**Example 1.** For a matrix $A \in M_{k \times n}(\mathbb{R})$ the map $f : \mathbb{R}^n \to \mathbb{R}^k$, $f(x) = Ax$, is linear. The zero map $v \mapsto 0$ and the identity map $\operatorname{id}_V : v \mapsto v$ are linear.

**Example 2.** Differentiation $D : \mathbb{R}[x]_{\le n} \to \mathbb{R}[x]_{\le n-1}$, $D(p) = p'$, is linear. The projection $(x, y, z) \mapsto (x, y)$ of $\mathbb{R}^3$ onto $\mathbb{R}^2$ is linear.

**Remark 1.** The map $f : \mathbb{R} \to \mathbb{R}$, $f(x) = x + 1$, is not linear because $f(0) = 1 \ne 0$. The map $g(x) = x^2$ is not linear either, since $g(1 + 1) = 4 \ne g(1) + g(1) = 2$.

**Theorem 2 (A linear map is determined by a basis).** Let $b_1, \dots, b_n$ be a basis of $V$ and let $w_1, \dots, w_n \in W$ be arbitrary vectors. Then there is exactly one linear map $f : V \to W$ with $f(b_i) = w_i$ for all $i = 1, \dots, n$.

**Proof.** (Uniqueness) Every $v \in V$ can be written as $v = c_1 b_1 + \dots + c_n b_n$, and by Theorem 1 necessarily $f(v) = c_1 w_1 + \dots + c_n w_n$. (Existence) Since the coefficients $c_i$ are unique, $f(v) = c_1 w_1 + \dots + c_n w_n$ is a well-defined function. It is additive and homogeneous because the coefficients of $u + v$ are the sums of the coefficients of $u$ and $v$, and the coefficients of $av$ are $a c_i$. Clearly $f(b_i) = w_i$. $\blacksquare$

<!-- page 2 -->
## 2. Null space (kernel) and image space (range)

**Definition 2 (Kernel).** The **kernel** (null space) of a linear map $f : V \to W$ is the set
$$\ker f = \{v \in V : f(v) = 0\}.$$

**Definition 3 (Image).** The **image** (range, image space) of $f : V \to W$ is the set
$$\operatorname{Im} f = f(V) = \{f(v) : v \in V\}.$$

**Theorem 3.** For a linear map $f : V \to W$, the kernel $\ker f$ is a subspace of $V$ and the image $\operatorname{Im} f$ is a subspace of $W$.

**Proof.** Since $f(0) = 0$, we have $0 \in \ker f$ and $0 \in \operatorname{Im} f$. If $u, v \in \ker f$ and $a, b \in F$, then $f(au + bv) = a f(u) + b f(v) = 0$, so $au + bv \in \ker f$. If $w_1 = f(u)$ and $w_2 = f(v)$ are in the image, then $a w_1 + b w_2 = f(au + bv) \in \operatorname{Im} f$. By the subspace test both sets are subspaces. $\blacksquare$

**Example 3.** For $f(x) = Ax$ with $A \in M_{k \times n}(\mathbb{R})$, the kernel $\ker f$ is the set of solutions of the homogeneous system $Ax = 0$. The image $\operatorname{Im} f$ is the span of the columns of $A$, because $Ax = x_1 a_1 + \dots + x_n a_n$ where $a_1, \dots, a_n$ are the columns.

**Example 4.** Let $f : \mathbb{R}^3 \to \mathbb{R}^2$, $f(x, y, z) = (x + y, y + z)$. Then $f(x, y, z) = 0$ if and only if $x = -y$ and $z = -y$, so $\ker f = \{t(1, -1, 1) : t \in \mathbb{R}\}$ is a line. The image is spanned by $f(e_1) = (1, 0)$, $f(e_2) = (1, 1)$, $f(e_3) = (0, 1)$, hence $\operatorname{Im} f = \mathbb{R}^2$.

**Example 5.** For the differentiation $D : \mathbb{R}[x]_{\le n} \to \mathbb{R}[x]_{\le n}$ we have $\ker D = \{\text{constant polynomials}\}$ and $\operatorname{Im} D = \mathbb{R}[x]_{\le n-1}$.

**Theorem 4 (Spanning set of the image).** If $v_1, \dots, v_n$ span $V$, then $f(v_1), \dots, f(v_n)$ span $\operatorname{Im} f$. In particular, the images of a basis of $V$ generate $\operatorname{Im} f$.

**Proof.** Each $v \in V$ is of the form $v = \sum c_i v_i$, so $f(v) = \sum c_i f(v_i)$ lies in the span of the $f(v_i)$. Conversely every linear combination of the $f(v_i)$ is $f(\sum c_i v_i) \in \operatorname{Im} f$. $\blacksquare$

<!-- page 3 -->
## 3. Rank and nullity, the rank-nullity theorem

**Definition 4 (Rank and nullity).** Let $f : V \to W$ be a linear map with $V$ finite-dimensional. The **rank** of $f$ is $\operatorname{rank} f = \dim \operatorname{Im} f$, and the **nullity** of $f$ is $\operatorname{null} f = \dim \ker f$.

**Remark 2.** For the map $x \mapsto Ax$ the rank equals the maximal number of linearly independent columns of $A$, and the nullity is the dimension of the solution space of $Ax = 0$.

**Theorem 5 (Rank-nullity theorem).** Let $V$ be a finite-dimensional vector space and $f : V \to W$ a linear map. Then
$$\dim V = \dim \ker f + \dim \operatorname{Im} f = \operatorname{null} f + \operatorname{rank} f.$$

**Proof.** Let $v_1, \dots, v_k$ be a basis of $\ker f$ and extend it to a basis $v_1, \dots, v_k, v_{k+1}, \dots, v_n$ of $V$. We show that $f(v_{k+1}), \dots, f(v_n)$ is a basis of $\operatorname{Im} f$; then $\dim \operatorname{Im} f = n - k$ and the formula follows. By Theorem 4 the vectors $f(v_1), \dots, f(v_n)$ span $\operatorname{Im} f$, and $f(v_1) = \dots = f(v_k) = 0$, so $f(v_{k+1}), \dots, f(v_n)$ span $\operatorname{Im} f$. For independence suppose $c_{k+1} f(v_{k+1}) + \dots + c_n f(v_n) = 0$. Then $f(c_{k+1} v_{k+1} + \dots + c_n v_n) = 0$, so this vector is in $\ker f$ and equals $d_1 v_1 + \dots + d_k v_k$ for some scalars $d_i$. Hence $-d_1 v_1 - \dots - d_k v_k + c_{k+1} v_{k+1} + \dots + c_n v_n = 0$, and since $v_1, \dots, v_n$ is a basis all coefficients are zero, in particular $c_{k+1} = \dots = c_n = 0$. $\blacksquare$

**Example 6.** For $f(x, y, z) = (x + y, y + z)$ from Example 4 we have $\dim \ker f = 1$ and $\dim \operatorname{Im} f = 2$, and indeed $1 + 2 = 3 = \dim \mathbb{R}^3$.

**Example 7.** Let $f : \mathbb{R}^4 \to \mathbb{R}^3$ be given by the matrix $A$ whose rows are $(1, 2, 0, 1)$, $(0, 1, 1, 0)$, $(1, 3, 1, 1)$. The third row is the sum of the first two, so the rank is $2$. By the rank-nullity theorem $\dim \ker f = 4 - 2 = 2$, without solving the system $Ax = 0$.

**Corollary 1.** Let $f : V \to W$ be linear with $V$ finite-dimensional. Then $\operatorname{rank} f \le \dim V$ and $\operatorname{rank} f \le \dim W$. If $\dim V > \dim W$, then $\ker f \ne \{0\}$.

**Proof.** The first inequality follows from the theorem, the second from $\operatorname{Im} f \le W$ and the dimension of a subspace. If $\dim V > \dim W$, then $\dim \ker f = \dim V - \operatorname{rank} f \ge \dim V - \dim W > 0$. $\blacksquare$

<!-- page 4 -->
## 4. Characterization of the image using kernel vectors

**Theorem 6 (Injectivity and the kernel).** A linear map $f : V \to W$ is injective if and only if $\ker f = \{0\}$.

**Proof.** If $f$ is injective and $f(v) = 0 = f(0)$, then $v = 0$. Conversely, let $\ker f = \{0\}$ and $f(u) = f(v)$. Then $f(u - v) = 0$, so $u - v \in \ker f = \{0\}$ and $u = v$. $\blacksquare$

**Theorem 7 (Preimages are translates of the kernel).** Let $f : V \to W$ be linear and $w \in \operatorname{Im} f$. If $f(v_0) = w$, then the set of all solutions of $f(v) = w$ is
$$f^{-1}(w) = v_0 + \ker f = \{v_0 + k : k \in \ker f\}.$$

**Proof.** If $k \in \ker f$, then $f(v_0 + k) = f(v_0) + f(k) = w$. Conversely, if $f(v) = w$, then $f(v - v_0) = 0$, so $v - v_0 \in \ker f$ and $v = v_0 + (v - v_0)$. $\blacksquare$

**Remark 3.** For $f(x) = Ax$ this is the familiar statement that the general solution of $Ax = b$ is one particular solution plus the general solution of the homogeneous system $Ax = 0$.

**Theorem 8 (The image described by a basis of a complement of the kernel).** Let $v_1, \dots, v_k$ be a basis of $\ker f$ and let $v_1, \dots, v_k, v_{k+1}, \dots, v_n$ be a basis of $V$. Then $f(v_{k+1}), \dots, f(v_n)$ is a basis of $\operatorname{Im} f$. Moreover, the images of vectors $u_1, \dots, u_m \in V$ are linearly independent if and only if no non-trivial linear combination of $u_1, \dots, u_m$ lies in $\ker f$.

**Proof.** The first statement was proved in the rank-nullity theorem. For the second, $\sum c_i f(u_i) = 0$ is equivalent to $f(\sum c_i u_i) = 0$, that is, to $\sum c_i u_i \in \ker f$. So the images are dependent exactly when some non-trivial combination $\sum c_i u_i$ with not all $c_i$ zero belongs to $\ker f$. $\blacksquare$

**Example 8.** For $f(x, y, z) = (x + y, y + z)$ we have $\ker f = \operatorname{span}((1, -1, 1))$. Extend $(1, -1, 1)$ to the basis $(1, -1, 1), (0, 1, 0), (0, 0, 1)$ of $\mathbb{R}^3$. Then $f(0, 1, 0) = (1, 1)$ and $f(0, 0, 1) = (0, 1)$ form a basis of $\operatorname{Im} f = \mathbb{R}^2$.

**Corollary 2.** Let $f : V \to W$ be linear with $V$ and $W$ finite-dimensional. Then $f$ is injective if and only if $\operatorname{rank} f = \dim V$, and $f$ is surjective if and only if $\operatorname{rank} f = \dim W$.

**Proof.** By Theorem 6 and the rank-nullity theorem, $f$ is injective if and only if $\dim \ker f = 0$, that is, $\operatorname{rank} f = \dim V$. By Theorem 5 in Lecture 2 a subspace of $W$ equals $W$ if and only if its dimension is $\dim W$, so $f$ is surjective if and only if $\operatorname{rank} f = \dim W$. $\blacksquare$

<!-- page 5 -->
## 5. Invertible linear maps

**Definition 5 (Invertible linear map, isomorphism).** A linear map $f : V \to W$ is **invertible** if there is a map $g : W \to V$ with $g \circ f = \operatorname{id}_V$ and $f \circ g = \operatorname{id}_W$. Such a $g$ is the **inverse** $f^{-1}$. An invertible linear map is also called an **isomorphism**, and $V$ and $W$ are **isomorphic**, $V \cong W$, if there is an isomorphism between them.

**Theorem 9.** A linear map $f : V \to W$ is invertible if and only if it is bijective, and in this case the inverse $f^{-1}$ is also linear.

**Proof.** An invertible map is bijective. Conversely, if $f$ is bijective, the inverse function $g = f^{-1}$ exists. For $w_1, w_2 \in W$ write $w_i = f(v_i)$. Then $f(a v_1 + b v_2) = a w_1 + b w_2$, hence $g(a w_1 + b w_2) = a v_1 + b v_2 = a g(w_1) + b g(w_2)$, so $g$ is linear. $\blacksquare$

**Theorem 10 (Characterizations of invertibility).** Let $f : V \to W$ be a linear map between finite-dimensional spaces. The following are equivalent:

(i) $f$ is invertible.

(ii) $\ker f = \{0\}$ and $\operatorname{Im} f = W$.

(iii) $f$ maps a basis of $V$ to a basis of $W$.

If moreover $\dim V = \dim W$, these are also equivalent to $\ker f = \{0\}$ alone, and to $\operatorname{Im} f = W$ alone.

**Proof.** (i)$\Leftrightarrow$(ii) follows from Theorem 6 and Theorem 9. (ii)$\Rightarrow$(iii): if $b_1, \dots, b_n$ is a basis of $V$, then $f(b_i)$ span $\operatorname{Im} f = W$ by Theorem 4, and they are independent by Theorem 8 since $\ker f = \{0\}$. (iii)$\Rightarrow$(ii): if $f(b_i)$ is a basis of $W$ then $\operatorname{Im} f = W$, and $f(\sum c_i b_i) = 0$ gives $\sum c_i f(b_i) = 0$, so all $c_i = 0$ and $\ker f = \{0\}$. If $\dim V = \dim W$, then by the rank-nullity theorem $\dim \ker f = 0$ is equivalent to $\operatorname{rank} f = \dim W$, that is, to $\operatorname{Im} f = W$. $\blacksquare$

**Theorem 11 (Classification of finite-dimensional spaces).** Two finite-dimensional vector spaces $V$ and $W$ over $F$ are isomorphic if and only if $\dim V = \dim W$. In particular every $n$-dimensional space over $F$ is isomorphic to $F^n$.

**Proof.** An isomorphism maps a basis of $V$ to a basis of $W$ by Theorem 10, so the dimensions agree. Conversely, if $b_1, \dots, b_n$ and $c_1, \dots, c_n$ are bases of $V$ and $W$, the linear map $f$ with $f(b_i) = c_i$ from Theorem 2 maps a basis to a basis, so it is an isomorphism. $\blacksquare$

**Example 9.** The map $f : \mathbb{R}^2 \to \mathbb{R}^2$, $f(x, y) = (x + y, x - y)$ has $\ker f = \{0\}$ (from $x + y = 0$ and $x - y = 0$ we get $x = y = 0$), so it is invertible because $\dim \mathbb{R}^2 = \dim \mathbb{R}^2$. Its inverse is $f^{-1}(s, t) = \left(\frac{s + t}{2}, \frac{s - t}{2}\right)$.

**Example 10.** The map $\mathbb{R}[x]_{\le n} \to \mathbb{R}^{n+1}$, $a_0 + a_1 x + \dots + a_n x^n \mapsto (a_0, \dots, a_n)$, is an isomorphism. The differentiation $D : \mathbb{R}[x]_{\le n} \to \mathbb{R}[x]_{\le n}$ is not invertible, since $\ker D \ne \{0\}$.

**Remark 4.** The composition of linear maps is linear, and the composition of invertible maps is invertible with $(g \circ f)^{-1} = f^{-1} \circ g^{-1}$. A linear map between spaces of different dimensions is never invertible.
