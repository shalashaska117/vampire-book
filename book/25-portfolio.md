[Previous](24-proofs.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](26-testing.md)

<a name="ch-portfolio"></a>
# 25. Portfolio mode, schedules and strategies

<a name="sec-sb-why-portfolio"></a>
## 25.1 Why a portfolio

**Definition (Strategy and schedule)**

A **strategy** is a full assignment of options. A **schedule** is a list of strategies, each with a time or instruction budget (a slice). **Portfolio mode** runs the strategies of a schedule, several at once on several cores, and stops at the first success.

No single strategy is best: problems that one strategy solves in a second are out of reach for another. Vampire's competition results come mostly from carefully built schedules, not from one good default.

<a name="sec-sb-portfolio-modes"></a>
## 25.2 Modes that use a portfolio

[`vampire.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/vampire.cpp) dispatches on [`--mode`](29-option-reference.md#opt-mode):

- `vampire` (default) One strategy, the one given by the options.
- `portfolio` Run the schedule named by [`--schedule`](29-option-reference.md#opt-schedule) ([`-sched`](29-option-reference.md#opt-schedule), default `casc`), or a file with `--schedule file --schedule_file f`.
- `casc` Portfolio with competition presets: schedule `casc`, or `casc_sat` when [`--intent sat`](29-option-reference.md#opt-intent); Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) output; proofs in Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) format; unknown options in old strategies only produce warnings.
- `smtcomp` Portfolio for Satisfiability Modulo Theories Competition ([SMT-COMP](glossary.md#acr-SMTCOMP)): schedule `smtcomp`, output `sat`/`unsat`/`unknown`, proofs off, normalisation on, all cores, no statistics.

Other modes do not search: `clausify` and `tclausify` print the clausal form, `preprocess` and `tpreprocess` the preprocessed problem, `output` and `profile` print the problem or its property profile, `model_check` checks a given model, `spider` prints output for strategy discovery runs.

<a name="sec-sb-portfolio-run"></a>
## 25.3 How the portfolio runs

`CASC::PortfolioMode` ([`CASC/PortfolioMode.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/CASC/PortfolioMode.cpp)):

1. The parent reads the problem once, computes its `Property` (category, features), normalises it if requested and runs `TheoryFinder`. Then it disables limit enforcement for itself: from now on it only waits for children.
1. `getSchedules` picks the schedule from `Schedules` according to [`--schedule`](29-option-reference.md#opt-schedule) and the property. For CADE ATP System Competition ([CASC](glossary.md#acr-CASC)) 2025 there are two lists, "quick" and "champions". With $`w`$ workers, the first $`\lfloor w/2 \rfloor`$ champions run first (long slices covering many problems), followed by the quick schedule.
1. `runSchedule` forks children until `_numWorkers` are running. Each child calls `runSlice`: it decodes the strategy string into the options, sets the slice time (scaled by [`--slowness`](29-option-reference.md#opt-slowness), capped by the remaining time), prints the strategy line and runs `ProvingHelper::runVampire`. If the child succeeds, it writes its result to a temporary file `vampire-proof-<parent pid>-<child pid>` and exits with status 0; otherwise it exits with a failure status.
1. When a child exits with 0, the parent sends the interrupt signal (SIGINT) to all other children, waits for them, deletes their temporary files, and prints the successful child's proof (or copies it to [`--print_proofs_to_file`](29-option-reference.md#opt-print_proofs_to_file)).
1. When the schedule is exhausted and time remains, it is repeated with all limits doubled, with shuffling enabled on repeats ([`--shuffle_on_schedule_repeats`](29-option-reference.md#opt-shuffle_on_schedule_repeats)).

[`--cores`](29-option-reference.md#opt-cores) sets the number of workers: default 1; `0` means "all", which is the number of hardware threads, minus two if there are at least eight. Each worker gets its own random seed unless [`--randomize_seed_for_portfolio_workers`](29-option-reference.md#opt-randomize_seed_for_portfolio_workers) is off.

**Example (A casc run)**

```text
% Detected formulas, will run a generic FOF schedule.
% lrs+1011_32_tgt=full:sil=2000:alpa=true:random_seed=1509124526:st=5:i=107:sd=1:ss=on:er=filter:ssat=axiom_1 on group for (1ds/107Mi)
%  found proof, printing to "/tmp/vampire-proof-1765-1768"...
% ...printing done.
% SZS status Theorem for group
```

The second line is the strategy of the slice that ran. With several workers each line is prefixed by the child's process identifier.

<a name="sec-sb-strategy-strings"></a>
## 25.4 Strategy strings

**Definition (Encoded strategy)**

An **encoded strategy** is a compact string with the form

```math
\underbrace{\texttt{lrs}}_{\text{algorithm}}\;\underbrace{\texttt{+1011}}_{\text{selection}}\;\texttt{\_}\;\underbrace{\texttt{32}}_{\text{age:weight}}\;\texttt{\_}\;\underbrace{\texttt{opt=val:opt=val:}\dots}_{\text{other options}}\;\texttt{\_}\;\underbrace{\texttt{1}}_{\text{deciseconds}}
```

The decoder is `Options::readFromEncodedOptions` and the encoder `Options::generateEncodedOptions` ([`Shell/Options.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Options.cpp)):

- The first three characters are the saturation algorithm: `lrs`, `dis`, `ott`, `fmb`.
- Then a sign and the selection number: `+1011` is selection 1011, `-10` is selection $`-10`$ (reversed polarity).
- The age-weight ratio is written `A:W`, or just `W` when $`A=1`$: `32` means `1:32`, `1` means `1:1`.
- The other options use short names, separated by `:`.
- The number after the last `_` is the time limit in deciseconds. A value of 0 means no time limit; such strategies carry an instruction limit `i=` in mega-instructions instead.

[`--encode`](29-option-reference.md#opt-encode) prints the string for the current options; [`--decode`](29-option-reference.md#opt-decode) sets all options from a string and is the way to replay a slice. For example `--encode on -sa discount -s 1011 -awr 3:1 -av off` prints `dis+1011_3:1_av=off_600`, and `--decode dis+1011_3:1_av=off_600` restores it. Related: [`--sample_strategy`](29-option-reference.md#opt-sample_strategy) draws a random strategy for experiments; [`--forced_options`](29-option-reference.md#opt-forced_options) and [`--forbidden_options`](29-option-reference.md#opt-forbidden_options) override or veto options inside every slice. An empty `--decode` argument is a user error.

<a name="sec-sb-schedules"></a>
## 25.5 Schedules

[`CASC/Schedules.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/CASC/Schedules.cpp) (about 6500 lines) is mostly lists of strategy strings, one function per schedule: `getCasc2025Schedule`, `getCascSat2025Schedule`, `getCasc2024Schedule`, `getSmtcomp2018Schedule`, the large-theory schedules of 2017, the induction schedules, and `snake_tptp_uns`/`snake_tptp_sat`. The CADE ATP System Competition ([CASC](glossary.md#acr-CASC)) functions branch on the problem's property: for a higher-order problem the 2025 schedule prints "Detected a higher-order problem, will run a greedy Higher-Order Logic ([HOL](glossary.md#acr-HOL)) sequence" and runs a dedicated list. The lists are produced offline by evaluating many strategies on benchmark sets and selecting a covering sequence; the `spider` mode exists to support those runs. In Satisfiability Modulo Theories Competition ([SMT-COMP](glossary.md#acr-SMTCOMP)) mode, `prepareScheduleAndPerform` also appends copies of the schedule with extra options (shuffling, split queues, arithmetic simplification rules, induction for datatypes).

**Takeaway**

To replay a failed portfolio run, copy the printed strategy line and pass it to [`--decode`](29-option-reference.md#opt-decode) together with the same [`--random_seed`](29-option-reference.md#opt-random_seed). With Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) also save and load the trace, and remember that on a machine without performance counters the instruction limit is translated to time.

[Previous](24-proofs.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](26-testing.md) · [Edit source](../chapters/implementation/25-portfolio.tex)
