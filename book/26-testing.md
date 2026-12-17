[Previous](25-portfolio.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](27-capabilities.md)

<a name="ch-testing"></a>
# 26. Testing and debugging Vampire

<a name="sec-sb-builds"></a>
## 26.1 Build configurations

Vampire builds with CMake ([`CMakeLists.txt`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/CMakeLists.txt)). The settings that matter for testing:

| **Setting** | **Effect** |
| --- | --- |
| `CMAKE_BUILD_TYPE=Release` (default) | `VDEBUG=0`; assertions compiled out; CMake's release optimisation and link-time optimisation if the toolchain supports it. |
| `CMAKE_BUILD_TYPE=Debug` | `VDEBUG=1`; all assertions checked; enables the unit-test target `vtest`. |
| `Z3_DIR=...` | Link Z3; defines `VZ3=1`, enabling theory instantiation, Z3 as Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) solver, Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) size enumeration. |
| `CHECK_LEAKS=ON` | Free more memory at exit so leak checkers see real leaks. |
| `UBSAN=ON` | UndefinedBehaviorSanitizer ([UBSan](glossary.md#acr-UBSan)) instrumentation, Debug only. |
| `TIME_PROFILING=ON` | Internal profiler (the `TIME_TRACE` blocks). |
| `COVERAGE=ON` | Coverage instrumentation and reports. |

There is no CMake switch for AddressSanitizer ([ASan](glossary.md#acr-ASan)); pass `-fsanitize=address` through `CMAKE_CXX_FLAGS` and the linker flags.

<a name="sec-sb-assertions"></a>
## 26.2 Assertions in Debug and Release

[`Debug/Assertion.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Debug/Assertion.hpp) defines the assertion macros. Their release behaviour differs, and the difference matters when reading or writing code.

| **Macro** | **Debug** | **Release** |
| --- | --- | --- |
| `ASS(c)`, `ASS_EQ`, `ASS_REP` | check, abort with a report if false | `{}`: the condition is not evaluated |
| `ALWAYS(c)` | same as `ASS(c)` | `if (!(c)) __UNREACHABLE`: `c` *is* evaluated, and the compiler may assume it is true |
| `NEVER(c)` | `ASS(!(c))` | `if ((c)) __UNREACHABLE` |
| `ASSERTION_VIOLATION` | abort | `__UNREACHABLE` |
| `DEBUG_CODE(x)` | `x` | nothing |

**Takeaway**

Never put side effects in `ASS`: they vanish in release. Put them in `ALWAYS`, which keeps the call. And remember that a violated `ALWAYS` or a reached `ASSERTION_VIOLATION` in release is Undefined Behaviour ([UB](glossary.md#acr-UB)): the optimiser may have removed the code that would have handled the case. This is why a debug build is the first tool for a wrong answer: it turns many silent wrong results into assertion failures.

<a name="sec-sb-unit-tests"></a>
## 26.3 Unit tests

Unit tests live in [`UnitTests/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/UnitTests/), one file `t<Suite>.cpp` per suite, using the framework in [`Test/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/Test/):

- `TEST_FUN(name)` declares a plain test function ([`Test/UnitTesting.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Test/UnitTesting.hpp)).
- `TEST_GENERATION`, `TEST_SIMPLIFICATION` and the testers in [`Test/GenerationTester.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Test/GenerationTester.hpp), [`Test/SimplificationTester.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Test/SimplificationTester.hpp), [`Test/FwdBwdSimplificationTester.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Test/FwdBwdSimplificationTester.hpp) check an inference rule: given input clauses and expected conclusions, they run the rule against a `MockedSaturationAlgorithm`.
- [`Test/SyntaxSugar.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Test/SyntaxSugar.hpp) provides a small language for writing terms and clauses in C++, so tests read like $`f(x) = a`$.

The test binary is the CMake target `vtest`, built only in Debug and only on request. Each suite is registered with CTest as a separate test with a 60-second timeout:

```text
cmake -DCMAKE_BUILD_TYPE=Debug .. && make -j20 vtest
ctest                        # all suites
./vtest run Hash             # one suite
```

<a name="sec-sb-sanity"></a>
## 26.4 The sanity checks

[`checks/sanity`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/checks/sanity) is a shell script that runs the binary on small problems and compares results. Continuous Integration ([CI](glossary.md#acr-CI)) runs it on the release build.

```text
sh checks/sanity build-release/vampire     # path relative to the repository root
```

It provides helpers `check_szs_status`, `check_exact_output`, `check_output_contains`, `check_rejected`, `check_smtcomp_status` and `check_lrs_replay`, and fails on any run whose standard error mentions a signal, an assertion violation or an error. Problems live in [`checks/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/checks/) ([`checks/Problems`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/checks/Problems), [`checks/fmb`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/checks/fmb), [`checks/hol`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/checks/hol), [`checks/theory`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/checks/theory), [`checks/induction`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/checks/induction), ...). By rule the script does not use portfolio modes, because they are hard to debug when they fail. `check_lrs_replay` records an Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) trace under an activation limit and replays it under a different time limit; it is timing-sensitive and can fail spuriously under heavy machine load. [`checks/headers`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/checks/headers) checks that every source file starts with the licence header.

<a name="sec-sb-debugging"></a>
## 26.5 Debugging techniques

- Look inside the loop [`--show_new`](29-option-reference.md#opt-show_new), [`--show_active`](29-option-reference.md#opt-show_active), [`--show_passive`](29-option-reference.md#opt-show_passive), [`--show_reductions`](29-option-reference.md#opt-show_reductions), [`--show_splitting`](29-option-reference.md#opt-show_splitting), [`--show_preprocessing`](29-option-reference.md#opt-show_preprocessing), [`--show_theory_axioms`](29-option-reference.md#opt-show_theory_axioms), [`--show_everything`](29-option-reference.md#opt-show_everything); `-stat full` for counters by rule; `--proof_extra free` for ages and weights.
- Make runs reproducible Fix [`--random_seed`](29-option-reference.md#opt-random_seed); bound runs with [`--activation_limit`](29-option-reference.md#opt-activation_limit) rather than time; save and load Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) traces; replay portfolio slices with [`--decode`](29-option-reference.md#opt-decode).
- Get a stack [`--traceback`](29-option-reference.md#opt-traceback) decodes crash backtraces; in a debugger use `catch throw`, because many errors travel as C++ exceptions and are caught far from their origin.
- Read the exit status 0 success (refutation or satisfiability established), 1 unknown, 2 other signal, 3 interrupted, 4 unhandled exception or user error ([`Lib/System.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Lib/System.hpp)). A violated assertion in a debug build prints "Condition at location ... violated" with a stack dump and also exits with 4, so exit 4 with no message at all usually means an exception whose message was lost.
- Narrow down the strategy Turn features off one at a time: `-av off`, `-newcnf off` (a good oracle for first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) problems), `-sa discount`, `-s 0`. A wrong answer that depends on one option points to the code behind that option.
- Differential testing Compare two builds or two option sets on many problems and investigate disagreements; run every comparison twice, against itself too, to filter out time-dependent noise.

[Previous](25-portfolio.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](27-capabilities.md) · [Edit source](../chapters/implementation/26-testing.tex)
