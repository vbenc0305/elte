<!-- Sample lecture for Algebra Academy (written for the demo; not an official course text). -->
# Lecture 3: Determinants and Eigenvalues

<!-- page 1 -->
## 1. Determinants

**Definition 1 (Determinant).** The **determinant** of a $2 \times 2$ matrix is $\det \begin{pmatrix} a & b \\ c & d \end{pmatrix} = ad - bc$. For larger matrices it is defined by Laplace expansion along a row or column.

**Theorem 1 (Properties of the determinant).** $\det(AB) = \det A \cdot \det B$; swapping two rows changes the sign; multiplying a row by $c$ multiplies the determinant by $c$; adding a multiple of one row to another does not change it; and $\det A = \det A^T$.

**Example 1.** Compute $\det \begin{pmatrix} 2 & 1 \\ 5 & 3 \end{pmatrix}$.

**Solution.** $\det = 2 \cdot 3 - 1 \cdot 5 = 1$.

## 2. Inverse matrices

**Definition 2 (Inverse matrix).** A square matrix $A$ is **invertible** if there is a matrix $A^{-1}$ with $A A^{-1} = A^{-1} A = I$.

**Theorem 2.** A square matrix $A$ is invertible if and only if $\det A \ne 0$. For a $2\times 2$ matrix, $A^{-1} = \frac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix}$.

<!-- page 2 -->
## 3. Eigenvalues and eigenvectors

**Definition 3 (Eigenvalue and eigenvector).** Let $A$ be a square matrix. A scalar $\lambda$ is an **eigenvalue** of $A$ if $Av = \lambda v$ for some non-zero vector $v$. Such a vector $v$ is called an **eigenvector** belonging to $\lambda$.

**Definition 4 (Characteristic polynomial).** The **characteristic polynomial** of $A$ is $p_A(\lambda) = \det(A - \lambda I)$.

**Theorem 3.** The eigenvalues of $A$ are exactly the roots of the characteristic polynomial $p_A(\lambda) = \det(A - \lambda I)$.

**Example 2.** Find the eigenvalues of $A = \begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}$.

**Solution.** $\det(A - \lambda I) = (2 - \lambda)^2 - 1 = \lambda^2 - 4\lambda + 3 = (\lambda - 1)(\lambda - 3)$, so the eigenvalues are $1$ and $3$.

<!-- page 3 -->
## 4. Eigenspaces and multiplicities

**Definition 5 (Eigenspace and multiplicities).** The **eigenspace** of $\lambda$ is $E_\lambda = \ker(A - \lambda I)$. The **geometric multiplicity** of $\lambda$ is $\dim E_\lambda$; its **algebraic multiplicity** is its multiplicity as a root of $p_A$.

**Theorem 4.** For every eigenvalue, $1 \le$ geometric multiplicity $\le$ algebraic multiplicity.

## 5. Diagonalization

**Definition 6 (Diagonalizable matrix).** A matrix $A$ is **diagonalizable** if there is an invertible $P$ and a diagonal $D$ with $A = P D P^{-1}$.

**Theorem 5.** An $n \times n$ matrix is diagonalizable if and only if it has $n$ linearly independent eigenvectors, i.e. if for every eigenvalue the geometric multiplicity equals the algebraic multiplicity.
