[Previous](19-indexing.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](21-theories.md)

<a name="ch-avatar"></a>
# 20. AVATAR

<a name="sec-sb-avatar-idea"></a>
## 20.1 The idea

**Definition (AVATAR)**

Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) (Voronkov, International Conference on Computer Aided Verification ([CAV](glossary.md#acr-CAV)) 2014) splits clauses into variable-disjoint *components*, gives each component a propositional name, and lets a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver choose which components to assume. The superposition engine then reasons only with the assumed components and their consequences. Contradictions found by the engine become propositional clauses that force the [SAT](glossary.md#acr-SAT) solver to choose differently.

A clause $`C_1 \lor C_2`$ whose parts share no variables is, read with its universal quantifiers, the disjunction $`(\forall \bar x\, C_1) \lor (\forall \bar y\, C_2)`$. The prover may treat each disjunct as a separate case. Before [AVATAR](glossary.md#acr-AVATAR), splitting either branched with backtracking (as in SPASS) or used naming tricks without backtracking (Riazanov and Voronkov, 2001). [AVATAR](glossary.md#acr-AVATAR) moves all case reasoning into a [SAT](glossary.md#acr-SAT) solver, which is far better at it than a saturation loop.

**Example (A split in a real run)**

Axioms $`(\forall x\, p(x)) \lor (\forall y\, q(y))`$, $`p(x) \to r(x)`$, $`q(x) \to r(x)`$; conjecture $`r(c)`$. The default strategy produces:

```text
9. p(X0) | q(X1) [cnf_transformation 1]
14. 1 <=> ! [X1] : q(X1) [avatar_definition]
15. q(X1) <- (1) [avatar_component_clause 14]
17. 2 <=> ! [X0] : p(X0) [avatar_definition]
18. p(X0) <- (2) [avatar_component_clause 17]
19. 1 | 2 [avatar_split_clause 9,17,14]
20. r(X0) <- (2) [resolution 10,18]
21. $false <- (2) [resolution 20,12]
22. ~2 [avatar_contradiction_clause 21]
23. r(X0) <- (1) [resolution 15,11]
24. $false <- (1) [resolution 23,12]
25. ~1 [avatar_contradiction_clause 24]
s1. 1 | 2 [sat_conversion 19]
s2. ~2 [sat_conversion 22]
s3. ~1 [sat_conversion 25]
s4. # [rat s1,s2,s3]
26. $false [avatar_sat_refutation s4]
```

Clause 9 has two components with disjoint variables. They get names 2 ($`p(X0)`$) and 1 ($`q(X1)`$), and the [SAT](glossary.md#acr-SAT) solver receives $`1 \lor 2`$. The notation `<- (2)` means "this clause holds under the assumption 2". Under assumption 2 the engine derives `$false`, so the [SAT](glossary.md#acr-SAT) solver learns $`\neg 2`$; under 1 it learns $`\neg 1`$. The [SAT](glossary.md#acr-SAT) clauses $`1\lor 2`$, $`\neg 2`$, $`\neg 1`$ are propositionally unsatisfiable (`s4`, the empty [SAT](glossary.md#acr-SAT) clause `#`), which is the refutation. The option [`--show_splitting`](29-option-reference.md#opt-show_splitting) shows the same run from [AVATAR](glossary.md#acr-AVATAR)'s side:

```text
[AVATAR] split a clause: 9. p(X0) | q(X1) [cnf_transformation 1]
[AVATAR] recomputeModel: + 2,	 -
[AVATAR] proved 18. p(X0) <- (2) [avatar_component_clause 17]
[AVATAR] recomputeModel: + 1,	 - 2,
[AVATAR] proved 15. q(X1) <- (1) [avatar_component_clause 14]
```

<a name="sec-sb-avatar-components"></a>
## 20.2 Components, names and split sets

**Definition (Component, name, split set)**

A **component** is a maximal subset of a clause's literals connected by shared variables. Its **name** is a propositional variable; the **split set** of a derived clause is the set of component names it depends on, written after `<-` in proofs. A clause holds whenever all names in its split set are true.

**In Vampire (The splitting code)**

Everything lives in [`Saturation/Splitter.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/Splitter.cpp).

- `Splitter::getComponents` finds components with union-find (`IntUnionFind`) over literal indices: two literals are joined when they share a variable. One component means the clause cannot be split.
- `Splitter::tryGetComponentNameOrAddNew` first looks for an existing name in a variant index of components (`HashingClauseVariantIndex`), so the same component derived twice gets the same name.
- A *ground* single-literal component is named by the Boolean satisfiability ([SAT](glossary.md#acr-SAT)) variable of its atom through `SAT2FO`; its negation gets the complementary name. With [`--avatar_add_complementary`](29-option-reference.md#opt-avatar_add_complementary) ([`-aac`](29-option-reference.md#opt-avatar_add_complementary), default `ground`) the complementary component is created at the same time. A non-ground component gets a fresh [SAT](glossary.md#acr-SAT) variable.
- Names are `SplitLevel`s: even numbers for positive [SAT](glossary.md#acr-SAT) literals, odd for negative. The record `_db[name]` is a `SplitRecord` with the component clause, its `children` (clauses whose split set contains the name), its `reduced` clauses (conditional deletions, below) and an `active` flag.
- `Splitter::buildAndInsertComponentClause` creates the definition formula (`avatar_definition`, for example `2 <=> ! [X0] : p(X0)`) and the component clause, whose split set is just its own name.

When a clause $`C = C_1 \lor \dots \lor C_n`$ with split set $`\{d_1,\dots,d_k\}`$ is split, Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) adds the [SAT](glossary.md#acr-SAT) clause

```math
\neg d_1 \lor \dots \lor \neg d_k \lor c_1 \lor \dots \lor c_n
```

where $`c_i`$ names $`C_i`$, and removes $`C`$ from the first-order search. The first-order record of this step is the `avatar_split_clause` formula.

### 20.2.1 Non-splittable clauses

A clause with one component is normally kept in the first-order search. [`--avatar_nonsplittable_components`](29-option-reference.md#opt-avatar_nonsplittable_components) ([`-anc`](29-option-reference.md#opt-avatar_nonsplittable_components), default `known`) controls an exception: if the clause is a variant of a component that already has a name $`c`$, [AVATAR](glossary.md#acr-AVATAR) adds the [SAT](glossary.md#acr-SAT) clause $`\neg d_1 \lor \dots \lor \neg d_k \lor c`$ and drops the clause, letting the model decide whether to assert the component. `all` also introduces new names for unnamed non-splittable clauses; `all_dependent` does so only for clauses that depend on some split; `none` disables it. [`--cleave_nonsplittables`](29-option-reference.md#opt-cleave_nonsplittables) ([`-cn`](29-option-reference.md#opt-cleave_nonsplittables)) additionally conjectures single-literal strengthenings of non-splittable clauses, which sometimes helps reach a finite saturation.

<a name="sec-sb-avatar-sat"></a>
## 20.3 The SAT side

`SplittingBranchSelector` owns the Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver. `init()` builds it from options:

- [`--sat_solver`](29-option-reference.md#opt-sat_solver) ([`-sas`](29-option-reference.md#opt-sat_solver)): `minisat` (default), `cadical`, or `z3`. With Z3, ground components are passed as first-order literals, so the model respects arithmetic and other theories (this is Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) modulo theories). [`--sat_fallback_for_smt`](29-option-reference.md#opt-sat_fallback_for_smt) runs MiniSat alongside in case Z3 answers unknown. On higher-order problems Z3 is replaced by MiniSat.
- [`--avatar_minimize_model`](29-option-reference.md#opt-avatar_minimize_model) ([`-amm`](29-option-reference.md#opt-avatar_minimize_model), default on) wraps the solver in a `MinimizingSolver` that turns unneeded assignments into don't-cares, so fewer components are asserted.
- [`--avatar_congruence_closure`](29-option-reference.md#opt-avatar_congruence_closure) ([`-acc`](29-option-reference.md#opt-avatar_congruence_closure)) adds a `ShortConflictMetaDP` over `SimpleCongruenceClosure`: ground equalities in the model are checked for consistency with the theory of equality, and conflicts go back to the solver as clauses.
- Every solver is wrapped in `ProofProducingSATSolver`, which remembers the clauses it was given so a refutation can be reconstructed.

[`--avatar_literal_polarity_advice`](29-option-reference.md#opt-avatar_literal_polarity_advice) ([`-alpa`](29-option-reference.md#opt-avatar_literal_polarity_advice)) tells the solver which polarity to try first for component variables.

<a name="sec-sb-avatar-model"></a>
## 20.4 Model updates and backtracking

New Boolean satisfiability ([SAT](glossary.md#acr-SAT)) clauses do not change the model at once. At the end of each unprocessed loop, `SaturationAlgorithm::onAllProcessed` calls `Splitter::onAllProcessed`, which, if clauses were added since the last time, calls `recomputeModel`: solve, check congruence-closure conflicts, then compare the new assignment with the current one. The result is two lists of names: components to add and components to remove.

- Adding a component `Splitter::addComponents` marks the record active and puts the component clause back into the search (with `add` at its default, `large`, previously kept children are restored instead, see below).
- Removing a component `Splitter::removeComponents` removes from active and passive every clause in `children`, since they depended on the assumption, and then *unfreezes* clauses that were deleted only because of this assumption.

[`--avatar_delete_deactivated`](29-option-reference.md#opt-avatar_delete_deactivated) ([`-add`](29-option-reference.md#opt-avatar_delete_deactivated)) decides what happens to children of a deactivated component. With `on` they are deleted and must be re-derived if the component returns. With `off` they are all kept and restored on reactivation. With `large` (the default) a child is kept only if it is no heavier than one of the components it depends on.

<a name="sec-sb-avatar-conditional"></a>
## 20.5 Conditional reductions

**Definition (Conditional reduction)**

A simplification is **conditional** when its premises depend on component names that the simplified clause does not depend on. The deletion is then valid only while those components are assumed.

`Splitter::onClauseReduction` computes the union of the premises' split sets minus the split set of the reduced clause. If the difference is empty, the reduction is unconditional. Otherwise the clause is *frozen*: it is recorded in the `reduced` list of every name in the difference. When one of those components is later removed, `removeComponents` puts the frozen clause back into the search (unless a later reduction invalidated the record, checked by a timestamp). This is what makes Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) sound and complete without the prover ever explicitly backtracking.

<a name="sec-sb-avatar-refutation"></a>
## 20.6 Empty clauses and the final refutation

An empty clause with a non-empty split set $`\{d_1,\dots,d_k\}`$ is a contradiction under those assumptions. `Splitter::handleEmptyClause` adds the Boolean satisfiability ([SAT](glossary.md#acr-SAT)) clause $`\neg d_1 \lor \dots \lor \neg d_k`$ (`avatar_contradiction_clause`) and the search continues. When the [SAT](glossary.md#acr-SAT) solver reports unsatisfiable, `SplittingBranchSelector::handleSatRefutation` builds an empty first-order clause whose inference is `avatar_sat_refutation`, carrying the [SAT](glossary.md#acr-SAT) refutation; with [`--minimize_sat_proofs`](29-option-reference.md#opt-minimize_sat_proofs) ([`-msp`](29-option-reference.md#opt-minimize_sat_proofs), default on) the premises are minimised first. The proof then shows the [SAT](glossary.md#acr-SAT) steps with numbers `s1`, `s2`, ...: `sat_conversion` links a [SAT](glossary.md#acr-SAT) clause to its first-order origin, and a step marked `rat` is a propositional consequence of the listed [SAT](glossary.md#acr-SAT) clauses.

<a name="sec-sb-avatar-options"></a>
## 20.7 AVATAR options

| **Option (default)** | **Effect** |
| --- | --- |
| [`--avatar`](29-option-reference.md#opt-avatar), [`-av`](29-option-reference.md#opt-avatar) (on) | Use Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) at all. |
| [`--sat_solver`](29-option-reference.md#opt-sat_solver), [`-sas`](29-option-reference.md#opt-sat_solver) (minisat) | Boolean satisfiability ([SAT](glossary.md#acr-SAT)) backend: minisat, cadical, z3. |
| [`--split_at_activation`](29-option-reference.md#opt-split_at_activation), [`-sac`](29-option-reference.md#opt-split_at_activation) (off) | Split when a clause is activated instead of when it enters passive. |
| [`--avatar_add_complementary`](29-option-reference.md#opt-avatar_add_complementary), [`-aac`](29-option-reference.md#opt-avatar_add_complementary) (ground) | Create the complementary ground component together with a ground component. |
| [`--avatar_nonsplittable_components`](29-option-reference.md#opt-avatar_nonsplittable_components), [`-anc`](29-option-reference.md#opt-avatar_nonsplittable_components) (known) | Treatment of non-splittable clauses ([Section 20.2](20-avatar.md#sec-sb-avatar-components)). |
| [`--avatar_delete_deactivated`](29-option-reference.md#opt-avatar_delete_deactivated), [`-add`](29-option-reference.md#opt-avatar_delete_deactivated) (large) | Keep or delete children of deactivated components. |
| [`--avatar_minimize_model`](29-option-reference.md#opt-avatar_minimize_model), [`-amm`](29-option-reference.md#opt-avatar_minimize_model) (on) | Minimise the [SAT](glossary.md#acr-SAT) model. |
| [`--avatar_congruence_closure`](29-option-reference.md#opt-avatar_congruence_closure), [`-acc`](29-option-reference.md#opt-avatar_congruence_closure) (off) | Equality reasoning on ground components. |
| [`--avatar_literal_polarity_advice`](29-option-reference.md#opt-avatar_literal_polarity_advice), [`-alpa`](29-option-reference.md#opt-avatar_literal_polarity_advice) (none) | Phase hint for component variables. |
| [`--avatar_turn_off_time_frac`](29-option-reference.md#opt-avatar_turn_off_time_frac), [`-atotf`](29-option-reference.md#opt-avatar_turn_off_time_frac) (1) | Stop creating new splits after this fraction of the time, to fight [AVATAR](glossary.md#acr-AVATAR)'s dynamic incompleteness. |
| [`--cleave_nonsplittables`](29-option-reference.md#opt-cleave_nonsplittables), [`-cn`](29-option-reference.md#opt-cleave_nonsplittables) (off) | Conjecture single-literal components. |
| [`--nonliterals_in_clause_weight`](29-option-reference.md#opt-nonliterals_in_clause_weight), [`-nicw`](29-option-reference.md#opt-nonliterals_in_clause_weight) (off) | Count the split set in the selection weight. |
| [`--avatar_split_queue`](29-option-reference.md#opt-avatar_split_queue), [`-avsq`](29-option-reference.md#opt-avatar_split_queue) (off) | Split passive queues by split-set size. |
| [`--show_splitting`](29-option-reference.md#opt-show_splitting) (off), [`--export_avatar`](29-option-reference.md#opt-export_avatar) | Trace [AVATAR](glossary.md#acr-AVATAR); export the [SAT](glossary.md#acr-SAT) problems as Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)). |

**Takeaway**

[AVATAR](glossary.md#acr-AVATAR) reasons in two layers that must stay in sync: the [SAT](glossary.md#acr-SAT) model says which components hold, and the clause containers must contain exactly the clauses that are valid under it. Every bug class in this area (a child not removed, a frozen clause not restored, a reduction recorded with the wrong split set) breaks that invariant. The one place where a [SAT](glossary.md#acr-SAT)-clause hash is consumed is the `_already_added` set in `Splitter::handleNonSplittable`; changing that hash value can change the [AVATAR](glossary.md#acr-AVATAR) split counts and with them the search.

[Previous](19-indexing.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](21-theories.md) · [Edit source](../chapters/implementation/20-avatar.tex)
