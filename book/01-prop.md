[Previous](first-proof.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](02-fol.md)

<a name="ch-prop"></a>
# 1. Propositional logic and SAT

Start with the last step of the proof on the cover. The clauses $`q(a)`$ and $`\neg q(a)`$ contradict each other regardless of what $`q`$ means. Replace $`q(a)`$ by a single letter $`p`$ and the contradiction remains. Propositional logic studies what follows from this Boolean structure alone.

<a name="sec-la-prop-syntax"></a>
## 1.1 Syntax

**Definition (Propositional formula)**

Fix a set $`\mathcal{P}`$ of **propositional variables** (also called atoms) $`p, q, r, \dots`$. The **formulas** are built by the grammar

```math
F ::= p \mid \top \mid \bot \mid \neg F \mid F \land F \mid F \lor F \mid F \rightarrow F \mid F \leftrightarrow F .
```

$`\top`$ is "true", $`\bot`$ is "false". The connectives are negation, conjunction, disjunction, implication and equivalence. Exclusive or, $`F \oplus G`$, abbreviates $`\neg(F \leftrightarrow G)`$. Binding strength, from strongest to weakest: $`\neg`$, $`\land`$, $`\lor`$, $`\rightarrow`$, $`\leftrightarrow`$. Implication associates to the right: $`p \rightarrow q \rightarrow r`$ is $`p \rightarrow (q \rightarrow r)`$.

A formula is a tree. Its subformulas are the subtrees. A subformula occurs **positively** or **negatively** (its polarity) depending on the number of negations above it, where the left side of an implication counts as one negation. A subformula under an equivalence occurs with both polarities. Polarity matters for clausification ([Section 1.6](01-prop.md#sec-la-tseitin), [Section 4.8](04-normal.md#sec-la-naming)).

<a name="sec-la-assignment"></a>
## 1.2 Semantics: truth assignments

**Definition (Truth assignment)**

A **truth assignment** (or valuation) is a function $`v : \mathcal{P} \to \{0,1\}`$. It extends to all formulas by the truth tables below. Write $`v \models F`$ when $`v(F) = 1`$ and say that $`v`$ **satisfies** $`F`$.

| $`F`$ | $`G`$ | $`\neg F`$ | $`F \land G`$ | $`F \lor G`$ | $`F \rightarrow G`$ | $`F \leftrightarrow G`$ |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 1 | 0 | 0 | 1 | 1 |
| 0 | 1 | 1 | 0 | 1 | 1 | 0 |
| 1 | 0 | 0 | 0 | 1 | 0 | 0 |
| 1 | 1 | 0 | 1 | 1 | 1 | 1 |

**Example (Evaluating a formula)**

Let $`v(p)=1`$ and $`v(q)=0`$. Then $`v(p \rightarrow q) = 0`$, so $`v(\neg(p \rightarrow q)) = 1`$ and $`v(\neg(p \rightarrow q) \lor q) = 1`$.

A formula with $`n`$ variables has $`2^n`$ assignments. Checking all of them (the truth-table method) is correct but exponential.

<a name="sec-la-sat-valid"></a>
## 1.3 Satisfiable, valid and unsatisfiable formulas

**Definition (Satisfiability and validity)**

A formula $`F`$ is **satisfiable** if some assignment satisfies it, **unsatisfiable** if none does, and **valid** (a tautology) if every assignment satisfies it. A set of formulas is satisfiable if a single assignment satisfies all of its members at once.

**Example**

$`p \lor \neg p`$ is valid. $`p \land \neg p`$ is unsatisfiable. $`p \rightarrow q`$ is satisfiable (take $`p=0`$) but not valid (take $`p=1, q=0`$).

**Takeaway (Validity and unsatisfiability are duals)**

$`F`$ is valid if and only if $`\neg F`$ is unsatisfiable. A procedure that detects unsatisfiability therefore also proves validity. Every refutational prover, Vampire included, is built on this fact.

<a name="sec-la-entailment"></a>
## 1.4 Entailment, equivalence and equisatisfiability

**Definition (Logical consequence)**

A set of formulas $`\Gamma`$ **entails** $`F`$, written $`\Gamma \models F`$, if every assignment that satisfies all formulas in $`\Gamma`$ also satisfies $`F`$. Two formulas are **equivalent**, $`F \equiv G`$, if exactly the same assignments satisfy them.

**Theorem (Refutation principle)**

$`\Gamma \models F`$ if and only if $`\Gamma \cup \{\neg F\}`$ is unsatisfiable.

Proof: an assignment that satisfies $`\Gamma \cup \{\neg F\}`$ is exactly an assignment that satisfies $`\Gamma`$ but not $`F`$, that is, a counterexample to $`\Gamma \models F`$.

Clausification needs a weaker notion than equivalence. Two formulas (or sets) are **equisatisfiable** when one is satisfiable exactly when the other is. $`p`$ and $`q`$ are equisatisfiable (both are satisfiable) but not equivalent. The Tseitin transformation ([Section 1.6](01-prop.md#sec-la-tseitin)) and Skolemization ([Section 4.5](04-normal.md#sec-la-skolem)) preserve only equisatisfiability. For a refutational prover that is enough: it only asks whether the set is unsatisfiable.

**Example (Equivalences used everywhere)**

De Morgan: $`\neg(F \land G) \equiv \neg F \lor \neg G`$ and $`\neg(F \lor G) \equiv \neg F \land \neg G`$. Double negation: $`\neg\neg F \equiv F`$. Implication: $`F \rightarrow G \equiv \neg F \lor G`$. Equivalence: $`F \leftrightarrow G \equiv (\neg F \lor G) \land (F \lor \neg G)`$. Distributivity: $`F \lor (G \land H) \equiv (F \lor G) \land (F \lor H)`$.

<a name="sec-la-cnf"></a>
## 1.5 Literals, clauses, CNF and DNF

**Definition (Literal and clause)**

A **literal** is a variable $`p`$ (a positive literal) or its negation $`\neg p`$ (a negative literal). Two literals are **complementary** if one is the negation of the other; $`\overline{L}`$ is the complement of $`L`$. A **clause** is a finite disjunction of literals $`L_1 \lor \dots \lor L_n`$, usually treated as a set. A **unit clause** has exactly one literal. The **empty clause**, written $`\square`$, has no literal and is unsatisfiable.

**Definition (Normal forms)**

A formula is in Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)) if it is a conjunction of clauses, and in Disjunctive Normal Form ([DNF](glossary.md#acr-DNF)) if it is a disjunction of conjunctions of literals. A [CNF](glossary.md#acr-CNF) is usually written as a set of clauses.

Every formula has an equivalent [CNF](glossary.md#acr-CNF) and an equivalent [DNF](glossary.md#acr-DNF): push negations to the atoms with De Morgan and double negation, then distribute. The two forms are asymmetric:

- Satisfiability of a [DNF](glossary.md#acr-DNF) is trivial (one conjunction without complementary literals suffices). Satisfiability of a [CNF](glossary.md#acr-CNF) is the hard problem Boolean satisfiability ([SAT](glossary.md#acr-SAT)).
- Validity of a [CNF](glossary.md#acr-CNF) is trivial (every clause must contain a complementary pair). Validity of a [DNF](glossary.md#acr-DNF) is hard.

**Example (Exponential blow-up of distribution)**

$`(p_1 \land q_1) \lor (p_2 \land q_2) \lor \dots \lor (p_n \land q_n)`$ has $`2n`$ literal occurrences. Its equivalent [CNF](glossary.md#acr-CNF) contains one clause for each way of picking $`p_i`$ or $`q_i`$ from every conjunction: $`2^n`$ clauses of length $`n`$. This is why provers do not clausify by distribution alone.

<a name="sec-la-tseitin"></a>
## 1.6 The Tseitin transformation

**Definition (Tseitin transformation)**

For each non-atomic subformula $`G`$ introduce a fresh variable $`n_G`$ and the defining equivalence $`n_G \leftrightarrow G'`$, where $`G'`$ is $`G`$ with its immediate subformulas replaced by their names. The result, the name of the whole formula asserted as a unit clause plus the clauses of all definitions, is equisatisfiable with the input and has linear size.

**Example (Tseitin on $`(p \land q) \lor r`$)**

Name $`n \leftrightarrow (p \land q)`$. Its clauses are $`\neg n \lor p`$, $`\neg n \lor q`$ and $`n \lor \neg p \lor \neg q`$. The top formula becomes the clause $`n \lor r`$. Any model of the four clauses satisfies $`(p \land q) \lor r`$; any model of $`(p \land q) \lor r`$ extends to the clauses by setting $`n := p \land q`$.

**Takeaway (Polarity halves the definitions (Plaisted and Greenbaum))**

If $`G`$ occurs only positively, the implication $`n_G \rightarrow G'`$ is enough; if only negatively, $`G' \rightarrow n_G`$ is enough. In the example $`n`$ occurs positively, so the clause $`n \lor \neg p \lor \neg q`$ can be dropped. The full equivalence is needed only for subformulas under $`\leftrightarrow`$ or $`\oplus`$.

**In Vampire**

The same idea at first-order level is naming, described in [Section 4.8](04-normal.md#sec-la-naming). [`Shell/Naming.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Naming.cpp) introduces a one-sided definition $`\neg n(\bar x) \lor F(\bar x)`$ and a two-sided one only for subformulas under an equivalence.

<a name="sec-la-np"></a>
## 1.7 Complexity: SAT is NP-complete

**Theorem (Cook 1971, Levin 1973)**

Boolean satisfiability ([SAT](glossary.md#acr-SAT)), the satisfiability problem for propositional formulas in Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)), is Nondeterministic Polynomial time ([NP](glossary.md#acr-NP))-complete. Consequently propositional validity is complement of NP ([coNP](glossary.md#acr-coNP))-complete.

[SAT](glossary.md#acr-SAT) is in [NP](glossary.md#acr-NP) because a satisfying assignment is a certificate that can be checked in linear time. Every problem in [NP](glossary.md#acr-NP) reduces to it. No polynomial algorithm is known, and none exists unless P = [NP](glossary.md#acr-NP). In practice, modern solvers decide industrial instances with millions of clauses, because real instances have structure that conflict-driven search exploits ([Section 1.10](01-prop.md#sec-la-cdcl)).

<a name="sec-la-prop-resolution"></a>
## 1.8 Propositional resolution

**Definition (Resolution rule)**

From two clauses that contain a complementary pair, derive their **resolvent**:

```math
\frac{C \lor p \qquad D \lor \neg p}{C \lor D}\;(\text{\rul{resolution}})
```

The rule is sound: any assignment that satisfies both premises satisfies the conclusion, because either $`p`$ is false and $`C`$ holds, or $`p`$ is true and $`D`$ holds. Resolving $`p`$ against $`\neg p`$ gives $`\square`$.

**Theorem (Refutational completeness of propositional resolution)**

A finite set of clauses $`S`$ is unsatisfiable if and only if $`\square`$ can be derived from $`S`$ by resolution.

**Example (A resolution refutation)**

$`S = \{\, p \lor q,\ \neg p \lor q,\ p \lor \neg q,\ \neg p \lor \neg q \,\}`$.
Resolve $`p \lor q`$ with $`\neg p \lor q`$ on $`p`$: $`q`$. Resolve $`p \lor \neg q`$ with $`\neg p \lor \neg q`$: $`\neg q`$. Resolve $`q`$ with $`\neg q`$: $`\square`$. So $`S`$ is unsatisfiable.

A set is **saturated** under resolution when every resolvent of its clauses is already in it (or is a tautology). A saturated set without $`\square`$ is satisfiable. This is the propositional seed of the saturation idea that Vampire is built on ([Chapter 7](07-superposition.md#ch-superposition)).

Resolution proofs can be long: Haken (1985) proved that every resolution refutation of the pigeonhole formulas (put $`n+1`$ pigeons in $`n`$ holes) has exponential size. Resolution is complete, not efficient on every input.

**In Vampire (Resolution as preprocessing)**

The Davis-Putnam idea of eliminating a variable by replacing all clauses on it with all their resolvents survives in Vampire as [`--predicate_elimination`](29-option-reference.md#opt-predicate_elimination) ([`-pel`](29-option-reference.md#opt-predicate_elimination), default `off`), which eliminates predicates after clausification (Khasidashvili and Korovin, 2016).

<a name="sec-la-dpll"></a>
## 1.9 The DPLL procedure

**Definition (DPLL)**

The Davis--Putnam--Logemann--Loveland procedure ([DPLL](glossary.md#acr-DPLL)) procedure (Davis, Putnam, Logemann, Loveland, 1962) decides satisfiability of a clause set by depth-first search over partial assignments, simplifying the clauses after each choice.

It uses three steps:

- Unit propagation. If a clause has all literals false except one unassigned literal $`L`$, then $`L`$ must be true. Set it and repeat. Also called Boolean Constraint Propagation ([BCP](glossary.md#acr-BCP)).
- Pure literal elimination. If a variable occurs with one polarity only, set it to satisfy those occurrences.
- Splitting. Otherwise pick an unassigned variable $`p`$ (a **decision**), try $`p = 1`$, and if that leads to a conflict, backtrack and try $`p = 0`$.

```text
DPLL(S, v):
  v := unit_propagate(S, v)
  if some clause is false under v: return UNSAT
  if every clause is true under v:  return SAT
  pick an unassigned p
  return DPLL(S, v + {p=1}) or DPLL(S, v + {p=0})
```

**Example (DPLL run)**

$`S = \{\, \neg p \lor q,\ \neg q \lor r,\ \neg r \lor \neg p,\ p \lor s \,\}`$. Decide $`p = 1`$. Propagate $`q = 1`$ from the first clause, $`r = 1`$ from the second; the third clause $`\neg r \lor \neg p`$ is now false: conflict. Backtrack, set $`p = 0`$. Propagate $`s = 1`$ from the fourth clause. All clauses are true: satisfiable with $`p=0, s=1`$.

<a name="sec-la-cdcl"></a>
## 1.10 CDCL: conflict-driven clause learning

Conflict-Driven Clause Learning ([CDCL](glossary.md#acr-CDCL)) is Davis--Putnam--Logemann--Loveland procedure ([DPLL](glossary.md#acr-DPLL)) plus learning. It is the algorithm inside MiniSat, CaDiCaL and every other competitive Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver.

<a name="sec-la-implication-graph"></a>
### 1.10.1 Decision levels and the implication graph

Each decision opens a new **decision level**. Every propagated literal records its reason, the clause that forced it. Literals as nodes and reasons as edges form the **implication graph**. A **conflict** is a clause whose literals are all false.

<a name="sec-la-learning"></a>
### 1.10.2 Conflict analysis and learned clauses

At a conflict the solver walks backwards through the implication graph and resolves the conflicting clause with the reasons of its literals, until the result contains exactly one literal assigned at the current decision level. That literal is the first Unique Implication Point ([UIP](glossary.md#acr-UIP)). The result is the **learned clause**. It is a logical consequence of the input, because it was obtained by resolution steps, and it is added to the clause set so the same conflict cannot recur.

**Example (Learning from the DPLL run above)**

The conflict clause is $`\neg r \lor \neg p`$. Its literal $`\neg r`$ was falsified by $`r`$, whose reason is $`\neg q \lor r`$; resolving gives $`\neg q \lor \neg p`$. $`q`$ has reason $`\neg p \lor q`$; resolving gives $`\neg p`$. Only one literal of the current level remains, so the learned clause is the unit $`\neg p`$: no model has $`p = 1`$.

<a name="sec-la-backjump"></a>
### 1.10.3 Non-chronological backjumping

The solver jumps back to the second-highest decision level that occurs in the learned clause (level 0 for a unit), not merely one level up. There the learned clause is unit and propagates immediately. This skips whole subtrees that [DPLL](glossary.md#acr-DPLL) would explore again.

<a name="sec-la-watched"></a>
### 1.10.4 Watched literals

Unit propagation dominates the running time. Each clause watches two of its non-false literals. A clause needs attention only when one of its watched literals becomes false; then the solver looks for a replacement watch, and if none exists the clause is unit or conflicting. Backtracking needs no work on the watches.

<a name="sec-la-restarts"></a>
### 1.10.5 Heuristics and restarts

Branching uses Variable State Independent Decaying Sum ([VSIDS](glossary.md#acr-VSIDS)): bump the activity of variables in each learned clause and decay all activities, so the search focuses on recent conflicts. Phase saving reuses the last value of a variable. Restarts periodically drop all decisions but keep the learned clauses. Learned clauses are deleted when they stop being useful.

**Takeaway (CDCL produces resolution proofs)**

Every learned clause is a resolvent chain. When a [CDCL](glossary.md#acr-CDCL) solver answers unsatisfiable, its learned clauses form a resolution refutation. Solvers can emit it in the Deletion Resolution Asymmetric Tautology ([DRAT](glossary.md#acr-DRAT)) format for independent checking.

<a name="sec-la-sat-in-vampire"></a>
## 1.11 SAT solvers in Vampire

**In Vampire (Which solvers, and what for)**

Vampire talks to Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solvers through the interface `SAT::SATSolver` ([`SAT/SATSolver.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/SAT/SATSolver.hpp)). The option [`--sat_solver`](29-option-reference.md#opt-sat_solver) ([`-sas`](29-option-reference.md#opt-sat_solver)) picks one of:

- `minisat` (default): MiniSat, bundled as source in [`Minisat/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/Minisat/), wrapped by [`SAT/MinisatInterfacing.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/SAT/MinisatInterfacing.cpp);
- `cadical`: CaDiCaL, a git submodule (version 2.1.3 in the current build), wrapped by [`SAT/CadicalInterfacing.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/SAT/CadicalInterfacing.cpp);
- `z3`: the Z3 Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) solver, only in builds linked to Z3, wrapped by [`SAT/Z3Interfacing.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/SAT/Z3Interfacing.cpp).

The chosen solver serves two consumers. Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) ([Chapter 20](20-avatar.md#ch-avatar)) uses it to choose which clause components are asserted. Finite model building ([Chapter 23](23-fmb.md#ch-fmb)) uses it to solve the ground encoding at fixed domain sizes. `SAT::ProofProducingSATSolver` wraps the solver and records which premises were asserted, so that the [AVATAR](glossary.md#acr-AVATAR) part of a proof can be reconstructed.

A third, separate use: SAT-based subsumption in [`SATSubsumption/SATSubsumptionAndResolution.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/SATSubsumption/SATSubsumptionAndResolution.cpp) encodes "does clause $`C`$ subsume clause $`D`$?" as a small [SAT](glossary.md#acr-SAT) problem and solves it with its own embedded solver in [`SATSubsumption/subsat/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/SATSubsumption/subsat/).

[Previous](first-proof.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](02-fol.md) · [Edit source](../chapters/logic/01-prop.tex)
