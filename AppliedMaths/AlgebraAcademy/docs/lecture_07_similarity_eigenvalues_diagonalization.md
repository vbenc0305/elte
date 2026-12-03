# Lecture 7: Applications of linear maps, similarity, eigenvalues, diagonalizable matrices

<!-- page 1 -->
## 1. Applications of linear maps and matrix functions

**Definition 1 (Matrix polynomial and matrix function).** For a polynomial $p(x) = a_k x^k + \dots + a_1 x + a_0$ and a square matrix $A \in M_n(F)$, the **matrix polynomial** is $p(A) = a_k A^k + \dots + a_1 A + a_0 I$. If $A = S D S^{-1}$ is diagonalizable with $D = \operatorname{diag}(\lambda_1, \dots, \lambda_n)$, then for any function $f$ defined on the eigenvalues of $A$, the **matrix function** is $f(A) = S f(D) S^{-1} = S \operatorname{diag}(f(\lambda_1), \dots, f(\lambda_n)) S^{-1}$.

**Theorem 1 (Properties of matrix functions).** Let $A = S D S^{-1}$ with $D = \operatorname{diag}(\lambda_1, \dots, \lambda_n)$.
- (1) For any integer $k \ge 0$, $A^k = S D^k S^{-1} = S \operatorname{diag}(\lambda_1^k, \dots, \lambda_n^k) S^{-1}$.
- (2) If all $\lambda_j \ne 0$, then $A$ is invertible and $A^{-1} = S D^{-1} S^{-1} = S \operatorname{diag}(\lambda_1^{-1}, \dots, \lambda_n^{-1}) S^{-1}$.
- (3) The eigenvalues of $f(A)$ are $f(\lambda_1), \dots, f(\lambda_n)$, and $A$ and $f(A)$ share the same eigenvectors.

**Proof.** For $A^k = (S D S^{-1})\dots(S D S^{-1}) = S D^k S^{-1}$ the adjacent $S^{-1}S$ terms cancel. By linearity this extends to all polynomials $p(A) = S p(D) S^{-1}$. For an eigenvector $v = S e_j$ of $A$ with $A v = \lambda_j v$, we have $f(A) v = S f(D) S^{-1} S e_j = S f(D) e_j = S (f(\lambda_j) e_j) = f(\lambda_j) S e_j = f(\lambda_j) v$. $\blacksquare$

**Example 1 (Matrix exponential and dynamical systems).** The matrix exponential is defined by $\exp(A) = \sum_{k=0}^\infty \frac{1}{k!} A^k$. For $A = S D S^{-1}$, $\exp(A) = S \operatorname{diag}(e^{\lambda_1}, \dots, e^{\lambda_n}) S^{-1}$. The continuous linear dynamical system $x'(t) = A x(t)$ with initial condition $x(0) = x_0$ has the unique solution $x(t) = \exp(tA) x_0 = S \operatorname{diag}(e^{\lambda_1 t}, \dots, e^{\lambda_n t}) S^{-1} x_0$, decoupling the system into $n$ independent scalar equations.

**Example 2 (Linear recurrence relations and powers).** Let $x_{k+1} = A x_k$ with $A = \begin{pmatrix} 1 & 1 \\ 1 & 0 \end{pmatrix}$ and $x_0 = \begin{pmatrix} 1 \\ 0 \end{pmatrix}$, generating the Fibonacci sequence. The closed form is given by $x_k = A^k x_0$. Diagonalizing $A = S \operatorname{diag}(\lambda_1, \lambda_2) S^{-1}$ yields Binet's formula directly from the matrix power $A^k$.

<!-- page 2 -->
## 2. Basis transformation and similar linear maps

**Definition 2 (Coordinates and the matrix of a linear map).** Let $V$ be an $n$-dimensional vector space over $F$ and let $B = (b_1, \dots, b_n)$ be an ordered basis of $V$. Every $v \in V$ can be written uniquely as $v = c_1 b_1 + \dots + c_n b_n$, and the column $[v]_B = (c_1, \dots, c_n)^T \in F^n$ is the **coordinate vector** of $v$ with respect to $B$. For a linear map $f : V \to V$ the **matrix of $f$ with respect to $B$** is the matrix $[f]_B \in M_n(F)$ whose $j$-th column is $[f(b_j)]_B$.

**Theorem 2.** Let $f : V \to V$ be linear and $B$ a basis of $V$. Then $[f(v)]_B = [f]_B [v]_B$ for every $v \in V$, and $[f]_B$ is the only matrix with this property.

**Proof.** Let $v = \sum_j c_j b_j$. By linearity $f(v) = \sum_j c_j f(b_j)$, and taking coordinates is linear, so $[f(v)]_B = \sum_j c_j [f(b_j)]_B = [f]_B [v]_B$. If a matrix $M$ also satisfies $[f(v)]_B = M [v]_B$ for all $v$, then choosing $v = b_j$ gives $M e_j = [f]_B e_j$, so $M$ and $[f]_B$ have the same columns. $\blacksquare$

**Definition 3 (Transition matrix).** Let $B = (b_1, \dots, b_n)$ and $B' = (b'_1, \dots, b'_n)$ be two bases of $V$. The **transition matrix** (basis transformation matrix) from $B'$ to $B$ is the matrix $S \in M_n(F)$ whose $j$-th column is $[b'_j]_B$, that is, the new basis vectors written in the old basis.

**Theorem 3 (Change of coordinates).** The transition matrix $S$ is invertible, and for every $v \in V$
$$[v]_B = S\,[v]_{B'}, \qquad [v]_{B'} = S^{-1} [v]_B.$$

**Proof.** Write $b'_j = \sum_i s_{ij} b_i$, so $S = (s_{ij})$. If $v = \sum_j c'_j b'_j$, then $v = \sum_j c'_j \sum_i s_{ij} b_i = \sum_i \left(\sum_j s_{ij} c'_j\right) b_i$, hence $[v]_B = S [v]_{B'}$. The vectors $b'_1, \dots, b'_n$ are linearly independent, and taking coordinates is an isomorphism $V \to F^n$, so the columns of $S$ are linearly independent and $S$ is invertible. Multiplying by $S^{-1}$ gives the second formula. $\blacksquare$

**Example 3.** In $\mathbb{R}^2$ let $B$ be the standard basis and $B' = ((1, 1), (1, -1))$. Then
$$S = \begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}, \qquad S^{-1} = \frac{1}{2} \begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}.$$
For $v = (3, 1)$ we get $[v]_{B'} = S^{-1} (3, 1)^T = (2, 1)^T$, and indeed $2 (1, 1) + 1 (1, -1) = (3, 1)$.

**Theorem 4 (Change of basis for the matrix of a linear map).** Let $f : V \to V$ be linear, let $B$ and $B'$ be bases of $V$ and let $S$ be the transition matrix from $B'$ to $B$. Then
$$[f]_{B'} = S^{-1} [f]_B S.$$

**Proof.** For every $v \in V$, using Theorem 3 and Theorem 2,
$$[f(v)]_{B'} = S^{-1} [f(v)]_B = S^{-1} [f]_B [v]_B = S^{-1} [f]_B S\, [v]_{B'}.$$
By the uniqueness part of Theorem 2 applied to the basis $B'$, the matrix $[f]_{B'}$ equals $S^{-1} [f]_B S$. $\blacksquare$

**Example 4.** Let $f : \mathbb{R}^2 \to \mathbb{R}^2$ be given in the standard basis by $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$ and let $B' = ((1, 1), (1, -1))$ as in Example 3. Then $f(1, 1) = (3, 3) = 3 \cdot (1, 1) + 0 \cdot (1, -1)$ and $f(1, -1) = (1, -1) = 0 \cdot (1, 1) + 1 \cdot (1, -1)$, so
$$S^{-1} A S = \begin{pmatrix} 3 & 0 \\ 0 & 1 \end{pmatrix}.$$
In the basis $B'$ the map $f$ has a much simpler matrix than in the standard basis.

**Definition 4 (Similar linear maps).** Two linear maps $f, g : V \to V$ are **similar** if there is an invertible linear map $\varphi : V \to V$ such that $g = \varphi^{-1} \circ f \circ \varphi$.

**Theorem 5.** Let $f, g : V \to V$ be linear. Then $f$ and $g$ are similar if and only if there are bases $B$ and $B'$ of $V$ with $[g]_B = [f]_{B'}$.

**Proof.** Let $g = \varphi^{-1} f \varphi$ and let $B = (b_1, \dots, b_n)$ be any basis. Put $b'_i = \varphi(b_i)$; since $\varphi$ is an isomorphism, $B' = (b'_1, \dots, b'_n)$ is a basis. Write $g(b_j) = \sum_i g_{ij} b_i$. Then $f(b'_j) = f(\varphi(b_j)) = \varphi(g(b_j)) = \sum_i g_{ij} \varphi(b_i) = \sum_i g_{ij} b'_i$, so $[f]_{B'} = [g]_B$. Conversely, let $[g]_B = [f]_{B'}$ and let $\varphi$ be the linear map with $\varphi(b_i) = b'_i$; it is an isomorphism because it maps a basis to a basis. Comparing the images of $b_j$ we get $\varphi(g(b_j)) = \sum_i g_{ij} b'_i = f(b'_j) = f(\varphi(b_j))$, so $\varphi g = f \varphi$ on a basis, hence $g = \varphi^{-1} f \varphi$. $\blacksquare$

**Example 5.** The maps $f(x, y) = (2x + y, x + 2y)$ and $g(x, y) = (3x, y)$ of $\mathbb{R}^2$ are similar: by Example 4 the matrix of $f$ in the basis $((1, 1), (1, -1))$ equals the matrix of $g$ in the standard basis.

**Remark 1.** Theorem 4 says that the matrices of one and the same linear map in different bases are related by $[f]_{B'} = S^{-1} [f]_B S$. Theorem 5 says that similar maps are "the same map seen in different bases". Choosing a good basis is therefore the main tool for understanding a linear map.

<!-- page 3 -->
## 3. Similarity of square matrices

**Definition 5 (Similar matrices).** Two matrices $A, B \in M_n(F)$ are **similar**, written $A \sim B$, if there is an invertible matrix $S \in M_n(F)$ such that $B = S^{-1} A S$.

**Theorem 6.** Similarity is an equivalence relation on $M_n(F)$.

**Proof.** Reflexivity: $A = I^{-1} A I$. Symmetry: if $B = S^{-1} A S$, then $A = (S^{-1})^{-1} B S^{-1}$. Transitivity: if $B = S^{-1} A S$ and $C = T^{-1} B T$, then $C = (ST)^{-1} A (ST)$. $\blacksquare$

**Theorem 7 (Similar matrices describe the same linear map).** Two matrices $A, B \in M_n(F)$ are similar if and only if there is a linear map $f : V \to V$ and bases $B_1$, $B_2$ of $V$ with $A = [f]_{B_1}$ and $B = [f]_{B_2}$.

**Proof.** If $A = [f]_{B_1}$ and $B = [f]_{B_2}$, then $B = S^{-1} A S$ by Theorem 4, where $S$ is the transition matrix. Conversely, let $B = S^{-1} A S$. Take $V = F^n$, the map $f(x) = Ax$ and the standard basis $E$, so $[f]_E = A$. The columns of the invertible matrix $S$ form a basis $B_2$ of $F^n$, and the transition matrix from $B_2$ to $E$ is $S$. By Theorem 4, $[f]_{B_2} = S^{-1} A S = B$. $\blacksquare$

**Definition 6 (Trace).** The **trace** of $A = (a_{ij}) \in M_n(F)$ is the sum of its diagonal entries, $\operatorname{tr} A = a_{11} + \dots + a_{nn}$. For $X, Y \in M_n(F)$ we have $\operatorname{tr}(XY) = \sum_{i,j} x_{ij} y_{ji} = \operatorname{tr}(YX)$.

**Theorem 8 (Invariants of similarity).** If $A$ and $B$ are similar, then $\det A = \det B$, $\operatorname{rank} A = \operatorname{rank} B$ and $\operatorname{tr} A = \operatorname{tr} B$.

**Proof.** Let $B = S^{-1} A S$. Determinant: $\det B = \det(S^{-1}) \det A \det S = \det A$. Rank: $x \mapsto Sx$ and $x \mapsto S^{-1} x$ are isomorphisms of $F^n$, and isomorphisms preserve the dimension of the image, so $\operatorname{rank}(S^{-1} A S) = \operatorname{rank} A$. Trace: $\operatorname{tr}(S^{-1} (AS)) = \operatorname{tr}((AS) S^{-1}) = \operatorname{tr} A$. $\blacksquare$

**Theorem 9 (Powers and polynomials).** If $B = S^{-1} A S$, then $B^k = S^{-1} A^k S$ for every $k \ge 0$, and $p(B) = S^{-1} p(A) S$ for every polynomial $p$. If $A$ is invertible, then so is $B$ and $B^{-1} = S^{-1} A^{-1} S$.

**Proof.** $B^k = (S^{-1} A S)(S^{-1} A S) \cdots (S^{-1} A S) = S^{-1} A^k S$, because every inner product $S S^{-1}$ equals $I$. The statement for $p(B) = \sum c_k B^k$ follows by linearity. Finally $(S^{-1} A S)(S^{-1} A^{-1} S) = I$. $\blacksquare$

**Example 6.** The matrices $\begin{pmatrix} 1 & 2 \\ 3 & 4 \end{pmatrix}$ and $\begin{pmatrix} 1 & 2 \\ 3 & 5 \end{pmatrix}$ have determinants $-2$ and $-1$, so by Theorem 8 they are not similar.

**Example 7.** Let $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$ and $D = \begin{pmatrix} 3 & 0 \\ 0 & 1 \end{pmatrix} = S^{-1} A S$ with $S = \begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}$ (Example 4). By Theorem 9, $A^k = S D^k S^{-1}$, that is,
$$A^k = \frac{1}{2} \begin{pmatrix} 3^k + 1 & 3^k - 1 \\ 3^k - 1 & 3^k + 1 \end{pmatrix}.$$
For $k = 1$ this gives back $A$.

**Remark 2.** The invariants of Theorem 8 are only necessary conditions. The matrices $I = \begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}$ and $J = \begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix}$ have the same determinant, rank and trace, but they are not similar: $S^{-1} I S = I$ for every invertible $S$, so the only matrix similar to $I$ is $I$ itself.

<!-- page 4 -->
## 4. Eigenvalues and eigenvectors of similar matrices

**Definition 7 (Eigenvalue, eigenvector, eigenspace).** Let $f : V \to V$ be linear. A scalar $\lambda \in F$ is an **eigenvalue** of $f$ if there is a vector $v \ne 0$ with $f(v) = \lambda v$; such a $v$ is an **eigenvector** belonging to $\lambda$. The set $E_\lambda = \{v \in V : f(v) = \lambda v\} = \ker(f - \lambda\, \mathrm{id})$ is the **eigenspace** of $\lambda$, a subspace of $V$. For a matrix $A \in M_n(F)$ the same notions are defined for the map $x \mapsto Ax$ of $F^n$, so $Ax = \lambda x$ with $x \ne 0$.

**Definition 8 (Characteristic polynomial).** The **characteristic polynomial** of $A \in M_n(F)$ is $\chi_A(\lambda) = \det(A - \lambda I)$, a polynomial of degree $n$ in $\lambda$. The multiplicity of $\lambda_0$ as a root of $\chi_A$ is its **algebraic multiplicity**, and $\dim E_{\lambda_0}$ is its **geometric multiplicity**.

**Theorem 10.** A scalar $\lambda \in F$ is an eigenvalue of $A \in M_n(F)$ if and only if $\chi_A(\lambda) = 0$.

**Proof.** The scalar $\lambda$ is an eigenvalue if and only if $(A - \lambda I)x = 0$ has a non-zero solution, that is, if and only if $A - \lambda I$ is singular, that is, if and only if $\det(A - \lambda I) = 0$. $\blacksquare$

**Theorem 11 (Similar matrices have the same characteristic polynomial).** If $A$ and $B$ are similar, then $\chi_A = \chi_B$. In particular $A$ and $B$ have the same eigenvalues with the same algebraic multiplicities.

**Proof.** Let $B = S^{-1} A S$. Since $\lambda I = S^{-1} (\lambda I) S$, we have $B - \lambda I = S^{-1} (A - \lambda I) S$, so $\det(B - \lambda I) = \det(S^{-1}) \det(A - \lambda I) \det S = \det(A - \lambda I)$. $\blacksquare$

**Theorem 12 (Eigenvectors of similar matrices).** Let $B = S^{-1} A S$ and $\lambda \in F$. Then $x$ is an eigenvector of $B$ belonging to $\lambda$ if and only if $Sx$ is an eigenvector of $A$ belonging to $\lambda$. Consequently $E_\lambda(A) = S\, E_\lambda(B)$ and $\dim E_\lambda(A) = \dim E_\lambda(B)$, so similar matrices also have the same geometric multiplicities.

**Proof.** We have $Bx = \lambda x$ if and only if $S^{-1} A S x = \lambda x$, which is equivalent (multiply by $S$) to $A(Sx) = \lambda (Sx)$. Moreover $x \ne 0$ if and only if $Sx \ne 0$. Hence $x \mapsto Sx$ maps $E_\lambda(B)$ onto $E_\lambda(A)$ bijectively and linearly, and an isomorphism preserves dimension. $\blacksquare$

**Corollary 1 (Eigenvalues of a linear map).** Let $f : V \to V$ be linear and $B$, $B'$ two bases of $V$. Then $\chi_{[f]_B} = \chi_{[f]_{B'}}$, and the eigenvalues of $f$ are exactly the eigenvalues of $[f]_B$ for any basis $B$. Hence the characteristic polynomial, the determinant and the trace of $f$ are well defined, independent of the basis.

**Proof.** The matrices $[f]_B$ and $[f]_{B'}$ are similar by Theorem 4, so the statement follows from Theorems 11 and 8. If $v$ has coordinates $x = [v]_B$, then $f(v) = \lambda v$ if and only if $[f]_B x = \lambda x$ by Theorem 2. $\blacksquare$

**Example 8.** For $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$ we have $\chi_A(\lambda) = (2 - \lambda)^2 - 1 = (\lambda - 1)(\lambda - 3)$, so the eigenvalues are $1$ and $3$. The similar matrix $D = \operatorname{diag}(3, 1)$ from Example 7 has the same characteristic polynomial. Its eigenvectors are $e_1$ for $3$ and $e_2$ for $1$, so by Theorem 12 the vectors $S e_1 = (1, 1)$ and $S e_2 = (1, -1)$ are eigenvectors of $A$ for $3$ and $1$. Indeed $A (1, 1)^T = (3, 3)^T$.

**Example 9.** The matrices $I$ and $J = \begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix}$ from Remark 2 both have characteristic polynomial $(\lambda - 1)^2$, but $\dim E_1(I) = 2$ while $\dim E_1(J) = 1$, because $(J - I)x = 0$ means $x_2 = 0$. By Theorem 12 they are not similar.

**Remark 3.** Theorem 11 cannot be reversed: equal characteristic polynomials do not imply similarity, as Example 9 shows. The full set of invariants, including the geometric multiplicities, is needed to decide similarity in general; two diagonalizable matrices with the same characteristic polynomial are similar, because both are similar to the same diagonal matrix (Section 5).

<!-- page 5 -->
## 5. Diagonalizable matrices

**Definition 9 (Diagonalizable).** A matrix $A \in M_n(F)$ is **diagonalizable** (over $F$) if it is similar to a diagonal matrix, that is, if there is an invertible $S \in M_n(F)$ such that $S^{-1} A S$ is diagonal. A linear map $f : V \to V$ is **diagonalizable** if $V$ has a basis $B$ for which $[f]_B$ is diagonal.

**Theorem 13 (Eigenbasis criterion).** A matrix $A \in M_n(F)$ is diagonalizable if and only if $F^n$ has a basis consisting of eigenvectors of $A$. In this case, if $s_1, \dots, s_n$ is such a basis with $A s_j = d_j s_j$ and $S = (s_1 | \dots | s_n)$, then $S^{-1} A S = \operatorname{diag}(d_1, \dots, d_n)$. Likewise, a linear map $f : V \to V$ is diagonalizable if and only if $V$ has a basis of eigenvectors of $f$, if and only if $[f]_B$ is a diagonalizable matrix for some (equivalently every) basis $B$.

**Proof.** For an invertible $S$ with columns $s_j$ and $D = \operatorname{diag}(d_1, \dots, d_n)$ the equation $S^{-1} A S = D$ is equivalent to $AS = SD$. Comparing the $j$-th columns, $AS = SD$ says exactly that $A s_j = d_j s_j$ for all $j$. The matrix $S$ is invertible if and only if its columns form a basis of $F^n$, and the columns are non-zero eigenvectors. This proves the statement for matrices in both directions. For a linear map the same argument applies to the matrix $[f]_B$, since $f(b_j) = d_j b_j$ means that the $j$-th column of $[f]_B$ is $d_j e_j$. If $[f]_B$ is diagonalizable, say $S^{-1} [f]_B S$ is diagonal, choose the basis $B'$ whose transition matrix to $B$ is $S$; then $[f]_{B'} = S^{-1} [f]_B S$ by Theorem 4. $\blacksquare$

**Theorem 14 (Eigenvectors for distinct eigenvalues are independent).** Let $v_1, \dots, v_k$ be eigenvectors of $A$ belonging to pairwise distinct eigenvalues $\lambda_1, \dots, \lambda_k$. Then $v_1, \dots, v_k$ are linearly independent.

**Proof.** We use induction on $k$. For $k = 1$ the vector $v_1 \ne 0$ is independent. Let $k \ge 2$, assume the claim for $k - 1$ vectors and suppose $c_1 v_1 + \dots + c_k v_k = 0$. Applying $A$ gives $c_1 \lambda_1 v_1 + \dots + c_k \lambda_k v_k = 0$, and subtracting $\lambda_k$ times the original equation gives $c_1 (\lambda_1 - \lambda_k) v_1 + \dots + c_{k-1} (\lambda_{k-1} - \lambda_k) v_{k-1} = 0$. By the induction hypothesis $c_i (\lambda_i - \lambda_k) = 0$ for $i < k$, and since the eigenvalues are distinct, $c_1 = \dots = c_{k-1} = 0$. Then $c_k v_k = 0$ and $v_k \ne 0$ give $c_k = 0$. $\blacksquare$

**Corollary 2.** If $A \in M_n(F)$ has $n$ distinct eigenvalues in $F$, then $A$ is diagonalizable.

**Proof.** Choose an eigenvector for each of the $n$ eigenvalues. By Theorem 14 they are $n$ linearly independent vectors of $F^n$, hence a basis of eigenvectors, and Theorem 13 applies. $\blacksquare$

**Remark 4.** The converse of Corollary 2 is false: the identity matrix $I$ is diagonal, but it has only one eigenvalue.

**Theorem 15 (Diagonalizability criterion).** A matrix $A \in M_n(F)$ is diagonalizable if and only if the sum of the dimensions of its eigenspaces is $n$, that is, $\sum_{\lambda} \dim E_\lambda = n$, where the sum runs over all distinct eigenvalues $\lambda \in F$ of $A$. Equivalently, $\chi_A$ is a product of linear factors over $F$ and $\dim E_\lambda$ equals the algebraic multiplicity of $\lambda$ for every eigenvalue $\lambda$.

**Proof.** Let $\lambda_1, \dots, \lambda_m$ be the distinct eigenvalues and let $\mathcal{B}_i$ be a basis of $E_{\lambda_i}$. First, the union of $\mathcal{B}_1, \dots, \mathcal{B}_m$ is linearly independent: if a linear combination of all its vectors is zero, it has the form $w_1 + \dots + w_m = 0$ with $w_i \in E_{\lambda_i}$, and the non-zero $w_i$ would be eigenvectors for distinct eigenvalues which are independent by Theorem 14, so all $w_i = 0$ and then all coefficients are zero. Hence $\sum_i \dim E_{\lambda_i} \le n$. If the sum equals $n$, the union is a basis of $F^n$ consisting of eigenvectors, and $A$ is diagonalizable by Theorem 13. Conversely, if $F^n$ has a basis of eigenvectors, every basis vector lies in some $E_{\lambda_i}$, so these eigenspaces together span $F^n$ and $\sum_i \dim E_{\lambda_i} \ge n$, hence equals $n$. For the equivalent form recall that $\dim E_\lambda$ never exceeds the algebraic multiplicity of $\lambda$, and the algebraic multiplicities add up to at most $n$, with equality if and only if $\chi_A$ splits into linear factors over $F$. $\blacksquare$

**Example 10 (A diagonalization).** Let $A = \begin{pmatrix} 4 & 1 \\ 2 & 3 \end{pmatrix}$. Then $\chi_A(\lambda) = (4 - \lambda)(3 - \lambda) - 2 = \lambda^2 - 7\lambda + 10 = (\lambda - 2)(\lambda - 5)$. For $\lambda = 5$ the system $(A - 5I)x = 0$ has the solution $(1, 1)$, and for $\lambda = 2$ the solution $(1, -2)$. Since the two eigenvalues are distinct, $A$ is diagonalizable by Corollary 2, and with
$$S = \begin{pmatrix} 1 & 1 \\ 1 & -2 \end{pmatrix}, \qquad S^{-1} = \frac{1}{3} \begin{pmatrix} 2 & 1 \\ 1 & -1 \end{pmatrix}$$
we get $S^{-1} A S = \operatorname{diag}(5, 2)$. By Theorem 9,
$$A^k = S \operatorname{diag}(5^k, 2^k) S^{-1} = \frac{1}{3} \begin{pmatrix} 2 \cdot 5^k + 2^k & 5^k - 2^k \\ 2 \cdot 5^k - 2 \cdot 2^k & 5^k + 2 \cdot 2^k \end{pmatrix}.$$

**Example 11 (Repeated eigenvalue, still diagonalizable).** Let $A$ be the $3 \times 3$ matrix with all entries equal to $1$. Its rank is $1$, and $\chi_A(\lambda) = \lambda^2 (3 - \lambda)$. The eigenspace $E_0 = \{x : x_1 + x_2 + x_3 = 0\}$ has dimension $2$ with basis $(1, -1, 0)$, $(1, 0, -1)$, and $E_3 = \operatorname{span}((1, 1, 1))$ has dimension $1$. Since $2 + 1 = 3$, $A$ is diagonalizable by Theorem 15, and for $S$ with these three columns we get $S^{-1} A S = \operatorname{diag}(0, 0, 3)$.

**Example 12 (Not diagonalizable).** Let $J = \begin{pmatrix} 1 & 1 \\ 0 & 1 \end{pmatrix}$. Its only eigenvalue is $1$ with $E_1 = \operatorname{span}((1, 0))$ of dimension $1 < 2$. By Theorem 15, $J$ is not diagonalizable. Alternatively, a diagonal matrix similar to $J$ would have to be $I$ by Theorem 11, but only $I$ itself is similar to $I$ (Remark 2).

**Example 13 (Depends on the field).** The rotation matrix $R = \begin{pmatrix} 0 & -1 \\ 1 & 0 \end{pmatrix}$ has $\chi_R(\lambda) = \lambda^2 + 1$, which has no real root. Over $\mathbb{R}$ the matrix $R$ has no eigenvalue and is not diagonalizable. Over $\mathbb{C}$ it has the two distinct eigenvalues $i$ and $-i$, so it is diagonalizable by Corollary 2.

**Remark 5 (Summary of the method).** To diagonalize $A \in M_n(F)$: (1) compute $\chi_A$ and find its roots in $F$; (2) for each eigenvalue $\lambda$ solve $(A - \lambda I)x = 0$ to get a basis of $E_\lambda$; (3) if the total number of basis vectors is $n$, put them into the columns of $S$, and then $S^{-1} A S$ is the diagonal matrix of the corresponding eigenvalues; otherwise $A$ is not diagonalizable over $F$.
