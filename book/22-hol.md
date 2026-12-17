[Previous](21-theories.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](23-fmb.md)

<a name="ch-hol"></a>
# 22. Higher-order reasoning

<a name="sec-sb-hol-scope"></a>
## 22.1 What is supported

Vampire proves theorems in Higher-Order Logic ([HOL](glossary.md#acr-HOL)) given in Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) Typed Higher-order Form ([THF](glossary.md#acr-THF)): typed lambda terms, application of variables to arguments, Boolean-valued functions, and the logical constants as first-class functions. The higher-order mode is detected from the input (`prb.isHigherOrder()`) and changes preprocessing, the inference rules and some defaults. The code is in [`Kernel/HOL/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/Kernel/HOL/) (representation, normalisation, unification) and [`Inferences/HOL/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/Inferences/HOL/) (rules).

Limits worth knowing:

- `Options::complete` always returns false for higher-order problems, so Vampire never reports `Satisfiable` or `CounterSatisfiable` from a higher-order saturation.
- Finite Model Building ([FMB](glossary.md#acr-FMB)) rejects higher-order (and polymorphic) input with a user error.
- Question answering is skipped with a warning ([`Shell/Preprocess.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Preprocess.cpp)). Before that guard, `-qa plain` crashed on higher-order input.
- Lookahead literal selection and Z3 as Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) solver are replaced by safe defaults; distinct objects are rejected.

<a name="sec-sb-hol-repr"></a>
## 22.2 Representation of higher-order terms

**Definition (Applicative encoding)**

In the **applicative encoding** every application $`s\,t`$ is a first-order term $`\mathit{app}(\tau_1,\tau_2,s,t)`$, where the type arguments give the type $`\tau_1 \to \tau_2`$ of $`s`$. A function symbol is then a constant, and a variable can stand in function position.

Vampire uses this encoding with a few special symbols in the signature ([`Kernel/Signature.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Signature.cpp)):

- `vAPP`: the polymorphic application symbol, with two type arguments.
- `vLAM`: lambda abstraction. Bound variables are de Bruijn indices, constants named `db0`, `db1`, ... (`getDeBruijnIndex`). A de Bruijn index counts how many lambdas outward its binder is, which removes the need for alpha-renaming.
- Logical proxies: `vNOT`, `vAND`, `vOR`, `vIMP`, `vIFF`, `vXOR`, `vPI`, `vSIGMA` (the quantifiers as functions over predicates) and an equality proxy. They let formulas occur inside terms, as first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) requires.

Normalisation ([`Kernel/HOL/BetaNormaliser.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/HOL/BetaNormaliser.hpp), [`Kernel/HOL/EtaNormaliser.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/HOL/EtaNormaliser.hpp), [`Kernel/HOL/RedexReducer.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/HOL/RedexReducer.cpp)) puts terms in beta-eta normal form; `TermShifter` shifts free de Bruijn indices when a term moves under or out of a lambda.

<a name="sec-sb-hol-cnf"></a>
## 22.3 Preprocessing and clausification on the fly

Higher-order problems always go through `FOOLElimination`; the new clausifier `NewCNF` is not used for them. Optional axioms are added in preprocessing: functional extensionality with [`--func_ext axiom`](29-option-reference.md#opt-func_ext) ([`-fe`](29-option-reference.md#opt-func_ext)) and Hilbert choice with [`--choice_ax`](29-option-reference.md#opt-choice_ax).

Formulas can appear inside terms and can be produced during search (for example by instantiating a predicate variable with a lambda). Clausification therefore also happens *during* saturation. [`--cnf_on_the_fly`](29-option-reference.md#opt-cnf_on_the_fly) ([`-cnfonf`](29-option-reference.md#opt-cnf_on_the_fly)) controls it:

- `eager` (default): `EagerClausificationISE` clausifies any clause with a top-level logical proxy immediately, possibly into several clauses.
- `lazy_gen`, `lazy_simp`, `lazy_not_gen`, `lazy_pi_sigma_gen`, `lazy_not_gen_be_off`, `lazy_not_be_gen`, `conj_eager`: one connective at a time, as a simplification (`LazyClausification`) or as a generating rule (`LazyClausificationGIE`), with variants for which connectives are handled which way.
- `off`: no clausification during search.

`BoolSimp` simplifies Boolean subterms, `IFFXORRewriterISE` rewrites equivalences ([`--iff_xor_rewriter`](29-option-reference.md#opt-iff_xor_rewriter), default on), `BetaEtaSimplify` keeps clauses in normal form, `FlexFlexSimplify` deals with literals between two flexible terms.

<a name="sec-hol-expand"></a>
### 22.3.1 Expand a lambda definition

[`examples/identity.p`](../examples/identity.p)

```text
thf(id_type, type, id: $i > $i).
thf(id_def, axiom, id = (^[X:$i]: X)).
thf(goal, conjecture, ![X:$i]: ((id @ X) = X)).
```

Run the following command and find the axiom `(id @ X0) = X0`.

```text
vampire --mode clausify --hol_fo_definitions on identity.p
```

Under extensionality, $`id=\lambda x.x`$ and $`\forall x.\,id(x)=x`$ say the same thing. The second form gives the prover an equation it can apply directly to an occurrence of $`id(t)`$. The transformation runs in [`Shell/FOOLElimination.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/FOOLElimination.cpp) before function definition elimination. Lazy clausification uses proxies and skips this expansion.

<a name="sec-sb-hol-unif"></a>
## 22.4 Higher-order unification

**Definition (Higher-order unification)**

**Higher-order unification** solves $`s \doteq t`$ where variables may stand for functions. It is undecidable, and two terms can have infinitely many incomparable unifiers. A term is flex if its head is a variable and rigid otherwise.

`HOL::UnificationNode` in [`Kernel/HOL/Unifier.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/HOL/Unifier.cpp) follows the transitions of Vukmirović et al., "Efficient Full Higher-Order Unification". It handles rigid-rigid pairs by decomposition, and flex-rigid pairs by imitation (guess that the variable copies the rigid head) and projection (guess that it returns one of its arguments). To keep the search finite, the unifier stops at depth [`--hol_unif_depth`](29-option-reference.md#opt-hol_unif_depth) ([`-hud`](29-option-reference.md#opt-hol_unif_depth), default 2) or above weight [`--hol_unif_max_weight`](29-option-reference.md#opt-hol_unif_max_weight) ([`-humw`](29-option-reference.md#opt-hol_unif_max_weight), default 1000) and returns the remaining pairs as *constraints*: negative equality literals added to the conclusion, as in Unification With Abstraction ([UWA](glossary.md#acr-UWA)). This is what [`--unification_with_abstraction hol`](29-option-reference.md#opt-unification_with_abstraction) means, and `auto` resolves to it on higher-order problems. With depth 0, the generating rule `ImitateProject` performs imitation and projection steps as separate inferences instead.

Use [`--unification_with_abstraction off`](29-option-reference.md#opt-unification_with_abstraction) for syntactic unification under binders. Vampire rejects bindings that would let a bound variable escape its scope. If a problem turns out to be first-order, an explicit [`-uwa hol`](29-option-reference.md#opt-unification_with_abstraction) triggers a warning and falls back to `off`.

<a name="sec-hol-guards"></a>
## 22.5 Clause weight and type guards

Set [`--hol_fo_weight on`](29-option-reference.md#opt-hol_fo_weight) to count $`f\,a\,b`$ much like $`f(a,b)`$ when selecting clauses. Application nodes on a symbol-headed spine cost zero. With a variable head, each application still costs one. The option leaves term ordering unchanged and disables early weight checks in Limited Resource Strategy ([LRS](glossary.md#acr-LRS)).

A type guard such as $`C(\alpha)=\top`$ asserts that a type belongs to a class. Selecting it while $`\alpha`$ is free can generate an instance for every matching class axiom. Try [`--type_guard_selection on`](29-option-reference.md#opt-type_guard_selection) to postpone non-ground guards until no other literal can be selected. This heuristic can lose completeness.

Use [`--sos type_classes`](29-option-reference.md#opt-sos) to put input clauses made entirely of guards and below conjecture affinity directly into the active set. This suppresses inferences among those clauses. It acts on whole clauses, whereas the previous switch changes literal selection within a clause.

<a name="sec-sb-hol-rules"></a>
## 22.6 Higher-order rules

| **Engine** | **What it does** | **Switch** |
| --- | --- | --- |
| `ArgCong` | from $`s = t`$ of function type derive $`s\,X = t\,X`$ | always |
| `NegativeExtensionality` | from $`s \neq t`$ of function type derive $`s\,\mathit{sk} \neq t\,\mathit{sk}`$ for a fresh Skolem | always |
| `PositiveExtensionality` | $`C \lor t\,X = s\,X \Rightarrow C \lor t = s`$ | [`--pos_ext`](29-option-reference.md#opt-pos_ext) |
| `PrimitiveInstantiation` | instantiate predicate variables with logical constants and simple lambdas | [`--complex_bool_reasoning`](29-option-reference.md#opt-complex_bool_reasoning) (on), set by [`--prim_inst_set`](29-option-reference.md#opt-prim_inst_set) |
| `LeibnizEqualityElimination` | recognise $`\forall P\,(P\,a \to P\,b)`$ as $`a=b`$ | [`--complex_bool_reasoning`](29-option-reference.md#opt-complex_bool_reasoning) |
| `Choice`, `ChoiceDefinitionISE` | reason with choice operators | [`--choice_reasoning`](29-option-reference.md#opt-choice_reasoning) |
| `Cases`, `CasesSimp` | case split on Boolean subterms (alternative to first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) paramodulation) | [`--cases`](29-option-reference.md#opt-cases), [`--cases_simp`](29-option-reference.md#opt-cases_simp) |
| `BoolEqToDiseq` | replace $`t = s`$ on Booleans by $`t \neq \neg s`$ | [`--bool_eq_trick`](29-option-reference.md#opt-bool_eq_trick) |
| `Injectivity` | detect injective functions and add a left inverse | [`--injectivity`](29-option-reference.md#opt-injectivity) |
| `TautologyDeletionISE2` | delete $`\bot \neq \top`$ and $`t = \top \lor t = \bot`$ | [`--new_taut_del`](29-option-reference.md#opt-new_taut_del) |

Superposition, demodulation and subsumption have higher-order instantiations (template parameter `true`), which use the higher-order unifier and filter out matches that would capture loose de Bruijn indices. The CADE ATP System Competition ([CASC](glossary.md#acr-CASC)) higher-order schedule ([Section 25.5](25-portfolio.md#sec-sb-schedules)) mixes these options heavily: its strategies set [`-cnfonf`](29-option-reference.md#opt-cnf_on_the_fly), [`-hud`](29-option-reference.md#opt-hol_unif_depth), [`-fe`](29-option-reference.md#opt-func_ext), [`-piset`](29-option-reference.md#opt-prim_inst_set) and [`-uwa`](29-option-reference.md#opt-unification_with_abstraction) per slice.

[Previous](21-theories.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](23-fmb.md) · [Edit source](../chapters/implementation/22-hol.tex)
