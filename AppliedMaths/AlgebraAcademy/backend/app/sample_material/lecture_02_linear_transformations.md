<!-- Sample lecture for Algebra Academy (written for the demo; not an official course text). -->
# Lecture 2: Linear Transformations

<!-- page 1 -->
## 1. Linear transformations

**Definition 1 (Linear transformation).** Let $V, W$ be vector spaces over $F$. A map $T: V \to W$ is a **linear transformation** if $T(u + v) = T(u) + T(v)$ and $T(av) = aT(v)$ for all $u, v \in V$ and $a \in F$.

**Example 1.** For a matrix $A \in \mathbb{R}^{m \times n}$ the map $x \mapsto Ax$ is a linear transformation $\mathbb{R}^n \to \mathbb{R}^m$.

**Theorem 1.** If $T$ is linear, then $T(0) = 0$. A linear transformation is determined by its values on a basis.

## 2. Kernel and image

**Definition 2 (Kernel).** The **kernel** of a linear transformation $T: V \to W$ is $\ker T = \{v \in V : T(v) = 0\}$.

**Definition 3 (Image).** The **image** (or range) of $T$ is $\operatorname{im} T = \{T(v) : v \in V\}$.

**Theorem 2.** $\ker T$ is a subspace of $V$ and $\operatorname{im} T$ is a subspace of $W$. The map $T$ is injective if and only if $\ker T = \{0\}$.

<!-- page 2 -->
**Example 2.** Let $T(x, y, z) = (x + y, y + z)$. Find $\ker T$.

**Solution.** $T(x,y,z) = 0$ means $x + y = 0$ and $y + z = 0$, so $x = -y$ and $z = -y$. Hence $\ker T = \{ t(-1, 1, -1) : t \in \mathbb{R} \}$, a one-dimensional subspace.

## 3. Rank and nullity

**Definition 4 (Rank and nullity).** The **rank** of $T$ is $\operatorname{rank} T = \dim \operatorname{im} T$ and the **nullity** is $\operatorname{null} T = \dim \ker T$. The rank of a matrix is the rank of its linear transformation.

**Theorem 3 (Rank-nullity theorem).** For a linear transformation $T: V \to W$ with $V$ finite-dimensional, $\dim V = \operatorname{rank} T + \operatorname{null} T$.

**Example 3.** For $T$ from Example 2, $\operatorname{null} T = 1$ and $\dim \mathbb{R}^3 = 3$, so $\operatorname{rank} T = 2$.

## 4. Matrix of a linear transformation

**Definition 5 (Coordinates and matrix).** Let $B = (b_1, \dots, b_n)$ be a basis of $V$. The **coordinate vector** $[v]_B$ lists the scalars with $v = c_1 b_1 + \dots + c_n b_n$. The matrix of $T$ with respect to bases $B$ and $C$ has as columns the coordinate vectors $[T(b_j)]_C$.

<!-- page 3 -->
## 5. Change of basis

**Theorem 4 (Change of basis).** Let $P$ be the matrix whose columns are the vectors of a new basis $B'$ written in the old basis $B$. Then $[v]_B = P\,[v]_{B'}$, and the matrices of an operator are related by $A' = P^{-1} A P$.
