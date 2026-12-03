# Vincent – Study Plan for the 2nd Midterm (Current Semester Track)

> Goal: Vincent (user id 2, username `Vincent`) must be able to pass the **2nd midterm**, which will be about as hard as
> [`TAM_2nd_midterm_2024_solution-1.pdf`](TAM_2nd_midterm_2024_solution-1.pdf).
>
> Every statement about Vincent's knowledge below was read from `backend/data/algebra_academy.db` (tables `chapters`,
> `assessments`, `exercise_attempts`, `review_schedules`, `learning_activities`). Nothing is assumed beyond that; where
> the data has no information it is marked **unknown**.

---

## 1. Top-level overview

### 1.1 What the exam asks (evidence: 2024 midterm)

| 2024 task | Weight | What it requires | Needed skills |
|---|---|---|---|
| Problem 1 | 10 + 10 % | On `X = R` with `d(x,y) = abs(x-y)`, show a second function `d*(x,y)` (a fractional power of `abs(x-y)`) is also a metric; decide whether the two metrics are equivalent (`m·d <= d* <= M·d`). The solution shows they are **not** and argues by letting `y -> x` (exponent `2/3` appears in the solution). | Metric axioms, triangle inequality for concave powers, definition of equivalent metrics, disproof by limit argument |
| Problem 2 | 8 + 10 + 2 % | On `R^(n×n)`: show `max abs(a_ij)` is a norm; show it is equivalent to the Frobenius norm (hint `m = 1`, `M = n`); show the "equivalence of norms" relation is symmetric (`m* = 1/n`, `M* = 1`). | Norm axioms, Frobenius norm, equivalent norms with explicit constants |
| Problem 3 | 20 % | For `A = [[2,1],[1,3]]` show `<x,y>_A := <Ax,y>` is an inner product on `R^2` (hint: definiteness of `A`). Graded 5 % bilinearity, 5 % symmetry, 10 % positive definiteness. | Inner-product axioms, symmetric positive definite matrices |
| Problem 4 | 15 + 5 % | SVD of `[[-4,6],[2,-3]]` (rank 1, `sigma_1 = sqrt(65)`, free choice of `u_2`), then the Moore–Penrose pseudoinverse `A+ = V Σ+ U^T`. | SVD by hand via eigenpairs of `A^T A`, `u_i = A v_i / sigma_i`, completing an orthonormal basis, pseudoinverse |
| Theory 1 | 10 % | Definition of probability space and σ-algebra | Probability spaces |
| Theory 2 | 10 % | Law of total probability and Bayes' theorem | Conditional probability |

Note: the PDF text extraction garbles the exponent in Problem 1 and the Frobenius norm formula; the exponents above are
inferred from the printed solution (`2/3` in the equivalence argument). Re-check against the original PDF when writing
the Problem 1 exercises.

### 1.2 Key observation (gap in the supplied topic list)

[`list-of-topics.txt`](list-of-topics.txt) only covers **Lectures 7–11**. The 2024 midterm, however, also tests
**metric spaces, equivalence of norms/metrics, positive definite matrices and basic probability**. In
[`List_of_Topics.pdf`](List_of_Topics.pdf) these are in the sections "Abstract spaces and some applications"
(items 2a, 2b, 3a, 3b, 6, 7) and "Probability spaces, statistics, information theory" (items 1, 2). Lectures 10–11
alone would leave 60 % of a comparable exam (Problems 1 and 2 and both theory questions) untrained. The plan
therefore adds bridge chapters on those topics.

> Confirmed by the user on 2026-12-03: the midterm covers these topics (see section 6, decision 1).

### 1.3 Approach

* Keep the existing engine: Subject → Chapter → Topic → Lesson → Exercise, Mini ZH (10 questions, 3 beginner /
  4 intermediate / 3 advanced, pass mark 80 %), remedial lessons, spaced repetition (see
  [`docs/ARCHITECTURE.md`](../docs/ARCHITECTURE.md)).
* Add new chapters to Vincent's **Current Semester Track** (`track = 'current'`, subject id 2). Chapter order is
  `(week_number, order_index)` within the track and a chapter unlocks when all earlier chapters of that track are
  completed, so the order in section 4 is the actual order Vincent works through.
* Every new chapter is written as a lecture-style markdown file in `docs/` in the same style as
  [`lecture_08_inner_product_spaces.md`](../docs/lecture_08_inner_product_spaces.md) (numbered Definitions, Theorems,
  Proofs, Examples, `<!-- page N -->` markers) and imported for Vincent via the Material Library.
* Exercises in the new chapters must be **exam-shaped**: "show that … is a norm / metric / inner product", "compute the
  SVD of a 2×2 matrix", "state the definition of …". The app can only auto-grade final answers; proofs are
  rubric-based self-assessment (README, *Known limitations*), so each proof exercise needs an explicit rubric that
  mirrors the 5 / 5 / 10 % style of the 2024 grading.
* Finish with mock midterms calibrated to the 2024 paper.

---

## 2. Vincent's current knowledge (from the database)

### 2.1 Completed chapters (Current Semester Track, subject 2)

| Chapter id | Chapter | Status | Mini ZH |
|---|---|---|---|
| 6 | Lecture 7: Applications of linear maps, similarity, eigenvalues, diagonalizable matrices | completed (2026-12-03 10:17) | attempt 1, score 1.0, passed |
| 7 | Lecture 8: Inner product spaces, induced norm, containment and representation problems | completed (2026-12-03 12:42) | attempt 1, score 1.0, passed |

Both passed on the first attempt with 100 %. No chapters other than these two exist for Vincent. (Chapter 5 and the
Foundation chapters 1–4 belong to the other user `student`, subject 1, and are sample lectures.)

### 2.2 Per-topic evidence (`exercise_attempts`, user 2; 65 attempts: 45 in lessons, 20 in Mini ZH)

| Topic | Attempts | Correct | Avg. score | Hints / revealed | Assessment |
|---|---|---|---|---|---|
| 27 Applications of linear maps and matrix functions | 8 | 8 | 1.00 | 0 / 0 | solid |
| 28 Basis transformation and similar linear maps | 5 | 5 | 1.00 | 0 / 0 | solid |
| 29 Similarity of square matrices | 5 | 5 | 1.00 | 0 / 0 | solid |
| 30 Eigenvalues and eigenvectors of similar matrices | 7 | 7 | 1.00 | 0 / 0 | solid |
| 31 Diagonalizable matrices | 7 | 7 | 1.00 | 0 / 0 | solid |
| **32 Inner product spaces: definition and basic properties** | 11 | 8 | **0.73** | 0 / 0 | **weak spot** |
| 33 Norm, angle and orthogonality | 5 | 5 | 1.00 | 0 / 0 | solid |
| **34 The induced norm and its properties** | 7 | 5 | **0.71** | 0 / 0 | **weak spot** |
| 35 The containment problem and the representation problem | 5 | 5 | 1.00 | 0 / 0 | solid |
| 36 The Gram matrix and the Gaussian normal equations | 5 | 5 | 1.00 | 0 / 0 | solid |

Overall by difficulty: beginner 22/24, intermediate 20/22, advanced 18/19. Hints were never used and solutions never
revealed. Ten spaced-repetition schedules exist (one per topic, from Lectures 7–8).

### 2.3 The five wrong answers (the relevant error patterns)

| Attempt | Topic | Question (shortened) | Vincent's answer | Pattern |
|---|---|---|---|---|
| 70, 71 | 32 | Is `<x,y> = 3 x1 y1 + (-3) x2 y2` an inner product on `R^2`? | "true" (twice, with non-mathematical justification) | **Did not check positive definiteness** – this is exactly the 10 % part of 2024 Problem 3 |
| 79 | 32 | Frobenius inner product `tr(B^T A)` on `M_2x2(R)`, numeric evaluation | -10 | Computation error with the trace/transposition formula |
| 75 | 34 | `‖x‖²=6`, `‖y‖²=5`, `‖x+y‖²=1`, find `‖x-y‖²` | 10 | Did not use the expansion identity: `1 = 6+5+2<x,y>` gives `<x,y> = -5`, so `‖x-y‖² = 11+10 = 21` |
| 83 | 34 | `‖x‖²=6`, `‖y‖²=5`, `<x,y>=4`, find `‖-3x-2y‖²` | 104 | Expansion of a norm with coefficients: `9·6 + 12·4 + 4·5 = 122`; the cross term / coefficients were mishandled (answer 104) |

Interpretation: Vincent is strong on mechanical computation (similarity, diagonalization, Gram matrix, normal
equations) but has **systematically skipped definiteness/axiom verification** and makes sign/coefficient slips in
norm expansions. Both directly affect Problems 1–3 of the exam (60 % of the points).

### 2.4 Not covered / unknown

* **Lecture 9 (orthogonality)**: lecture notes exist in
  [`docs/lecture_09_orthogonality.md`](../docs/lecture_09_orthogonality.md) but **no chapter exists for Vincent**.
* **Lectures 10 and 11**: no lecture notes in `docs/`, no chapters. Content known only from
  [`list-of-topics.txt`](list-of-topics.txt).
* **Metric spaces, norm equivalence, matrix norms, positive definite matrices, probability**: no chapter, no attempts.
  Whether Vincent saw them in lectures: **unknown**.
* **Weeks 1–6 (Foundation)**: Vincent has no Foundation chapters or attempts, so his prior knowledge of vector spaces,
  linear maps, determinants and eigenvalues is **unknown** from data. The only indirect evidence is his 100 % in the
  Lecture 7 chapter, which depends on those concepts. The plan treats them as sufficient; the user has decided not to import Weeks 1–6.
* Time spent: `learning_activities` for user 2 span only 2026-12-03 (10:17–12:42), so there is no long-term
  retention data yet.

---

## 3. Chapters still needed (summary)

| # | Chapter | Why it is needed | Exam link | Source for content |
|---|---|---|---|---|
| 9 | Lecture 9: Orthogonality, Pythagoras, orthogonal systems, orthogonal decomposition | Next lecture, notes exist, not imported | Prerequisite for Gram–Schmidt, QR, SVD | [`docs/lecture_09_orthogonality.md`](../docs/lecture_09_orthogonality.md) |
| B1 | Bridge: Verifying inner products & positive definite matrices | Fixes the exact weak spot (topic 32); needed for Problem 3 and SVD (`A^T A` is PSD) | Problem 3 | Strang 6.2; List_of_Topics "Abstract spaces" item 6 |
| B2 | Bridge: Normed spaces, equivalence of norms, matrix norms | Fixes topic 34 slips; Problem 2 | Problem 2 | Strang 7.2; List_of_Topics items 2a, 2b |
| B3 | Bridge: Metric spaces, equivalent metrics, Cauchy sequences, completeness | Problem 1 is not covered by Lectures 7–11 | Problem 1 | List_of_Topics items 3a, 3b, 4a |
| 10 | Lecture 10: Gram–Schmidt, QR decomposition, spectral decomposition | In the semester list | Prerequisite for Problem 4 | Strang 3.4, 5.5 (Hermitian part, Theorem 5O), 5.6 |
| 11a | Lecture 11 (part 1): SVD and Moore–Penrose pseudoinverse | Problem 4 (20 %) | Problem 4 | Strang 6.3, Appendix C |
| 11b | Lecture 11 (part 2): Applications (robust solutions, matrix approximation, PCA, rank-1 / low-rank) | In the semester list | Consolidates SVD; PCA needs covariance | Strang 6.3 (Application of the SVD), 3.3 |
| P1 | Bridge: Probability spaces, σ-algebras, conditional probability, total probability, Bayes | Both theory questions (20 %) | Theory 1, 2 | List_of_Topics "Probability" items 1–2; Rice Ch. 1 |
| P2 | Stretch: Random variables, expectation, variance, covariance, entropy | Rest of the probability list; covariance matrix for PCA | Not in 2024 midterm; optional | List_of_Topics items 3–10 |
| M | Midterm simulation and cumulative review | Calibration to the 2024 paper | All | Built from the 2024 paper structure |

Book section numbers were checked against the contents page of the supplied PDF
([`Gilbert_Strang_...pdf`](Gilbert_Strang_Linear_Algebra_and_Its_Applicatio_230928_225121.pdf), 545 pages): 3.2 Cosines
and Projections onto Lines (p. 171), 3.3 Projections and Least Squares (p. 180), 3.4 Orthogonal Bases and
Gram–Schmidt (p. 195), 5.5 Complex Matrices (p. 312), 5.6 Similarity Transformations (p. 325), 6.2 Tests for Positive
Definiteness (p. 352), 6.3 Singular Value Decomposition (p. 367), 7.2 Matrix Norm and Condition Number (p. 391); page
numbers are the book's printed page numbers from the contents page.

---

## 4. Order of work (dependencies)

```
9 Orthogonality -> B1 PD matrices / inner products -> B2 Norms -> B3 Metric spaces
      -> 10 Gram-Schmidt, QR, spectral -> 11a SVD, pseudoinverse -> 11b Applications
              -> P1 Probability -> (P2 stretch) -> M Mock midterms
```

Rationale: Lecture 9 is the next unlocked lecture and everything after depends on projections/orthogonality; B1 and B2
come immediately after because the weak spots are fresh and they directly feed Problems 2–3; B3 completes the abstract
spaces block before the decomposition block; SVD is placed after the spectral decomposition because the exam solution
builds SVD from the eigen-decomposition of `A^T A`; probability is independent and goes last before the mocks so it can
be shortened or moved without affecting the linear algebra chain.

Weeks for the platform (chapters unlock in `(week_number, order_index)` order, several documents may share a week):
Lecture 9, B1, B2, B3 → week 9; Lecture 10 → week 10; Lecture 11a/11b → week 11; P1, P2 → week 12; M → week 13.
(Week numbers are only ordering slots. The real calendar is in section 8; the exam is on 18 Dec 2026.)

---

## 5. Sub-tasks

Each sub-task is independent and reviewable on its own. Do them in order; wait for the user's OK after each.

### Sub-task 0 – Baseline diagnostic (dropped)

* **Decision (2026-12-03)**: The user will not import Weeks 1–6 (no Foundation track for Vincent). The diagnostic is
  replaced by the Lecture 7 and 8 results (100 %), which already exercise the prerequisites.
* **Status**: `[x] dropped`

### Sub-task 1 – Chapter 9: Orthogonality (Lecture 9)

* **Intent**: Make the next lecture available; it is ready and only needs importing.
* **Expected outcomes**: A chapter "Lecture 9 …" in Vincent's Current Semester Track (week 9) with topics matching the
  doc sections: orthogonality of vectors/subspaces, Pythagorean theorem, orthogonal and orthonormal systems (incl.
  Gaussian normal equations in orthogonal systems), orthogonal decomposition and its consequences (projection, Cauchy
  inequality, triangle inequality). Chapter unlocks automatically after chapter 7 (already completed).
* **Todo list**:
  1. Import [`docs/lecture_09_orthogonality.md`](../docs/lecture_09_orthogonality.md) via Material Library for Vincent,
     track "current", week 9.
  2. Check the generated topics/lessons/exercises (formulas survive; Examples 1–7 become worked examples).
  3. Make sure the exercise set contains: `U^⊥` computation, Pythagoras with numbers, orthonormal-basis coordinates,
     projection onto a subspace, a proof of the Cauchy inequality from the decomposition.
* **Relevant context**: [`docs/lecture_09_orthogonality.md`](../docs/lecture_09_orthogonality.md) (168 lines, sections
  1–5), `backend/app/services/importer.py`, `content_builder.py`, `source_exercises.py`.
* **Status**: `[~] content built and imported into Vincent's account (study pending)`

### Sub-task 2 – Chapter B1: Verifying inner products and positive definite matrices

* **Intent**: Eliminate Vincent's only systematic error (not checking definiteness) and prepare 2024 Problem 3.
* **Expected outcomes**: Vincent can, for any bilinear form on `R^n` or a matrix space, check linearity, symmetry and
  positive definiteness in a structured way, and can show `<x,y>_A = <Ax,y>` is an inner product for a symmetric
  positive definite `A` (including `A = [[2,1],[1,3]]`).
* **Todo list**:
  1. Write `docs/lecture_B1_positive_definite_and_inner_products.md` with: definition of positive (semi)definite /
     negative / indefinite; tests (eigenvalues, leading principal minors, `x^T A x > 0` by completing squares; Strang
     6.2); the theorem "`<Ax,y>` is an inner product iff `A` is symmetric positive definite"; diagonal weights
     `w1 x1 y1 + w2 x2 y2` with negative `w2` as counter-example (Vincent's failed exercise);
     non-symmetric counter-example; Gram matrix `G = B^T B` is PSD; `A^T A` is PSD (needed for SVD).
  2. Provide worked solution of 2024 Problem 3 in the 5 % / 5 % / 10 % structure.
  3. Create exercises: "is it an inner product? justify" (true/false **with required counter-example** when false),
     definiteness of 2×2 and 3×3 matrices, proof exercises with rubrics, 2–3 numeric items on `tr(B^T A)` (fix of
     attempt 79).
  4. Mark topics with `skill_tags` that the concept layer can map to "inner product" so that weak topic 32 is
     reinforced via spaced repetition.
* **Relevant context**: attempts 70, 71, 79 (section 2.3); 2024 Problem 3; Strang Section 6.2; existing lecture 8
  Section 1.
* **Status**: `[~] content built and imported into Vincent's account (study pending)`

### Sub-task 3 – Chapter B2: Normed spaces, equivalent norms, matrix norms

* **Intent**: Cover 2024 Problem 2 and repair the norm-expansion slips (topic 34).
* **Expected outcomes**: Vincent can prove the norm axioms for `max`-type norms on matrices, show equivalence with
  explicit constants (e.g. `max <= Frobenius <= n·max`), derive `m*, M*` for the symmetric direction, use the
  expansion `|ax + by|^2 = a^2|x|^2 + 2ab<x,y> + b^2|y|^2`, parallelogram law and polarization identity, and
  compute operator norms (1-norm, ∞-norm, spectral norm).
* **Todo list**:
  1. Write `docs/lecture_B2_normed_spaces_and_matrix_norms.md`: norm axioms; `l1`, `l2`, `l∞` and `lp` examples;
     reverse triangle inequality; equivalent norms (definition with `m`, `M`; the relation is an equivalence relation,
     with the proof of symmetry as in the 2024 solution); open/closed balls; norm induced by an inner product;
     parallelogram law, polarization identity; operator norm for square matrices (Strang 7.2).
  2. Worked solution of 2024 Problem 2 (a, b, c).
  3. Exercises: norm axioms for entry-wise norms, finding `m`, `M` between `l1/l2/l∞` on `R^n` and between matrix
     norms, symmetric constants, 3 expansion exercises replicating attempts 75 and 83 with varied numbers, operator
     norm computations for 2×2 matrices.
* **Relevant context**: attempts 75, 83 (section 2.3); 2024 Problem 2; List_of_Topics items 2a, 2b; Strang 7.2 incl.
  problems 18–20 (referenced in the topic list); [`docs/lecture_08_inner_product_spaces.md`](../docs/lecture_08_inner_product_spaces.md) Section 3.
* **Status**: `[~] content built and imported into Vincent's account (study pending)`

### Sub-task 4 – Chapter B3: Metric spaces and equivalent metrics

* **Intent**: Cover 2024 Problem 1, which is not part of Lectures 7–11.
* **Expected outcomes**: Vincent can verify metric axioms (incl. triangle inequality for `d* = d^(1/p)`-type
  constructions, using subadditivity of concave powers), recognise standard examples (discrete, taxicab, Hamming,
  norm-induced), define equivalent metrics and refute equivalence with a limit argument, and state Cauchy sequence /
  completeness.
* **Todo list**:
  1. Write `docs/lecture_B3_metric_spaces.md`: metric axioms; examples listed in List_of_Topics 3a; induced metric of a
     norm; metrics `d` and `d^α` (0 < α < 1) and the inequality `(a+b)^α <= a^α + b^α`; equivalence of metrics and the
     non-equivalence argument from the 2024 solution; Cauchy sequences, completeness, a non-complete example;
     brief mention of Banach/Hilbert spaces (4a) – definitions only.
  2. Worked solution of 2024 Problem 1 (a, b); check the exponent in the original PDF first (section 1.1 note).
  3. Exercises: "show `d*` is a metric" for several `d*`, determine equivalence (both directions: equivalent with
     constants, or not by a sequence/limit), taxicab vs. Euclidean constants, discrete metric facts.
* **Relevant context**: 2024 Problem 1 and its solution; List_of_Topics items 3a, 3b, 4a and the Wikipedia links
  listed there (metric space, Hamming distance, Cauchy sequence).
* **Status**: `[~] content built and imported into Vincent's account (study pending)`

### Sub-task 5 – Chapter 10: Gram–Schmidt, QR and spectral decomposition (Lecture 10)

* **Intent**: Cover Lecture 10 and build the orthogonal toolkit needed for SVD.
* **Expected outcomes**: Vincent can run Gram–Schmidt on 2–3 vectors by hand, obtain `A = QR`, state and apply the
  spectral theorem for real symmetric matrices (`A = Q Λ Q^T`, orthonormal eigenbasis), and write a symmetric 2×2/3×3
  matrix as a sum of rank-1 projections `Σ λ_i q_i q_i^T`.
* **Todo list**:
  1. Write `docs/lecture_10_gram_schmidt_qr_spectral.md` following [`list-of-topics.txt`](list-of-topics.txt)
     Lecture 10: construction of an orthogonal basis from generating vectors (also with dependent vectors), QR
     decomposition, spectral decomposition. Use Strang 3.4 (Gram–Schmidt, orthogonal matrices), 5.5 (Theorem 5O,
     principal axis theorem), 5.6 (diagonalizing symmetric matrices).
  2. Exercises: Gram–Schmidt in `R^3` and in a function space with a given inner product; QR of 2×2 and 3×2 matrices;
     spectral decomposition of 2×2 symmetric matrices with full eigen-computation (this is the skill used in SVD).
  3. Include "generating vectors that are linearly dependent" because the SVD case in 2024 Problem 4 has a zero
     singular value (analogous situation: no meaningful vector to normalise).
* **Relevant context**: Lecture 10 in `list-of-topics.txt`; `docs/lecture_09_*.md` Section 4 (orthogonal
  decomposition); List_of_Topics items 31–33, 36 of the "Linear maps" section.
* **Status**: `[~] content built and imported into Vincent's account (study pending)`

### Sub-task 6 – Chapter 11a: Singular value decomposition and Moore–Penrose pseudoinverse (Lecture 11, part 1)

* **Intent**: Cover 2024 Problem 4 (20 % of the paper) fully, by hand, without software.
* **Expected outcomes**: Vincent can compute `A^T A`, its eigenvalues/eigenvectors, `Σ`, `V`, `U` (using
  `u_i = A v_i / sigma_i` and completing with an orthonormal vector when `sigma_i = 0`), assemble `A = U Σ V^T`, and
  obtain `A+ = V Σ+ U^T`; he knows that `u_2` is a free choice in the rank-1 case and that `A+` does not depend on it
  (as the 2024 solution shows with two choices).
* **Todo list**:
  1. Write `docs/lecture_11a_svd_pseudoinverse.md`: existence and construction of SVD; singular values as square roots
     of eigenvalues of `A^T A`; rank and SVD; full vs. reduced SVD; Moore–Penrose pseudoinverse definition and formula
     `A+ = V Σ+ U^T`; properties (the four Penrose conditions); special cases (invertible `A`, full column rank
     `A+ = (A^T A)^-1 A^T`).
  2. Worked solution of 2024 Problem 4 with the printed numbers (`A = [[-4,6],[2,-3]]`, eigenvalues `65, 0` of
     `A^T A = [[20,-30],[-30,45]]`, `A+ = (1/65)·[[-4,2],[6,-3]]`).
  3. Exercises: 2×2 SVDs of rank 1 and rank 2 (integer entries so that eigenvalues are clean), pseudoinverse from SVD,
     verification of the Penrose conditions, 3×2 / 2×3 example, "which choices are free" questions.
  4. Automatic grading: entries are exact fractions/radicals; use matrix-valued answers (SymPy entry-wise comparison),
     and for `U` accept either valid sign/choice by checking `U Σ V^T = A` rather than comparing `U`.
* **Relevant context**: 2024 Problem 4 solution (page 2–3 of the PDF); Strang 6.3 and Appendix C; List_of_Topics
  items 5, 7 in "Abstract spaces". Answer evaluation: [`backend/app/services/mathcheck.py`](../backend/app/services/mathcheck.py),
  `questions.py`.
* **Status**: `[~] content built and imported into Vincent's account (study pending)`

### Sub-task 7 – Chapter 11b: Applications of SVD (Lecture 11, part 2)

* **Intent**: Cover the remaining Lecture 11 bullet points at the depth a midterm could ask.
* **Expected outcomes**: Vincent can use `A+ b` as the minimum-norm least-squares solution (robust solution of
  `A x = b`), write the best rank-`k` approximation from the SVD (Eckart–Young statement), do rank-1 updates /
  rank-1 decomposition `A = Σ σ_i u_i v_i^T`, describe PCA as the SVD / eigen-decomposition of the (centred) covariance
  matrix, and state the principle of iterative solution methods.
* **Todo list**:
  1. Write `docs/lecture_11b_svd_applications.md` with the topics of Lecture 11 "Applications".
  2. Link least squares to the Gaussian normal equations Vincent already knows (Lecture 8 Section 5, topic 36) and to
     orthogonal projection (Lecture 9).
  3. Exercises: minimum-norm least-squares for an under- and over-determined 2×2/3×2 system, best rank-1
     approximation of a 2×2 matrix with error `sigma_2`, tiny PCA example (3–4 data points in `R^2`).
  4. Mark PCA covariance parts as depending on P2 (covariance), but keep the chapter solvable without P2 by giving
     the covariance matrix explicitly.
* **Relevant context**: Lecture 11 in `list-of-topics.txt`; Strang 6.3 (Application of the SVD), 3.3; List_of_Topics
  "Abstract spaces" items 5 and 7.
* **Status**: `[~] content built and imported into Vincent's account (study pending)`

### Sub-task 8 – Chapter P1: Probability spaces, conditional probability, Bayes

* **Intent**: Make the two theory questions (20 %) safe points.
* **Expected outcomes**: Vincent can write from memory: the definition of a σ-algebra (contains `Ω`, closed under
  complement and countable union), a measure / probability measure (`P(Ω) = 1`, countable additivity), a probability
  space `(Ω, F, P)`; the definition of conditional probability, independence, the law of total probability for a
  partition, and Bayes' theorem; and can apply them in 2–3 step numeric problems.
* **Todo list**:
  1. Write `docs/lecture_P1_probability_spaces.md` (items 1 and 2 of the probability list; Rice Ch. 1, Feller as
     listed).
  2. Exercises of type "State the definition of …" with a rubric listing the required components (so self-assessment
     is faithful), plus numeric Bayes / total-probability problems and σ-algebra checks on small finite sets.
  3. Add the 2024 Theory 1 and Theory 2 as worked rubrics.
* **Relevant context**: List_of_Topics "Probability spaces, statistics, information theory" items 1–2; 2024 Theory 1,
  2.
* **Status**: `[~] content built and imported into Vincent's account (study pending)`

### Sub-task 9 – Chapter P2 (stretch): Random variables, covariance, entropy

* **Intent**: Cover the rest of the probability list in case this year's midterm goes beyond the 2024 definitions, and
  support PCA.
* **Expected outcomes**: Vincent can work with PMF/PDF/CDF, expected value, variance, Markov's inequality, Bernoulli
  and normal distributions, covariance/correlation and entropy at definition level.
* **Todo list**: write `docs/lecture_P2_random_variables_covariance_entropy.md` (items 3–10 of the probability list)
  with definition-style and short computation exercises. Skip if the user confirms the exam stays at the 2024 level.
* **Relevant context**: List_of_Topics items 3–10 of the probability section; Rice Ch. 2, 4; Cover–Thomas Ch. 2.1.
* **Status**: `[ ] cut (only if ahead of schedule)`

### Sub-task 10 – Chapter M: Midterm simulations and cumulative review

* **Intent**: Calibrate to the exam format and expose remaining weaknesses.
* **Expected outcomes**: At least two full mock midterms with the 2024 structure and weights (metric 20 %, norms 20 %,
  inner product 20 %, SVD + pseudoinverse 20 %, two theory questions 10 % + 10 %), with different numbers and
  variations in the same style (e.g. another metric `d^(1/p)`, another matrix norm pair, another SPD `A`, another
  rank-1 or rank-2 2×2 SVD), plus a rubric-based grading sheet in the 5 / 5 / 10 style.
* **Todo list**:
  1. Write `docs/midterm_mock_1.md`, `docs/midterm_mock_2.md` (and a third if weak topics remain) as a chapter with
     "exam" exercises; the Mini ZH of this chapter uses the standard 10-question engine, so also prepare a paper
     version (full proofs, self-graded with rubric).
  2. Cumulative problem set mixing Lectures 7–11 (similarity/diagonalization of symmetric matrices connecting to
     spectral and SVD; Gram matrix connecting to PSD; projection connecting to pseudoinverse).
  3. After each mock: read weak topics (mastery < 70 %) and assign remedial reading and spaced-repetition reviews.
* **Relevant context**: full 2024 paper structure (section 1.1); `backend/app/services/mastery.py`, `remedial.py`,
  `review.py`.
* **Status**: `[~] content built and imported into Vincent's account (study pending)`

---

## 6. Decisions and open points

| # | Question | Answer (2026-12-03) | Consequence |
|---|---|---|---|
| 1 | Does the midterm also include metric spaces, norm equivalence and probability? | **Yes (confirmed 2026-12-03)** | B1–B3 and P1 are required and scheduled; P2 only if ahead. |
| 2 | Import Weeks 1–6 as Foundation track? | No | Sub-task 0 dropped; no Foundation chapters. |
| 3 | Lecture 10 / 11 source material available? | No | Chapters are written from the Strang sections and `List_of_Topics.pdf` only; no lecturer-specific wording or examples. |
| 4 | Are proof exercises needed? | Unsure | Recommendation below. |
| 5 | Midterm date | **18 December 2026** (today is 3 December 2026) | Dated schedule in section 8; P2 is cut from the main plan. |

**On proof exercises (recommendation).** The 2024 paper is mostly "show that …": Problems 1–3 are 60 % of the points and
Theory 1–2 are "state the definition". So the *skill* is needed. The *machinery* (rubric engine, self-assessment grading)
is not. Instead of a rubric system, each proof exercise gets a short checklist of the steps the grader would give points
for (e.g. 5 % bilinearity / 5 % symmetry / 10 % positive definiteness) and a model solution shown after Vincent has
written his own answer on paper. This keeps the work small. Numeric questions stay auto-graded.

---

## 7. Progress log

| Date | Update |
|---|---|
| 2026-12-03 | Plan created from database state: chapters 6 and 7 completed (100 %), weak topics 32 and 34, no chapters for Lecture 9–11 |
| 2026-12-03 | Answers received: no Foundation import, no Lecture 10/11 notes, midterm on 2026-12-18. Sub-task 0 dropped, dated schedule added (section 8) |
| 2026-12-03 | Platform extended: 20 new leaf topic tags (`pd.*`, `norm.*`, `metric.*`, `gs.*`, `spec.*`, `svd.*`, `prob.*`) with concept statements, algorithms and about 65 exercise generators plus 6 guided families (`generators_midterm.py`); 363 tests pass |
| 2026-12-03 | Imported for Vincent (subject 2, current track) in unlock order: Lecture 9, B1, B2, B3, Lecture 10, Lecture 11a, Lecture 11b, P1, M (`Current_semester_path/import_plan_chapters.py`; no import warnings, no flagged blocks). Lecture 9 is available, the rest unlock in sequence |
| 2026-12-03 | Mock midterms written (paper, not imported): `mock_midterm_1.md`, `mock_midterm_2.md` with solutions and point checklists in `*_solution.md`; numbers verified with SymPy. Sub-task 10 note: the paper mocks replace `docs/midterm_mock_*.md`; chapter M (week 13) is the cumulative review |

---

## 8. Dated schedule (3 December – 18 December 2026) and schedule status

Planning basis: 15 days remain (3 Dec is day 1, the exam is on Fri 18 Dec). The schedule assumes **one chapter per day**
until 11 Dec, then review, two full mock midterms and a light last day. The amount of daily study time is not stated
anywhere, so it is not assumed. Evidence for pace: Lecture 8 went from week creation (10:26) to a passed Mini ZH (12:42)
in about 2 h 15 min. The Lecture 7 chapter was completed 1 min 29 s after the account was created, so it is not a
usable pace measurement.

### 8.1 Schedule

| Day | Date | Planned work | Must be completed by end of day | Mini ZH (80 % pass) |
|---|---|---|---|---|
| Thu | 3 Dec | Lectures 7 and 8 | done | passed, 100 % and 100 % |
| Fri | 4 Dec | Lecture 9 orthogonality (sub-task 1) | Lecture 9 chapter completed | yes |
| Sat | 5 Dec | B1 inner products, positive definite matrices (sub-task 2) | B1 completed | yes |
| Sun | 6 Dec | B2 norms, equivalent norms, matrix norms (sub-task 3) | B2 completed | yes |
| Mon | 7 Dec | B3 metric spaces (sub-task 4) | B3 completed | yes |
| Tue | 8 Dec | Lecture 10 Gram–Schmidt, QR, spectral (sub-task 5) | Lecture 10 completed | yes |
| Wed | 9 Dec | Lecture 11a SVD and pseudoinverse (sub-task 6) | 11a completed | yes |
| Thu | 10 Dec | Lecture 11b SVD applications (sub-task 7) | 11b completed | yes |
| Fri | 11 Dec | P1 probability, conditional probability, Bayes (sub-task 8) | P1 completed | yes |
| Sat | 12 Dec | Buffer: failed Mini ZH retakes and remedial lessons, spaced-repetition reviews, weak topics | all chapters above completed | – |
| Sun | 13 Dec | Mock midterm 1, written, exam format (sub-task 10) | mock 1 written | – |
| Mon | 14 Dec | Check mock 1 against the model solution, drill the lost points | weak topics drilled | – |
| Tue | 15 Dec | Mock midterm 2, written | mock 2 written | – |
| Wed | 16 Dec | Check mock 2, SVD drill by hand, definitions (σ-algebra, probability space, total probability, Bayes) from memory | – | – |
| Thu | 17 Dec | Light day: formula sheet, definitions, no new material | – | – |
| Fri | 18 Dec | **2nd midterm** | – | – |

Rules:
* A chapter is only "done" when its Mini ZH is passed (80 %). Chapters unlock in order, so a missed day delays everything
  after it.
* If Vincent falls behind by one chapter, use 12 Dec (buffer). If he is behind by more, drop P2 (already cut), shorten B3
  to the two exam-relevant parts (axioms and equivalence) and merge 11a/11b into one day. Do **not** cut Lecture 11a
  (SVD, Problem 4) or B1/B2/B3 (Problems 1–3): they carry 80 % of the paper.
* Content has to exist before the day it is needed. Lecture 9 can be imported immediately; B1, B2, B3, Lecture 10,
  Lecture 11a/b and P1 still have to be written, one chapter per day at the latest the evening before.

### 8.2 Status as of 3 December 2026, 13:53

| Check | Result |
|---|---|
| Chapters due by end of 3 Dec (Lecture 7, Lecture 8) | **2 of 2 completed** (both passed with 100 %) |
| Chapters overdue | none |
| Next due | Lecture 9, tomorrow (4 Dec). The notes exist, the chapter is not yet imported for Vincent |
| **Verdict** | **On schedule.** Nothing is late, but the schedule has no slack until 12 Dec |
| Risks | (1) Content for 7 further chapters does not exist yet, so the content pipeline is the bottleneck, not Vincent. (2) His two weak topics (32, 34) can cost a failed Mini ZH in B1/B2. (3) Exam scope is confirmed, so no scope risk remains. |

### 8.3 Refreshing the status

Run `python3 Current_semester_path/schedule_status.py` (optional argument: a date, e.g. `2026-12-05`). It reads
`backend/data/algebra_academy.db`, compares Vincent's completed chapters with the schedule above and prints
`ON SCHEDULE` or `BEHIND by N chapter(s)`. Chapters are matched by a keyword in their title (`Lecture 9`, `B1`, `B2`,
`B3`, `Lecture 10`, `Lecture 11a`, `Lecture 11b`, `P1`), so the imported chapters must carry that keyword in their title.
| 2026-12-03 | Exam scope confirmed: metric spaces, norm equivalence and probability are on the midterm |
