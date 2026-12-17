[Previous](06-equality.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](08-simplification.md)

<a name="ch-superposition"></a>
# 7. The superposition calculus, redundancy and saturation

Superposition is the calculus inside Vampire. It is resolution plus paramodulation, both restricted by a term ordering and a literal selection function, together with a notion of redundancy that allows deleting clauses during the search. This chapter states the rules exactly, explains why they are complete, and describes the abstract procedure that applies them.

<a name="sec-lb-sup-ingredients"></a>
## 7.1 Ingredients

The calculus is parametrised by two choices:

- a simplification ordering $`\succ`$ on terms that is total on ground terms ([Section 6.6](06-equality.md#sec-lb-reduction-orderings)), extended to literals and clauses ([Section 6.10](06-equality.md#sec-lb-multiset));
- a literal selection function ([Section 7.2](07-superposition.md#sec-lb-selection)).

Inferences are only allowed on *eligible* literals, and only into the *bigger* side of an equation. Every restriction removes inferences that a complete search does not need.

<a name="sec-lb-selection"></a>
## 7.2 Literal selection

**Definition (Selection function)**

A **selection function** maps each clause $`C`$ to a sub-multiset of its literals, the selected literals. It is **well-behaved** if in every clause either at least one negative literal is selected, or all maximal literals are selected (possibly none selected at all, which is read as "use maximality").

**Definition (Eligible literal)**

A literal $`L`$ of clause $`C`$ is **eligible** for an inference with substitution $`\sigma`$ if either $`L`$ is selected in $`C`$, or nothing is selected in $`C`$ and $`L\sigma`$ is maximal in $`C\sigma`$. For a positive literal used as the "from" or "into" premise of a superposition, *strictly* maximal is required.

The intuition: if a clause has a negative literal, the clause is a conditional fact ("if $`A`$ then ..."), and it is enough to resolve away one condition at a time. Selecting one negative literal makes all other literals of that clause invisible to inferences until it is gone. This is the same idea as hyperresolution and the set-of-support strategy, but built into the calculus.

**In Vampire (Selection)**

[`--selection`](29-option-reference.md#opt-selection) ([`-s`](29-option-reference.md#opt-selection)) chooses the function; the default is `10`. The values `2`, `3`, `4`, `10` and `11` are complete: they pick the "best" literal among those allowed by the well-behaved condition. Values `1002`, `1003`, `1004`, `1010`, `1011` are their incomplete relaxations, which often find proofs faster but cannot prove satisfiability. `0` selects everything, `1` is pure maximality, `11` is lookahead selection (select the literal with the fewest inference partners), and a negative value reverses the polarity for non-equality literals. Code: [`Kernel/LiteralSelector.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/LiteralSelector.cpp), [`Kernel/MaximalLiteralSelector.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/MaximalLiteralSelector.cpp), [`Kernel/LookaheadLiteralSelector.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/LookaheadLiteralSelector.cpp).

<a name="sec-lb-sup-rules"></a>
## 7.3 The inference rules

All rules below use premises with disjoint variables (rename apart first) and $`\sigma`$ is a most general unifier (Most General Unifier ([MGU](glossary.md#acr-MGU))). The notation $`L[u]`$ means literal $`L`$ with a distinguished subterm occurrence $`u`$; $`L[r]`$ is the result of replacing that occurrence by $`r`$. "$`a \not\preceq b`$" means $`a \prec b`$ is false, so $`a \succ b`$ or the two are incomparable after instantiation.

<a name="sec-lb-rule-sup"></a>
### 7.3.1 Superposition

**Definition (Superposition into a positive equality)**

```math
\frac{l \simeq r \lor C \qquad s[u] \simeq t \lor D}{(s[r] \simeq t \lor C \lor D)\sigma}
```

with side conditions:

1. $`\sigma = \operatorname{mgu}(l, u)`$ and $`u`$ is not a variable;
1. $`r\sigma \not\succeq l\sigma`$ and $`t\sigma \not\succeq s[u]\sigma`$ (rewrite only the bigger side, into the bigger side);
1. $`(l \simeq r)\sigma`$ is strictly maximal in $`(l \simeq r \lor C)\sigma`$ and nothing is selected in the left premise;
1. $`(s[u] \simeq t)\sigma`$ is strictly maximal in its premise $`\sigma`$ and nothing is selected there.

**Definition (Superposition into a negative literal)**

```math
\frac{l \simeq r \lor C \qquad s[u] \not\simeq t \lor D}{(s[r] \not\simeq t \lor C \lor D)\sigma}
```

with conditions 1 and 3 as above, $`r\sigma \not\succeq l\sigma`$, $`t\sigma \not\succeq s[u]\sigma`$, and $`(s[u] \not\simeq t)\sigma`$ eligible in its premise (selected, or maximal with nothing selected).

**Definition (Superposition into a non-equality literal)**

```math
\frac{l \simeq r \lor C \qquad L[u] \lor D}{(L[r] \lor C \lor D)\sigma}
```

where $`L`$ is a predicate literal $`p(\dots u \dots)`$ or $`\neg p(\dots u \dots)`$, conditions 1 and 3 hold, $`r\sigma \not\succeq l\sigma`$, and $`L\sigma`$ is eligible in its premise (strictly maximal if positive).

The rule never rewrites into a variable position (condition 1), never rewrites a smaller term by a bigger one (condition 2), and only uses the biggest literal of each clause unless a selection says otherwise. Each restriction is needed for efficiency; none of them loses completeness.

<a name="sec-lb-rule-er"></a>
### 7.3.2 Equality resolution

**Definition (Equality resolution)**

```math
\frac{s \not\simeq t \lor C}{C\sigma}\qquad \sigma = \operatorname{mgu}(s,t),\ (s \not\simeq t)\sigma \text{ eligible.}
```

This is resolution with the reflexivity axiom $`x \simeq x`$, built in. With $`\sigma`$ empty it deletes a trivially false literal $`s \not\simeq s`$; Vampire does that case as a simplification (*trivial inequality removal*).

<a name="sec-lb-rule-ef"></a>
### 7.3.3 Equality factoring

**Definition (Equality factoring)**

```math
\frac{s \simeq t \lor s' \simeq t' \lor C}{(t \not\simeq t' \lor s' \simeq t' \lor C)\sigma}
```

with $`\sigma = \operatorname{mgu}(s, s')`$, $`t\sigma \not\succeq s\sigma`$, $`t'\sigma \not\succeq s'\sigma`$, $`(s \simeq t)\sigma`$ maximal in the premise $`\sigma`$, and nothing selected.

Equality factoring only applies to clauses with two positive equations whose bigger sides unify. It is still needed: in the model construction of [Section 7.6.1](07-superposition.md#sec-lb-candidate-model), a clause $`s \simeq t \lor s \simeq t' \lor C`$ cannot produce the rule $`s \to t`$ when $`t`$ and $`t'`$ are already equal, because adding the rule would also make $`s \simeq t'`$ true. The factor $`t \not\simeq t' \lor s \simeq t' \lor C`$ is smaller and covers exactly that case. Without the rule superposition is incomplete.

<a name="sec-lb-rule-res"></a>
### 7.3.4 Binary resolution and factoring

For non-equality atoms the calculus contains ordered *binary resolution* and *factoring* ([Chapter 5](05-resolution.md#ch-resolution)), restricted by the same eligibility conditions:

```math
\frac{A \lor C \qquad \neg A' \lor D}{(C \lor D)\sigma}\qquad
\frac{A \lor A' \lor C}{(A \lor C)\sigma}\qquad \sigma = \operatorname{mgu}(A, A').
```

Formally they are superposition steps if $`A`$ is read as $`A \simeq \top`$, which is how the theory treats predicates.

**In Vampire (Where the rules live)**

[`Inferences/Superposition.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/Superposition.cpp) (all three superposition variants), [`Inferences/EqualityResolution.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/EqualityResolution.cpp), [`Inferences/EqualityFactoring.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/EqualityFactoring.cpp), [`Inferences/BinaryResolution.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/BinaryResolution.cpp), [`Inferences/Factoring.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/Factoring.cpp). Option [`--superposition_from_variables`](29-option-reference.md#opt-superposition_from_variables) (default on) allows superposition from an equation whose bigger side is a variable, which can happen with incomparable sides. [`--binary_resolution`](29-option-reference.md#opt-binary_resolution) (default on) and [`--unit_resulting_resolution`](29-option-reference.md#opt-unit_resulting_resolution) (default off) control the resolution side.

<a name="sec-lb-sup-example"></a>
## 7.4 A worked refutation

The group-theory problem: from left identity, left inverse and associativity, prove right identity $`x \cdot e \simeq x`$. Vampire's actual proof (default options, 0.002 seconds):

```text
7.  sK0 != mult(sK0,e)                              [skolemize 6]
8.  mult(e,X0) = X0                                 [cnf_transformation 1]
9.  e = mult(inv(X0),X0)                            [cnf_transformation 2]
10. mult(mult(X0,X1),X2) = mult(X0,mult(X1,X2))     [cnf_transformation 3]
13. mult(inv(X0),mult(X0,X1)) = mult(e,X1)          [superposition 10,9]
16. mult(inv(X0),mult(X0,X1)) = X1                  [forward_demodulation 13,8]
19. mult(inv(inv(X0)),e) = X0                       [superposition 16,9]
21. mult(X1,X0) = mult(inv(inv(X1)),X0)             [superposition 16,16]
24. mult(X0,e) = X0                                 [forward_demodulation 19,21]
31. sK0 != sK0                                      [superposition 11,24]
32. $false                                          [trivial_inequality_removal 31]
```

Reading it:

- Clause 7 is the negated conjecture after Skolemization: some element $`sK0`$ with $`sK0 \cdot e \not\simeq sK0`$.
- Step 13 superposes $`i(x)\cdot x \simeq e`$ into the subterm $`X0 \cdot X1`$ of associativity's left side: the critical pair of [Section 6.4.3](06-equality.md#sec-lb-critical-pairs).
- Step 16 is a simplification, not an inference: $`e \cdot X1`$ is rewritten to $`X1`$ and clause 13 is replaced.
- Step 21 superposes clause 16 into itself, deriving $`X1\cdot X0 \simeq i(i(X1))\cdot X0`$; step 24 uses it to rewrite clause 19.
- Step 31 rewrites the negated conjecture with the new rule $`x\cdot e \to x`$, giving $`sK0 \not\simeq sK0`$, and the trivial literal is removed: the empty clause `$false`.

<a name="sec-lb-redundancy"></a>
## 7.5 Redundancy

Superposition alone still generates far too much. What makes it practical is that most generated clauses can be *deleted*. The justification is redundancy, due to Bachmair and Ganzinger.

**Definition (Redundant clause)**

A ground clause $`C`$ is **redundant** with respect to a set $`N`$ of ground clauses if there are clauses $`C_1,\dots,C_k \in N`$, each smaller than $`C`$ in the clause ordering, such that $`C_1,\dots,C_k \models C`$. A non-ground clause is redundant with respect to $`N`$ if each of its ground instances is redundant with respect to the ground instances of $`N`$.

**Definition (Redundant inference)**

A ground inference with maximal premise $`C`$ and conclusion $`D`$ is **redundant** with respect to $`N`$ if one of its premises is redundant, or $`D`$ follows from clauses of $`N`$ that are smaller than $`C`$. A non-ground inference is redundant if all its ground instances are.

**Example (Redundancy in practice)**

- A clause subsumed by a smaller one is redundant: $`P(a) \lor Q(b)`$ follows from $`P(a)`$, which is smaller.
- A tautology $`A \lor \neg A \lor C`$ or $`s \simeq s \lor C`$ is redundant: it follows from the empty set.
- After rewriting $`C[l\sigma]`$ to $`C[r\sigma]`$ with $`l \simeq r`$ and $`l\sigma \succ r\sigma`$, the old clause follows from $`C[r\sigma]`$ and $`l\sigma \simeq r\sigma`$; both are smaller (under the conditions of [Section 8.3](08-simplification.md#sec-lb-demodulation)), so the old clause is redundant and can be deleted.

Redundancy is a semantic notion, so it is undecidable in general. Provers use sufficient conditions: subsumption, tautology checks, demodulation. [Chapter 8](08-simplification.md#ch-simplification) lists them.

<a name="sec-lb-saturation"></a>
## 7.6 Saturation and the completeness theorem

**Definition (Saturated set)**

A set of clauses $`N`$ is **saturated up to redundancy** if every inference of the calculus whose premises are in $`N`$ is redundant with respect to $`N`$. In particular, the conclusion of every non-redundant inference is in $`N`$ or is itself redundant.

**Theorem (Refutational completeness of superposition, Bachmair and Ganzinger 1994)**

Let $`\succ`$ be a simplification ordering total on ground terms and the selection function well-behaved. If $`N`$ is saturated up to redundancy and does not contain the empty clause, then $`N`$ is satisfiable in a structure where $`\simeq`$ is identity.

Contrapositive: if $`N`$ is unsatisfiable, saturation must eventually produce $`\square`$. The theorem holds for any combination of the restrictions above, which is why each of them is safe.

<a name="sec-lb-candidate-model"></a>
### 7.6.1 The candidate model construction

The proof builds a model directly from a saturated set, and the construction explains every side condition.

1. Consider the ground instances of $`N`$, ordered by the clause ordering from smallest to largest.
1. Go through them in order, maintaining a ground Term Rewriting System ([TRS](glossary.md#acr-TRS)) $`R`$, initially empty. When visiting clause $`C`$: if $`C`$ is already true in the structure defined by $`R`$ (terms are equal when they have the same $`R`$-normal form), do nothing. Otherwise, write $`C = l \simeq r \lor C'`$. If $`l \simeq r`$ is strictly maximal in $`C`$ with $`l \succ r`$, nothing is selected in $`C`$, $`l`$ is irreducible by $`R`$, and $`C'`$ stays false after adding $`l \to r`$, then $`C`$ **produces** the rule $`l \to r`$ and it is added to $`R`$.
1. The final $`R`$ is convergent: it terminates because every rule goes down in $`\succ`$, and it is confluent because left sides are irreducible by earlier rules.
1. The candidate model is the quotient of ground terms by $`R`$-normal forms.

Assume some clause is false in the candidate model and take the smallest one, $`C`$. Case analysis shows that some inference with $`C`$ (superposition, equality resolution or equality factoring, depending on why $`C`$ failed to be true or to produce) has a conclusion that is smaller than $`C`$ and also false. Saturation says that conclusion is in $`N`$ or redundant, and either way a smaller false clause exists: a contradiction. So the candidate model satisfies every clause unless $`\square \in N`$.

**Takeaway**

The side conditions are exactly what the model construction needs. "Only rewrite the maximal side" and "only use strictly maximal positive literals" come from how rules are produced. Equality factoring exists because a clause may fail to produce only because a second maximal equation is already made true.

<a name="sec-lb-fairness"></a>
## 7.7 Fairness

A prover cannot build a saturated set in one step; it generates a sequence $`N_0, N_1, N_2, \dots`$ by adding conclusions and deleting redundant clauses.

**Definition (Fair derivation)**

A clause is **persistent** if it appears in some $`N_i`$ and is never deleted afterwards. A derivation is **fair** if every inference whose premises are all persistent is eventually made redundant (typically by adding its conclusion) in some $`N_j`$.

**Theorem (Fair derivations saturate)**

If a derivation is fair and deletes only clauses redundant at the time of deletion, the set of persistent clauses is saturated up to redundancy. Hence, if $`N_0`$ is unsatisfiable, a fair derivation derives $`\square`$ after finitely many steps.

Fairness is a property of the proof procedure, not of the calculus. It is what the next section's clause selection must guarantee.

<a name="sec-lb-given-clause"></a>
## 7.8 The given-clause algorithm

**Definition (Given-clause algorithm)**

The **given-clause algorithm** keeps two sets: active clauses, among which all inferences have been done, and passive clauses, waiting. It loops:

1. pick a clause $`G`$ from passive (the **given clause**);
1. simplify $`G`$ by the active clauses; if it becomes redundant, drop it;
1. use $`G`$ to simplify active clauses (backward simplification);
1. move $`G`$ to active and do all inferences between $`G`$ and the active clauses, including $`G`$ with itself;
1. simplify the new clauses and add the survivors to passive;

until $`\square`$ is derived (refutation), passive is empty (saturation), or a limit is hit.

Every inference among active clauses has been done, so active is saturated relative to itself. The algorithm is fair if every passive clause is eventually selected.

<a name="sec-lb-otter-discount"></a>
### 7.8.1 The Otter loop and the DISCOUNT loop

The two classic variants differ in which clauses take part in simplification.

**Definition (Otter loop)**

In the **Otter loop** (from William McCune's Otter prover), new clauses are simplified by both active and passive clauses as soon as they are generated, and they also simplify the passive clauses. Simplification is maximal, but the passive set is huge, so every new clause is compared with very many clauses.

**Definition (DISCOUNT loop)**

In the **DISCOUNT loop** (from the DISCOUNT prover of Denzinger and others), only active clauses take part in simplification. New clauses go to passive after cheap checks, and are simplified fully only when selected. Passive clauses are just waiting.

Otter spends more time per clause and keeps passive smaller; DISCOUNT is cheaper per clause but may store clauses that would have been deleted. Neither dominates.

**In Vampire (Saturation algorithms)**

[`--saturation_algorithm`](29-option-reference.md#opt-saturation_algorithm) ([`-sa`](29-option-reference.md#opt-saturation_algorithm)) chooses `discount`, `otter`, `lrs` (the default) or `fmb`; with Z3 linked, also `z3`. `fmb` is not saturation at all but finite model building ([Section 10.5](10-models.md#sec-lb-mace)). Code: [`Saturation/Discount.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/Discount.cpp), [`Saturation/Otter.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/Otter.cpp), [`Saturation/LRS.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/LRS.cpp), sharing [`Saturation/SaturationAlgorithm.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/SaturationAlgorithm.cpp). [Chapter 17](17-saturation-impl.md#ch-saturation-impl) describes the implementation.

<a name="sec-lb-clause-selection"></a>
### 7.8.2 Clause selection: age and weight

The choice of the given clause is the most important heuristic in a saturation prover.

- **Weight** selection picks a clause with the fewest symbols. Small clauses are more general and more likely to be part of a short proof.
- **Age** selection picks the oldest passive clause, first in, first out.

Real provers interleave them with an **age-weight ratio**: for every $`a`$ clauses picked by age, pick $`w`$ by weight.

**Takeaway (Why fairness needs age)**

Age selection is fair by construction: every clause eventually becomes the oldest. Weight selection alone is fair only if there are finitely many clauses below every weight, which can fail once the search keeps introducing new symbols (splitting names, definitions) or uses weight schemes where some symbols cost nothing. A heavy clause could then wait forever while light clauses keep arriving. Mixing in age guarantees every clause is picked, so the derivation is fair and the completeness theorem applies.

**In Vampire (Age-weight ratio)**

[`--age_weight_ratio`](29-option-reference.md#opt-age_weight_ratio) ([`-awr`](29-option-reference.md#opt-age_weight_ratio)) takes `A:W`; the default is `1:1`. One of the two may be $`0`$, which switches that queue off (and with `1:0`, pure age, the search is a breadth-first enumeration). Vampire adds further queues on top: split queues by amount of theory reasoning ([`--theory_split_queue`](29-option-reference.md#opt-theory_split_queue)), by Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) split level ([`--avatar_split_queue`](29-option-reference.md#opt-avatar_split_queue)), by SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) level ([`--sine_level_split_queue`](29-option-reference.md#opt-sine_level_split_queue)) and by number of positive literals ([`--positive_literal_split_queue`](29-option-reference.md#opt-positive_literal_split_queue)), with a layered arrangement option ([`Saturation/AWPassiveClauseContainers.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/AWPassiveClauseContainers.cpp), [`Saturation/PredicateSplitPassiveClauseContainers.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/PredicateSplitPassiveClauseContainers.cpp)).

<a name="sec-lb-lrs"></a>
## 7.9 The Limited Resource Strategy

**Definition (Limited Resource Strategy)**

The Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) (Riazanov and Voronkov, 2003) is a given-clause algorithm, built on the Otter loop, that uses the time limit as information. At regular points it estimates how many more passive clauses can be selected before the limit, given the selection rate so far. From that estimate it computes a weight limit (and an age limit), and it discards passive and newly generated clauses that would never be selected in time.

[LRS](glossary.md#acr-LRS) gives up completeness on purpose: clauses discarded for exceeding the limit may be needed for a proof that the remaining time would never have reached anyway. It cannot prove satisfiability after discarding, because the set it saturates is no longer the original one. In return, the passive set stays small and memory and time go to clauses that have a chance. It was a main reason for Vampire's early competition results and is still the default.

**In Vampire (LRS)**

[`Saturation/LRS.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/LRS.cpp); class `LRS` is a subclass of `Otter`. The first estimate is made after [`--lrs_first_time_check`](29-option-reference.md#opt-lrs_first_time_check) percent of the time limit (default `5`); [`--lrs_weight_limit_only`](29-option-reference.md#opt-lrs_weight_limit_only) keeps only the weight limit; [`--lrs_estimate_correction_coef`](29-option-reference.md#opt-lrs_estimate_correction_coef) scales the estimate. Because the limit depends on elapsed time, a run with [LRS](glossary.md#acr-LRS) is not reproducible from the options alone; [`--simulated_time_limit`](29-option-reference.md#opt-simulated_time_limit) and replay of recorded limit updates exist for that reason.

<a name="sec-lb-what-saturation-proves"></a>
## 7.10 What saturation proves

**Takeaway**

A run of a saturation prover ends in one of three ways, and each means something different.

- **Empty clause derived.** The clause set is unsatisfiable, so the conjecture is a theorem (`Theorem`), or the axioms are inconsistent (`ContradictoryAxioms` if the negated conjecture was not used, `Unsatisfiable` if there was no conjecture). Sound regardless of strategy.
- **Passive set empty, nothing discarded.** The final set is saturated. If the calculus instance was complete (well-behaved selection, ground-total ordering, no incomplete options, no Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) discards, no incomplete preprocessing such as axiom selection), the set is satisfiable: `Satisfiable`, or `CounterSatisfiable` for a conjecture. Otherwise the result is only `GaveUp`.
- **Limit reached.** Nothing is known: `Timeout` or `MemoryOut`.

**In Vampire (Recording completeness)**

Vampire tracks whether the current strategy is complete and whether nonredundant clauses were discarded. When it saturates with an incomplete setting it prints `Refutation not found, incomplete strategy` ([`Shell/Statistics.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Statistics.cpp)) and status `GaveUp` ([`Shell/UIHelper.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/UIHelper.cpp)), not `Satisfiable`.

[Previous](06-equality.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](08-simplification.md) · [Edit source](../chapters/logic/07-superposition.tex)
