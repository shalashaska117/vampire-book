[Previous](12-vampire-intro.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](14-architecture.md)

<a name="ch-running"></a>
# 13. Running Vampire

Use a Release build with Z3 4.14 and CaDiCaL 2.1.3 to reproduce the examples. Run the problems from the `examples/` directory.

<a name="sec-sa-build"></a>
## 13.1 Getting a binary

Download a binary from the [release page](https://github.com/vprover/vampire/releases). To match the source revision in this book, build from the pinned commit. If Z3 is installed outside the default search path, pass `-DZ3_DIR=/path/to/z3/build` when configuring CMake. On Linux, add `-DSTATIC=ON` to request static linking.

```text
git clone https://github.com/vprover/vampire && cd vampire
git checkout 0314140bd
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --target vampire -j 4
build/vampire --version
```

### 13.1.1 Build types

- Release (default) Optimised, with link-time optimisation when the toolchain supports it. Assertions compile to nothing ([Section 15.15](15-datastructures.md#sec-sa-assertions)).
- Debug Defines `VDEBUG=1`: every `ASS` assertion is checked, the default memory limit drops to 1 GB, and the unit-test binary `vtest` and its tests become available. A debug binary prints "% WARNING: debug build, do not use in anger".
- RelWithDebInfo Optimised with debug symbols.

Extra CMake switches: `CHECK_LEAKS` (free more memory at exit, for leak checkers), `TIME_PROFILING` (internal profiler), `COVERAGE`, and sanitizer switches for Debug builds.

### 13.1.2 Z3 is optional

CMake looks for Z3 in `z3/build/` or in the directory given by `-DZ3_DIR`. Without it the build prints "no Z3 found - compiling without SMT support" and defines `VZ3=0`; features that need Z3 (theory instantiation, Z3 as Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) backend) are then unavailable.

<a name="sec-sa-cli"></a>
## 13.2 The command line

```text
vampire [options] [problem-file]
```

- Options have a long form [`--saturation_algorithm`](29-option-reference.md#opt-saturation_algorithm) and usually a short form [`-sa`](29-option-reference.md#opt-saturation_algorithm). Both take the value as the next argument: [`-sa discount`](29-option-reference.md#opt-saturation_algorithm).
- Without a file, Vampire reads standard input.
- [`--help`](29-option-reference.md#opt-help), [`--show_options on`](29-option-reference.md#opt-show_options) (all options, grouped), [`--show_experimental_options on`](29-option-reference.md#opt-show_experimental_options), and [`-explain`](29-option-reference.md#opt-explain_option) `name` (one option) print help and exit.

### 13.2.1 Input syntax detection

[`--input_syntax`](29-option-reference.md#opt-input_syntax) is `auto` by default ([Section 14.3](14-architecture.md#sec-sa-architecture-parse)). With a file, Vampire tries Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) first and falls back to Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) if parsing fails; if the file name ends in `.smt` or `.smt2`, it tries [SMT-LIB](glossary.md#acr-SMTLIB) first. Standard input with `auto` is always read as [TPTP](glossary.md#acr-TPTP). The first output line tells which parser won: "% Running in auto input_syntax mode. Trying TPTP".

<a name="sec-sa-modes"></a>
## 13.3 Modes

[`--mode`](29-option-reference.md#opt-mode) selects what Vampire does with the parsed problem. Each value maps to one function in [`vampire.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/vampire.cpp) (`dispatchByMode`).

| **Mode** | **What it does** |
| --- | --- |
| `vampire` | Default. One strategy: preprocess, saturate (or Finite Model Building ([FMB](glossary.md#acr-FMB))), print the result. |
| `portfolio` | Run a schedule of strategies ([`--schedule`](29-option-reference.md#opt-schedule), [`--cores`](29-option-reference.md#opt-cores), [`--slowness`](29-option-reference.md#opt-slowness)); [Chapter 25](25-portfolio.md#ch-portfolio). |
| `casc` | Portfolio with the competition presets: schedule `casc` (or `casc_sat` with [`--intent sat`](29-option-reference.md#opt-intent)), Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) output, Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) proofs, warnings for removed options. |
| `smtcomp` | Portfolio with Satisfiability Modulo Theories Competition ([SMT-COMP](glossary.md#acr-SMTCOMP)) presets: schedule `smtcomp`, output only `sat`/`unsat`/`unknown`, no proof, all cores, no statistics. |
| `clausify` | Preprocess and print the clauses as [TPTP](glossary.md#acr-TPTP) `cnf` (after removing tautologies, duplicate literals and trivial disequalities). |
| `tclausify` | The same for typed input, printed as Typed Clause Form ([TCF](glossary.md#acr-TCF)). |
| `preprocess`, `preprocess2` | Preprocess without clausifying and print the formulas (`preprocess2` keeps the true/false simplification step). |
| `tpreprocess` | The theory variant of `preprocess`: clauses printed as quantified formulas with sorts. |
| `output` | Print the parsed problem without preprocessing. Converts Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) to [TPTP](glossary.md#acr-TPTP). |
| `profile` | Print the problem category and properties ([Section 14.7](14-architecture.md#sec-sa-property)). |
| `model_check` | Check a model given in the [TPTP](glossary.md#acr-TPTP) input against the axioms ([`FMB/ModelCheck.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/FMB/ModelCheck.hpp)); [TPTP](glossary.md#acr-TPTP) only. |
| `spider` | For the developers' test runs: one-letter status (`+` refutation, `-` satisfiable, `t` time, `m` memory, `u` unknown, `n`/`i` refutation not found with or without discarded clauses). |
| `consequence_elimination` | Unmaintained. |

**In Vampire (intent)**

[`--intent unsat`](29-option-reference.md#opt-intent) (default) means "look for a refutation"; [`--intent sat`](29-option-reference.md#opt-intent) means "look for a model". In `casc` mode the intent picks the schedule (`casc` or `casc_sat`); `--mode casc --intent sat` replaces the old `--mode casc_sat`. The intent also constrains options: with `sat`, SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) and the equality proxy must be off.

<a name="sec-sa-limits"></a>
## 13.4 Resource limits

- [`--time_limit`](29-option-reference.md#opt-time_limit) ([`-t`](29-option-reference.md#opt-time_limit)) Wall-clock limit. Default `600d`: the unit `d` is deciseconds, so 60 seconds. Suffixes `d`, `s`, `m`, `h` and `D` (days); `0` means no limit.
- [`--instruction_limit`](29-option-reference.md#opt-instruction_limit) ([`-i`](29-option-reference.md#opt-instruction_limit)) Limit in millions of executed user-space instructions, read from Linux hardware performance counters. Only compiled in where those counters exist (`VAMPIRE_PERF_EXISTS`); on machines without them, such as WSL, portfolio strategies print a warning and translate instructions into time.
- [`--memory_limit`](29-option-reference.md#opt-memory_limit) ([`-m`](29-option-reference.md#opt-memory_limit)) In MB. Default 131072 (128 GB) in Release, 1024 in Debug.
- [`--activation_limit`](29-option-reference.md#opt-activation_limit) ([`-al`](29-option-reference.md#opt-activation_limit)) Stop after this many iterations of the main loop. Deterministic, unlike the clock, so it is the right limit for reproducible comparisons.

### 13.4.1 How limits are enforced

**In Vampire (the timer thread)**

[`Lib/Timer.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Lib/Timer.cpp) starts one detached thread per process (`Timer::reinitialise`). Every millisecond it compares the elapsed time and the instruction count with the limits; when one is reached it prints "Time limit reached!" and terminates the process. The thread receives the limits as arguments and never reads `env.options`, because it can outlive the options during global cleanup. When a proof is found, `Timer::disableLimitEnforcement` stops the thread from killing the process while the proof is printed.

**Takeaway**

In `vampire` mode a timeout prints "% Time limit reached!" and the termination reason, but no Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) line. Only the portfolio parent process prints "% SZS status Timeout".

<a name="sec-sa-output"></a>
## 13.5 Reading the output

### 13.5.1 A proof, line by line

Problem `involution.p`: $`f`$ is an involution, $`p`$ is closed under $`f`$; prove the converse.

[`examples/involution.p`](../examples/involution.p)

```text
fof(involution, axiom, ![X]: f(f(X)) = X).
fof(p_closed, axiom, ![X]: (p(X) => p(f(X)))).
fof(goal, conjecture, ![X]: (p(f(X)) => p(X))).
```

Output of `vampire involution.p`:

```text
% Running in auto input_syntax mode. Trying TPTP
% Refutation found. Thanks to Tanya!
% SZS status Theorem for involution
% SZS output start Proof for involution
1. ! [X0] : (f(f(X0)) = X0) [input involution "involution.p"]
2. ! [X0] : (p(X0) => p(f(X0))) [input p_closed "involution.p"]
3. ! [X0] : (p(f(X0)) => p(X0)) [input_conjecture goal "involution.p"]
4. ~ ! [X0] : (p(f(X0)) => p(X0)) [conjecture_negation 3]
5. ! [X0] : (p(f(X0)) | ~p(X0)) [ennf_transformation 2]
6. ? [X0] : (~p(X0) & p(f(X0))) [ennf_transformation 4]
7. ~p(sK0) & p(f(sK0)) [skolemize 6]
8. f(f(X0)) = X0 [cnf_transformation 1]
9. p(f(X0)) | ~p(X0) [cnf_transformation 5]
10. p(f(sK0)) [cnf_transformation 7]
11. ~p(sK0) [cnf_transformation 7]
12. ~p(f(X0)) | p(X0) [superposition 9,8]
13. p(sK0) [resolution 12,10]
16. $false [forward_subsumption_resolution 13,11]
% SZS output end Proof for involution
% ...
% Termination reason: Refutation
% Time elapsed: 0.0000 s
% Peak memory usage: 10 MB
```

How to read it:

- Each line is *number. formula-or-clause [rule premises]*. The number is the unit number ([Section 15.7](15-datastructures.md#sec-sa-units)); gaps (14, 15) are clauses derived but not used in the proof.
- Lines 1-3 are the input. Line 4 negates the conjecture (*conjecture negation*).
- Lines 5-7 are preprocessing: *ENNF transformation* pushes negations in and rewrites implications ([Section 16.4](16-preprocessing.md#sec-sa-pp-nnf)); *skolemize* replaces the existential $`X_0`$ by the fresh constant `sK0`.
- Lines 8-11 are the clauses (*CNF transformation*); variables are implicitly universal.
- Line 12 is *superposition*: rewrite inside clause 9 with the equation of clause 8. With $`X_0 := f(X_1)`$, clause 9 becomes $`p(f(f(X_1))) \lor \neg p(f(X_1))`$ and $`f(f(X_1))`$ rewrites to $`X_1`$.
- Line 13 is *binary resolution* of 12 with 10; line 16 removes the last literal by *subsumption resolution* with 11, leaving the empty clause `$false`.
- The footer gives the termination reason, time and peak memory.

"Thanks to Tanya!" is the default value of the hidden option `thanks`.

### 13.5.2 TPTP proof format

[`-p tptp`](29-option-reference.md#opt-proof) prints the same proof as Thousands of Solutions from Theorem Provers ([TSTP](glossary.md#acr-TSTP)) derivation lines:

```text
fof(f4,negated_conjecture,(
  ~ ! [X0] : (p(f(X0)) => p(X0))),
  inference(conjecture_negation,[status(cth)],[f3])).
fof(f7,plain,(
  ~p(sK0) & p(f(sK0))),
  inference(skolemize,[status(esa),new_symbols(skolem,[sK0]),
            skolemize(X0,sK0)],[f6])).
```

`status(cth)` says the conclusion is the counter-theorem (negation) of its premise; `status(esa)` says it is equisatisfiable with it, which is all Skolemisation guarantees. The proof is printed in the Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) fragment of the input (First-Order Form ([FOF](glossary.md#acr-FOF)) here, typed when the input is typed).

<a name="sec-sa-szs"></a>
### 13.5.3 The SZS statuses Vampire prints

| **Status** | **When** |
| --- | --- |
| `Theorem` | A refutation whose derivation involves the negated conjecture. |
| `ContradictoryAxioms` | A refutation that does not involve the conjecture: the axioms alone are inconsistent. Decided by the goal affinity of the empty clause ([Section 15.10](15-datastructures.md#sec-sa-affinity)). |
| `Unsatisfiable` | A refutation of a problem without a conjecture. |
| `CounterSatisfiable` | With a conjecture: a finite model, or a saturated clause set under a complete strategy. |
| `Satisfiable` | The same without a conjecture. |
| `GaveUp` | Saturation ended with an incomplete strategy, so neither answer is justified (`vampire` mode). |
| `Timeout`, `InstrOut` | Printed by the portfolio parent when the time or instruction limit is reached. |

<a name="sec-sa-sessions"></a>
## 13.6 Worked sessions

### 13.6.1 A countermodel: saturation versus finite model building

[`examples/swap.p`](../examples/swap.p)

```text
fof(involution, axiom, ![X]: f(f(X)) = X).
fof(two_elements, axiom, a != b).
fof(f_is_identity, conjecture, ![X]: f(X) = X).
```

The default run saturates: after simplification nothing new can be derived, the strategy is complete, so the clause set has a model.

```text
% SZS status CounterSatisfiable for swap
% SZS output start Saturation.
cnf(u7,axiom, (f(f(X0)) = X0)).
cnf(u8,axiom, (a != b)).
cnf(u9,negated_conjecture, (sK0 != f(sK0))).
% SZS output end Saturation.
```

With [`-sa fmb`](29-option-reference.md#opt-saturation_algorithm) Vampire builds an explicit model instead, trying domain size 1, then 2:

```text
% TRYING [1]
% TRYING [2]
% Finite Model Found!
% SZS status CounterSatisfiable for swap
% SZS output start FiniteModel for swap
tff('finite_domain_$i',axiom, ! [X:$i] : ( X = 'fmb_$i_1' | X = 'fmb_$i_2' ) ).
tff(a_definition,axiom,a = 'fmb_$i_1').
tff(b_definition,axiom,b = 'fmb_$i_2').
tff(function_f,axiom, f('fmb_$i_1') = 'fmb_$i_2' & f('fmb_$i_2') = 'fmb_$i_1' ).
% SZS output end FiniteModel for swap
```

The model is the swap on a two-element domain: an involution that is not the identity.

When preprocessing removes a symbol, the saturation output ends with a "Definitions and Model Updates" block that tells how to extend the model to it, for example `define p(X0) := $false` for a predicate that occurred with one polarity only. These records live in `Problem::interferences`.

### 13.6.2 An SMT-LIB problem with arithmetic

[`examples/fx_gt_x.smt2`](../examples/fx_gt_x.smt2)

```text
(set-logic UFLIA)
(declare-fun f (Int) Int)
(assert (forall ((x Int)) (> (f x) x)))
(assert (< (f 3) 3))
(check-sat)
```

```text
% Running in auto input_syntax mode. Trying SMTLIB2
% SZS status Unsatisfiable for fx_gt_x
1. ! [X0 : $int] : $greater(f(X0),X0) [input]
2. $less(f(3),3) [input]
3. ! [X0 : $int] : $less(X0,f(X0)) [theory_normalization 1]
9. ~ $less(X0,X0) [tha_non_reflexivity]
10. ~ $less(X1,X2) | ~ $less(X0,X1) | $less(X0,X2) [tha_transitivity]
16. $less(X0,f(X0)) [cnf_transformation 3]
17. $less(f(3),3) [cnf_transformation 2]
38. $less(X0,f(X1)) | ~ $less(X0,X1) [resolution 10,16]
43. ~ $less(f(X0),X0) [resolution 38,9]
50. $false [resolution 43,17]
```

No conjecture, so the status is `Unsatisfiable`. The file name ends in `.smt2`, so Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) was tried first. Vampire normalised $`>`$ into $`<`$ and added theory axioms (irreflexivity and transitivity of $`<`$), then refuted with plain resolution. [`--mode output`](29-option-reference.md#opt-mode) prints the same problem in Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) (`$greater(f(X0),X0)`), and [`--mode tclausify`](29-option-reference.md#opt-mode) shows all the integer axioms that were added.

<a name="sec-sa-qa"></a>
### 13.6.3 Question answering

[`examples/parent.p`](../examples/parent.p)

```text
fof(a1, axiom, father(john, mary)).
fof(a2, axiom, ![X,Y]: (father(X,Y) => parent(X,Y))).
fof(q, question, ?[X]: parent(X, mary)).
```

```text
5. ~ ? [X0] : (parent(X0,mary) & ans0(X0)) [answer_literal_injection 4]
12. ~ans0(john) [resolution 11,10]
13. ans0(X0) [answer_literal_resolver]
14. $false [unit_resulting_resolution 12,13]
% SZS answers Tuple [[X:=john]|_] for family
```

The [TPTP](glossary.md#acr-TPTP) role `question` turns on Question Answering ([QA](glossary.md#acr-QA)): [`--question_answering`](29-option-reference.md#opt-question_answering) is `auto` by default and resolves to `plain` as soon as the parser has seen a question (and the saturation algorithm is not Finite Model Building ([FMB](glossary.md#acr-FMB))). Vampire adds an answer literal $`\mathit{ans}_0(X)`$ to the negated conjecture; when a clause contains only answer literals, their arguments are the answer. Higher-order input skips [QA](glossary.md#acr-QA) with a warning; before that guard existed, `-qa plain` on higher-order input crashed.

<a name="sec-sa-casc"></a>
### 13.6.4 Portfolio mode and strategy strings

`vampire --mode casc group.p`, proving that a left identity and left inverse give a right identity in a group:

```text
% Detected formulas, will run a generic FOF schedule.
% lrs+1011_32_tgt=full:sil=2000:alpa=true:random_seed=3956693193:st=5:i=107:
    sd=1:ss=on:er=filter:ssat=axiom_1 on group for (1ds/107Mi)
%  found proof, printing to "/tmp/vampire-proof-986-989"...
% SZS status Theorem for group
```

Each strategy is printed as an encoded **strategy string**:

```math
\underbrace{\texttt{lrs}}_{\text{saturation algorithm}}\;
\underbrace{\texttt{+1011}}_{\text{selection}}\texttt{\_}
\underbrace{\texttt{32}}_{\text{age:weight}}\texttt{\_}
\underbrace{\texttt{tgt=full:...:ssat=axiom}}_{\text{other options, short names}}\texttt{\_}
\underbrace{\texttt{1}}_{\text{time, ds}}
```

The algorithm is `lrs`, `dis` or `ott` (or `fmb`); the sign is the sign of the [`--selection`](29-option-reference.md#opt-selection) value; the age-weight part prints only the weight when the age ratio is 1 (so `32` means 1:32); the time is in deciseconds. Here `tgt=full` ([`--twee_goal_transformation`](29-option-reference.md#opt-twee_goal_transformation)) introduced the constant `sF1` that appears in the printed proof. [`--encode on`](29-option-reference.md#opt-encode) prints the string of the current options and [`--decode`](29-option-reference.md#opt-decode) replays one: `--encode on -sa discount -s 10 -awr 2:3 -t 1` gives `dis+10_2:3_10`. An empty [`--decode`](29-option-reference.md#opt-decode) argument is rejected as a user error.

### 13.6.5 Statistics

[`--statistics full`](29-option-reference.md#opt-statistics) prints counters by category; the `PROOF` column counts the inferences used in the proof, `TOTAL` all of them. Trimmed, for `involution.p`:

```text
% GENERATING INFERENCES          | PROOF | TOTAL
% Resolution                     |     1 |     2
% Superposition                  |     1 |     2
% SATURATION                     |         TOTAL
% Initial clauses                |             4
% Activations started            |             5
% DELETION INFERENCES            |         TOTAL
% Simple tautologies             |             1
% Forward subsumptions           |             1
```

[Previous](12-vampire-intro.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](14-architecture.md) · [Edit source](../chapters/implementation/13-running.tex)
