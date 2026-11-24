<!-- Sample lecture for Algebra Academy (written for the demo; not an official course text). -->
# Lecture 2: Linear Dependence, Basis, and Dimension

<!-- page 1 -->
## 1. Linear dependence and independence

**Definition 1 (Linear dependence).** Vectors $v_1, \dots, v_k \in V$ are **linearly dependent** if there exist scalars $a_1, \dots, a_k \in F$, not all zero, such that $a_1 v_1 + \dots + a_k v_k = 0$.

**Definition 2 (Linear independence).** Vectors $v_1, \dots, v_k \in V$ are **linearly independent** if $a_1 v_1 + \dots + a_k v_k = 0$ implies $a_1 = a_2 = \dots = a_k = 0$.

**Remark 1.** A single non-zero vector $v$ is always linearly independent, since $av = 0$ and $v \neq 0$ forces $a = 0$. The empty family is linearly independent by convention.

**Theorem 1 (Dependence via combinations).** A family $v_1, \dots, v_k$ with $k \geq 2$ is linearly dependent if and only if at least one of the vectors is a linear combination of the others.

**Proof.** ($\Rightarrow$) If the family is dependent there is a non-trivial relation $\sum a_i v_i = 0$. Let $j$ be an index with $a_j \neq 0$. Dividing by $-a_j$ gives $v_j = \sum_{i \neq j} \frac{a_i}{a_j} v_i$. ($\Leftarrow$) If $v_j = \sum_{i \neq j} c_i v_i$ then $v_j - \sum_{i \neq j} c_i v_i = 0$ is a non-trivial relation. $\blacksquare$

**Example 1.** Are $(1, 2, 1)$, $(0, 1, 1)$, $(1, 3, 2)$ linearly dependent?

**Solution.** We test $a(1,2,1) + b(0,1,1) + c(1,3,2) = 0$, giving the system $a + c = 0$, $2a + b + 3c = 0$, $a + b + 2c = 0$. From the first equation $c = -a$. Substituting into the third: $a + b - 2a = 0 \Rightarrow b = a$. The second then gives $2a + a - 3a = 0$ ✓. So any $a \neq 0$ (e.g. $a = 1, b = 1, c = -1$) gives a non-trivial relation, hence the vectors are **linearly dependent**.

<!-- page 2 -->
## 2. Theorem on unique representations

**Theorem 2 (Unique representation).** Let $v_1, \dots, v_n$ be a linearly independent family that spans $V$. Then every vector $v \in V$ can be written **uniquely** as $v = c_1 v_1 + \dots + c_n v_n$.

**Proof.** (Existence) Since $\{v_1, \dots, v_n\}$ spans $V$, some representation $v = c_1 v_1 + \dots + c_n v_n$ exists. (Uniqueness) Suppose also $v = d_1 v_1 + \dots + d_n v_n$. Subtracting: $(c_1 - d_1)v_1 + \dots + (c_n - d_n)v_n = 0$. By linear independence all coefficients are zero, so $c_i = d_i$ for all $i$. $\blacksquare$

**Remark 2.** This theorem is the key reason bases are useful: they provide a unique coordinate system on the whole space.

## 3. Basis of a vector space

**Definition 3 (Basis).** A **basis** of a vector space $V$ is a linearly independent family $\mathcal{B} = (b_1, \dots, b_n)$ of vectors that spans $V$; equivalently, a family for which every vector in $V$ has a unique representation as a linear combination of the $b_i$.

**Example 2.** The **standard basis** of $\mathbb{R}^n$ is $e_1 = (1,0,\dots,0), e_2 = (0,1,0,\dots,0), \dots, e_n = (0,\dots,0,1)$. These are linearly independent and every $(x_1,\dots,x_n) = x_1 e_1 + \dots + x_n e_n$.

**Example 3.** The monomials $1, x, x^2, \dots, x^n$ form a basis of $\mathcal{P}_n$, the space of polynomials of degree at most $n$.

<!-- page 3 -->
## 4. The exchange lemma (Steinitz exchange)

**Lemma 1 (Steinitz exchange lemma).** Let $v_1, \dots, v_n$ be a basis of $V$ and let $w \in V$ be any non-zero vector. Write $w = \sum_{i=1}^n c_i v_i$. If $c_j \neq 0$ for some $j$, then replacing $v_j$ by $w$ still gives a basis: $(v_1, \dots, v_{j-1}, w, v_{j+1}, \dots, v_n)$ is a basis of $V$.

**Proof.** (Spans $V$) From $w = \sum c_i v_i$ with $c_j \neq 0$ we get $v_j = \frac{1}{c_j}\bigl(w - \sum_{i \neq j} c_i v_i\bigr)$, so $v_j$ is in the span of the new family. Since the old basis spanned $V$, the new family does too. (Independence) Suppose $a_1 v_1 + \dots + a_{j-1}v_{j-1} + a_j w + a_{j+1}v_{j+1} + \dots + a_n v_n = 0$. Substituting $w = \sum c_i v_i$ and collecting the $v_j$ term: $(a_j c_j)v_j + \sum_{i \neq j}(a_i + a_j c_i)v_i = 0$. Independence of the original basis gives $a_j c_j = 0$. Since $c_j \neq 0$, we get $a_j = 0$, and then all other $a_i = 0$ too. $\blacksquare$

**Corollary 1.** A linearly independent family has at most as many elements as any spanning family.

**Proof.** By repeated application of the exchange lemma, the independent family can be inserted into any basis without contradiction, so its size cannot exceed the size of the basis. $\blacksquare$

<!-- page 4 -->
## 5. Dimension

**Theorem 3 (Invariance of dimension).** Any two bases of a finite-dimensional vector space $V$ have the same number of elements.

**Proof.** Let $\mathcal{B} = (b_1, \dots, b_m)$ and $\mathcal{C} = (c_1, \dots, c_n)$ be two bases. Since $\mathcal{B}$ is independent and $\mathcal{C}$ spans, Corollary 1 gives $m \leq n$. By symmetry $n \leq m$, hence $m = n$. $\blacksquare$

**Definition 4 (Dimension).** The **dimension** of a finite-dimensional vector space $V$, written $\dim V$, is the number of elements in any basis of $V$. We set $\dim\{0\} = 0$.

**Example 4.** $\dim \mathbb{R}^n = n$, $\dim \mathcal{P}_n = n+1$, $\dim M_{m \times n}(\mathbb{R}) = mn$.

**Theorem 4 (Dimension criteria).** Let $V$ be an $n$-dimensional vector space. The following are equivalent for a family of $n$ vectors $v_1, \dots, v_n$:

(i) $(v_1, \dots, v_n)$ is a basis of $V$.

(ii) $(v_1, \dots, v_n)$ is linearly independent.

(iii) $(v_1, \dots, v_n)$ spans $V$.

**Proof.** (i)$\Rightarrow$(ii),(iii) by definition. (ii)$\Rightarrow$(i): An independent family of size $n = \dim V$ spans $V$ (extend it to a basis; by dimension it already is a basis). (iii)$\Rightarrow$(i): A spanning family of size $n$ must be independent (a dependent spanning family contains a redundant vector whose removal still spans, giving a basis of size $< n$, contradicting $\dim V = n$). $\blacksquare$

<!-- page 5 -->
## 6. Codimension

**Definition 5 (Codimension).** Let $W$ be a subspace of a finite-dimensional vector space $V$. The **codimension** of $W$ in $V$ is $\operatorname{codim}_V W = \dim V - \dim W$.

**Remark 3.** Codimension measures how many dimensions are "missing" from $W$ relative to $V$. For example, a hyperplane (the solution set of one non-trivial linear equation) in $\mathbb{R}^n$ has dimension $n-1$, hence codimension $1$.

**Theorem 5 (Dimension of a subspace).** If $W$ is a subspace of a finite-dimensional vector space $V$, then $\dim W \leq \dim V$, with equality if and only if $W = V$.

**Proof.** A basis of $W$ is a linearly independent family in $V$. By Corollary 1 it has at most $\dim V$ elements, so $\dim W \leq \dim V$. If $\dim W = \dim V$, the basis of $W$ is an independent family of $\dim V$ vectors in $V$, hence a basis of $V$ by Theorem 4, so $W = V$. $\blacksquare$

**Example 5.** In $\mathbb{R}^4$, the subspace $W = \{(x_1,x_2,x_3,x_4) : x_1 + x_2 = 0,\; x_3 - x_4 = 0\}$ is defined by two independent linear equations, so $\dim W = 4 - 2 = 2$ and $\operatorname{codim} W = 2$.
