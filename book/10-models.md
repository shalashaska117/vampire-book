[Previous](09-extensions.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](11-languages.md)

<a name="ch-models"></a>
# 10. Satisfiability and models

A prover does not only prove theorems. When a conjecture is false, the useful answer is a *countermodel*; when a specification is consistent, the answer is a model. This chapter covers what kinds of models exist and how a prover finds them.

<a name="sec-lb-herbrand"></a>
## 10.1 Herbrand models

**Definition (Herbrand universe, base and model)**

The **Herbrand universe** of a clause set $`S`$ is the set of ground terms built from its function symbols (with one constant added if there is none). The **Herbrand base** is the set of ground atoms over that universe. A **Herbrand interpretation** has the Herbrand universe as domain, interprets each term as itself, and is given by the set of ground atoms it makes true.

**Theorem (Herbrand models suffice)**

A set of clauses without equality is satisfiable if and only if it has a Herbrand model. With equality, the same holds for quotients of the Herbrand universe by a congruence: these are exactly the candidate models of [Section 7.6.1](07-superposition.md#sec-lb-candidate-model).

The theorem is why a prover can reason syntactically: every question about all structures reduces to a question about ground terms. It is stated in [Chapter 3](03-metatheory.md#ch-metatheory) together with its consequence, the semi-decidability of unsatisfiability.

<a name="sec-lb-finite-models"></a>
## 10.2 Finite models

**Definition (Finite model property)**

A class of formulas has the **finite model property** if every satisfiable formula in the class has a finite model.

If a class has the finite model property and its unsatisfiability is semi-decidable (always true in first-order logic), the class is decidable: run a prover and a model enumerator in parallel. But first-order logic as a whole lacks the property.

**Example (A formula with only infinite models)**

```math
\forall x\,\forall y\,(f(x) \simeq f(y) \to x \simeq y) \ \land\ \forall x\, f(x) \not\simeq c.
```

$`f`$ is injective and $`c`$ is not in its range. On a finite domain an injective function is surjective, so $`c`$ would be in the range. The formula is satisfiable (the natural numbers, $`f`$ the successor, $`c = 0`$) but only in infinite domains. A finite model finder searches forever; a saturation prover may saturate or run forever.

**Theorem (Trakhtenbrot, 1950)**

It is undecidable whether a first-order formula has a finite model. The finitely satisfiable formulas are recursively enumerable (enumerate finite structures and check), so their complement is not. Satisfiability in general is not recursively enumerable either: its complement, unsatisfiability, is, and both together would make validity decidable, contradicting Church and Turing. So no procedure confirms every satisfiable formula.

<a name="sec-lb-decidable"></a>
## 10.3 Decidable classes

Several syntactic classes are decidable, some because they have the finite model property and some because a resolution or superposition strategy terminates on them.

| Class | Why decidable |
| --- | --- |
| Propositional logic | finitely many interpretations ([Chapter 1](01-prop.md#ch-prop)) |
| Effectively Propositional Reasoning ([EPR](glossary.md#acr-EPR)) (Bernays-Schönfinkel) | prenex $`\exists^*\forall^*`$, no function symbols: after Skolemization only constants, so a model of size at most the number of constants exists; grounding gives a finite propositional problem |
| Monadic first-order logic | only unary predicates, no functions: finite model property (Löwenheim) |
| Two-variable fragment | formulas with two variable names: finite model property (Mortimer; Grädel, Kolaitis and Vardi) |
| Guarded fragment | quantifiers guarded by atoms: decided by ordered resolution with suitable orderings |
| Ground equational problems | congruence closure |

**Takeaway (Saturation as a decision procedure)**

For some classes, a resolution or superposition prover with a suitable ordering and selection always terminates: either with $`\square`$ or with a finite saturated set. On such classes the prover is a decision procedure, and a saturated set is a proof of satisfiability. Outside them, saturation may run forever even on satisfiable problems.

<a name="sec-lb-saturation-sat"></a>
## 10.4 Saturation as a satisfiability proof

When a complete strategy saturates without $`\square`$, the final set is satisfiable by the completeness theorem, and the candidate model is a model. Vampire then reports `Satisfiable`, or `CounterSatisfiable` if there was a conjecture, and prints the saturated set.

**Example (A countermodel from saturation)**

Axiom $`\forall x\,(p(x) \to q(x))`$, conjecture $`\forall x\,(q(x) \to p(x))`$. Vampire answers immediately:

```text
% SZS status CounterSatisfiable for csa
% SZS output start Saturation.
% SZS output end Saturation.
% SZS output start Definitions and Model Updates.
for all inputs,
    define p(X0) := $false
for all inputs,
    define q(X0) := $true
```

Preprocessing eliminated both predicates ([Chapter 16](16-preprocessing.md#ch-preprocessing)), so the saturated set is empty, and Vampire prints how to rebuild a model of the original problem: $`p`$ false everywhere, $`q`$ true everywhere. In that model the axiom holds and the conjecture fails at any element where $`q`$ is true.

<a name="sec-lb-mace"></a>
## 10.5 MACE-style finite model finding

**Definition (MACE-style model finding)**

Models And CounterExamples ([MACE](glossary.md#acr-MACE))-style model finding (McCune; Claessen and Sörensson's Paradox, 2003) looks for a model of a fixed domain size $`n`$ by translating the clause set into a propositional problem and calling a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver. If the solver says unsatisfiable, it tries $`n+1`$.

<a name="sec-lb-mace-encoding"></a>
### 10.5.1 The encoding

1. Flattening: rewrite each clause so that every literal is shallow, of the form $`f(x_1,\dots,x_k) \simeq y`$, $`p(x_1,\dots,x_k)`$, or $`x \simeq y`$. Nested terms are pulled out with fresh variables: $`p(f(x))`$ becomes $`f(x) \not\simeq y \lor p(y)`$.
1. Grounding: replace variables by all domain elements $`1,\dots,n`$ in every combination.
1. Propositional variables: one for each $`f(d_1,\dots,d_k) \simeq e`$ and one for each $`p(d_1,\dots,d_k)`$, with domain elements $`d_i, e`$. Ground equations $`d \simeq e`$ between elements are true exactly when $`d = e`$.
1. Functionality: for each argument tuple, at most one value: $`\neg(f(\bar d) \simeq e_1) \lor \neg(f(\bar d) \simeq e_2)`$ for $`e_1 \ne e_2`$.
1. Totality: at least one value: $`f(\bar d) \simeq 1 \lor \dots \lor f(\bar d) \simeq n`$.

A satisfying assignment is a function table and predicate table on $`\{1,\dots,n\}`$, which is a model.

<a name="sec-lb-symmetry"></a>
### 10.5.2 Symmetry breaking

Any permutation of domain elements turns a model into another model, so the [SAT](glossary.md#acr-SAT) solver may waste time on $`n!`$ copies of every failed attempt. **Symmetry breaking** adds clauses that fix an order: the first constant is element 1, the second is 1 or 2, and so on; Paradox and Vampire extend this to "principal terms".

<a name="sec-lb-fmb-sorts"></a>
### 10.5.3 Sorts and size bounds

Flattening makes the number of variables per clause, not term depth, the cost driver: a clause with $`k`$ variables yields $`n^k`$ ground instances. Sort inference splits the domain into sorts that never meet in an equation, so each sort can have its own size; small sorts keep the grounding small. If the problem implies an upper bound on a sort's size (for example, Effectively Propositional Reasoning ([EPR](glossary.md#acr-EPR)) sorts are bounded by their constants), exhausting all sizes up to the bound proves unsatisfiability.

**Takeaway**

"No model of size $`n`$" says nothing about size $`n+1`$ or about infinite models. Only with a proven size bound can a finite model finder answer `Unsatisfiable`.

**Example (Vampire's finite model builder)**

Axioms $`\forall x\, f(f(x)) \simeq x`$, $`\forall x\, f(x) \not\simeq x`$, $`p(a) \land \neg p(f(a))`$. With [`--saturation_algorithm fmb`](29-option-reference.md#opt-saturation_algorithm), Vampire tries size 1, then size 2, and prints:

```text
% TRYING [1]
% TRYING [2]
% Finite Model Found!
% SZS status Satisfiable for sat
tff(a_definition,axiom,a = 'fmb_$i_1').
tff(function_f,axiom,
           f('fmb_$i_1') = 'fmb_$i_2'
         & f('fmb_$i_2') = 'fmb_$i_1').
tff(predicate_p,axiom,
           p('fmb_$i_1')
         & ~p('fmb_$i_2')).
```

**In Vampire (FMB)**

[`FMB/FiniteModelBuilder.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/FMB/FiniteModelBuilder.cpp) with [`FMB/ClauseFlattening.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/FMB/ClauseFlattening.cpp), [`FMB/SortInference.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/FMB/SortInference.cpp), [`FMB/Monotonicity.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/FMB/Monotonicity.cpp). Reger, Suda and Voronkov, "Finding finite models in multi-sorted first-order logic" (2016), describes the multi-sorted version. Options: [`--fmb_start_size`](29-option-reference.md#opt-fmb_start_size), [`--fmb_symmetry_ratio`](29-option-reference.md#opt-fmb_symmetry_ratio), [`--fmb_adjust_sorts`](29-option-reference.md#opt-fmb_adjust_sorts), [`--fmb_detect_sort_bounds`](29-option-reference.md#opt-fmb_detect_sort_bounds), [`--fmb_enumeration_strategy`](29-option-reference.md#opt-fmb_enumeration_strategy) (only `smt` and `contour` are complete enough to return unsatisfiable, per its description). [Chapter 23](23-fmb.md#ch-fmb) has the details.

<a name="sec-lb-countermodels"></a>
## 10.6 Countermodels

**Definition (Countermodel)**

A **countermodel** to a conjecture $`C`$ under axioms $`A`$ is a structure that satisfies $`A`$ and falsifies $`C`$, that is, a model of $`A \land \neg C`$.

A countermodel is the strongest possible answer to a false conjecture: it can be checked independently, by evaluating the formulas on the finite tables. In practice countermodels catch wrong conjectures and missing axioms in verification conditions and formalisations. Vampire reports `CounterSatisfiable` and prints the model (finite model building) or the saturated set (saturation).

[Previous](09-extensions.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](11-languages.md) · [Edit source](../chapters/logic/10-models.tex)
