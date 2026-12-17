[Previous](17-saturation-impl.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](19-indexing.md)

<a name="ch-inferences"></a>
# 18. Inference rules in the code

This chapter is a map from rules to code. For each engine it gives the file, the rule it implements and the option that switches it on. Everything here is read off `SaturationAlgorithm::createFromOptions` and `SaturationAlgorithm::createISE` at the pinned revision.

<a name="sec-sb-engine-interfaces"></a>
## 18.1 The engine interfaces

All inference engines derive from interfaces in [`Inferences/InferenceEngine.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/InferenceEngine.hpp). Check the interface to determine when the rule runs.

| **Interface** | **Contract** |
| --- | --- |
| `GeneratingInferenceEngine` | `generateClauses(premise)`: all conclusions of the rule with the given clause and active partners. |
| `SimplifyingGeneratingInference` | `generateSimplify(premise)`: conclusions, plus a flag saying the premise became redundant. Used by arithmetic and Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) rules. |
| `ImmediateSimplificationEngine` | `simplify(cl)`: return the clause, a simpler replacement, or null for deletion. No partners. |
| `ImmediateSimplificationEngineMany` | As above but may return several clauses. |
| `ForwardSimplificationEngine` | `perform(cl, replacement, premises)`: true if `cl` is redundant given stored clauses. |
| `BackwardSimplificationEngine` | `perform(cl, records)`: the stored clauses that `cl` makes redundant, each with an optional replacement. |
| `SimplificationEngine` | Replace a clause by an iterator of clauses (lazy higher-order clausification). |

Composites bundle engines: `CompositeGIE` for generating rules, `CompositeSGI` for simplifying-generating ones (the composite generating engine is pushed into it first), `CompositeISE` and `CompositeISEMany` for immediate simplifications.

<a name="sec-sb-generating-table"></a>
## 18.2 Generating inferences

The table lists every generating engine that `createFromOptions` can register. "Equality" means `couldEqualityArise(prb,opt)`: the problem has equality or preprocessing may introduce it. "Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA))" means `doesAlascaTakeOver`: [`--abstracting_linear_arithmetic_superposition_calculus`](29-option-reference.md#opt-abstracting_linear_arithmetic_superposition_calculus) is on and the problem has arithmetic that [ALASCA](glossary.md#acr-ALASCA) handles.

| **Engine (file in `Inferences/`)** | **Rule** | **Registered when** |
| --- | --- | --- |
| `Superposition` ([`Inferences/Superposition.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/Superposition.cpp)) | *Superposition* into positive and negative literals | equality, [`--superposition`](29-option-reference.md#opt-superposition) on (default), not [ALASCA](glossary.md#acr-ALASCA) |
| `EqualityResolution` | *Equality resolution* | equality, or Unification With Abstraction ([UWA](glossary.md#acr-UWA)) not off |
| `EqualityFactoring` | *Equality factoring* | equality, not [ALASCA](glossary.md#acr-ALASCA) |
| `BinaryResolution` | *Binary resolution* (ordered, with selection) | [`--binary_resolution`](29-option-reference.md#opt-binary_resolution) on (default), not [ALASCA](glossary.md#acr-ALASCA) |
| `Factoring` | *Factoring* | always |
| `URResolution` | *Unit-resulting resolution* | [`--unit_resulting_resolution`](29-option-reference.md#opt-unit_resulting_resolution) not off |
| `ExtensionalityResolution` | *Extensionality resolution* | [`--extensionality_resolution`](29-option-reference.md#opt-extensionality_resolution) not off |
| `FOOLParamodulation` | *FOOL paramodulation*: $`C[s] \Rightarrow C[\top] \lor s = \bot`$ | [`--fool_paramodulation`](29-option-reference.md#opt-fool_paramodulation) |
| `Induction` | *Induction* ([Section 21.10](21-theories.md#sec-sb-induction)) | [`--induction`](29-option-reference.md#opt-induction) not `none` |
| `Instantiation` | heuristic instantiation of variables | [`--instantiation`](29-option-reference.md#opt-instantiation) |
| `DefinitionIntroduction` | introduce definitions for repeated terms | [`-fdi`](29-option-reference.md#opt-function_definition_introduction) $`>0`$ |
| `FunctionDefinitionRewriting` | rewrite with recognised function definitions | [`--function_definition_rewriting`](29-option-reference.md#opt-function_definition_rewriting) |
| `AcyclicityGIE`, `AcyclicityGIE1` | datatype acyclicity | equality, term algebras, [`--term_algebra_acyclicity`](29-option-reference.md#opt-term_algebra_acyclicity) `rule` or `light` |
| `InjectivityGIE` | constructor injectivity | equality, term algebras, [`--term_algebra_rules`](29-option-reference.md#opt-term_algebra_rules) on (default) |
| `ArgCong`, `NegativeExtensionality` | higher-order argument congruence and negative extensionality | higher-order problem |
| `PositiveExtensionality` | $`C \lor t\,X = s\,X \Rightarrow C \lor t = s`$ | higher-order, [`--pos_ext`](29-option-reference.md#opt-pos_ext) |
| `ImitateProject` | imitation and projection steps of higher-order unification | higher-order, unless [UWA](glossary.md#acr-UWA) is `hol` with depth $`>0`$ |
| `Choice`, `Cases`, `PrimitiveInstantiation`, `LeibnizEqualityElimination`, `BoolEqToDiseq`, `Injectivity`, `LazyClausificationGIE` | higher-order rules ([Chapter 22](22-hol.md#ch-hol)) | higher-order and their options |

Simplifying-generating rules pushed into the `CompositeSGI`:

- `PolynomialEvaluationRule`, `Cancellation`, `GaussianVariableElimination` and the arithmetic subterm generalisations, when [`--evaluation`](29-option-reference.md#opt-evaluation), [`--cancellation`](29-option-reference.md#opt-cancellation), [`--gaussian_variable_elimination`](29-option-reference.md#opt-gaussian_variable_elimination) or [`--arithmetic_subterm_generalizations`](29-option-reference.md#opt-arithmetic_subterm_generalizations) is `cautious`. With `force` the same rules run as immediate simplifications instead.
- `TheoryInstAndSimp`, when [`--theory_instantiation`](29-option-reference.md#opt-theory_instantiation) is not `off` and Vampire is built with Z3 ([Section 21.4](21-theories.md#sec-sb-thi)).
- The [ALASCA](glossary.md#acr-ALASCA) rules, when [ALASCA](glossary.md#acr-ALASCA) takes over ([Section 21.6](21-theories.md#sec-sb-alasca)).

<a name="sec-sb-ise-table"></a>
## 18.3 Immediate simplifications

Built by `createISE` and applied to every new clause. Listed in the order they run (the reverse of registration).

| **Engine** | **Effect and switch** |
| --- | --- |
| answer-literal processors | With [`--question_answering`](29-option-reference.md#opt-question_answering): resolve or remove answer literals. |
| `DuplicateLiteralRemovalISE` | Remove repeated literals. Always. |
| `TautologyDeletionISE` | Delete clauses containing $`L`$ and $`\neg L`$, or $`t=t`$. Always. |
| `TrivialInequalitiesRemovalISE` | Remove literals $`t \neq t`$. With equality. |
| `PushUnaryMinus` | $`-(t+s) \Rightarrow -t + -s`$, $`-(-t) \Rightarrow t`$. [`--push_unary_minus`](29-option-reference.md#opt-push_unary_minus). |
| `InterpretedEvaluation` | Evaluate ground arithmetic, for example $`2+3 \Rightarrow 5`$. [`--evaluation simple`](29-option-reference.md#opt-evaluation) (default) on arithmetic problems. |
| `DistinctnessISE`, `InjectivityISE`, `NegativeInjectivityISE` | Datatype constructor rules. Term algebras and [`--term_algebra_rules`](29-option-reference.md#opt-term_algebra_rules). |
| `DistinctEqualitySimplifier` | Use declared distinct objects. Only if distinct groups exist. |
| `BetaEtaSimplify`, `FlexFlexSimplify`, `BoolSimp` | Higher-order normalisation ([Chapter 22](22-hol.md#ch-hol)). |
| `Condensation`, `FastCondensation` | Replace $`C`$ by a proper subclause that is an instance of it. [`--condensation`](29-option-reference.md#opt-condensation) `on` or `fast`. |
| `EquationalTautologyRemoval` | Delete clauses valid by congruence closure. [`--equational_tautology_removal`](29-option-reference.md#opt-equational_tautology_removal). |
| `SubsumptionEqualityResolution` | Subsumption resolution against the implicit $`x=x`$. [`--subsumption_equality_resolution`](29-option-reference.md#opt-subsumption_equality_resolution). |
| `InnerRewriting` | $`C[t_1] \lor t_1 \neq t_2 \Rightarrow C[t_2] \lor t_1 \neq t_2`$ if $`t_1 \succ t_2`$. [`--inner_rewriting`](29-option-reference.md#opt-inner_rewriting). Runs last because it is expensive. |

<a name="sec-sb-forward-table"></a>
## 18.4 Forward and backward simplifications

Forward simplifiers run in this order; the first that succeeds ends the check.

1. **Forward subsumption and subsumption resolution**: `CodeTreeForwardSubsumptionAndResolution` when [`--code_tree_subsumption`](29-option-reference.md#opt-code_tree_subsumption) is on (default), otherwise `ForwardSubsumptionAndResolution`, which uses Boolean satisfiability ([SAT](glossary.md#acr-SAT))-based matching. Switched by [`--forward_subsumption`](29-option-reference.md#opt-forward_subsumption) ([`-fs`](29-option-reference.md#opt-forward_subsumption), default on) and [`--forward_subsumption_resolution`](29-option-reference.md#opt-forward_subsumption_resolution) ([`-fsr`](29-option-reference.md#opt-forward_subsumption_resolution), default on; it requires [`-fs`](29-option-reference.md#opt-forward_subsumption)).
1. **Forward demodulation**: `ForwardDemodulation` rewrites the new clause with stored unit equalities. [`--forward_demodulation`](29-option-reference.md#opt-forward_demodulation) ([`-fd`](29-option-reference.md#opt-forward_demodulation)): `all` (default) or `preordered` (only equations already oriented by the ordering).
1. **Forward subsumption demodulation**: `ForwardSubsumptionDemodulation`, demodulation with a non-unit equation whose other literals subsume part of the target. [`--forward_subsumption_demodulation`](29-option-reference.md#opt-forward_subsumption_demodulation) ([`-fsd`](29-option-reference.md#opt-forward_subsumption_demodulation)).
1. **Forward literal rewriting**: `ForwardLiteralRewriting`, using stored equivalences between literals. [`--forward_literal_rewriting`](29-option-reference.md#opt-forward_literal_rewriting) ([`-flr`](29-option-reference.md#opt-forward_literal_rewriting)); incomplete.
1. **Global subsumption**: `GlobalSubsumption`, which grounds generated clauses into a [SAT](glossary.md#acr-SAT) solver and replaces $`C \lor L`$ by $`C`$ when the grounding of $`C`$ is implied. [`--global_subsumption`](29-option-reference.md#opt-global_subsumption) ([`-gs`](29-option-reference.md#opt-global_subsumption)).
1. **Function definition demodulation**, with [`--function_definition_rewriting`](29-option-reference.md#opt-function_definition_rewriting).

The expensive forward simplifier `ForwardGroundJoinability` ([`--forward_ground_joinability`](29-option-reference.md#opt-forward_ground_joinability), [`-fgj`](29-option-reference.md#opt-forward_ground_joinability)) runs only on the selected clause, just before activation: it deletes an equation whose ground instances are all joinable by the current rewrite system.

Backward simplifiers, in the order they run:

1. `BackwardSubsumptionAndResolution`: [`--backward_subsumption`](29-option-reference.md#opt-backward_subsumption) ([`-bs`](29-option-reference.md#opt-backward_subsumption)) and [`--backward_subsumption_resolution`](29-option-reference.md#opt-backward_subsumption_resolution) ([`-bsr`](29-option-reference.md#opt-backward_subsumption_resolution)), each `off` (default), `on` or `unit_only`.
1. `BackwardSubsumptionDemodulation`: [`--backward_subsumption_demodulation`](29-option-reference.md#opt-backward_subsumption_demodulation) ([`-bsd`](29-option-reference.md#opt-backward_subsumption_demodulation)).
1. `BackwardDemodulation`: [`--backward_demodulation`](29-option-reference.md#opt-backward_demodulation) ([`-bd`](29-option-reference.md#opt-backward_demodulation)), `off` (default), `all` or `preordered`.

**Takeaway (What runs with no options at all)**

Generating: superposition, equality resolution, equality factoring, binary resolution, factoring. Immediate: duplicate literal removal, tautology deletion, trivial inequality removal, simple evaluation on arithmetic. Forward: subsumption and subsumption resolution with code trees, then forward demodulation. Backward: *nothing*; backward subsumption and backward demodulation are off by default and are switched on by most portfolio strategies. Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) splitting is on ([`--avatar`](29-option-reference.md#opt-avatar)).

<a name="sec-sb-rule-details"></a>
## 18.5 Details of the main rules as implemented

### 18.5.1 Superposition

`Superposition` retrieves partners from two term indexes: `SuperpositionSubtermIndex` (subterms of selected literals, to rewrite *into*) and `SuperpositionLHSIndex` (maximal sides of selected positive equalities, to rewrite *from*). Options that change the rule:

- [`--simultaneous_superposition`](29-option-reference.md#opt-simultaneous_superposition) ([`-sims`](29-option-reference.md#opt-simultaneous_superposition), default on): rewrite every occurrence of the unified subterm in the whole clause, not only in the target literal.
- [`--superposition_from_variables`](29-option-reference.md#opt-superposition_from_variables) ([`-sfv`](29-option-reference.md#opt-superposition_from_variables), default on): allow the rewritten side to be a variable. Turning it off is incomplete.
- [`--literal_maximality_aftercheck`](29-option-reference.md#opt-literal_maximality_aftercheck) ([`-lma`](29-option-reference.md#opt-literal_maximality_aftercheck), default on): after applying the unifier, recheck that the literals are still maximal, and skip the inference if not.

### 18.5.2 Demodulation and its redundancy check

Forward demodulation looks up generalisations of each subterm of the new clause in `DemodulationLHSIndex`, a code tree. A rewrite with $`s=t`$ needs $`s\sigma \succ t\sigma`$. Some rewrites of equations are not redundancy steps and would break completeness; [`--demodulation_redundancy_check`](29-option-reference.md#opt-demodulation_redundancy_check) ([`-drc`](29-option-reference.md#opt-demodulation_redundancy_check)) controls this: `encompass` (default) treats demodulation as encompassment demodulation (Duarte and Korovin, International Joint Conference on Automated Reasoning ([IJCAR](glossary.md#acr-IJCAR)) 2022), `ordering` checks the condition explicitly, `labeled` adds rewriting between incomparable equations by derivation order, `off` skips the check and is incomplete. [`--forward_demodulation_term_ordering_diagrams`](29-option-reference.md#opt-forward_demodulation_term_ordering_diagrams) ([`-fdtod`](29-option-reference.md#opt-forward_demodulation_term_ordering_diagrams), default on) precompiles the ordering checks of each demodulator into a term ordering diagram so they run faster.

### 18.5.3 Subsumption and subsumption resolution

$`C`$ subsumes $`D`$ if $`C\sigma \subseteq D`$ as multisets. Subsumption resolution deletes a literal: if $`C = C' \lor L`$ and $`D = D' \lor \neg L\sigma`$ with $`C'\sigma \subseteq D'`$, then $`D`$ can be replaced by $`D'`$. The default forward check uses code trees, which compile stored clauses into matching programs ([Section 19.3](19-indexing.md#sec-sb-code-trees)). Backward checks and the non-code-tree forward check use Boolean satisfiability ([SAT](glossary.md#acr-SAT))-based subsumption ([Section 19.6](19-indexing.md#sec-sb-sat-subsumption)).

### 18.5.4 Unit-resulting resolution

`URResolution` resolves a non-unit clause against unit clauses until one literal remains. `ec_only` derives only empty clauses (useful with Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR))), `on` derives units with a heuristic that skips extra empty clauses, `full` drops that heuristic and is complete also under [AVATAR](glossary.md#acr-AVATAR).

### 18.5.5 Partial redundancy

[`--partial_redundancy_check`](29-option-reference.md#opt-partial_redundancy_check) ([`-prc`](29-option-reference.md#opt-partial_redundancy_check)) and its companions skip generating inferences on clause *instances* on which a simplifying inference was already done. The data lives in `PartialRedundancyHandler` ([`Shell/PartialRedundancyHandler.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/PartialRedundancyHandler.cpp)) and is attached to [AVATAR](glossary.md#acr-AVATAR) split levels so it can be deactivated on backtracking.

[Previous](17-saturation-impl.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](19-indexing.md) · [Edit source](../chapters/implementation/18-inferences.tex)
