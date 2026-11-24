<!-- Sample lecture for Algebra Academy (written for the demo; not an official course text). -->
# Lecture 1: Vector Spaces

<!-- page 1 -->
## 1. Vector spaces

**Definition 1 (Vector space).** Let $F$ be a field (for us $\mathbb{R}$). A **vector space** over $F$ is a set $V$ with an addition $V \times V \to V$ and a scalar multiplication $F \times V \to V$ such that for all $u, v, w \in V$ and $a, b \in F$: addition is associative and commutative, there is a zero vector $0$ with $v + 0 = v$, every $v$ has an additive inverse $-v$, and $a(u+v) = au + av$, $(a+b)v = av + bv$, $(ab)v = a(bv)$, $1v = v$.

**Example 1.** $\mathbb{R}^n$ with componentwise addition and scalar multiplication is a vector space. The set of all polynomials of degree at most $n$ is also a vector space.

**Theorem 1.** In every vector space $0 \cdot v = 0$ and $(-1)v = -v$ for all $v \in V$.

**Proof.** We have $0 \cdot v = (0+0)v = 0 \cdot v + 0 \cdot v$. Adding the additive inverse of $0 \cdot v$ to both sides gives $0 = 0 \cdot v$. Moreover $v + (-1)v = (1 + (-1))v = 0 \cdot v = 0$, hence $(-1)v = -v$. $\blacksquare$

<!-- page 2 -->
## 2. Subspaces

**Definition 2 (Subspace).** A subset $W \subseteq V$ is a **subspace** of $V$ if $W$ is itself a vector space with the operations of $V$.

**Theorem 2 (Subspace test).** A subset $W \subseteq V$ is a subspace if and only if $0 \in W$, and $u + v \in W$ and $au \in W$ for all $u, v \in W$ and $a \in F$.

**Example 2.** The set $W = \{(x, y, z) \in \mathbb{R}^3 : x + y + z = 0\}$ is a subspace of $\mathbb{R}^3$, because it contains $0$ and is closed under addition and scalar multiplication.

**Remark 1.** The set $\{(x, y) \in \mathbb{R}^2 : x + y = 1\}$ is not a subspace, since it does not contain the zero vector.

## 3. Linear combinations and span

**Definition 3 (Linear combination).** A vector $v$ is a **linear combination** of $v_1, \dots, v_k$ if $v = a_1 v_1 + \dots + a_k v_k$ for some scalars $a_1, \dots, a_k$.

**Definition 4 (Span).** The **span** of $v_1, \dots, v_k$ is the set of all their linear combinations. It is the smallest subspace containing $v_1, \dots, v_k$.

<!-- page 3 -->
**Example 3.** Is $(3, 5)$ a linear combination of $(1, 1)$ and $(1, 2)$?

**Solution.** We need $a(1,1) + b(1,2) = (3,5)$, i.e. $a + b = 3$ and $a + 2b = 5$. Subtracting gives $b = 2$ and then $a = 1$. So $(3,5) = 1\cdot(1,1) + 2\cdot(1,2)$.

## 4. Linear independence

**Definition 5 (Linear independence).** Vectors $v_1, \dots, v_k$ are **linearly independent** if $a_1 v_1 + \dots + a_k v_k = 0$ implies $a_1 = \dots = a_k = 0$. Otherwise they are linearly dependent.

**Theorem 3.** Vectors $v_1, \dots, v_k$ with $k \ge 2$ are linearly dependent if and only if one of them is a linear combination of the others.

**Example 4.** The vectors $(1,2,3)$, $(2,4,6)$ are linearly dependent because $(2,4,6) = 2(1,2,3)$.

## 5. Basis and dimension

**Definition 6 (Basis).** A **basis** of $V$ is a linearly independent family of vectors that spans $V$.

**Theorem 4 (Dimension).** Any two bases of a finite-dimensional vector space have the same number of elements. This number is the **dimension** of $V$, written $\dim V$.

**Example 5.** The standard basis $e_1, \dots, e_n$ shows $\dim \mathbb{R}^n = n$.
