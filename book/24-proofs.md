[Previous](23-fmb.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](25-portfolio.md)

<a name="ch-proofs"></a>
# 24. Proofs and output

<a name="sec-sb-proof-record"></a>
## 24.1 How a proof is recorded

**Definition (Inference record)**

Every `Unit` (formula or clause) carries an `Inference` object: the rule that produced it (an `InferenceRule` value such as `RESOLUTION` or `AVATAR_SPLIT_CLAUSE`) and its premises. Following premises from the empty clause back to the input gives the **proof graph**, a directed acyclic graph.

Nothing is stored separately during search; the proof is implicit in the premise links (reference counting keeps premises alive). `InferenceStore` ([`Kernel/InferenceStore.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/InferenceStore.cpp)) is a singleton that adds what the links do not carry, such as the names introduced for Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) components, and prints proofs. To print, `outputProof` schedules the refutation, walks its ancestors and prints them in order of their unit numbers, so every step comes after its premises.

Before printing, `minimizeAncestorsAndUpdateSelectedStats()` trims the proof. Steps decided by a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver ([AVATAR](glossary.md#acr-AVATAR) refutations, global subsumption) have their premises minimised when [`--minimize_sat_proofs`](29-option-reference.md#opt-minimize_sat_proofs) ([`-msp`](29-option-reference.md#opt-minimize_sat_proofs)) is on, which is the default. The same pass fixes the goal affinity used to choose between `Theorem` and `ContradictoryAxioms`.

<a name="sec-sb-proof-native"></a>
## 24.2 Reading a native proof

**Example (A superposition proof)**

The group-theory problem "if $`x\cdot x = e`$ for all $`x`$, the group is commutative" gives (abridged):

```text
5. ! [X0, X1] : (mult(X0,X1) = mult(X1,X0)) [input_conjecture comm "group.p"]
6. ~ ! [X0, X1] : (mult(X0,X1) = mult(X1,X0)) [conjecture_negation 5]
7. ? [X0, X1] : (mult(X0,X1) != mult(X1,X0)) [ennf_transformation 6]
8. mult(sK0,sK1) != mult(sK1,sK0) [skolemize 7]
12. e = mult(X0,X0) [cnf_transformation 4]
15. mult(X0,mult(X0,X1)) = mult(e,X1) [superposition 9,12]
22. mult(X0,mult(X0,X1)) = X1 [forward_demodulation 15,10]
158. mult(X0,X1) = mult(X1,X0) [superposition 22,86]
249. mult(sK0,sK1) != mult(sK0,sK1) [superposition 13,158]
250. $false [trivial_inequality_removal 249]
```

Each line is: unit number, formula or clause, then in brackets the rule and the premise numbers. Input lines name the formula and the file. The first steps are preprocessing (negation of the conjecture, `ennf_transformation` to negation normal form, `skolemize`, `cnf_transformation`); the rest is saturation. Numbers have gaps because only the ancestors of the empty clause are printed.

Common proof labels include `avatar_definition`, `avatar_component_clause`, `avatar_split_clause`, `avatar_contradiction_clause`, `avatar_sat_refutation`, `sat_conversion` and Boolean satisfiability ([SAT](glossary.md#acr-SAT)) lines `s1`, `s2`, ... ([Section 20.6](20-avatar.md#sec-sb-avatar-refutation)); `theory_axiom` for added axioms; `definition_unfolding`, `flattening`, `rectify`, `nnf_transformation` from preprocessing.

<a name="sec-sb-proof-formats"></a>
## 24.3 Output formats

[`--proof`](29-option-reference.md#opt-proof) ([`-p`](29-option-reference.md#opt-proof)) selects the printer in `InferenceStore::createProofPrinter`:

| **Value** | **Output** |
| --- | --- |
| `on` (default) | Native format, as above (`ProofPrinter`). |
| `tptp` | Thousands of Solutions from Theorem Provers ([TSTP](glossary.md#acr-TSTP)) format: one `fof`, `tff` or `thf` line per step with `inference(rule,[status],[parents])` ([`Shell/TPTPProofPrinter.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/TPTPProofPrinter.cpp)). The language matches the input fragment. Set automatically by `--mode casc`. |
| `proofcheck` | Each inference step as a separate small Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) problem: the conclusion as conjecture, the premises as axioms, separated by `%#`. Any prover can then check each step. |
| `smt2_proofcheck` | The same idea in Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) 2. |
| `smtcheck` | A ground [SMT-LIB](glossary.md#acr-SMTLIB) script for checking the proof with an Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) solver ([`Shell/SMTCheck.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/SMTCheck.cpp)). It requires [`--proof_extra full`](29-option-reference.md#opt-proof_extra); without it Vampire stops with a broken-constraint user error. |
| `property` | Developer statistics about the proof (`ProofPropertyPrinter`). |
| `off` | No proof, only the status. |

**Example (`-p proofcheck`)**

```text
fof(r10,conjecture, q(a) ). %resolution
fof(pr7,axiom, (! [X0] : (~p(X0) | q(X0))) ).
fof(pr8,axiom, p(a) ).
%#
fof(r11,conjecture, $false ). %forward_subsumption_resolution
fof(pr10,axiom, q(a) ).
fof(pr9,axiom, ~q(a) ).
```

Related options:

- [`--proof_extra`](29-option-reference.md#opt-proof_extra) (`off`, `free`, `full`): annotate steps with extra data. With `free` each clause shows `{a:age, w:weight, wCS:selection weight, nSel:selected literals, ga:goal affinity}`. In the group example, `w:9,wCS:90,ga:1` shows the default non-goal multiplier of 10 at work ([Section 17.7](17-saturation-impl.md#sec-sb-clause-selection)). `full` computes more (for example unifiers) and can be slow.
- [`--output_mode`](29-option-reference.md#opt-output_mode) ([`-om`](29-option-reference.md#opt-output_mode)): `szs` (default) prints Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) lines, `vampire` the same without the [SZS](glossary.md#acr-SZS) prefix, `smtcomp` only `sat`/`unsat`/`unknown`, `ucore` an [SMT-LIB](glossary.md#acr-SMTLIB) unsatisfiable core of named assertions, `spider` profile output for strategy discovery.
- [`--print_proofs_to_file`](29-option-reference.md#opt-print_proofs_to_file) ([`-pptf`](29-option-reference.md#opt-print_proofs_to_file)): write the proof to a file (portfolio modes only); [`--print_clausifier_premises`](29-option-reference.md#opt-print_clausifier_premises); [`--statistics`](29-option-reference.md#opt-statistics) ([`-stat`](29-option-reference.md#opt-statistics): `brief`, `full`, `none`).

A known problem in this area: native Boolean satisfiability ([SAT](glossary.md#acr-SAT)) derivation lines are printed unconditionally and can corrupt the `smtcheck` and `property` outputs.

<a name="sec-sb-proof-sat"></a>
## 24.4 Satisfiable results

A satisfiable answer comes with one of two certificates. A complete saturation prints the saturated clause set between `SZS output start Saturation` and `end Saturation`, followed by "Definitions and Model Updates" for symbols removed in preprocessing that a model would need ([Section 17.9](17-saturation-impl.md#sec-sb-termination)). Finite Model Building ([FMB](glossary.md#acr-FMB)) prints a finite model ([Section 23.3](23-fmb.md#sec-sb-fmb-results)).

<a name="sec-sb-proof-check"></a>
## 24.5 Checking proofs outside Vampire

Vampire does not certify its own proofs. Three routes exist:

1. `-p proofcheck`: run another prover (or Vampire itself) on each obligation.
1. `-p tptp`: feed the Thousands of Solutions from Theorem Provers ([TSTP](glossary.md#acr-TSTP)) derivation to a Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) derivation verifier, which checks each step with trusted provers.
1. `-p smtcheck` with `--proof_extra full`: check the ground script with an Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) solver.

**Takeaway (Not every step is a logical consequence)**

Skolemisation, naming (definition introduction), Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) definitions and splitting are *satisfiability-preserving*, not consequence-preserving: the conclusion uses fresh symbols. Per-step checkers must treat them specially ([TSTP](glossary.md#acr-TSTP) marks such steps with the status `esa`, equisatisfiable); a checker that only tests "premises imply conclusion" will reject them or skip them.

[Previous](23-fmb.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](25-portfolio.md) · [Edit source](../chapters/implementation/24-proofs.tex)
