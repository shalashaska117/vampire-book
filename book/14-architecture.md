[Previous](13-running.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](15-datastructures.md)

<a name="ch-architecture"></a>
# 14. Source code architecture

<a name="sec-sa-dirs"></a>
## 14.1 The directory map

| **Directory** | **Role** |
| --- | --- |
| [`vampire.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/vampire.cpp) | `main()`, mode dispatch, the small modes (clausify, output, profile, model_check). |
| `Lib/` | Containers, hashing, allocator, environment (`env`), timer, exceptions, iterators, process support (`Lib/Sys`). |
| `Debug/` | Assertions, tracing, time profiling. |
| `Kernel/` | Terms, literals, sorts, formulas, clauses, units, signature, inferences, substitutions, orderings (Knuth--Bendix Ordering ([KBO](glossary.md#acr-KBO)), Lexicographic Path Ordering ([LPO](glossary.md#acr-LPO))), literal selection, problem, main-loop interface, Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) and higher-order kernels. |
| `Shell/` | Options, command line, preprocessing and both clausifiers, problem properties, theory axioms, statistics, printers, result output ([`Shell/UIHelper.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/UIHelper.cpp)). |
| `Parse/` | Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) and Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) parsers (the [SMT-LIB](glossary.md#acr-SMTLIB) lexer and Lisp parser are in `Shell/`). |
| `Indexing/` | Term sharing, substitution trees, code trees, the index manager ([Chapter 19](19-indexing.md#ch-indexing)). |
| `Saturation/` | Saturation algorithms (Discount, Otter, Limited Resource Strategy ([LRS](glossary.md#acr-LRS))), clause containers, the Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) splitter, proving helper. |
| `Inferences/` | Generating and simplifying inference rules, induction, theory and higher-order rules ([Chapter 18](18-inferences.md#ch-inferences)). |
| `SAT/`, `SATSubsumption/` | Boolean satisfiability ([SAT](glossary.md#acr-SAT)) interfaces (MiniSat, CaDiCaL, Z3), [SAT](glossary.md#acr-SAT) clauses and proofs, [SAT](glossary.md#acr-SAT)-based subsumption. |
| `DP/` | Decision procedures: congruence closure for [AVATAR](glossary.md#acr-AVATAR). |
| `FMB/` | Finite model building ([Chapter 23](23-fmb.md#ch-fmb)). |
| `CASC/` | Portfolio mode and the schedules ([Chapter 25](25-portfolio.md#ch-portfolio)). |
| `Minisat/`, `cadical/`, `z3/` | Bundled solvers (`cadical` and `z3` are git submodules). |
| `mini-gmp-6.3.0/`, `viras/` | Big-number arithmetic (GNU Multiple Precision Arithmetic Library ([GMP](glossary.md#acr-GMP))) and the Virtual Integer-Real Arithmetic Substitution ([VIRAS](glossary.md#acr-VIRAS)) quantifier elimination (submodule). |
| `Test/`, `UnitTests/` | The unit-test framework and about one hundred test files ([Section 14.9](14-architecture.md#sec-sa-build-test)). |
| `checks/` | End-to-end checks: [`checks/sanity`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/checks/sanity), [`checks/headers`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/checks/headers) and their problem folders. |
| `samplers/`, `scripts/`, `starexec/` | Strategy samplers, helper scripts, competition packaging. |
| [`Forwards.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Forwards.hpp) | Forward declarations of the common types and containers. |

**Takeaway**

The dependency direction is `Lib` $`\leftarrow`$ `Kernel` $`\leftarrow`$ `Indexing`, `Inferences`, `Saturation` $`\leftarrow`$ `Shell`, `CASC`, [`vampire.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/vampire.cpp). `Lib` cannot name kernel types, which is why the hash functor for terms lives next to `TermList` and not in [`Lib/Hash.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Lib/Hash.hpp).

<a name="sec-sa-main-flow"></a>
## 14.2 From main to the answer

The whole run of `vampire problem.p` in default mode:

1. `main()` installs signal handlers and reads the command line into `env.options` (`Shell::CommandLine`).
1. Help options print and exit. The memory limit is set (`Lib::setMemoryLimit`).
1. `Timer::reinitialise` starts the timer thread, so parsing counts against the time limit.
1. `UIHelper::parseFile` parses the input into units ([Section 14.3](14-architecture.md#sec-sa-architecture-parse)); `UIHelper::getInputProblem` wraps them in a `Problem`.
1. `dispatchByMode` calls `vampireMode`, which calls `doProving`:

    1. force and check option values (`setForcedOptionValues`, `checkGlobalOptionConstraints`);
    1. `preprocessProblem`: set the random seed, check problem-dependent option constraints, run `Shell::Preprocess` ([Chapter 16](16-preprocessing.md#ch-preprocessing));
    1. `ProvingHelper::runVampireSaturation`: mark the end of preprocessing (`Unit::onPreprocessingEnd`), resolve the remaining `auto` options (term ordering, Unification With Abstraction ([UWA](glossary.md#acr-UWA))), create the main loop with `MainLoop::createFromOptions` and run it.

1. The main loop ends by an exception or a result: `RefutationFoundException`, a time or activation limit, or `MainLoopFinishedException` (saturation). `MainLoopResult` copies the termination reason and the refutation into `env.statistics`.
1. `UIHelper::outputResult` prints the Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) status, the proof or model, and the statistics.
1. `main()` returns 0 on refutation or satisfiability, non-zero otherwise. User errors, parse errors, Z3 exceptions and `std::bad_alloc` are caught in `main()`.

command line $`\to`$ `env.options`
$`\downarrow`$
`Parse::TPTP` / `Parse::SMTLIB2` $`\to`$ units, signature
$`\downarrow`$
`Problem` + `Property`
$`\downarrow`$
`Preprocess`: formulas $`\to`$ clauses
$`\downarrow`$
`MainLoop`: `SaturationAlgorithm` (Discount, Otter, Limited Resource Strategy ([LRS](glossary.md#acr-LRS))) or `FiniteModelBuilder`
$`\downarrow`$
`MainLoopResult` $`\to`$ `env.statistics` $`\to`$ `UIHelper::outputResult`

In portfolio mode the parent parses once, computes the `Property`, picks a schedule and forks workers; each worker runs `ProvingHelper::runVampire`, which preprocesses its own copy of the problem with its strategy's options and saturates ([Chapter 25](25-portfolio.md#ch-portfolio)).

<a name="sec-sa-architecture-parse"></a>
## 14.3 Parsing

- [`Parse/TPTP.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Parse/TPTP.cpp) reads all Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) languages, resolves `include` directives (path prefix [`--include`](29-option-reference.md#opt-include)), negates conjectures immediately (*conjecture negation*), and records question roles for Question Answering ([QA](glossary.md#acr-QA)).
- [`Parse/SMTLIB2.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Parse/SMTLIB2.cpp) reads Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) scripts through [`Shell/LispLexer.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/LispLexer.cpp) and [`Shell/LispParser.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/LispParser.cpp): declarations, definitions, datatypes, `assert`, `let`, `match`.
- Both fill the global `Signature` and produce a list of units with their goal affinity ([Section 15.10](15-datastructures.md#sec-sa-affinity)).

<a name="sec-sa-env"></a>
## 14.4 The global environment

**Definition (env)**

`env` is the one global `Lib::Environment` object ([`Lib/Environment.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Lib/Environment.cpp)). It owns `env.options`, `env.signature`, `env.sharing` (the term-sharing structure) and `env.statistics`, plus some heuristic state such as SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) levels.

Almost every component reads `env`. This makes the code short but ties lifetimes together: anything that runs during global cleanup (a detached thread, a signal handler, a destructor of a static object) can see freed parts of `env`. A timer thread that reads `env.options` after cleanup, or a cached property that is never released, are bugs of this kind.

<a name="sec-sa-options-class"></a>
## 14.5 Options

`Shell::Options` declares every option as a member of type `OptionValue<T>`, built in the constructor's initialiser list with designated initialisers:

```text
, _naming("naming",this,8,
    {.short_name = "nm",
     .description = "Introduce names for subformulas. ...",
     .tag = OptionTag::PREPROCESSING})
```

- The tag groups the option in [`--show_options on`](29-option-reference.md#opt-show_options) (Global, Input, Preprocessing, Saturation, Limited Resource Strategy ([LRS](glossary.md#acr-LRS)), Theories, Induction, Inferences, Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)), Boolean satisfiability ([SAT](glossary.md#acr-SAT)) Solving, Finite Model Building, Portfolio, Output, Development, Higher-order).
- Constraints relate options: hard constraints raise a user error; soft ones (`onlyUsefulWith`, `addProblemConstraint`) print "% WARNING" under the default [`--bad_option soft`](29-option-reference.md#opt-bad_option). A problem constraint never stops a run by itself.
- Auto values are resolved late. `resolveAwayAutoValues0` runs at the start of preprocessing (it turns `-qa auto` into `plain` or `off`); `resolveAwayAutoValues` runs after preprocessing (it turns `-to auto_kbo` into Knuth--Bendix Ordering ([KBO](glossary.md#acr-KBO)) or an arithmetic variant, and `-uwa auto` into the right abstraction mode).
- `generateEncodedOptions` and `readFromEncodedOptions` implement the strategy strings of [Section 13.6.4](13-running.md#sec-sa-casc).

<a name="sec-sa-statistics"></a>
## 14.6 Statistics and termination

`Shell::Statistics` (`env.statistics`) holds every counter of the statistics output, the current execution phase (parsing, preprocessing steps, saturation, finalization) and the final `TerminationReason`:

| `REFUTATION` | Empty clause with no split dependencies. |
| --- | --- |
| `SATISFIABLE` | Saturated set with a complete strategy, or a model. |
| `REFUTATION_NOT_FOUND` | Saturated, but the strategy was incomplete (`GaveUp`). |
| `INAPPROPRIATE` | The strategy cannot handle the problem. |
| `TIME_LIMIT`, `INSTRUCTION_LIMIT`, `MEMORY_LIMIT`, `ACTIVATION_LIMIT` | A resource ran out. |
| `UNKNOWN` | Anything else. |

Completeness is decided by `Options::complete`: higher-order input, Unification With Abstraction ([UWA](glossary.md#acr-UWA)), arithmetic, arrays, non-finite datatypes, answer literals, distinct groups, set of support, forward literal rewriting, or an incomplete preprocessing step (`hadIncompleteTransformation`, reported by SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) and by some equality proxy variants) all make a saturation inconclusive.

<a name="sec-sa-property"></a>
## 14.7 Problem and Property

**Definition (Problem)**

`Kernel::Problem` owns the list of units being worked on, flags such as `mayHaveEquality` and `hadIncompleteTransformation`, the model-reconstruction records, and a lazily computed `Property`.

**Definition (Property)**

`Shell::Property` is a syntactic profile of the problem: counts of formulas, clauses, Horn and unit clauses, equality atoms, maximal arities, which theories occur (integers, rationals, reals, arrays, datatypes, strings), first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) and higher-order features, and a set of bit flags (`PR_HAS_...`) for recognisable axiom groups (groups, rings, lattices, combinators).

`Property` drives three things: which schedule the portfolio picks, which options make sense (problem constraints), and which preprocessing steps run. It is cached; every transformation that changes the units must call `invalidateProperty` (or one of its variants). Errors in this bookkeeping give wrong counts: a cached property that is updated incrementally must not count existing clauses again.

### 14.7.1 Problem categories

`Property` also computes the CADE ATP System Competition ([CASC](glossary.md#acr-CASC))-style category, which [`--mode profile`](29-option-reference.md#opt-mode) prints first ("`FEQ 0 4`" for `group.p`):

| `FEQ`, `FNE` | Formulas (not clauses) in the input, with or without equality. |
| --- | --- |
| `UEQ` | Clauses, all unit equalities (Unit EQuality ([UEQ](glossary.md#acr-UEQ))). |
| `PEQ` | Clauses, all pure equational but not all unit. |
| `EPR` | Clauses, no function symbols of positive arity (Effectively Propositional Reasoning ([EPR](glossary.md#acr-EPR))). |
| `HNE`, `NNE` | Clauses without equality, all Horn or not all Horn. |
| `HEQ`, `NEQ` | Clauses with equality, all Horn or not all Horn. |

<a name="sec-sa-mainloop"></a>
## 14.8 The main loop

`Kernel::MainLoop` is the abstract interface of a proof search: `init()` then `runImpl()`, with results delivered by return value or exception. `MainLoop::createFromOptions` chooses the implementation from [`--saturation_algorithm`](29-option-reference.md#opt-saturation_algorithm):

- `fmb`: `FMB::FiniteModelBuilder`; rejects polymorphic and higher-order problems with a user error.
- `z3`: `SAT::Z3MainLoop`; in the pinned source a hard-coded `isComplete = false` makes it always end in a user error, so it is effectively disabled.
- `lrs` (default), `discount`, `otter`: `Saturation::SaturationAlgorithm::createFromOptions` ([Chapter 17](17-saturation-impl.md#ch-saturation-impl)).

A clause is a refutation when it is empty and has no Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) split dependencies (`MainLoop::isRefutation`).

<a name="sec-sa-build-test"></a>
## 14.9 Building and testing

- [`CMakeLists.txt`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/CMakeLists.txt) builds all sources into one object library `common` and links `vampire` from it and [`vampire.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/vampire.cpp).
- In Debug builds every file `UnitTests/tX.cpp` becomes a CTest test `X`, run by the binary `vtest` (`vtest run X`). `vtest` is excluded from `make all`: build it with `make vtest`, then run `ctest`. Tests are written with the `TEST_FUN(name)` macro of [`Test/UnitTesting.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Test/UnitTesting.hpp), often with the syntax sugar of [`Test/SyntaxSugar.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Test/SyntaxSugar.hpp) and the testers for generating and simplifying rules.
- [`checks/sanity`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/checks/sanity) runs a Release binary on small problems and checks the expected status; it deliberately uses no portfolio modes. [`checks/headers`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/checks/headers) checks the copyright headers.
- Continuous Integration ([CI](glossary.md#acr-CI)) (`.github/workflows/CI.yml`): check headers, build Z3, build Debug with unit tests and run `ctest`, build Release and run [`checks/sanity`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/checks/sanity).

[Previous](13-running.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](15-datastructures.md) · [Edit source](../chapters/implementation/14-architecture.tex)
