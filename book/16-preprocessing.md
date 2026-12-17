[Previous](15-datastructures.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](17-saturation-impl.md)

<a name="ch-preprocessing"></a>
# 16. Preprocessing and clausification

<a name="sec-sa-pp-purpose"></a>
## 16.1 What preprocessing is for

**Definition (Preprocessing)**

The transformations that turn the parsed problem into a set of clauses for saturation. Clausification preserves satisfiability. Axiom selection may drop a premise, so a proof from the remaining axioms still holds but a model may fail to satisfy the original input. Use the inference records to trace each clause back to its source.

Preprocessing does three jobs:

1. **Clausification**: formulas with quantifiers and arbitrary connectives become clauses (normal forms, naming, Skolemisation).
1. **Translation**: features the calculus does not handle natively are compiled away (first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)), distinct objects, some theory symbols, optionally equality itself).
1. **Simplification**: the problem is made smaller or easier (unused definitions, function definitions, predicate elimination, blocked clauses, axiom selection).

All of it lives in `Shell::Preprocess::preprocess` ([`Shell/Preprocess.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Preprocess.cpp)). Steps run only when the `Problem` may contain what they handle (`mayHaveFormulas`, `mayHaveEquality`, `hasFOOL`, ...), and only when their option asks for them.

<a name="sec-sa-pp-order"></a>
## 16.2 The pipeline in order

This is the exact order in the pinned source. The last column gives the short option name and its default; the long names are in the sections below and in [Chapter 29](29-option-reference.md#ch-option-reference).

| # | **Step** | **Class** | **Option, default** |
| --- | --- | --- | --- |
| 1 | Resolve `auto` values before preprocessing | `resolveAwayAutoValues0` | [`-qa`](29-option-reference.md#opt-question_answering), `auto` |
| 2 | Add answer literals for questions | `AnswerLiteralManager` | [`-qa`](29-option-reference.md#opt-question_answering) |
| 3 | Compute `Property` | `Problem::getProperty` | always |
| 4 | Early handling of special function definitions | `FunctionDefinitionHandler` | when no rewriting or induction option needs them |
| 5 | Normalisation (reorder units) | `Normalisation` | [`-norm`](29-option-reference.md#opt-normalize), off |
| 6 | Shuffling, first of four | `Shuffling` | [`-si`](29-option-reference.md#opt-shuffle_input), off |
| 7 | Distinct group expansion | `DistinctGroupExpansion` | [`-dgel`](29-option-reference.md#opt-distinct_group_expansion_limit), 140 |
| 8 | Goal guessing | `GoalGuessing` | [`-gtg`](29-option-reference.md#opt-guess_the_goal), off |
| 9 | Interpreted normalisation, theory axioms | `InterpretedNormalizer`, `TheoryAxioms` | [`-tha`](29-option-reference.md#opt-theory_axioms), on |
| 10 | first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) elimination | `FOOLElimination` | Always for higher-order input. Otherwise unless [`-newcnf`](29-option-reference.md#opt-newcnf) is on. |
| 11 | Higher-order axioms | `HOL::create` | [`-fe`](29-option-reference.md#opt-func_ext), [`-cha`](29-option-reference.md#opt-choice_ax) |
| 12 | SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) levels for heuristics | `SineSelector` | [`-s2a`](29-option-reference.md#opt-sine_to_age) and related |
| 13 | [SInE](glossary.md#acr-SInE) axiom selection | `SineSelector` | [`-ss`](29-option-reference.md#opt-sine_selection), off |
| The modes preprocess and tpreprocess stop here, preprocess2 after step 14. |  |  |  |
| 14 | Rectify, simplify true/false, flatten | `Rectify`, `SimplifyFalseTrue`, `Flattening` | always |
| 15 | Unused predicate definition removal | `PredicateDefinition` | [`-updr`](29-option-reference.md#opt-unused_predicate_definition_removal), on |
| 16 | Extended Negation Normal Form ([ENNF](glossary.md#acr-ENNF)) and flattening | `NNF`, `Flattening` | always |
| 17a | NewCNF: naming, Negation Normal Form ([NNF](glossary.md#acr-NNF)), Skolemisation and Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)) in one pass | `NewCNF` | [`-newcnf`](29-option-reference.md#opt-newcnf), off |
| 17b | Otherwise: naming; then [NNF](glossary.md#acr-NNF), flattening, Skolemisation; then [CNF](glossary.md#acr-CNF) | `Naming`, `NNF`, `Skolem`, `CNF` | [`-nm`](29-option-reference.md#opt-naming), 8 |
| 18 | [FOOL](glossary.md#acr-FOOL) theory axioms for `$$true`, `$$false` | `TheoryAxioms` | when [FOOL](glossary.md#acr-FOOL) is present |
| 19 | Function definition elimination | `FunctionDefinition` | [`-fde`](29-option-reference.md#opt-function_definition_elimination), `all` |
| 20 | Inequality splitting | `InequalitySplitting` | [`-ins`](29-option-reference.md#opt-inequality_splitting), 0 (off) |
| 21 | Equality resolution with deletion | `EqResWithDeletion` | [`-erd`](29-option-reference.md#opt-equality_resolution_with_deletion), on |
| 22 | Late handling of special function definitions | `FunctionDefinitionHandler` | when rewriting or induction needs them |
| 23 | General splitting | `GeneralSplitting` | [`-gsp`](29-option-reference.md#opt-general_splitting), off |
| 24 | Twee goal transformation | `TweeGoalTransformation` | [`-tgt`](29-option-reference.md#opt-twee_goal_transformation), off |
| 25 | Higher-order heuristic instantiation | `findAbstractions` | [`-hi`](29-option-reference.md#opt-heur_inst), off |
| 26 | Equality proxy | `EqualityProxy` | [`-ep`](29-option-reference.md#opt-equality_proxy), off |
| 27 | Theory flattening | `TheoryFlattening` | [`-thf`](29-option-reference.md#opt-theory_flattening), off |
| 28 | Blocked clause elimination | `BlockedClauseElimination` | [`-bce`](29-option-reference.md#opt-blocked_clause_elimination), off |
| 29 | Predicate elimination | `PredicateElimination` | [`-pel`](29-option-reference.md#opt-predicate_elimination), off |
| 30 | Last shuffle, random polarities | `Shuffling` | [`-si`](29-option-reference.md#opt-shuffle_input), [`-rp`](29-option-reference.md#opt-random_polarities), off |

After step 30, `ProvingHelper` marks the end of preprocessing and resolves the remaining `auto` options ([Section 14.2](14-architecture.md#sec-sa-main-flow)). [`--show_preprocessing on`](29-option-reference.md#opt-show_preprocessing) prints the name of each step, the input and output of each transformation, and the final clauses.

<a name="sec-sa-pp-rectify"></a>
## 16.3 Rectification, flattening and true/false simplification

**Definition (Rectified formula)**

A formula is **rectified** when no variable is both free and bound, and no variable is bound by two quantifiers.

`Rectify` renames bound variables to make this true, so later steps can treat a variable name as one variable. `SimplifyFalseTrue` removes `$true` and `$false` from formulas ($`A \land \top`$ becomes $`A`$, $`A \lor \top`$ becomes $`\top`$). `Flattening` merges nested conjunctions and disjunctions ($`A \land (B \land C)`$ becomes one conjunction of three) and removes double negations. All three are cheap and run on every formula.

<a name="sec-sa-pp-nnf"></a>
## 16.4 ENNF and NNF

**Definition (ENNF)**

A formula is in Extended Negation Normal Form ([ENNF](glossary.md#acr-ENNF)) when negation is applied only to atoms and the only connectives are $`\land`$, $`\lor`$, $`\leftrightarrow`$ and exclusive or ($`\oplus`$), plus quantifiers.

[ENNF](glossary.md#acr-ENNF) differs from Negation Normal Form ([NNF](glossary.md#acr-NNF)) in keeping equivalences: $`\neg(A \leftrightarrow B)`$ becomes $`A \oplus B`$ rather than a disjunction of conjunctions. Implications become disjunctions ($`A \to B`$ becomes $`B \lor \neg A`$; proofs show this as *ENNF transformation*). Keeping $`\leftrightarrow`$ lets the naming step decide where to cut an equivalence before it is expanded, which is where clause sets explode. The full [NNF](glossary.md#acr-NNF) of step 17b then expands what remains.

<a name="sec-sa-pp-naming"></a>
## 16.5 Naming

**Definition (Naming)**

Replace a subformula $`F(x_1,\dots,x_k)`$ of a formula $`G`$ by a new atom $`n(x_1,\dots,x_k)`$ and add a definition of $`n`$. The result is satisfiable if and only if the original is.

Distributing $`\lor`$ over $`\land`$ can produce exponentially many clauses; naming a subformula that would be copied many times keeps the clause set small (the Tseitin idea, lifted to first-order logic). The new predicates are called `sP0`, `sP1`, and so on. The value of [`--naming`](29-option-reference.md#opt-naming) (default 8) is the threshold: a subformula is named when it would otherwise be copied at least that many times; `0` turns naming off. Vampire adds only the half of the definition the polarity needs ($`n \to F`$ or $`F \to n`$).

<a name="sec-sa-pp-skolem"></a>
## 16.6 Skolemisation

**Definition (Skolemisation)**

Replace an existentially quantified variable $`y`$ in $`\forall x_1 \dots \forall x_k\, \exists y\, F`$ by a term $`f(x_1,\dots,x_k)`$ with a fresh function symbol $`f`$.

The result is equisatisfiable, not equivalent (the Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) proof marks it `status(esa)`). `Skolem` runs on formulas in Negation Normal Form ([NNF](glossary.md#acr-NNF)), so every existential is in positive position. The fresh symbols are `sK0`, `sK1`, and so on, and take as arguments only the universal variables in whose scope the existential occurs. In the worked example of [Section 16.14](16-preprocessing.md#sec-sa-pp-example), $`\forall X (p(X) \to \exists Y\, r(X,Y))`$ gives the clause $`r(X_0,\mathit{sK}_0(X_0)) \lor \neg p(X_0)`$, and the negated conjecture $`\exists X\, (p(X) \land \dots)`$ gives the constant $`\mathit{sK}_1`$.

<a name="sec-sa-pp-cnf"></a>
## 16.7 The two clausifiers

### 16.7.1 The classic path

With [`--newcnf off`](29-option-reference.md#opt-newcnf) (the default), clausification is step 17b: `Naming` on the Extended Negation Normal Form ([ENNF](glossary.md#acr-ENNF)) formula, then `preprocess3` (full Negation Normal Form ([NNF](glossary.md#acr-NNF)), flattening, Skolemisation), then `CNF`, which distributes and splits the result into clauses. Each clause records the rule *CNF transformation*.

### 16.7.2 NewCNF

**Definition (NewCNF)**

`Shell::NewCNF` ([`--newcnf on`](29-option-reference.md#opt-newcnf)) does naming, negation normal form, Skolemisation and clause generation in one pass over the formula, and handles first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) constructs (if-then-else, let-in, formulas as terms) directly instead of after a separate [FOOL](glossary.md#acr-FOOL) elimination.

It is described in Reger, Suda and Voronkov's 2016 paper *New Techniques in Clausal Form Generation*. It works with generalised clauses: lists of formulas with polarities, refined step by step until only literals remain. Higher-order input always uses the classic path (Vampire warns and ignores [`--newcnf`](29-option-reference.md#opt-newcnf)).

**Takeaway (testing the clausifiers)**

NewCNF relies on the invariant that generalised clauses contain no negations; a negated formula stored in a generalised clause breaks it and can change the answer. Because Vampire has two clausifiers, [`--newcnf off`](29-option-reference.md#opt-newcnf) serves as a reliable oracle for [FOOL](glossary.md#acr-FOOL) problems: clausifier bugs can be found by differential testing against it.

<a name="sec-sa-pp-fool"></a>
## 16.8 FOOL elimination

first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) allows formulas where terms are expected and terms of sort `$o` where formulas are expected, plus `$ite` (if-then-else) and `$let` (local definitions). `FOOLElimination` translates them into plain first-order logic: a formula in term position becomes a fresh function of its free variables with a defining axiom, `$ite` is split by cases, and `$let` is expanded or turned into a fresh symbol with a definition ([`--inline_let`](29-option-reference.md#opt-inline_let), on by default, prefers expansion). After clausification, step 18 adds the [FOOL](glossary.md#acr-FOOL) theory axioms: the two Boolean constants `$$true` and `$$false` are distinct, and every Boolean term equals one of them.

<a name="sec-sa-pp-sine"></a>
## 16.9 Axiom selection with SInE

**Definition (SInE)**

A syntactic relevance filter for large axiom sets. A symbol **triggers** an axiom if it occurs in the axiom and is among the least common symbols of that axiom. Starting from the symbols of the goal, SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) selects every axiom triggered by a selected symbol, adds that axiom's symbols, and repeats.

- [`--sine_selection`](29-option-reference.md#opt-sine_selection) ([`-ss`](29-option-reference.md#opt-sine_selection)), default `off` Turn selection on.
- [`--sine_tolerance`](29-option-reference.md#opt-sine_tolerance) ([`-st`](29-option-reference.md#opt-sine_tolerance)), default 1 An axiom is triggered by its least general symbol (generality $`g_{\min}`$ = number of formulas the symbol occurs in) and by any of its symbols with generality up to $`g_{\min} \cdot \mathit{tolerance}`$. Larger values select more.
- [`--sine_depth`](29-option-reference.md#opt-sine_depth) ([`-sd`](29-option-reference.md#opt-sine_depth)), default 0 Maximum number of iterations; 0 means until fixpoint.
- [`--sine_generality_threshold`](29-option-reference.md#opt-sine_generality_threshold) ([`-sgt`](29-option-reference.md#opt-sine_generality_threshold)), default 0 Symbols rarer than this always trigger.
- [`--sine_affinity_threshold`](29-option-reference.md#opt-sine_affinity_threshold) ([`-ssat`](29-option-reference.md#opt-sine_affinity_threshold)), default `assumption` Units with at least this goal affinity are the seeds and always kept; selection works on the units below it.

Selection discards axioms, so a saturation after [SInE](glossary.md#acr-SInE) proves nothing about satisfiability: `SineSelector` reports an incomplete transformation. The same machinery can instead only assign SInE levels (distance from the goal) for heuristics: [`--sine_to_age`](29-option-reference.md#opt-sine_to_age) makes distant axioms enter the search later, [`--sine_level_split_queue`](29-option-reference.md#opt-sine_level_split_queue) uses levels in clause selection, [`--sine_to_pred_levels`](29-option-reference.md#opt-sine_to_pred_levels) uses them in the symbol precedence. In the `casc` example of [Section 13.6.4](13-running.md#sec-sa-casc), the strategy had `ss=on:st=5:sd=1`.

<a name="sec-sa-pp-defs"></a>
## 16.10 Definitions of predicates and functions

- Unused predicate definition removal ([`--unused_predicate_definition_removal`](29-option-reference.md#opt-unused_predicate_definition_removal), on) For a definition $`\forall \bar X\, (p(\bar X) \leftrightarrow F)`$ where $`p`$ does not occur in $`F`$: if $`p`$ occurs elsewhere only positively (only negatively), $`\leftrightarrow`$ weakens to $`\to`$ ($`\leftarrow`$); if $`p`$ does not occur elsewhere, the definition is removed. Pure predicates (one polarity only) are removed too, with a model update recorded.
- Function definition elimination ([`--function_definition_elimination`](29-option-reference.md#opt-function_definition_elimination), `all`) A unit clause $`f(X_1,\dots,X_n) = t`$ with distinct variables and $`f`$ not in $`t`$: with `all`, every $`f(s_1,\dots,s_n)`$ is replaced by $`t\{X_i \mapsto s_i\}`$ and the definition dropped; with `unused`, only unused definitions are removed.

<a name="sec-sa-pp-equality"></a>
## 16.11 Equality transformations

- Equality resolution with deletion ([`--equality_resolution_with_deletion`](29-option-reference.md#opt-equality_resolution_with_deletion), on) Removes a disequality $`X \neq t`$ ($`X`$ not in $`t`$) from a clause by substituting $`t`$ for $`X`$.
- Inequality splitting ([`--inequality_splitting`](29-option-reference.md#opt-inequality_splitting), 0) With threshold $`w > 0`$, a clause $`C \lor s \neq t`$ with ground $`s`$ of weight at least $`w`$ becomes $`C \lor p(s)`$, plus the unit $`\neg p(t)`$ for a fresh $`p`$.
- Equality proxy ([`--equality_proxy`](29-option-reference.md#opt-equality_proxy), off) Replaces equality by an ordinary predicate $`E`$ and adds axioms: `R` reflexivity, `S` symmetry, `T` transitivity, `C` congruence (values `R`, `RS`, `RST`, `RSTC`). Without `C` the result is incomplete and Vampire records it. It helps strategies that work better without superposition.
- Twee goal transformation ([`--twee_goal_transformation`](29-option-reference.md#opt-twee_goal_transformation), off) Adds definitions $`\mathit{sF}_i = t`$ for ground subterms $`t`$ of the goal (with `full`, also non-ground ones), a goal-directed idea taken from the Twee prover.
- Theory flattening ([`--theory_flattening`](29-option-reference.md#opt-theory_flattening), off) Separates theory and non-theory parts of clauses with fresh variables.

<a name="sec-sa-pp-elim"></a>
## 16.12 Clause-level eliminations

- Blocked Clause Elimination ([BCE](glossary.md#acr-BCE)) ([`--blocked_clause_elimination`](29-option-reference.md#opt-blocked_clause_elimination), off) A clause $`C \lor L`$ is blocked on $`L`$ if every resolvent on $`L`$ is a tautology; removing it preserves satisfiability, and the removal is recorded so that a model can be repaired.
- Predicate elimination ([`--predicate_elimination`](29-option-reference.md#opt-predicate_elimination), off) A predicate that occurs at most once in every clause is removed by replacing its clauses with all pairwise resolvents (Khasidashvili and Korovin, 2016); the `multi` variant also handles repeated occurrences under conditions.
- General splitting ([`--general_splitting`](29-option-reference.md#opt-general_splitting), off) Splits $`C[X] \lor D[Y]`$ into $`S(Z) \lor C[X]`$ and $`\neg S(Z) \lor D[Y]`$, with $`Z`$ the shared variables, to reduce the number of variables per clause.
- Distinct group expansion ([`--distinct_group_expansion_limit`](29-option-reference.md#opt-distinct_group_expansion_limit), 140) Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) `$distinct` and distinct objects (double-quoted constants) are expanded into pairwise disequalities when the group has at most this many elements (0 means always). Distinct objects in higher-order problems are a user error.

<a name="sec-sa-pp-theory"></a>
## 16.13 Theory axioms and answer literals

When the problem uses interpreted symbols or datatypes, `InterpretedNormalizer` first rewrites them into a normal set (for example $`a > b`$ becomes $`b < a`$, as in the Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) session of [Section 13.6](13-running.md#sec-sa-sessions)), then `TheoryAxioms` adds the axioms for the symbols that occur: commutativity and associativity of addition, ordering axioms, and so on. [`--theory_axioms some`](29-option-reference.md#opt-theory_axioms) adds a cheaper subset, `off` none. Details are in [Chapter 21](21-theories.md#ch-theories).

For Question Answering ([QA](glossary.md#acr-QA)), `AnswerLiteralManager` adds the answer literal $`\mathit{ans}(X_1,\dots,X_n)`$ to each question before anything else, so the answer survives every later step ([Section 13.6.3](13-running.md#sec-sa-qa)).

<a name="sec-sa-pp-example"></a>
## 16.14 A worked example

[`examples/prepro.p`](../examples/prepro.p)

```text
fof(def_p, axiom, ![X]: (p(X) <=> ?[Y]: r(X,Y))).
fof(r_to_q, axiom, ![X,Y]: (r(X,Y) => q(Y))).
fof(goal, conjecture, ![X]: (p(X) => ?[Z]: q(Z))).
```

The command `vampire --mode clausify --show_preprocessing on prepro.p` prints (trimmed):

```text
[PP] input: 1. ! [X0] : (p(X0) <=> ? [X1] : r(X0,X1)) [input]
[PP] input: 4. ~ ! [X0] : (p(X0) => ? [X1] : q(X1)) [conjecture_negation 3]
preprocess1 (rectify, simplify false true, flatten)
unused predicate definition removal
p: +(1) -(0) 0(1)
[PP] definition 1 ... replaced by
     5. ! [X0] : (p(X0) => ? [X1] : r(X0,X1)) [unused_predicate_definition_removal 1]
preprocess 2 (ennf,flatten)
[PP] ennf out: 6. ! [X0] : (? [X1] : r(X0,X1) | ~p(X0)) [ennf_transformation 5]
[PP] ennf out: 8. ? [X0] : (! [X1] : ~q(X1) & p(X0)) [ennf_transformation 4]
naming
preprocess3 (nnf, flatten, skolemize)
clausify
[PP] clausify: 9. ! [X0] : (r(X0,sK0(X0)) | ~p(X0)) [skolemize 6]
[PP] clausify: 10. ! [X1] : ~q(X1) & p(sK1) [skolemize 8]
[PP] final: 11. r(X0,sK0(X0)) | ~p(X0) [cnf_transformation 9]
[PP] final: 12. q(X1) | ~r(X0,X1) [cnf_transformation 7]
[PP] final: 14. ~q(X1) [cnf_transformation 10]
[PP] final: 13. p(sK1) [cnf_transformation 10]
```

What happened:

1. The occurrence count `p: +(1) -(0) 0(1)` says that outside its definition $`p`$ occurs once positively and never negatively. So only $`p \to \exists Y\, r`$ is needed: the definition weakens from $`\leftrightarrow`$ to $`\to`$ (unit 5).
1. Extended Negation Normal Form ([ENNF](glossary.md#acr-ENNF)) turns implications into disjunctions and pushes the negation of the conjecture inside, turning $`\neg\forall`$ into $`\exists`$ (units 6 to 8).
1. Naming found nothing worth naming (threshold 8).
1. Skolemisation introduced $`\mathit{sK}_0(X_0)`$ for $`Y`$ (it depends on $`X`$) and the constant $`\mathit{sK}_1`$ for the existential of the negated conjecture.
1. Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)) produced four clauses. Saturation refutes them in three resolution steps.

With [`--newcnf on`](29-option-reference.md#opt-newcnf) the same four clauses come out, numbered differently and with the literals in a different order.

<a name="sec-sa-pp-preserve"></a>
## 16.15 What preprocessing preserves

- Each step preserves satisfiability. Most also preserve equivalence; Skolemisation, naming, first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) elimination, the equality proxy and Blocked Clause Elimination ([BCE](glossary.md#acr-BCE)) preserve only satisfiability (in an extended signature).
- Steps that may lose completeness report it (`reportIncompleteTransformation`): SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) selection, and the equality proxy without congruence axioms. After them a saturation does not justify `CounterSatisfiable`.
- Steps that remove symbols record model updates (`Problem::interferences`): trivial predicates, eliminated predicates and functions, flipped polarities, blocked clauses. They are printed, last first, in the "Definitions and Model Updates" block, so that a model of the final clauses can be turned into a model of the input.

[Previous](15-datastructures.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](17-saturation-impl.md) · [Edit source](../chapters/implementation/16-preprocessing.tex)
