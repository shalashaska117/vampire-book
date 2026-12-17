[Previous](20-avatar.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](22-hol.md)

<a name="ch-theories"></a>
# 21. Theory reasoning

<a name="sec-sb-interpreted"></a>
## 21.1 Interpreted symbols

**Definition (Interpreted symbol)**

An **interpreted symbol** has a fixed meaning given by a background theory: `$sum`, `$product`, `$less` and the numerals over `$int`, `$rat` and `$real`; array select and store; datatype constructors and destructors. All other symbols are uninterpreted and range over all models.

The theory is described in [`Kernel/Theory.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Theory.hpp), where every interpreted operation is an `Interpretation` value (`INT_PLUS`, `RAT_LESS`, `INT_QUOTIENT_E`, ...). Before theory axioms are added, `InterpretedNormalizer` rewrites derived symbols into a smaller set (for example `$greater` into `$less` with swapped arguments), so later steps only see normalised symbols.

First-order reasoning modulo arithmetic is not semi-decidable in general (it can express the integers with multiplication). Vampire combines several incomplete techniques that work well in practice. `Options::complete` returns false whenever interpreted arithmetic is present, so Vampire never reports `Satisfiable` from a saturation of an arithmetic problem.

<a name="sec-sb-evaluation"></a>
## 21.2 Evaluation and arithmetic simplification

- `InterpretedEvaluation` ([`Inferences/InterpretedEvaluation.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/InterpretedEvaluation.cpp)) evaluates ground arithmetic: $`2+3`$ becomes $`5`$, $`1 < 2`$ becomes true and is removed. It is the default ([`--evaluation simple`](29-option-reference.md#opt-evaluation)).
- `PolynomialEvaluationRule` brings arithmetic terms to a polynomial normal form (`ev=cautious` or `force`). In rare cases the normal form is not smaller in the term ordering; `cautious` then adds the normalised clause instead of replacing the premise, `force` replaces it anyway and may break completeness.
- `Cancellation` ([`--cancellation`](29-option-reference.md#opt-cancellation)), `GaussianVariableElimination` ([`--gaussian_variable_elimination`](29-option-reference.md#opt-gaussian_variable_elimination), for example $`6x \neq 2y \lor p(x,y) \Rightarrow p(2y/6, y)`$), the arithmetic subterm generalisations ([`--arithmetic_subterm_generalizations`](29-option-reference.md#opt-arithmetic_subterm_generalizations)) and `PushUnaryMinus` come from the paper "Making Theory Reasoning Simpler" (International Conference on Tools and Algorithms for the Construction and Analysis of Systems ([TACAS](glossary.md#acr-TACAS)) 2021). Each has the same `cautious`/`force` distinction.

<a name="sec-sb-theory-axioms"></a>
## 21.3 Theory axioms

`TheoryAxioms::apply` ([`Shell/TheoryAxioms.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/TheoryAxioms.cpp)) adds axioms for the interpreted operations that actually occur. For integers with only addition and ordering it adds commutative group axioms for $`+`$, total order axioms for $`<`$, monotonicity ($`x<y \to x+z < y+z`$) and the integer-specific $`\neg(x<y) \lor \neg(y < x+1)`$. With multiplication, division, divisibility, floor, ceiling, round or truncation it adds the corresponding axiom groups; rationals and reals get the field versions; arrays get read-over-write (`addArrayWriteAxioms`) and extensionality. Each axiom is marked cheap or expensive; [`--theory_axioms`](29-option-reference.md#opt-theory_axioms) ([`-tha`](29-option-reference.md#opt-theory_axioms)) chooses `on` (all, default), `some` (cheap only) or `off`. [`--show_theory_axioms`](29-option-reference.md#opt-show_theory_axioms) prints them.

**Takeaway**

Theory axioms make arithmetic reasoning possible by plain superposition, but they are prolific: commutativity and associativity alone generate many clauses. This is why the portfolio has strategies with `sos=theory` (theory axioms in the set of support) and theory split queues ([`-thsq`](29-option-reference.md#opt-theory_split_queue)).

<a name="sec-sb-thi"></a>
## 21.4 Theory instantiation

**Definition (Theory instantiation)**

**Theory instantiation** (Reger, Suda and Voronkov, "Unification with Abstraction and Theory Instantiation in Saturation-Based Reasoning", International Conference on Tools and Algorithms for the Construction and Analysis of Systems ([TACAS](glossary.md#acr-TACAS)) 2018) takes a clause $`T[\bar x] \lor C[\bar x]`$ where $`T`$ is a pure theory part, asks an Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) solver for terms $`\bar t`$ such that $`\neg T[\bar t]`$ is valid, and derives $`C[\bar t]`$.

For example, from $`x \geq 5 \lor p(x)`$ the solver can propose $`x := 0`$, since $`\neg(0 \geq 5)`$ holds, giving $`p(0)`$. The rule is `TheoryInstAndSimp` ([`Inferences/TheoryInstAndSimp.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/TheoryInstAndSimp.cpp)), available only in builds with Z3 (`VZ3`). [`--theory_instantiation`](29-option-reference.md#opt-theory_instantiation) ([`-thi`](29-option-reference.md#opt-theory_instantiation)) selects which theory literals form $`T`$: `all`, `strong` (interpreted predicates but no positive equalities), `neg_eq` (negative equalities), `overlap`; `new` and `full` are deprecated. [`--theory_instantiation_tautology_deletion`](29-option-reference.md#opt-theory_instantiation_tautology_deletion) deletes clauses whose theory part is valid; [`--theory_instantiation_generalisation`](29-option-reference.md#opt-theory_instantiation_generalisation) asks for more general instances (useful with datatypes, at the price of two solver calls).

<a name="sec-sb-uwa"></a>
## 21.5 Unification with abstraction

**Definition (Unification with abstraction)**

Unification With Abstraction ([UWA](glossary.md#acr-UWA)) replaces failure of unification on interpreted terms by a constraint. Instead of failing to unify $`s`$ and $`t`$, it unifies the rest and adds the literal $`s \neq t`$ to the conclusion. It comes from the same International Conference on Tools and Algorithms for the Construction and Analysis of Systems ([TACAS](glossary.md#acr-TACAS)) 2018 paper as theory instantiation.

**Example**

Resolving $`p(1) \lor C`$ with $`\neg p(a+2)`$ fails syntactically. With [UWA](glossary.md#acr-UWA) it produces $`C \lor 1 \neq a+2`$, and arithmetic reasoning can later solve the constraint ($`a = -1`$) or refute it.

[`--unification_with_abstraction`](29-option-reference.md#opt-unification_with_abstraction) ([`-uwa`](29-option-reference.md#opt-unification_with_abstraction)) chooses when to abstract ([`Kernel/UnificationWithAbstraction.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/UnificationWithAbstraction.cpp)):

| **Value** | **Abstract when** |
| --- | --- |
| `off` | never |
| `interpreted_only` | both terms have interpreted top symbols |
| `one_side_interpreted` | at least one does |
| `one_side_constant` | one is an interpreted constant (a numeral) |
| `all`, `ground` | always; only when both are ground |
| `func_ext` | for functional extensionality in higher-order problems |
| `alasca_one_interp`, `alasca_can_abstract`, `alasca_main`, `alasca_main_floor` | the Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) variants (International Conference on Logic for Programming, Artificial Intelligence and Reasoning ([LPAR](glossary.md#acr-LPAR)) 2023, "Refining Unification with Abstraction") |
| `hol` | higher-order parts whose unification is undecidable |
| `auto` (default) | resolved before saturation (below) |

`Options::resolveAwayAutoValues` turns `auto` into `alasca_main_floor` when [ALASCA](glossary.md#acr-ALASCA) is on and applies, into `hol` with fixed-point iteration on higher-order problems, and into `off` otherwise. [`--unification_with_abstraction_fixed_point_iteration`](29-option-reference.md#opt-unification_with_abstraction_fixed_point_iteration) ([`-uwa_fpi`](29-option-reference.md#opt-unification_with_abstraction_fixed_point_iteration)) reruns the abstracting unifier to avoid unnecessary constraints that depend on argument order. Any [UWA](glossary.md#acr-UWA) other than `off` makes `Options::complete` false, because spurious saturations become possible.

<a name="sec-sb-alasca"></a>
## 21.6 ALASCA

**Definition (ALASCA)**

Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) is a superposition calculus for first-order logic with linear real arithmetic and uninterpreted functions (Korovin, Kovács, Reger, Schoisswohl, Voronkov; International Conference on Tools and Algorithms for the Construction and Analysis of Systems ([TACAS](glossary.md#acr-TACAS)) 2023). It works on arithmetic literals normalised to the form $`\sum k_i t_i \mathrel{\diamond} 0`$ with $`\diamond \in \{>, \geq, =, \neq\}`$ and replaces axiom-based arithmetic by dedicated inference rules.

**Takeaway (Off by default in this revision)**

The option texts of [`--unification_with_abstraction`](29-option-reference.md#opt-unification_with_abstraction) and [`--term_ordering`](29-option-reference.md#opt-term_ordering) say [ALASCA](glossary.md#acr-ALASCA) is "on by default", but the code default of [`--abstracting_linear_arithmetic_superposition_calculus`](29-option-reference.md#opt-abstracting_linear_arithmetic_superposition_calculus) ([`-alasca`](29-option-reference.md#opt-abstracting_linear_arithmetic_superposition_calculus)) is `false`. [ALASCA](glossary.md#acr-ALASCA) runs only when switched on and when the problem contains arithmetic it handles (`doesAlascaTakeOver`).

When [ALASCA](glossary.md#acr-ALASCA) takes over, `createFromOptions` does not register ordinary superposition, binary resolution or equality factoring; it registers [ALASCA](glossary.md#acr-ALASCA)'s versions ([`Inferences/ALASCA/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/Inferences/ALASCA/)):

- `ALASCA::Superposition`, `ALASCA::BinaryResolution`, `ALASCA::EqFactoring`: the standard rules adapted to arithmetic normal forms.
- `ALASCA::FourierMotzkin`: from $`s + t > 0`$ and $`-s + u > 0`$ derive $`t + u > 0`$, the first-order lifting of Fourier-Motzkin elimination; `IntegerFourierMotzkin` and `FloorFourierMotzkin` handle integers and floor.
- `ALASCA::InequalityFactoring`, `ALASCA::TermFactoring`: factoring rules for inequalities and repeated subterms.
- `ALASCA::VariableElimination` or, by default, `ALASCA::VirasQuantifierElimination`: eliminate variables that occur only in arithmetic positions.
- `ALASCA::Coherence`, `CoherenceNormalization`, `FloorBounds`: reasoning about floor and the integer-real interface.
- Immediate simplifications: `ALASCA::Normalization`, `ALASCA::TautologyDeletion`, `FloorElimination`, and optionally abstraction ([`--alasca_abstraction`](29-option-reference.md#opt-alasca_abstraction)) and strong inequality normalisation; demodulation ([`--alasca_demodulation`](29-option-reference.md#opt-alasca_demodulation)) as forward and backward simplification.

With [ALASCA](glossary.md#acr-ALASCA) the `auto_kbo` ordering resolves to one of the arithmetic-aware orderings QKBO or LAKBO, depending on the mix of integer and real arithmetic ([`Kernel/QKbo.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/QKbo.cpp)).

<a name="sec-sb-viras"></a>
## 21.7 VIRAS

**Definition (VIRAS)**

Virtual Integer-Real Arithmetic Substitution ([VIRAS](glossary.md#acr-VIRAS)) is a conflict-driven quantifier elimination method for linear integer-real arithmetic (International Conference on Logic for Programming, Artificial Intelligence and Reasoning ([LPAR](glossary.md#acr-LPAR)) 2024, "[VIRAS](glossary.md#acr-VIRAS): Conflict-Driven Quantifier Elimination for Integer-Real Arithmetic"). In Vampire it eliminates a variable from a clause by replacing it with finitely many candidate terms, as virtual substitution does in classical quantifier elimination.

The option is [`--virtual_integer_real_arithmetic_substitution`](29-option-reference.md#opt-virtual_integer_real_arithmetic_substitution) ([`-viras`](29-option-reference.md#opt-virtual_integer_real_arithmetic_substitution)), on by default but only useful together with Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)); when it is off, [ALASCA](glossary.md#acr-ALASCA) uses its older `VariableElimination`. The algorithm itself is a separate library, the git submodule [`viras/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/viras/), called through [`Inferences/ALASCA/VirasInterfacing.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/ALASCA/VirasInterfacing.hpp). A plain `git archive` of Vampire leaves that directory empty; CMake checks it out automatically when building from a git clone.

<a name="sec-sb-arrays"></a>
## 21.8 Arrays

Arrays are handled by axioms. `addArrayWriteAxioms` adds read-over-write: $`\mathit{select}(\mathit{store}(a,i,v), i) = v`$ and $`i = j \lor \mathit{select}(\mathit{store}(a,i,v), j) = \mathit{select}(a,j)`$. `addArrayExtensionalityAxioms` adds extensionality with a fresh "difference" function. Unification With Abstraction ([UWA](glossary.md#acr-UWA)) and theory instantiation can help with array indices. Arrays make `Options::complete` false.

<a name="sec-sb-datatypes"></a>
## 21.9 Datatypes (term algebras)

**Definition (Term algebra)**

A **term algebra** is a sort whose elements are exactly the finite terms built from its constructors, such as lists from `nil` and `cons`. Its theory says constructors are injective, distinct constructors give distinct values, every value is built by some constructor (exhaustiveness), and no term is a proper subterm of itself (acyclicity).

Datatypes come from Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) `declare-datatypes` or from Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) extensions. Vampire supports them in two ways:

- Axioms (`TheoryAxioms::addExhaustivenessAxiom`, `addDistinctnessAxiom`, `addInjectivityAxiom`, `addDiscriminationAxiom`, `addAcyclicityAxiom`); [`--term_algebra_exhaustiveness_axiom`](29-option-reference.md#opt-term_algebra_exhaustiveness_axiom) ([`-taea`](29-option-reference.md#opt-term_algebra_exhaustiveness_axiom), default on).
- Rules ([`Inferences/TermAlgebraReasoning.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/TermAlgebraReasoning.cpp)), switched by [`--term_algebra_rules`](29-option-reference.md#opt-term_algebra_rules) ([`-tar`](29-option-reference.md#opt-term_algebra_rules), default on): distinctness ($`c_1(\dots) = c_2(\dots) \lor A \Rightarrow A`$ for distinct constructors), distinctness tautology deletion, injectivity, negative injectivity.

Acyclicity needs care because it is not first-order axiomatisable without a subterm predicate. [`--term_algebra_acyclicity`](29-option-reference.md#opt-term_algebra_acyclicity) ([`-tac`](29-option-reference.md#opt-term_algebra_acyclicity)) chooses `off` (default; sound but incomplete), `axiom` (subterm predicate with transitivity axioms), `rule` (a dedicated hyper-resolution rule, `AcyclicityGIE`) or `light` (`AcyclicityGIE1`: derive disequalities between a term and its known subterms). Codatatypes (infinite terms) have different semantics and do not get the acyclicity treatment.

<a name="sec-sb-induction"></a>
## 21.10 Induction

**Definition (Induction in saturation)**

**Induction in saturation** (Reger and Voronkov, Conference on Automated Deduction ([CADE](glossary.md#acr-CADE)) 2019, and later work with Hajdu, Hozzová, Kovács and Schoisswohl) adds instances of induction schemata as clauses during proof search. When a clause such as $`\neg L[t]`$ appears, where $`t`$ is a term of an inductive sort (typically a Skolem constant from the negated goal), the rule adds the clausal form of an induction axiom for $`L`$, chosen so that it resolves with the premise.

**Example**

From the negated goal $`\neg(\mathit{len}(\mathit{app}(\sigma, \mathit{nil})) = \mathit{len}(\sigma))`$ with Skolem list $`\sigma`$, structural induction adds
$`\big(L[\mathit{nil}] \land \forall x\,\forall y\,(L[y] \to L[\mathit{cons}(x,y)])\big) \to \forall z\, L[z]`$
for $`L[z] = (\mathit{len}(\mathit{app}(z,\mathit{nil})) = \mathit{len}(z))`$. Resolving its clausal form with the premise leaves the base case and the step case as new goals.

**In Vampire (The induction code)**

`Induction` ([`Inferences/Induction.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/Induction.cpp)) is a generating inference. For each premise that `InductionHelper::isInductionClause` accepts, `processLiteral` finds induction terms through `InductionTermIndex` and `StructInductionTermIndex`, builds an `InductionContext`, instantiates an `InductionTemplate` ([`Kernel/InductionTemplate.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/InductionTemplate.hpp): cases with hypotheses and a conclusion), clausifies the formula and resolves the result against the premises (inference `INDUCTION_HYPERRESOLUTION`). Integer induction uses bounds found in `UnitIntegerComparisonLiteralIndex` and produces up, down, finite-interval or default-bound schemata. `InductionFormulaIndex` remembers induction formulas already added so they are not repeated.

| **Option (default)** | **Effect** |
| --- | --- |
| [`--induction`](29-option-reference.md#opt-induction), [`-ind`](29-option-reference.md#opt-induction) (none) | `struct`, `int` or `both`. |
| [`--structural_induction_kind`](29-option-reference.md#opt-structural_induction_kind), [`-sik`](29-option-reference.md#opt-structural_induction_kind) (one) | Schema: `one`, `two`, `three`, `recursion`, `all`. |
| [`--int_induction_kind`](29-option-reference.md#opt-int_induction_kind), [`-iik`](29-option-reference.md#opt-int_induction_kind) (one) | Integer schema kind. |
| [`--int_induction_interval`](29-option-reference.md#opt-int_induction_interval) (both) | Infinite intervals, finite intervals, or both. |
| [`--induction_max_depth`](29-option-reference.md#opt-induction_max_depth), [`-indmd`](29-option-reference.md#opt-induction_max_depth) (0) | Bound on nested induction (0: none). |
| [`--induction_neg_only`](29-option-reference.md#opt-induction_neg_only), [`--induction_unit_only`](29-option-reference.md#opt-induction_unit_only), [`--induction_ground_only`](29-option-reference.md#opt-induction_ground_only) (on) | Restrict premises to negative, unit, ground literals. |
| [`--induction_on_complex_terms`](29-option-reference.md#opt-induction_on_complex_terms), [`-indoct`](29-option-reference.md#opt-induction_on_complex_terms) (off) | Induct on compound ground terms, not only constants. |
| [`--induction_gen`](29-option-reference.md#opt-induction_gen), [`-indgen`](29-option-reference.md#opt-induction_gen) (off) | Induction with generalisation over occurrences. |
| [`--induction_strengthen_hypothesis`](29-option-reference.md#opt-induction_strengthen_hypothesis) (off) | Generalise other Skolems in hypotheses. |
| [`--non_unit_induction`](29-option-reference.md#opt-non_unit_induction), [`-nui`](29-option-reference.md#opt-non_unit_induction) (off) | Induct on clause sets, not only units. |

The portfolio has dedicated schedules: `induction`, `struct_induction`, `struct_induction_tip`, `integer_induction`, `intind_oeis`.

[Previous](20-avatar.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](22-hol.md) · [Edit source](../chapters/implementation/21-theories.tex)
