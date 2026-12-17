[Previous](22-hol.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](24-proofs.md)

<a name="ch-fmb"></a>
# 23. Finite model building

<a name="sec-sb-fmb-method"></a>
## 23.1 The method

**Definition (MACE-style finite model building)**

**Finite model building** in the style of Models And CounterExamples ([MACE](glossary.md#acr-MACE)) searches for a model with domain $`\{1,\dots,n\}`$ by grounding the clauses over that domain and handing the result to a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver. If the [SAT](glossary.md#acr-SAT) problem is unsatisfiable, $`n`$ is increased. A satisfying assignment is a finite model.

The method is complete for finding finite models: if a finite model of size $`n`$ exists, the search reaches $`n`$ and finds one. It cannot show that no model exists unless an upper bound on the domain size is known. Vampire's implementation is `FMB::FiniteModelBuilder` ([`FMB/FiniteModelBuilder.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/FMB/FiniteModelBuilder.cpp)), selected with [`--saturation_algorithm fmb`](29-option-reference.md#opt-saturation_algorithm). It works with many sorts (Reger, Suda and Voronkov, "Finding Finite Models in Multi-Sorted First-Order Logic", the 2016 conference on Theory and Applications of Satisfiability Testing).

**Takeaway (When FMB refuses)**

The constructor marks the problem as inappropriate, and the run ends with "Terminated due to inappropriate strategy", if the problem has interpreted operations, a provably infinite datatype, an incomplete preprocessing step, or SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) selection. Polymorphic and higher-order problems are rejected with a user error.

<a name="sec-sb-fmb-steps"></a>
## 23.2 Step by step

### 23.2.1 Preparation (`init`)

1. **Sort bounds** (optional, [`--fmb_detect_sort_bounds`](29-option-reference.md#opt-fmb_detect_sort_bounds), [`-fmbdsb`](29-option-reference.md#opt-fmb_detect_sort_bounds)): `FunctionRelationshipInference` runs a short saturation to find relations between sort sizes, for example an injective function from sort $`A`$ to sort $`B`$ implies $`|A| \leq |B|`$.
1. **Monotonic sorts** ([`--fmb_adjust_sorts`](29-option-reference.md#opt-fmb_adjust_sorts), [`-fmbas`](29-option-reference.md#opt-fmb_adjust_sorts), default `group`): a sort is monotonic if any model can be enlarged in it. `Monotonicity` detects them; `group` collapses monotonic sorts into one, `predicate` and `function` add sort predicates or functions for the non-monotonic ones.
1. **Flattening**: `ClauseFlattening::flatten` turns every clause into a form where each function occurs only as $`f(x_1,\dots,x_n) = y`$ with variables as arguments, for example $`p(f(a))`$ becomes $`a \neq x \lor f(x) \neq y \lor p(y)`$. Definitions for repeated ground terms are introduced first ([`FMB/DefinitionIntroduction.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/FMB/DefinitionIntroduction.hpp)).
1. **Splitting**: `GeneralSplitting` breaks clauses with many variables into smaller ones joined by new predicates, because the number of ground instances grows as $`n^{\text{variables}}`$.
1. **Sort inference**: `SortInference` computes finer sub-sorts from how variables are used, so different positions can get different domain sizes.
1. **Symmetry order**: the ground terms used for symmetry breaking are ordered by occurrence or usage ([`--fmb_symmetry_symbol_order`](29-option-reference.md#opt-fmb_symmetry_symbol_order)).

### 23.2.2 The encoding for one size vector

For the current sizes the builder adds Boolean satisfiability ([SAT](glossary.md#acr-SAT)) clauses (`runImpl` calls these in order):

- Ground clauses and instances (`addGroundClauses`, `addNewInstances`). Every flattened clause is instantiated with all tuples of domain elements. The propositional variable for $`f(d_1,\dots,d_n) = d`$ or for $`p(d_1,\dots,d_n)`$ comes from `getSATLiteral`.
- Functionality (`addNewFunctionalDefs`). $`f(\bar d) \neq y \lor f(\bar d) \neq z`$ for $`y < z`$: a function has at most one value.
- Totality (`addNewTotalityDefs`). $`f(\bar d) = 1 \lor \dots \lor f(\bar d) = n`$: a function has at least one value.
- Symmetry breaking (`addNewSymmetryAxioms`). Domain elements are interchangeable, so the builder forces an order: the $`i`$-th ground term in the symmetry order may only take values up to $`i`$, and an element may be used only if the previous one is. This follows the symmetry reduction of the Paradox model finder (Claessen and Sörensson); the option texts cite the paper "Symmetry Avoidance in Models And CounterExamples ([MACE](glossary.md#acr-MACE))-Style Finite Model Finding". [`--fmb_symmetry_ratio`](29-option-reference.md#opt-fmb_symmetry_ratio) ([`-fmbsr`](29-option-reference.md#opt-fmb_symmetry_ratio)) scales how many terms take part.

The clauses are added to the [SAT](glossary.md#acr-SAT) solver incrementally, with marker literals as assumptions so the solver can say which size limits caused unsatisfiability. The solver is MiniSat, by default with its internal simplification ([`--fmb_use_simplifying_solver`](29-option-reference.md#opt-fmb_use_simplifying_solver), [`-fmbuss`](29-option-reference.md#opt-fmb_use_simplifying_solver)), or CaDiCaL if [`--sat_solver`](29-option-reference.md#opt-sat_solver) says so.

### 23.2.3 Choosing the next size

If the [SAT](glossary.md#acr-SAT) call fails, the failed assumptions tell which sorts were too small, and the builder picks the next size vector. [`--fmb_enumeration_strategy`](29-option-reference.md#opt-fmb_enumeration_strategy) ([`-fmbes`](29-option-reference.md#opt-fmb_enumeration_strategy)) selects how:

- `sbeam` (default): learn a "nogood" constraint on the sizes from the failed assumptions and enumerate size vectors that avoid it.
- `contour`: grow one sort at a time, choosing by estimated instance count or by size ([`--fmb_size_weight_ratio`](29-option-reference.md#opt-fmb_size_weight_ratio)).
- `smt`: let Z3 propose the next size vector.

Only `smt` and `contour` are complete enough to conclude that no finite model exists; [`--fmb_keep_sbeam_generators`](29-option-reference.md#opt-fmb_keep_sbeam_generators) makes `sbeam` more complete at a cost.

<a name="sec-sb-fmb-results"></a>
## 23.3 Results

**Example (A model found)**

For $`a\neq b`$, $`\forall x\, f(f(x))=x`$, $`\forall x\, f(x)\neq x`$:

```text
% TRYING [1]
% TRYING [2]
% Finite Model Found!
% SZS status Satisfiable for sat
% SZS output start FiniteModel for sat
tff('finite_domain_$i',axiom,
      ! [X:$i] : ( X = 'fmb_$i_1' | X = 'fmb_$i_2' ) ).
tff(a_definition,axiom,a = 'fmb_$i_1').
tff(b_definition,axiom,b = 'fmb_$i_2').
tff(function_f,axiom,
           f('fmb_$i_1') = 'fmb_$i_2'
         & f('fmb_$i_2') = 'fmb_$i_1' ).
% SZS output end FiniteModel for sat
```

Size 1 fails because $`a \neq b`$; size 2 succeeds. `onModelFound` reconstructs the model for the original signature (undoing flattening, splitting and sort changes) and prints it in Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) finite-model format.

**Example (Unsatisfiability from a size bound)**

Add the axioms $`\forall x\,(x = a \lor x = b)`$ and $`f(a)=a \lor f(b)=b \lor f(a)=f(b)`$ to $`\forall x\, f(x) \neq x`$. The builder prints "Detected maximum model sizes of [2]", tries sizes 1 and 2, and both fail. Since no larger model can exist, it reports `Unsatisfiable` with a proof whose last step is `model_not_found`.

<a name="sec-sb-fmb-options"></a>
## 23.4 FMB options

| **Option (default)** | **Effect** |
| --- | --- |
| [`--fmb_start_size`](29-option-reference.md#opt-fmb_start_size), [`-fmbss`](29-option-reference.md#opt-fmb_start_size) (1) | First size to try. |
| [`--fmb_enumeration_strategy`](29-option-reference.md#opt-fmb_enumeration_strategy), [`-fmbes`](29-option-reference.md#opt-fmb_enumeration_strategy) (sbeam) | `sbeam`, `contour`, `smt`. |
| [`--fmb_adjust_sorts`](29-option-reference.md#opt-fmb_adjust_sorts), [`-fmbas`](29-option-reference.md#opt-fmb_adjust_sorts) (group) | Monotonic sort handling. |
| [`--fmb_detect_sort_bounds`](29-option-reference.md#opt-fmb_detect_sort_bounds), [`-fmbdsb`](29-option-reference.md#opt-fmb_detect_sort_bounds) (off) | Saturation-based bound detection; time limit [`--fmb_detect_sort_bounds_time_limit`](29-option-reference.md#opt-fmb_detect_sort_bounds_time_limit). |
| [`--fmb_symmetry_ratio`](29-option-reference.md#opt-fmb_symmetry_ratio), [`-fmbsr`](29-option-reference.md#opt-fmb_symmetry_ratio) (1) | Multiplier for the number of symmetry-breaking terms. |
| [`--fmb_symmetry_symbol_order`](29-option-reference.md#opt-fmb_symmetry_symbol_order), [`-fmbsso`](29-option-reference.md#opt-fmb_symmetry_symbol_order) (occurrence) | Order of symbols for symmetry breaking. |
| [`--fmb_size_weight_ratio`](29-option-reference.md#opt-fmb_size_weight_ratio), [`-fmbswr`](29-option-reference.md#opt-fmb_size_weight_ratio) (1) | Size versus instance count when growing (contour). |
| [`--fmb_keep_sbeam_generators`](29-option-reference.md#opt-fmb_keep_sbeam_generators), [`-fmbksg`](29-option-reference.md#opt-fmb_keep_sbeam_generators) (off) | More complete sbeam. |
| [`--fmb_use_simplifying_solver`](29-option-reference.md#opt-fmb_use_simplifying_solver), [`-fmbuss`](29-option-reference.md#opt-fmb_use_simplifying_solver) (on) | Let MiniSat simplify. |
| [`--show_fmb_sort_info`](29-option-reference.md#opt-show_fmb_sort_info) (off) | Print inferred sorts. |

[Previous](22-hol.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](24-proofs.md) · [Edit source](../chapters/implementation/23-fmb.tex)
