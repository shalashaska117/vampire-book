[Previous](26-testing.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](28-key-options.md)

<a name="ch-capabilities"></a>
# 27. What Vampire can solve

Choose a task, run the example and check the status before reading the proof. The final section explains which conclusions a failed search permits.

<a name="sec-op-question"></a>
## 27.1 The question Vampire answers

**Definition (Vampire's task)**

Given a set of formulas $`A`$ (axioms) and possibly a conjecture $`G`$, Vampire tries to show that $`A \cup \{\neg G\}`$ is **unsatisfiable**. If it succeeds, $`G`$ follows from $`A`$. Without a conjecture, it tries to show that $`A`$ itself is unsatisfiable.

Vampire is a refutation prover: it negates the goal, turns everything into clauses, and searches for a contradiction (the empty clause) by saturation ([Chapter 7](07-superposition.md#ch-superposition)). A run ends in one of three ways:

1. **A refutation is found.** The answer is `Theorem` (with a conjecture), `Unsatisfiable` (without one) or `ContradictoryAxioms` (the contradiction does not use the conjecture).
1. **The problem is shown satisfiable.** Either the clause set saturates under a complete strategy, or the finite model builder finds a model. The answer is `CounterSatisfiable` (with a conjecture) or `Satisfiable` (without one).
1. **Neither happens.** A time, memory or instruction limit stops the run, or the strategy gives up because it is incomplete. No claim is made.

**Takeaway**

First-order validity is only semi-decidable ([Chapter 3](03-metatheory.md#ch-metatheory)). Vampire is guaranteed to find a proof of every theorem given enough time and a complete strategy, but it cannot be guaranteed to stop on a non-theorem. A missing answer is never evidence either way.

<a name="sec-op-languages"></a>
## 27.2 Input languages

Vampire reads two families of input: the Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) languages and Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) version 2. Both are described as logics in [Chapter 11](11-languages.md#ch-languages); this section lists what this build accepts.

<a name="sec-op-tptp"></a>
### 27.2.1 TPTP

A [TPTP](glossary.md#acr-TPTP) file is a list of annotated formulas `lang(name, role, formula).` plus `include('file').` directives. The parser in [`Parse/TPTP.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Parse/TPTP.cpp) accepts six statement kinds:

| **Statement** | **What it contains** |
| --- | --- |
| `cnf(...)` | Clauses: disjunctions of literals, variables implicitly universal (the Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)) language). |
| `fof(...)` | Untyped first-order formulas with quantifiers and all connectives: the First-Order Form ([FOF](glossary.md#acr-FOF)) language. |
| `tff(...)` | Typed first-order formulas, the Typed First-order Form ([TFF](glossary.md#acr-TFF)) language: declared sorts, arithmetic over `$int`, `$rat`, `$real`, Boolean terms with `$ite` and `$let`, and rank-1 polymorphism, the Typed First-order form, rank-1 polymorphic ([TF1](glossary.md#acr-TF1)) extension, with type quantifiers `!>`. |
| `tcf(...)` | Typed clauses: the Typed Clause Form ([TCF](glossary.md#acr-TCF)) language. Vampire also prints this format in [`--mode tclausify`](29-option-reference.md#opt-mode). |
| `thf(...)` | Typed higher-order formulas, the Typed Higher-order Form ([THF](glossary.md#acr-THF)) language: function variables, application `@`, lambda `^`, Boolean variables. |
| `vampire(...)` | Vampire-specific directives inside the file, for example `vampire(option, age_weight_ratio, 3).` sets an option. |

Roles decide how a formula is used. `axiom`, `hypothesis`, `definition` and similar are assumptions. `conjecture` is negated before the search. `negated_conjecture` is taken as already negated. `question` is a conjecture whose existential witnesses Vampire should report ([Section 27.4.4](27-capabilities.md#sec-op-task-qa)).

**In Vampire (where includes are found)**

`include('Axioms/GRP001-0.ax').` is resolved in this order ([`Parse/TPTP.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Parse/TPTP.cpp), `TPTP::resolveInclude`): an absolute path as given; relative to the including file's directory; relative to the environment variable `TPTP`; relative to the [`--include`](29-option-reference.md#opt-include) option; relative to the current directory.

<a name="sec-op-smtlib"></a>
### 27.2.2 SMT-LIB 2

An [SMT-LIB](glossary.md#acr-SMTLIB) file is a script of commands. [`Parse/SMTLIB2.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Parse/SMTLIB2.cpp) accepts `set-logic`, `set-info`, `set-option`, `declare-sort`, `define-sort`, `declare-sort-parameter`, `declare-fun`, `declare-const`, `define-fun`, `define-fun-rec`, `define-funs-rec`, `define-const`, `declare-datatype`, `declare-datatypes`, `declare-codatatypes`, `assert`, `check-sat`, `push`, `get-info`, `get-unsat-core`, `reset` and `exit`. An assertion can be marked as the goal with the annotation `(! F :goal name)` (option [`--parse_goal_annotations`](29-option-reference.md#opt-parse_goal_annotations), on by default).

The logic named by `set-logic` must be one Vampire knows ([`Shell/SMTLIBLogic.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/SMTLIBLogic.hpp)). Logic names are built from letters: `QF_` means quantifier-free, `A` arrays, `UF` uninterpreted functions, `DT` datatypes, `L`/`N` linear or non-linear, `I`/`R`/`IRA` integer, real or both, `IDL`/`RDL` difference logic, `BV` bit-vectors.

| **Behaviour** | **Logics** |
| --- | --- |
| Accepted | `ALL`, `UF`, `UFDT`, `UFIDL`, `UFLIA`, `UFNIA`, `UFDTLIA`, `UFDTLIRA`, `UFDTNIA`, `UFDTNIRA`, `LIA`, `NIA`, `ALIA`, `ANIA`, `AUFLIA`, `AUFNIA`, `AUFLIRA`, `AUFNIRA`, `AUFDTLIA`, `AUFDTLIRA`, `AUFDTNIRA`, `QF_UF`, `QF_AX`, `QF_IDL`, `QF_LIA`, `QF_LIRA`, `QF_NIA`, `QF_NIRA`, `QF_ALIA`, `QF_ANIA`, `QF_AUFLIA`, `QF_AUFNIA`, `QF_UFIDL`, `QF_UFLIA`, `QF_UFNIA` |
| Accepted, decimals read as reals | `LRA`, `NRA`, `UFLRA`, `QF_LRA`, `QF_NRA`, `QF_RDL`, `QF_UFLRA`, `QF_UFNRA` |
| Rejected (user error) | every bit-vector logic: `BV`, `UFBV`, `QF_BV`, `QF_ABV`, `QF_AUFBV`, `QF_UFBV` |
| Unknown name | rejected unless [`--ignore_unrecognized_logic on`](29-option-reference.md#opt-ignore_unrecognized_logic), which tries anyway |

There is no support for strings, bit-vectors or floating point.

<a name="sec-op-syntax"></a>
### 27.2.3 Choosing the syntax

[`--input_syntax`](29-option-reference.md#opt-input_syntax) takes `tptp`, `smtlib2` or `auto` (default). With `auto`, a file whose name ends in `smt` or `smt2` is tried as [SMT-LIB](glossary.md#acr-SMTLIB) first and as [TPTP](glossary.md#acr-TPTP) if that fails; any other file is tried in the opposite order. Every run prints which one it tried first:

```text
% Running in auto input_syntax mode. Trying TPTP
```

Standard input has no file name, so `auto` falls back to [TPTP](glossary.md#acr-TPTP) there.

<a name="sec-op-theories"></a>
## 27.3 Logics and theories

The table lists every fragment Vampire handles and where the support stops. The second column gives the Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) or Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) syntax; the third names the methods involved, among them Finite Model Building ([FMB](glossary.md#acr-FMB)), Unification With Abstraction ([UWA](glossary.md#acr-UWA)) and Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)), which Part II explains. "Complete" means that, with default options, a refutation exists for every unsatisfiable input and a finished saturation proves satisfiability ([Section 27.6](27-capabilities.md#sec-op-limits)).

| **Fragment** | **Written as** | **Support and limits** |
| --- | --- | --- |
| Propositional and Effectively Propositional Reasoning ([EPR](glossary.md#acr-EPR)) | `cnf`, `fof`, [SMT-LIB](glossary.md#acr-SMTLIB) `QF_UF` | Complete; decidable fragments, so Vampire terminates on them in principle. The portfolio has a dedicated schedule for them. |
| First-order logic without equality | `fof`, `cnf` | Complete (resolution, [Chapter 5](05-resolution.md#ch-resolution)). |
| First-order logic with equality | `fof`, `cnf` | Complete (superposition, [Chapter 7](07-superposition.md#ch-superposition)). |
| Many-sorted logic | `tff` | Complete. Sorts are respected by unification; [FMB](glossary.md#acr-FMB) infers and uses them. |
| Rank-1 polymorphism: Typed First-order form, rank-1 polymorphic ([TF1](glossary.md#acr-TF1)) | `tff` with `!>` | Supported in saturation. Rejected by [FMB](glossary.md#acr-FMB) and by `model_check`; general splitting and theory flattening are skipped with a warning. Only prenex type quantification is allowed. |
| Boolean terms: first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) | `$ite`, `$let`, formulas as arguments | Supported, by two clausifiers ([`--newcnf`](29-option-reference.md#opt-newcnf), [Chapter 16](16-preprocessing.md#ch-preprocessing)). |
| Integer, rational and real arithmetic | `$int`, `$rat`, `$real`; [SMT-LIB](glossary.md#acr-SMTLIB) `Int`, `Real` | Supported and incomplete. Theory axioms, evaluation, [UWA](glossary.md#acr-UWA), theory instantiation through Z3, [ALASCA](glossary.md#acr-ALASCA) ([Chapter 21](21-theories.md#ch-theories)). Arithmetic makes Vampire unable to report satisfiable by saturation. |
| Arrays | [SMT-LIB](glossary.md#acr-SMTLIB) `Array`, [TPTP](glossary.md#acr-TPTP) `$select`/`$store` | Supported with read-over-write axioms and extensionality reasoning; incomplete. |
| Datatypes and codatatypes | [SMT-LIB](glossary.md#acr-SMTLIB) `declare-datatypes`, `declare-codatatypes` | Term-algebra rules for distinctness, injectivity and acyclicity ([`--term_algebra_rules`](29-option-reference.md#opt-term_algebra_rules), [`--term_algebra_acyclicity`](29-option-reference.md#opt-term_algebra_acyclicity)). Complete only for datatypes with finitely many values. |
| Induction | datatypes or integers, [`--induction`](29-option-reference.md#opt-induction) | Off by default. Structural and integer induction are added as inferences; induction is incomplete by nature. |
| Higher-order logic | `thf` | Supported, including lambdas, choice and extensionality. Not combinable with arithmetic or other theories (user error), no `$distinct`; incomplete (bounded higher-order unification). |
| Strings, bit-vectors, floating point | [SMT-LIB](glossary.md#acr-SMTLIB) | Not supported. |

<a name="sec-op-tasks"></a>
## 27.4 What Vampire can be asked to do

Each subsection shows one task with a real run. Output is trimmed where marked by "..."; the version banner and statistics at the end of each run are omitted.

<a name="sec-op-task-prove"></a>
### 27.4.1 Prove a theorem

The problem `rule.p`:

[`examples/rule.p`](../examples/rule.p)

```text
fof(rule, axiom, ![X]: (p(X) => q(X))).
fof(fact, axiom, p(a)).
fof(goal, conjecture, q(a)).
```

Command `vampire -t 10 rule.p`:

```text
% Running in auto input_syntax mode. Trying TPTP
% Refutation found. Thanks to Tanya!
% SZS status Theorem for rule
% SZS output start Proof for rule
1. ! [X0] : (p(X0) => q(X0)) [input rule "rule.p"]
2. p(a) [input fact "rule.p"]
3. q(a) [input_conjecture goal "rule.p"]
4. ~ q(a) [conjecture_negation 3]
5. ~q(a) [flattening 4]
6. ! [X0] : (q(X0) | ~p(X0)) [ennf_transformation 1]
7. ~p(X0) | q(X0) [cnf_transformation 6]
8. p(a) [cnf_transformation 2]
9. ~q(a) [cnf_transformation 5]
10. q(a) [resolution 7,8]
11. $false [forward_subsumption_resolution 10,9]
% SZS output end Proof for rule
```

Every line is one step: a number, the formula or clause, and in brackets the rule and the premises. Steps 1-3 are the input; 4 negates the conjecture; 5-9 are preprocessing, that is Extended Negation Normal Form ([ENNF](glossary.md#acr-ENNF)) and clausification ([Chapter 4](04-normal.md#ch-normal)); 10 is *binary resolution*; 11 derives the empty clause `$false` by *subsumption resolution*. [Chapter 24](24-proofs.md#ch-proofs) explains the proof format; [`--proof`](29-option-reference.md#opt-proof) changes it.

A larger example with equality, `group.p` (every element is its own inverse, so the group is commutative), is solved by *superposition* and *demodulation*. The core of the proof:

```text
8. mult(sK0,sK1) != mult(sK1,sK0) [skolemize 7]
...
15. mult(X0,mult(X0,X1)) = mult(e,X1) [superposition 9,12]
22. mult(X0,mult(X0,X1)) = X1 [forward_demodulation 15,10]
25. mult(X0,e) = X0 [superposition 22,12]
86. mult(X1,mult(X0,X1)) = X0 [forward_demodulation 78,25]
158. mult(X0,X1) = mult(X1,X0) [superposition 22,86]
249. mult(sK0,sK1) != mult(sK0,sK1) [superposition 13,158]
250. $false [trivial_inequality_removal 249]
```

`sK0` and `sK1` are Skolem constants: the negated conjecture says "there are $`x,y`$ with $`xy \neq yx`$", and Skolemisation names them.

<a name="sec-op-task-refute"></a>
### 27.4.2 Refute a set of formulas

Without a conjecture the answer is `Unsatisfiable`. In Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) the convention is that the assertions are checked for satisfiability:

[`examples/parity.smt2`](../examples/parity.smt2)

```text
(set-logic LIA)
(declare-fun x () Int)
(declare-fun y () Int)
(assert (= (+ x y) 10))
(assert (= (- x y) 3))
(check-sat)
```

$`x+y=10`$ and $`x-y=3`$ give $`2x = 13`$, impossible over the integers. Vampire answers `% SZS status Unsatisfiable for lia`; the proof uses the integer theory axioms Vampire adds (`tha_...` steps). With [`--output_mode smtcomp`](29-option-reference.md#opt-output_mode) it prints only `unsat`, as an Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) solver would.

The arrays problem below (`QF_AX`) is refuted from the read-over-write axiom `tha_array_write2`:

[`examples/arrays.smt2`](../examples/arrays.smt2)

```text
(set-logic QF_AX)
(declare-sort I 0)
(declare-sort V 0)
(declare-const a (Array I V))
(declare-const i I)
(declare-const j I)
(declare-const v V)
(assert (not (= i j)))
(assert (not (= (select (store a i v) j) (select a j))))
(check-sat)
```

<a name="sec-op-task-countersat"></a>
### 27.4.3 Show that a conjecture does not follow

Vampire has two ways to answer `CounterSatisfiable`.

**By saturation.** If the clause set saturates under a complete strategy, it is satisfiable ([Chapter 7](07-superposition.md#ch-superposition)). For `nontheorem.p`:

[`examples/nontheorem.p`](../examples/nontheorem.p)

```text
fof(distinct, axiom, a != b).
fof(swap1, axiom, f(a) = b).
fof(swap2, axiom, f(b) = a).
fof(goal, conjecture, ![X]: f(X) = X).
```

the default run prints the saturated set itself:

```text
% SZS status CounterSatisfiable for nontheorem
% SZS output start Saturation.
cnf(u10,axiom, (a = f(b))).
cnf(u8,axiom, (a != b)).
cnf(u11,negated_conjecture, (sK0 != f(sK0))).
cnf(u9,axiom, (b = f(a))).
% SZS output end Saturation.
```

No inference applies to these four clauses any more, and the strategy is complete, so they have a model. When preprocessing removed symbols (here, a predicate that occurs with one polarity only), Vampire prints how to extend the model in a section `Definitions and Model Updates`, for example `define r(X0) := $false`.

**By finite model building.** [`--saturation_algorithm fmb`](29-option-reference.md#opt-saturation_algorithm) searches for a finite model directly ([Chapter 23](23-fmb.md#ch-fmb)):

```text
% TRYING [1]
% TRYING [2]
% Finite Model Found!
% SZS status CounterSatisfiable for nontheorem
% SZS output start FiniteModel for nontheorem
tff('declare_$i1',type,'fmb_$i_1':$i).
tff('declare_$i2',type,'fmb_$i_2':$i).
tff('finite_domain_$i',axiom,
      ! [X:$i] : ( X = 'fmb_$i_1' | X = 'fmb_$i_2' ) ).
tff(a_definition,axiom,a = 'fmb_$i_1').
tff(b_definition,axiom,b = 'fmb_$i_2').
tff(function_f,axiom,
           f('fmb_$i_1') = 'fmb_$i_2'
         & f('fmb_$i_2') = 'fmb_$i_1' ).
% SZS output end FiniteModel for nontheorem
```

Size 1 fails because $`a \neq b`$; size 2 works: $`f`$ swaps the two elements and is not the identity.

<a name="sec-op-task-qa"></a>
### 27.4.4 Answer a question

A `question` asks for witnesses of an existential conjecture. Vampire adds an answer literal $`\mathit{ans}(x)`$ to the negated question and reports the term it is instantiated with when the refutation closes.

[`examples/grandparent.p`](../examples/grandparent.p)

```text
fof(parent1, axiom, parent(tom, bob)).
fof(parent2, axiom, parent(bob, ann)).
fof(grand, axiom, ![X,Y,Z]: ((parent(X,Y) & parent(Y,Z)) => grandparent(X,Z))).
fof(who, question, ?[G]: grandparent(tom, G)).
```

```text
6. ~ ? [X0] : (grandparent(tom,X0) & ans0(X0)) [answer_literal_injection 5]
...
17. ~ans0(ann) [resolution 16,13]
18. ans0(X0) [answer_literal_resolver]
19. $false [unit_resulting_resolution 17,18]
% SZS output end Proof for question
% SZS answers Tuple [[G:=ann]|_] for question
```

The default [`--question_answering auto`](29-option-reference.md#opt-question_answering) turns this on as soon as the parser sees a `question` role ([Section 28.18](28-key-options.md#sec-op-qa)).

<a name="sec-op-task-induction"></a>
### 27.4.5 Prove by induction

Facts about all natural numbers need induction, which plain first-order reasoning does not provide.

[`examples/plus.smt2`](../examples/plus.smt2)

```text
(set-logic UFDT)
(declare-datatypes ((Nat 0)) (((zero) (s (pred Nat)))))
(declare-fun plus (Nat Nat) Nat)
(assert (forall ((y Nat)) (= (plus zero y) y)))
(assert (forall ((x Nat) (y Nat)) (= (plus (s x) y) (s (plus x y)))))
(assert (not (forall ((x Nat)) (= (plus x zero) x))))
(check-sat)
```

With default options Vampire runs until the time limit (`Termination reason: Time limit`). With [`--induction struct`](29-option-reference.md#opt-induction) it proves it at once:

```text
8. sK0 != plus(sK0,zero) [skolemize 7]
12. ((zero = plus(zero,zero)) & ! [X0 : 'Nat'] : ((plus(X0,zero) = X0) =>
    (s(X0) = plus(s(X0),zero)))) => ! [X1 : 'Nat'] : (plus(X1,zero) = X1)
    [structural_induction_formula_one]
...
21. sK2 != plus(sK2,zero) [term_algebras_negative_injectivity_simplifying 20]
22. $false [forward_subsumption_resolution 21,19]
```

Step 12 is the induction axiom instance for the goal literal: base case, step case, conclusion. The rest is ordinary superposition reasoning on its clauses ([Section 28.15](28-key-options.md#sec-op-ind)).

<a name="sec-op-task-hol"></a>
### 27.4.6 Reason in higher-order logic

[`examples/function.p`](../examples/function.p)

```text
thf(f_type, type, f: $i > $i).
thf(goal, conjecture, ?[G: $i > $i]: ![X: $i]: ((G @ X) = (f @ X))).
```

The goal asks for a function equal to $`f`$ on every argument. Vampire finds $`G := \lambda y.\, f\,((\lambda z.z)\,y)`$ by higher-order unification and closes the proof after *beta-eta normalisation*:

```text
6. f != (^[Y0 : $i]: (f @ ((^[Y1 : $i]: Y1) @ Y0))) [equality_resolution 5]
9. f != f [beta_eta_normalization 6]
10. $false [trivial_inequality_removal 9]
```

<a name="sec-op-task-poly"></a>
### 27.4.7 Reason with polymorphic types

[`examples/list.p`](../examples/list.p)

```text
tff(list_type, type, list: $tType > $tType).
tff(nil_type, type, nil: !>[A: $tType]: list(A)).
tff(cons_type, type, cons: !>[A: $tType]: (A * list(A)) > list(A)).
tff(nil_not_cons, axiom, ![A: $tType, X: A, L: list(A)]: nil(A) != cons(A, X, L)).
tff(goal, conjecture, ![X: $i]: cons($i, X, nil($i)) != nil($i)).
```

Type arguments are explicit (`nil($i)`); the type variable $`A`$ unifies with `$i` like any other variable. Vampire proves it by one superposition. Polymorphism also combines with arithmetic in this build: `$less(id($int,1),2)` with a polymorphic identity `id` is proved by superposition and evaluation.

<a name="sec-op-task-transform"></a>
### 27.4.8 Transform a problem without solving it

Several modes stop before the search and print a transformed problem. They are useful to feed another tool or to see what Vampire actually reasons about.

| **Mode** | **Prints** |
| --- | --- |
| [`--mode clausify`](29-option-reference.md#opt-mode) | The clauses after preprocessing, as `cnf` |
| [`--mode tclausify`](29-option-reference.md#opt-mode) | The same with sorted variables, as `tcf`; the theory axioms appear too |
| [`--mode preprocess`](29-option-reference.md#opt-mode) | The preprocessed formulas (before clausification) |
| [`--mode tpreprocess`](29-option-reference.md#opt-mode) | The same, typed |
| [`--mode output`](29-option-reference.md#opt-mode) | The parsed input, re-printed in Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) |
| [`--mode profile`](29-option-reference.md#opt-mode) | One line: the problem category, a bit set of properties, the number of atoms |

`vampire --mode clausify rule.p` prints:

```text
cnf(u7,axiom, (q(X0) | ~p(X0))).
cnf(u8,axiom, (p(a))).
cnf(u9,negated_conjecture, (~q(a))).
```

`vampire --mode profile group.p` prints `FEQ 0 5`: the category is First-order theorems with EQuality ([FEQ](glossary.md#acr-FEQ)), meaning the input has non-clausal formulas and equality; no special property bits are set; there are five atoms. The categories, defined in `Property::Category`, are the classical ones: unit equality, pure equality, Horn and non-Horn with or without equality, formulas with or without equality, and Effectively Propositional Reasoning ([EPR](glossary.md#acr-EPR)).

<a name="sec-op-task-portfolio"></a>
### 27.4.9 Run a portfolio

[`--mode casc`](29-option-reference.md#opt-mode) runs a schedule: a list of strategies, each with its own options and a time slice ([Chapter 25](25-portfolio.md#ch-portfolio)). The schedule is picked from the problem's properties:

```text
% Detected formulas, will run a generic FOF schedule.
% lrs+1011_32_tgt=full:sil=2000:alpa=true:...:ss=on:er=filter:ssat=axiom_1
    on group for (1ds/107Mi)
%  found proof, printing to "/tmp/vampire-proof-579-581"...
% SZS status Theorem for group
```

The long string is an encoded strategy ([Section 28.1](28-key-options.md#sec-op-how)). Other dispatch messages in [`CASC/Schedules.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/CASC/Schedules.cpp): a higher-order problem runs a greedy Higher-Order Logic ([HOL](glossary.md#acr-HOL)) sequence; arithmetic picks an arithmetic schedule aware of Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)); unit equality runs a dedicated Unit EQuality ([UEQ](glossary.md#acr-UEQ)) schedule; effectively propositional or ground problems run an [EPR](glossary.md#acr-EPR) schedule; clausal input runs a generic Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)) schedule. [`--mode casc`](29-option-reference.md#opt-mode) with [`--intent sat`](29-option-reference.md#opt-intent) runs the satisfiability schedule instead. [`--mode casc`](29-option-reference.md#opt-mode) also switches proof output to [TPTP](glossary.md#acr-TPTP) format.

<a name="sec-op-task-other"></a>
### 27.4.10 Other tasks

- **Check a model**: [`--mode model_check`](29-option-reference.md#opt-mode) checks a finite model written in the input against the axioms. It accepts only [TPTP](glossary.md#acr-TPTP) input, without polymorphism or higher order.
- **Interpolation**: [`--show_interpolant`](29-option-reference.md#opt-show_interpolant) (experimental) prints a Craig interpolant from a refutation whose symbols are coloured with `vampire(symbol, ...)` directives.
- **Unsat cores**: [`--output_mode ucore`](29-option-reference.md#opt-output_mode) prints the names of the input assertions used in the refutation, for [SMT-LIB](glossary.md#acr-SMTLIB) problems with named assertions.
- **Ground problems to Z3**: [`--saturation_algorithm z3`](29-option-reference.md#opt-saturation_algorithm) hands a problem that is ground after preprocessing to Z3. A non-ground problem is rejected: `User error: Z3 saturation algorithm is only appropriate where preprocessing produces a ground problem`.

<a name="sec-op-answers"></a>
## 27.5 Reading the answer

In the default output mode ([`--output_mode szs`](29-option-reference.md#opt-output_mode)) the result is one Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) status line, followed by the evidence between `SZS output start` and `SZS output end`.

| **Status** | **Meaning and when it is printed** | **Evidence printed** |
| --- | --- | --- |
| `Theorem` | Refutation found, it uses the negated conjecture. | Proof |
| `ContradictoryAxioms` | Refutation found that does not depend on the conjecture: the axioms alone are inconsistent. | Proof |
| `Unsatisfiable` | Refutation found; the problem has no conjecture. | Proof |
| `CounterSatisfiable` | The axioms plus negated conjecture have a model: saturation finished under a complete strategy, or Finite Model Building ([FMB](glossary.md#acr-FMB)) found a model. | Saturation or FiniteModel |
| `Satisfiable` | Same, for a problem without a conjecture. | Saturation or FiniteModel |
| `GaveUp` | Saturation stopped without a refutation, but the strategy was incomplete, so no claim is possible. The line before it gives the reason: `incomplete strategy`, `non-redundant clauses discarded` (by Limited Resource Strategy ([LRS](glossary.md#acr-LRS))), `SMT solver inside AVATAR returned Unknown`, and others. | - |
| `Timeout` | The time limit was reached. In [`--mode vampire`](29-option-reference.md#opt-mode) the run prints only `Time limit reached!` and no status line; the portfolio parent prints the status. | - |
| `InstrOut` | The instruction limit was reached (same rule as Timeout). | - |

After the evidence comes a statistics block. Its `Termination reason` line repeats the outcome in Vampire's own words (`Refutation`, `Satisfiable`, `Time limit`, `Memory limit`, `Refutation not found, incomplete strategy`, ...). [`--statistics full`](29-option-reference.md#opt-statistics) adds counters per inference rule and per clause container.

**Takeaway (Theorem versus ContradictoryAxioms)**

The distinction is computed from the proof: if the empty clause does not descend from the negated conjecture, the axioms are inconsistent. A differential test that sees "a new proof" must check which of the two it is. A clausification bug that makes the axioms inconsistent produces exactly such apparent extra theorems, reported as `ContradictoryAxioms`.

In [`--output_mode smtcomp`](29-option-reference.md#opt-output_mode) the answer is one word: `unsat`, `sat` or `unknown`. In these examples the process exit code was 0 when the problem was solved, 1 when the time limit stopped the run, and 4 on a user error.

<a name="sec-op-limits"></a>
## 27.6 The limits

### 27.6.1 No decision procedure

First-order logic is undecidable. For a non-theorem, saturation may run forever: the clause set grows without end and neither a refutation nor a saturated set appears. This is not a bug and no option removes it. Some fragments are decidable, such as propositional logic and Effectively Propositional Reasoning ([EPR](glossary.md#acr-EPR)), and there Vampire terminates in principle, but the time needed can still be exponential.

### 27.6.2 When Vampire may say satisfiable

A finished saturation proves satisfiability only if the calculus with the chosen options is refutationally complete ([Chapter 7](07-superposition.md#ch-superposition)). Vampire checks this in `Options::complete` ([`Shell/Options.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Options.cpp)). It returns *false*, and a finished saturation then ends in `GaveUp` instead of `CounterSatisfiable`, when any of these holds:

- the problem is higher-order;
- Unification With Abstraction ([UWA](glossary.md#acr-UWA)) is on (it can cause spurious saturations), or interpolation is on;
- preprocessing used an incomplete transformation (for example an equality proxy without all its axioms);
- the problem has interpreted operations, integers, rationals, reals or arrays; or datatypes or codatatypes with infinitely many values; or answer literals;
- there are `$distinct` groups;
- the set-of-support strategy is on ([`--sos`](29-option-reference.md#opt-sos)), or forward literal rewriting is ([`--forward_literal_rewriting`](29-option-reference.md#opt-forward_literal_rewriting));
- the problem has equality and [`--superposition`](29-option-reference.md#opt-superposition) is off, or [`--superposition_from_variables`](29-option-reference.md#opt-superposition_from_variables) is off, or [`--demodulation_redundancy_check off`](29-option-reference.md#opt-demodulation_redundancy_check);
- literal selection is one of the incomplete functions (absolute value at least 1000) or [`--literal_comparison_mode reverse`](29-option-reference.md#opt-literal_comparison_mode), except for unit equality problems;
- the problem has Boolean variables or logical proxies, which come from first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) input;
- without equality, binary resolution is off and unit-resulting resolution cannot replace it.

Separately, Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) deletes clauses it estimates it cannot reach in time; if a deleted clause was not redundant, the run reports `Refutation not found, non-redundant clauses discarded` and `GaveUp` ([Section 28.7](28-key-options.md#sec-op-sa)).

### 27.6.3 Arithmetic

Arithmetic makes the problem harder than first-order logic: first-order logic over the integers with uninterpreted functions is not even semi-decidable. Vampire's arithmetic reasoning is sound and incomplete. In practice it finds many proofs and almost never shows satisfiability. A one-line satisfiable Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) problem shows it:

[`examples/bound.smt2`](../examples/bound.smt2)

```text
(set-logic LIA)
(declare-fun x () Int)
(assert (> x 5))
(check-sat)
```

With [`-t 2`](29-option-reference.md#opt-time_limit), this run reaches the time limit. Check satisfiability directly by taking $`x=6`$, or use an Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) solver.

### 27.6.4 Induction

No complete calculus exists for inductive theorems (the standard model of arithmetic has no complete axiomatisation, [Chapter 3](03-metatheory.md#ch-metatheory)). Vampire's induction adds selected instances of induction schemata during the search. Whether a proof is found depends on which terms and literals are chosen for induction, which the options in [Section 28.15](28-key-options.md#sec-op-ind) control.

### 27.6.5 Finite model building

Finite Model Building ([FMB](glossary.md#acr-FMB)) finds finite models only. A problem whose models are all infinite (for example, an injective non-surjective function) has none. It rejects polymorphic and higher-order input. Its default enumeration (`sbeam`) cannot conclude unsatisfiability; only [`--fmb_enumeration_strategy smt`](29-option-reference.md#opt-fmb_enumeration_strategy) and `contour` are complete for finite models and can return unsatisfiable (option text in [`Shell/Options.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Options.cpp)).

### 27.6.6 Higher-order logic

Higher-order unification is undecidable and may have infinitely many most general unifiers. Vampire bounds it ([`--hol_unif_depth`](29-option-reference.md#opt-hol_unif_depth), default 2) and treats what is left as constraints. Every higher-order run counts as incomplete.

### 27.6.7 Resources

The default time limit is 60 seconds ([`--time_limit`](29-option-reference.md#opt-time_limit) is `600d`, and `d` means deciseconds) and the memory limit is 128 gigabytes in Release builds (1 gigabyte in Debug). The instruction limit needs hardware performance counters: where they are missing, as under the Windows Subsystem for Linux, portfolio mode prints `WARNING: time unlimited strategy and instruction limiting not in place - attempting to translate instructions to time` and converts the limit to time.

[Previous](26-testing.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](28-key-options.md) · [Edit source](../chapters/options/27-capabilities.tex)
