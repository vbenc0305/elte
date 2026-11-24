# Lecture 1: Vector spaces and subspaces

<!-- page 1 -->
## 1. Vector spaces: motivation, definition, examples

**Remark 1 (Motivation).** The same rules of calculation appear in many places: arrows in the plane, columns of numbers, polynomials, functions and matrices can all be added and multiplied by numbers. Instead of proving the same facts again and again, we collect the common rules as axioms and study every structure that satisfies them at once.

**Definition 1 (Vector space).** Let $F$ be a field (for us $\mathbb{R}$ or $\mathbb{C}$). A **vector space** over $F$ is a set $V$ together with an addition $V \times V \to V$ and a scalar multiplication $F \times V \to V$ such that for all $u, v, w \in V$ and $a, b \in F$:
- $(u+v)+w = u+(v+w)$ and $u+v = v+u$,
- there is a zero vector $0 \in V$ with $v + 0 = v$, and every $v$ has an additive inverse $-v$ with $v + (-v) = 0$,
- $a(u+v) = au + av$ and $(a+b)v = av + bv$,
- $(ab)v = a(bv)$ and $1v = v$.

**Example 1.** $\mathbb{R}^n$ with componentwise addition and scalar multiplication is a vector space over $\mathbb{R}$. For $n = 2$ and $n = 3$ these are the plane and the space of geometric vectors.

**Example 2.** The set $\mathbb{R}[x]_{\le n}$ of all polynomials of degree at most $n$, the set $M_{k \times n}(\mathbb{R})$ of all $k \times n$ matrices, and the set of all functions $f : \mathbb{R} \to \mathbb{R}$ (with pointwise operations) are vector spaces over $\mathbb{R}$.

**Example 3.** The set $\{0\}$ with the only possible operations is a vector space, the **zero space**.

**Remark 2.** The set of polynomials of degree exactly $n$ is not a vector space: the sum $x^n + (-x^n + 1) = 1$ has degree $0$, so the addition is not an operation on this set. The set $\{(x, y) \in \mathbb{R}^2 : x \ge 0\}$ is not a vector space either, because it is not closed under multiplication by $-1$.

**Theorem 1.** In every vector space $0 \cdot v = 0$, $a \cdot 0 = 0$ and $(-1)v = -v$ for all $v \in V$ and $a \in F$.

**Proof.** We have $0 \cdot v = (0+0)v = 0 \cdot v + 0 \cdot v$. Adding the additive inverse of $0 \cdot v$ to both sides gives $0 = 0 \cdot v$. Similarly $a \cdot 0 = a(0+0) = a \cdot 0 + a \cdot 0$ gives $a \cdot 0 = 0$. Moreover $v + (-1)v = (1 + (-1))v = 0 \cdot v = 0$, hence $(-1)v = -v$. $\blacksquare$

<!-- page 2 -->
## 2. Subspaces

**Definition 2 (Subspace).** A subset $W \subseteq V$ is a **subspace** of $V$ if $W$ is itself a vector space over $F$ with the addition and scalar multiplication of $V$. We write $W \le V$.

**Theorem 2 (Subspace test).** A subset $W \subseteq V$ is a subspace if and only if $W \ne \emptyset$ (equivalently $0 \in W$), and $u + v \in W$ and $au \in W$ for all $u, v \in W$ and $a \in F$.

**Proof.** If $W$ is a subspace, then it is a vector space, so it is non-empty, and the operations of $V$ restricted to $W$ are operations on $W$, hence $W$ is closed under them. Conversely, let the three conditions hold. The operations are well defined on $W$, and all the axioms that are identities (associativity, commutativity, distributivity, $1v = v$) hold in $W$ because they hold in $V$. By closedness $0 = 0 \cdot u \in W$ for any $u \in W$, and $-u = (-1)u \in W$, so the zero vector and the additive inverses exist in $W$. $\blacksquare$

**Remark 3.** The two closure conditions can be merged into one: $W \ne \emptyset$ is a subspace if and only if $au + bv \in W$ for all $u, v \in W$ and $a, b \in F$.

**Example 4.** The set $W = \{(x, y, z) \in \mathbb{R}^3 : x + y + z = 0\}$ is a subspace of $\mathbb{R}^3$, because it contains $0$ and is closed under addition and scalar multiplication. Every subspace of $\mathbb{R}^3$ is $\{0\}$, a line through the origin, a plane through the origin, or $\mathbb{R}^3$.

**Example 5.** The set of solutions of a homogeneous system of linear equations $Ax = 0$ is a subspace of $\mathbb{R}^n$. The set of polynomials $\mathbb{R}[x]_{\le m}$ is a subspace of $\mathbb{R}[x]_{\le n}$ for $m \le n$.

**Remark 4.** The set $\{(x, y) \in \mathbb{R}^2 : x + y = 1\}$ is not a subspace, since it does not contain the zero vector. The set $\{(x, y) \in \mathbb{R}^2 : xy = 0\}$ contains $0$ and is closed under scalar multiplication, but it is not closed under addition: $(1, 0) + (0, 1) = (1, 1)$.

**Remark 5.** The intersection of two subspaces is always a subspace, and so is the Cartesian product $V_1 \times V_2$ of two vector spaces with componentwise operations. The union of two subspaces is in general not a subspace. These facts are discussed on Practice 1.

<!-- page 3 -->
## 3. Linear combinations

**Definition 3 (Linear combination).** A vector $v \in V$ is a **linear combination** of the vectors $v_1, \dots, v_k \in V$ if $v = a_1 v_1 + \dots + a_k v_k$ for some scalars $a_1, \dots, a_k \in F$. The scalars $a_1, \dots, a_k$ are called the coefficients of the linear combination.

**Remark 6.** The zero vector is always a linear combination of any vectors (take all coefficients equal to $0$). The empty system has only the zero vector as linear combination.

**Example 6.** Is $(3, 5)$ a linear combination of $(1, 1)$ and $(1, 2)$?

**Solution.** We need $a(1,1) + b(1,2) = (3,5)$, i.e. $a + b = 3$ and $a + 2b = 5$. Subtracting gives $b = 2$ and then $a = 1$. So $(3,5) = 1\cdot(1,1) + 2\cdot(1,2)$.

**Example 7.** Is $(1, 0, 0)$ a linear combination of $(1, 1, 0)$ and $(0, 1, 1)$?

**Solution.** We need $a(1,1,0) + b(0,1,1) = (a, a+b, b) = (1, 0, 0)$. The first coordinate gives $a = 1$, the third gives $b = 0$, but then the second coordinate is $a + b = 1 \ne 0$. The system has no solution, so $(1,0,0)$ is not a linear combination of the two vectors.

**Remark 7.** Deciding whether $v$ is a linear combination of $v_1, \dots, v_k$ means solving the linear system whose columns are $v_1, \dots, v_k$ and whose right-hand side is $v$.

<!-- page 4 -->
## 4. Vector spaces and subspaces spanned by a finite system of vectors

**Definition 4 (Span).** The **span** of the vectors $v_1, \dots, v_k \in V$ is the set of all their linear combinations,
$$\operatorname{span}(v_1, \dots, v_k) = \{a_1 v_1 + \dots + a_k v_k : a_1, \dots, a_k \in F\}.$$
We also say that $v_1, \dots, v_k$ generate this set, and that it is the subspace generated by the system.

**Theorem 3.** For any $v_1, \dots, v_k \in V$ the set $\operatorname{span}(v_1, \dots, v_k)$ is a subspace of $V$, and it is the smallest subspace of $V$ containing $v_1, \dots, v_k$.

**Proof.** The span contains $0$ (all coefficients $0$). The sum of $a_1 v_1 + \dots + a_k v_k$ and $b_1 v_1 + \dots + b_k v_k$ is $(a_1+b_1)v_1 + \dots + (a_k+b_k)v_k$, and $c(a_1 v_1 + \dots + a_k v_k) = (ca_1)v_1 + \dots + (ca_k)v_k$, so the span is closed under both operations and is a subspace by Theorem 2. Any subspace containing $v_1, \dots, v_k$ is closed under scalar multiplication and addition, hence contains all their linear combinations, that is, the whole span. $\blacksquare$

**Definition 5 (Generating system).** If $\operatorname{span}(v_1, \dots, v_k) = V$, then $v_1, \dots, v_k$ is a **generating system** of $V$, and $V$ is finitely generated.

**Example 8.** $\operatorname{span}((1,0,0), (0,1,0)) = \{(x, y, 0) : x, y \in \mathbb{R}\}$ is the $xy$-plane in $\mathbb{R}^3$. The vectors $(1,0), (0,1)$ generate $\mathbb{R}^2$, and $1, x, \dots, x^n$ generate $\mathbb{R}[x]_{\le n}$.

**Example 9.** $\operatorname{span}((1,2,3), (2,4,6))$ is the line $\{t(1,2,3) : t \in \mathbb{R}\}$, because $(2,4,6) = 2(1,2,3)$ adds nothing new.

**Remark 8.** Whether $v \in \operatorname{span}(v_1, \dots, v_k)$ is decided by the same linear system as in Remark 7. Adding a vector that is already a linear combination of the others does not change the span.
