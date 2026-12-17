[Previous](07-superposition.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](09-extensions.md)

<a name="ch-simplification"></a>
# 8. Simplification rules

Generating rules add clauses; **simplification rules** replace or delete them. A simplification removes a clause that has become redundant ([Section 7.5](07-superposition.md#sec-lb-redundancy)), possibly adding a simpler one in its place. This chapter lists the simplifications every superposition prover uses.

<a name="sec-lb-simp-why"></a>
## 8.1 Why simplification decides performance

**Example (One problem, with and without demodulation)**

Prove $`i(x\cdot y) \simeq i(y)\cdot i(x)`$ from left identity, left inverse and associativity. Run the same problem three times. Fix the budget at 500 activations to remove the clock from the comparison.

```text
vampire -sa discount -av off -al 500 -stat full inverse.p
vampire -sa discount -av off -al 500 -stat full -fd off inverse.p
vampire -sa discount -av off -al 500 -stat full -fd off -fs off -fsr off inverse.p
```

| Disabled rules | Activations started | Final passive | Result |
| --- | --- | --- | --- |
| None beyond the common settings | 69 | 139 | Proof |
| Forward demodulation | 500 | 98,421 | Limit |
| Also forward subsumption and |  |  |  |
|   subsumption resolution | 500 | 125,956 | Limit |

Read the `Final passive clauses` counter. With rewriting enabled, many terms collapse to the same normal form. Without it, thousands of variants remain in the queue. Neither run that hit the limit settles the conjecture.

The general picture: generating inferences grow the clause set, simplification keeps it small and in normal form. A prover spends most of its time on simplification, and that time is what makes the remaining inferences useful.

<a name="sec-lb-simp-justified"></a>
## 8.2 Simplification and deletion are justified by redundancy

**Takeaway**

A clause may be deleted if it is redundant with respect to the clauses that remain. A clause $`C`$ may be replaced by $`D`$ if $`D`$ together with remaining clauses implies $`C`$ and makes $`C`$ redundant. Under these conditions the completeness theorem of [Section 7.6](07-superposition.md#sec-lb-saturation) still holds, because a fair derivation with redundancy deletion saturates up to redundancy. Every rule below is an instance of this principle; when a rule violates it, completeness can be lost even though soundness is never affected.

Simplification comes in two directions:

- **forward simplification**: a new clause is simplified using clauses already kept;
- **backward simplification**: a new clause is used to simplify clauses already kept, which are then removed and possibly replaced.

Forward and backward describe data flow relative to the new clause, not logical direction.

<a name="sec-lb-demodulation"></a>
## 8.3 Demodulation

**Definition (Demodulation)**

*Demodulation* rewrites a clause with a unit equation:

```math
\frac{l \simeq r \qquad C[l\sigma]}{C[r\sigma]}\qquad l\sigma \succ r\sigma,
```

where $`\sigma`$ is a *matching* substitution: it instantiates only the equation, not the clause. The premise $`C[l\sigma]`$ is deleted.

Matching instead of unification is essential: the clause is rewritten as it is, never instantiated. The ordering condition makes rewriting terminate and ensures $`C[r\sigma] \prec C[l\sigma]`$.

<a name="sec-lb-demod-condition"></a>
### 8.3.1 The redundancy condition

Deleting $`C[l\sigma]`$ is justified only if both $`C[r\sigma]`$ and the instance $`l\sigma \simeq r\sigma`$ are smaller than $`C[l\sigma]`$. The first follows from $`l\sigma \succ r\sigma`$. The second can fail in one case: $`l\sigma`$ is the whole bigger side of a positive equation in $`C`$, as in

```math
\frac{l \simeq r \qquad l\sigma \simeq t \lor C'}{r\sigma \simeq t \lor C'}
```

with $`t \prec r\sigma`$. Then $`l\sigma \simeq r\sigma`$ is bigger than $`l\sigma \simeq t`$, and the deletion is not justified by redundancy. Two standard ways to keep it safe:

- **encompassment**: allow the step if $`l\sigma`$ is a proper instance of $`l`$, that is $`\sigma`$ is not just a renaming; then the unit $`l \simeq r`$ is strictly more general and the step is redundant by a refined ordering;
- an **ordering check**: allow the step if $`(l \simeq r)\sigma \prec (l\sigma \simeq t)`$, which holds when $`r\sigma \prec t`$.

**In Vampire (Demodulation)**

[`--forward_demodulation`](29-option-reference.md#opt-forward_demodulation) ([`-fd`](29-option-reference.md#opt-forward_demodulation)): `all` (default), `preordered` (only equations oriented independently of the instance), `off`. [`--backward_demodulation`](29-option-reference.md#opt-backward_demodulation) ([`-bd`](29-option-reference.md#opt-backward_demodulation)) takes the same values but defaults to `off`; many portfolio strategies switch it to `all` or `preordered`. [`--demodulation_redundancy_check`](29-option-reference.md#opt-demodulation_redundancy_check) ([`-drc`](29-option-reference.md#opt-demodulation_redundancy_check)): `encompass` (default), `ordering`, `labeled`, `off` (fast, may lose completeness). Code: [`Inferences/ForwardDemodulation.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/ForwardDemodulation.cpp), [`Inferences/BackwardDemodulation.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/BackwardDemodulation.cpp), [`Inferences/DemodulationHelper.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/DemodulationHelper.cpp).

<a name="sec-lb-ordered-rewriting"></a>
### 8.3.2 Ordered rewriting with unorientable equations

An incomparable unit such as commutativity $`x\cdot y \simeq y \cdot x`$ can still demodulate: the instance $`b\cdot a \to a \cdot b`$ is allowed when $`b \cdot a \succ a \cdot b`$ for that ground instance. This is ordered rewriting; it normalises products to a fixed argument order without ever looping.

<a name="sec-lb-subsumption"></a>
## 8.4 Subsumption

**Definition (Subsumption)**

A clause $`C`$ **subsumes** clause $`D`$ if there is a substitution $`\sigma`$ with $`C\sigma \subseteq D`$ as multisets. The subsumed clause $`D`$ is deleted.

**Example**

$`P(x) \lor Q(f(x))`$ subsumes $`P(a) \lor Q(f(a)) \lor R(b)`$ with $`\sigma = \{x \mapsto a\}`$. It does not subsume $`P(a) \lor Q(f(b))`$: one substitution must work for all literals.

The multiset condition matters: $`P(x) \lor P(y)`$ would subsume $`P(a)`$ under a set reading ($`\sigma = \{x,y \mapsto a\}`$), but $`P(a)`$ is its own factor and must not be deleted by its parent. Deciding subsumption is hard in general: it is [NP](glossary.md#acr-NP)-complete (Nondeterministic Polynomial time), because it is a matching problem with variables shared between literals. Provers use indexing and pre-filters, and Vampire solves hard instances with a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver.

**In Vampire (Subsumption)**

[`--forward_subsumption`](29-option-reference.md#opt-forward_subsumption) ([`-fs`](29-option-reference.md#opt-forward_subsumption), default on); [`--backward_subsumption`](29-option-reference.md#opt-backward_subsumption) ([`-bs`](29-option-reference.md#opt-backward_subsumption), values `off` (default), `on`, `unit_only`). Forward subsumption and subsumption resolution are done together in [`Inferences/ForwardSubsumptionAndResolution.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/ForwardSubsumptionAndResolution.cpp), which encodes hard multi-literal matching problems for a [SAT](glossary.md#acr-SAT) solver ([`SATSubsumption/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/SATSubsumption/)). A code-tree based variant is [`Inferences/CodeTreeForwardSubsumptionAndResolution.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/CodeTreeForwardSubsumptionAndResolution.cpp).

<a name="sec-lb-subsumption-resolution"></a>
## 8.5 Subsumption resolution

**Definition (Subsumption resolution)**

```math
\frac{L \lor C \qquad \neg L' \lor D}{D}\qquad L\sigma = L',\ C\sigma \subseteq D,
```

and the second premise is deleted. (Also with the polarities exchanged.)

The resolvent of the two premises is $`D`$ itself after instantiating only the first premise, and $`D`$ subsumes the second premise. So the second premise is replaced by a strictly shorter clause. Also called contextual literal cutting.

**Example**

From $`P(x) \lor Q(x)`$ and $`\neg P(a) \lor Q(a) \lor R`$, subsumption resolution deletes $`\neg P(a)`$: the result is $`Q(a) \lor R`$.

The special case where the first premise is a unit is **unit deletion**: a unit $`L`$ removes every literal $`\neg L\sigma`$ from every clause.

**In Vampire**

[`--forward_subsumption_resolution`](29-option-reference.md#opt-forward_subsumption_resolution) ([`-fsr`](29-option-reference.md#opt-forward_subsumption_resolution), default on) and [`--backward_subsumption_resolution`](29-option-reference.md#opt-backward_subsumption_resolution) ([`-bsr`](29-option-reference.md#opt-backward_subsumption_resolution), default off). In the proof of [Section 9.3.1](09-extensions.md#sec-lb-languages-fool-example), step 15 is a `forward_subsumption_resolution`.

<a name="sec-lb-subsumption-demodulation"></a>
## 8.6 Subsumption demodulation

**Definition (Subsumption demodulation)**

*Subsumption demodulation* rewrites with a non-unit equation $`l \simeq r \lor C`$ inside a clause $`D`$, when $`C\sigma \subseteq D`$ (the conditions of the equation are already in the clause being rewritten) and the usual ordering conditions hold.

It generalises demodulation to conditional equations, which are common in program verification problems. Introduced by Gleiss, Kovács and Rath (2020) in Vampire. Options [`--forward_subsumption_demodulation`](29-option-reference.md#opt-forward_subsumption_demodulation) ([`-fsd`](29-option-reference.md#opt-forward_subsumption_demodulation)) and [`--backward_subsumption_demodulation`](29-option-reference.md#opt-backward_subsumption_demodulation) ([`-bsd`](29-option-reference.md#opt-backward_subsumption_demodulation)), both off by default, code [`Inferences/ForwardSubsumptionDemodulation.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/ForwardSubsumptionDemodulation.cpp).

<a name="sec-lb-tautology"></a>
## 8.7 Tautology deletion

**Definition (Tautology)**

A clause is a **tautology** if it is true in every structure. Syntactic tautologies are clauses containing a complementary pair $`A`$ and $`\neg A`$, or an equation $`s \simeq s`$.

A tautology follows from the empty set, so it is redundant and is deleted. Cheap and always applied.

<a name="sec-lb-eq-tautology"></a>
### 8.7.1 Equational tautologies

A clause like $`a \not\simeq b \lor f(a) \simeq f(b)`$ is also valid, but not syntactically. Detecting it needs congruence closure: assume the negations of the negative literals ($`a \simeq b`$), close under congruence, and check whether a positive literal becomes true. Vampire does this with [`--equational_tautology_removal`](29-option-reference.md#opt-equational_tautology_removal) (default off), code [`Inferences/EquationalTautologyRemoval.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/EquationalTautologyRemoval.cpp) using [`DP/SimpleCongruenceClosure.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/DP/SimpleCongruenceClosure.cpp).

<a name="sec-lb-trivial"></a>
## 8.8 Trivial literal removal

**Definition (Trivial inequality removal and duplicate literal removal)**

*Trivial inequality removal* deletes literals $`s \not\simeq s`$ from a clause. *Duplicate literal removal* deletes repeated copies of the same literal.

Both produce a clause that implies the original and is smaller, so the original is redundant. The final step of the proof in [Section 7.4](07-superposition.md#sec-lb-sup-example) is trivial inequality removal turning $`sK0 \not\simeq sK0`$ into the empty clause.

<a name="sec-lb-condensation"></a>
## 8.9 Condensation

**Definition (Condensation)**

If $`C\sigma`$ is a proper sub-multiset of $`C`$ after removing duplicate literals, and $`C\sigma`$ subsumes $`C`$, then $`C`$ is replaced by its **condensation** $`C\sigma`$.

**Example**

$`P(x) \lor P(a)`$: with $`\sigma = \{x \mapsto a\}`$, $`C\sigma = P(a) \lor P(a)`$, which is $`P(a)`$ after duplicate removal, and $`P(a)`$ subsumes the original. The clause becomes $`P(a)`$. (Note: $`P(x)\lor P(a)`$ is equivalent to $`\forall x\,P(x)\lor P(a)`$, which is equivalent to $`P(a)`$.)

Condensation is a factor that subsumes its parent. Option [`--condensation`](29-option-reference.md#opt-condensation) ([`-cond`](29-option-reference.md#opt-condensation)): `off` (default), `on`, `fast`; code [`Inferences/Condensation.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/Condensation.cpp), [`Inferences/FastCondensation.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/FastCondensation.cpp).

<a name="sec-lb-ac"></a>
## 8.10 Associativity and commutativity

Associativity and Commutativity ([AC](glossary.md#acr-AC)) symbols ($`+`$, $`\cdot`$, $`\land`$, set union, ...) are a known weak point. Commutativity cannot be oriented, and associativity plus commutativity together generate every permutation and bracketing of a sum: a term with $`n`$ summands has exponentially many equal variants, all of which superposition can produce.

Approaches:

- ordered rewriting with commutativity and with the derived "left-commutativity" law $`x\cdot(y\cdot z) \simeq y \cdot (x \cdot z)`$, which together normalise any product to a sorted right-nested form;
- unification and orderings modulo [AC](glossary.md#acr-AC) (AC-unification), where the calculus works on equivalence classes of terms; complete but expensive, and not in Vampire's default setting;
- ground joinability: delete an equation if all of its ground instances can be joined by ordered rewriting (Avenhaus, Hillenbrand, Löchner), which removes most [AC](glossary.md#acr-AC) variants.

**In Vampire (Ground joinability)**

[`--forward_ground_joinability`](29-option-reference.md#opt-forward_ground_joinability) ([`-fgj`](29-option-reference.md#opt-forward_ground_joinability), default off) enables the ground joinability check. It uses the term ordering diagrams of [`Kernel/TermOrderingDiagram.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/TermOrderingDiagram.cpp) and partial orderings in [`Kernel/PartialOrdering.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/PartialOrdering.cpp). For arithmetic, the Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) calculus builds [AC](glossary.md#acr-AC) of $`+`$ into its normal forms instead ([Chapter 21](21-theories.md#ch-theories)).

<a name="sec-lb-calculus-summary"></a>
## 8.11 Summary of the calculus

| Rule | Effect | Kind |
| --- | --- | --- |
| Superposition | Rewrite an eligible literal with a maximal equation, after unification | generating |
| Equality resolution | Remove an eligible $`s \not\simeq t`$ whose sides unify | generating |
| Equality factoring | Merge two positive equations whose big sides unify | generating |
| Binary resolution | Resolve complementary eligible atoms | generating |
| Factoring | Unify two positive eligible atoms | generating |
| Demodulation | Rewrite with a smaller instance of a unit equation (matching) | simplifying |
| Subsumption | Delete a clause that is an instance superset of another | deleting |
| Subsumption resolution | Delete a literal using a clause that almost subsumes | simplifying |
| Tautology deletion | Delete valid clauses | deleting |
| Trivial inequality removal | Delete $`s \not\simeq s`$ | simplifying |
| Condensation | Replace a clause by a factor that subsumes it | simplifying |

[Previous](07-superposition.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](09-extensions.md) · [Edit source](../chapters/logic/08-simplification.tex)
