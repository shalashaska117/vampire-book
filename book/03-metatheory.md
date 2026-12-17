[Previous](02-fol.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](04-normal.md)

<a name="ch-metatheory"></a>
# 3. The fundamental theorems

This chapter collects the results that say what a first-order prover can and cannot do. They explain why Vampire looks for refutations, why it may run forever, and why a `Timeout` says nothing about the problem.

<a name="sec-la-soundness"></a>
## 3.1 Proof systems, soundness and completeness

**Definition (Derivability)**

A **proof system** (or calculus) is a set of inference rules. $`\Gamma \vdash F`$ means that $`F`$ can be derived from $`\Gamma`$ by finitely many rule applications. $`\models`$ is about truth in all models, $`\vdash`$ is about syntactic derivations.

**Definition (Soundness and completeness)**

A proof system is **sound** if $`\Gamma \vdash F`$ implies $`\Gamma \models F`$: it derives only consequences. It is **complete** if $`\Gamma \models F`$ implies $`\Gamma \vdash F`$: it derives every consequence. A refutation calculus is **refutationally complete** if it derives $`\square`$ (or $`\bot`$) from every unsatisfiable set.

**Takeaway (What completeness does and does not give)**

Refutational completeness is the property that matters for provers like Vampire: if the conjecture follows, a refutation exists. It does not say how to find it fast, and it does not say what happens when the conjecture does not follow.

<a name="sec-la-goedel"></a>
## 3.2 Gödel's completeness theorem

**Theorem (Gödel 1929)**

There is a sound and complete proof system for first-order logic: $`\Gamma \models F`$ if and only if $`\Gamma \vdash F`$.

Every valid first-order formula has a finite proof. This is the foundation of automated theorem proving. Do not confuse it with Gödel's incompleteness theorems (1931), which concern specific theories such as arithmetic: no consistent, effectively axiomatised theory containing enough arithmetic proves all sentences true in $`\mathbb{N}`$.

<a name="sec-la-compactness"></a>
## 3.3 Compactness

**Theorem (Compactness)**

A set of first-order sentences has a model if and only if every finite subset has a model. Equivalently, if $`\Gamma \models F`$ then some finite $`\Gamma_0 \subseteq \Gamma`$ has $`\Gamma_0 \models F`$.

Compactness follows from completeness, since a proof uses finitely many premises. For a prover it means that a refutation of an infinite clause set (such as the set of all ground instances, [Section 3.8](03-metatheory.md#sec-la-herbrand-theorem)) always uses finitely many clauses.

<a name="sec-la-lowenheim"></a>
## 3.4 Löwenheim-Skolem

**Theorem (Downward Löwenheim-Skolem)**

If a countable set of first-order sentences has a model, it has a countable model.

Combined with compactness: a set with arbitrarily large finite models also has an infinite model, and a set with an infinite model has models of every infinite cardinality. First-order logic cannot express "the domain is finite" or "the domain is exactly $`\mathbb{N}`$". For Vampire this explains why some satisfiable problems have only infinite models, which finite model building ([Chapter 10](10-models.md#ch-models), [Chapter 23](23-fmb.md#ch-fmb)) can never find.

**Example (A satisfiable set without finite models)**

$`\forall x\, \neg(x < x)`$, $`\forall x\,\forall y\,\forall z\,(x < y \land y < z \rightarrow x < z)`$, $`\forall x\, x < s(x)`$. In a finite domain the chain $`a < s(a) < s(s(a)) < \dots`$ must repeat an element, which together with transitivity gives some $`b < b`$, contradicting irreflexivity. $`\mathbb{N}`$ with $`<`$ and successor is a model.

<a name="sec-la-undecidability"></a>
## 3.5 Undecidability: Church and Turing

**Theorem (Church 1936, Turing 1936)**

Validity of first-order formulas is undecidable: no algorithm takes an arbitrary formula and always answers correctly, in finite time, whether it is valid.

The proof reduces the halting problem (or a similar undecidable problem) to validity: from a machine $`M`$ one builds a formula valid exactly when $`M`$ halts. Undecidability holds already for small signatures, for example a single binary predicate.

<a name="sec-la-semidecidability"></a>
## 3.6 Semi-decidability and what it means for a prover

**Theorem (Semi-decidability)**

The set of valid first-order formulas is recursively enumerable: there is a procedure that halts with "valid" on every valid input. On invalid input it may run forever. Dually, the set of unsatisfiable formulas is recursively enumerable, while the set of satisfiable formulas is not.

A procedure enumerating all proofs is enough, by completeness. A refutationally complete prover with a fair search strategy is such a procedure. This shapes how Vampire's answers must be read.

**Takeaway (Reading Vampire's answers)**

- `Theorem` (or `Unsatisfiable` for a set without conjecture): a refutation was found. This is the semi-decidable direction; given enough time, a complete strategy finds it.
- `CounterSatisfiable` (or `Satisfiable`): the negated problem has a model. Vampire can only conclude this in special cases: a finite model was found, or the search saturated finitely under a complete strategy with no information discarded.
- `Timeout` or `GaveUp`: nothing is known. The conjecture may follow and the proof was not reached, or it may not follow.

**In Vampire**

When the saturation loop runs out of clauses, `SaturationAlgorithm::isComplete` decides the answer. It is true only if `Options::complete` accepts the problem and the settings, and no non-redundant clause was discarded (the clause deletion of Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) counts as discarding). Then Vampire reports satisfiability; otherwise it reports `GaveUp`. Settings that break completeness include [`--selection`](29-option-reference.md#opt-selection) values with absolute value at least 1000, [`--sos`](29-option-reference.md#opt-sos) other than `off`, axiom selection by [`--sine_selection`](29-option-reference.md#opt-sine_selection) ([`Shell/SineUtils.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/SineUtils.cpp) marks the problem as incompletely transformed), and any interpreted arithmetic in the problem. See [Chapter 17](17-saturation-impl.md#ch-saturation-impl), [Chapter 11](11-languages.md#ch-languages).

<a name="sec-la-herbrand"></a>
## 3.7 Herbrand universe, base and interpretations

Herbrand's idea: to test a set of clauses for unsatisfiability, it is enough to look at structures built from the syntax itself.

**Definition (Herbrand universe and base)**

The **Herbrand universe** $`H_\Sigma`$ is the set of ground terms over $`\Sigma`$ (add one constant if $`\Sigma`$ has none). The **Herbrand base** is the set of ground atoms over $`\Sigma`$ with arguments from $`H_\Sigma`$.

**Definition (Herbrand interpretation)**

A **Herbrand interpretation** has domain $`H_\Sigma`$ and interprets each function symbol syntactically: $`f^{\mathcal{H}}(t_1,\dots,t_n)`$ is the term $`f(t_1,\dots,t_n)`$. Only the predicates are free, so a Herbrand interpretation is just a subset of the Herbrand base: the ground atoms it makes true.

**Example**

For $`\Sigma = \{a/0, f/1, P/1\}`$: $`H_\Sigma = \{a, f(a), f(f(a)), \dots\}`$, and the Herbrand base is $`\{P(a), P(f(a)), \dots\}`$. The set $`\{P(a), \neg P(f(f(a)))\}`$ of ground literals is satisfied by the Herbrand interpretation $`\{P(a)\}`$.

**Theorem (Herbrand models suffice for clauses)**

A set of clauses (without equality) is satisfiable if and only if it has a Herbrand model.

With equality, the same holds for Herbrand interpretations modulo a congruence: the domain becomes equivalence classes of ground terms. This is the setting of the model construction behind superposition ([Chapter 7](07-superposition.md#ch-superposition)).

<a name="sec-la-herbrand-theorem"></a>
## 3.8 Herbrand's theorem and ground instances

**Theorem (Herbrand)**

A set $`S`$ of clauses is unsatisfiable if and only if some finite set of ground instances of clauses in $`S`$ is propositionally unsatisfiable.

A **ground instance** of a clause replaces all its variables by ground terms. The theorem reduces first-order unsatisfiability to a sequence of Boolean satisfiability ([SAT](glossary.md#acr-SAT)) problems over growing sets of ground instances.

**Example**

$`S = \{\, P(x) \lor Q(x),\ \neg P(a),\ \neg Q(y) \,\}`$. The ground instances $`P(a) \lor Q(a)`$, $`\neg P(a)`$, $`\neg Q(a)`$ are propositionally unsatisfiable. Hence $`S`$ is unsatisfiable.

The first provers (Gilmore 1960; Davis and Putnam 1960) enumerated ground instances blindly. Resolution with unification (Robinson 1965, [Chapter 5](05-resolution.md#ch-resolution)) avoids guessing instances: unification computes the instance needed at each step. Instance-based methods (for example Inst-Gen by Korovin, implemented in iProver) apply Herbrand's theorem directly but guide the instance choice with a [SAT](glossary.md#acr-SAT) solver. Vampire is a saturation prover; it no longer contains an Inst-Gen loop (the old option group survives in [`Shell/Options.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Options.cpp) as global subsumption only).

<a name="sec-la-decidable"></a>
## 3.9 Decidable fragments

Some syntactic classes of first-order formulas are decidable. A prover can sometimes decide them by saturation or by finite model building.

- **Propositional logic.** Decidable, Nondeterministic Polynomial time ([NP](glossary.md#acr-NP))-complete for satisfiability.
- **Monadic first-order logic** (only unary predicates, no function symbols): decidable, also with equality.
- **The Bernays--Schönfinkel class**: sentences with prefix $`\exists^* \forall^*`$ and no function symbols. After Skolemization only constants appear, so the Herbrand universe is finite and satisfiability reduces to Boolean satisfiability ([SAT](glossary.md#acr-SAT)). Its clausal form is called Effectively Propositional Reasoning ([EPR](glossary.md#acr-EPR)). Satisfiability is NEXPTIME-complete.
- **The two-variable fragment** and the **guarded fragment**: decidable fragments related to modal and description logics; resolution with suitable orderings decides some of them.

**In Vampire**

[EPR](glossary.md#acr-EPR) problems have finite Herbrand universes: a satisfiable [EPR](glossary.md#acr-EPR) set has a model with no more elements than it has constants. This bounds the search of finite model building ([`--saturation_algorithm fmb`](29-option-reference.md#opt-saturation_algorithm), [Chapter 23](23-fmb.md#ch-fmb)). [EPR](glossary.md#acr-EPR) is a CADE ATP System Competition ([CASC](glossary.md#acr-CASC)) division.

<a name="sec-la-refutational"></a>
## 3.10 Refutational theorem proving

All the pieces combine into the method Vampire implements.

**Definition (Refutational proof of a conjecture)**

To prove $`A_1, \dots, A_n \models G`$:

1. form $`A_1 \land \dots \land A_n \land \neg G`$;
1. convert it to an equisatisfiable set of clauses ([Chapter 4](04-normal.md#ch-normal));
1. derive new clauses with a sound, refutationally complete calculus until $`\square`$ appears.

If $`\square`$ is derived, the set is unsatisfiable and $`G`$ follows. If the search ends without $`\square`$ under a complete strategy, the set is satisfiable and $`G`$ does not follow.

**Example (Socrates)**

Axioms $`\forall x\,(\mathit{man}(x) \rightarrow \mathit{mortal}(x))`$ and $`\mathit{man}(s)`$; conjecture $`\mathit{mortal}(s)`$. Clauses: $`\neg \mathit{man}(x) \lor \mathit{mortal}(x)`$, $`\mathit{man}(s)`$, $`\neg \mathit{mortal}(s)`$. Resolving the first two with $`x \mapsto s`$ gives $`\mathit{mortal}(s)`$; resolving with the third gives $`\square`$.

**In Vampire (Where the conjecture is negated)**

The Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) parser negates a `conjecture` as soon as it reads it: [`Parse/TPTP.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Parse/TPTP.cpp) wraps the formula in a `NegatedFormula` with inference rule `CONJECTURE_NEGATION`. In proofs it appears as a step labelled "negated conjecture". A file whose formulas carry no `conjecture` role is a satisfiability problem; Vampire then answers `Unsatisfiable` or `Satisfiable` instead of `Theorem` or `CounterSatisfiable`.

[Previous](02-fol.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](04-normal.md) · [Edit source](../chapters/logic/03-metatheory.tex)
