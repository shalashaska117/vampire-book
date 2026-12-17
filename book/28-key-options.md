[Previous](27-capabilities.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](29-option-reference.md)

<a name="ch-key-options"></a>
# 28. Choose options by task

This build exposes 288 options. Start with the decision that affects the problem, then check the default and accepted values in [Chapter 29](29-option-reference.md#ch-option-reference).

<a name="sec-op-how"></a>
## 28.1 How options are set

### 28.1.1 Syntax

Every option has a long name and usually a short one: [`--saturation_algorithm discount`](29-option-reference.md#opt-saturation_algorithm) and [`-sa discount`](29-option-reference.md#opt-saturation_algorithm) are the same. The value always follows as a separate word. Boolean options take `on` or `off`. Options can also be set in a Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) file with `vampire(option, name, value).`

### 28.1.2 Finding an option

`vampire --show_options on` lists every option by group; [`--show_experimental_options on`](29-option-reference.md#opt-show_experimental_options) adds the 31 experimental options. `vampire --explain_option sa` prints one option:

```text
--saturation_algorithm (-sa)
	Select the saturation algorithm:
	 - discount:
	 - otter:
	 - limited resource:
	 - fmb : finite model building for satisfiable problems.
	 - z3 : pass the preprocessed problem to z3, will terminate if the resulting
	problem is not ground.
	default: lrs
	values: discount,fmb,lrs,otter,z3
```

### 28.1.3 Automatic values

Some options default to `auto` and are resolved once the problem is known (`Options::resolveAwayAutoValues`):

- [`--question_answering auto`](29-option-reference.md#opt-question_answering) becomes `plain` if the input has a `question` and the algorithm is not Finite Model Building ([FMB](glossary.md#acr-FMB)), `off` otherwise. It is resolved before preprocessing.
- [`--term_ordering auto_kbo`](29-option-reference.md#opt-term_ordering) becomes `kbo`, or, when Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) is on and the problem has arithmetic, `qkbo`, the Knuth--Bendix ordering variant for linear arithmetic ([QKBO](glossary.md#acr-QKBO)), or `lakbo` for mixed integer-real problems.
- [`--unification_with_abstraction auto`](29-option-reference.md#opt-unification_with_abstraction) becomes `alasca_main_floor` when [ALASCA](glossary.md#acr-ALASCA) is on with arithmetic, `hol` with fixed-point iteration for higher-order problems, `off` otherwise.

### 28.1.4 Constraints between options

Options declare constraints: a value may only make sense with another option or with a kind of problem. [`--bad_option`](29-option-reference.md#opt-bad_option) decides what a violation does: `soft` (default) prints a warning and continues, `hard` stops with a user error, `off` is silent. [`--forced_options`](29-option-reference.md#opt-forced_options) (`opt1=val1:opt2=val2`) overrides values everywhere, including inside portfolio strategies; [`--forbidden_options`](29-option-reference.md#opt-forbidden_options) makes Vampire refuse such values, or skip such strategies in a portfolio.

<a name="sec-op-encode"></a>
### 28.1.5 Encoded strategies

A strategy is written compactly as one string, which is how schedules store their strategies. [`--encode on`](29-option-reference.md#opt-encode) prints the string of the current options; [`--decode`](29-option-reference.md#opt-decode) replays one.

```text
$ vampire --encode on -sa discount -awr 1:4 -t 10 -p off rule.p
dis+10_4_100
```

The format (`Options::generateEncodedOptions`) is

```math
\underbrace{\texttt{dis}}_{\text{algorithm}}\;
\underbrace{\texttt{+10}}_{\text{selection}}\texttt{\_}
\underbrace{\texttt{4}}_{\text{age:weight}}\texttt{\_}
\underbrace{\texttt{opt=val:\dots}}_{\text{non-default options}}\texttt{\_}
\underbrace{\texttt{100}}_{\text{time, deciseconds}}
```

The algorithm is `lrs`, `dis`, `ott` or `fmb`. The selection carries its sign. The age part of the ratio is left out when it is 1, so `4` means `1:4` and `32` means `1:32`. Options use their short names. The middle part is absent when every other option has its default, as here. `vampire --decode dis+10_4_100 rule.p` runs exactly this strategy. An empty [`--decode`](29-option-reference.md#opt-decode) argument is rejected as a user error.

<a name="sec-op-io"></a>
## 28.2 Input and output

Reference: [Input options](29-option-reference.md#sec-op-ref-input), [Output options](29-option-reference.md#sec-op-ref-output).

### 28.2.1 Input

[`--input_syntax`](29-option-reference.md#opt-input_syntax) (`auto`) chooses the parser, [`--include`](29-option-reference.md#opt-include) adds a directory for Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) includes ([Section 27.2.1](27-capabilities.md#sec-op-tptp)). [`--distinct_group_expansion_limit`](29-option-reference.md#opt-distinct_group_expansion_limit) (140) expands a `$distinct` group of at most that many constants into pairwise disequalities; larger groups are handled natively. [`--guess_the_goal`](29-option-reference.md#opt-guess_the_goal) marks some input as the goal when there is none, which helps goal-directed heuristics on Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) problems.

### 28.2.2 What is printed

[`--output_mode`](29-option-reference.md#opt-output_mode) (`szs`) chooses the frame: `szs` prints status lines of the Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)), `vampire` the same without the [SZS](glossary.md#acr-SZS) prefixes, `smtcomp` only `sat`/`unsat`/`unknown`, `ucore` an unsat core, `spider` a status line for the developers' test system.

[`--proof`](29-option-reference.md#opt-proof) (`on`) chooses the proof format:

- `on`: Vampire's native format, one numbered line per step ([Section 27.4.1](27-capabilities.md#sec-op-task-prove)).
- `tptp`: Thousands of Solutions from Theorem Provers ([TSTP](glossary.md#acr-TSTP)) format, `fof(f5,plain,(...),inference(rule,[status],[parents]))`, readable by [TPTP](glossary.md#acr-TPTP) proof checkers. It uses the [TPTP](glossary.md#acr-TPTP) language of the input (`fof` for untyped problems, `tff` or `thf` otherwise).
- `proofcheck`: every inference as a separate small [TPTP](glossary.md#acr-TPTP) problem for an external prover to check.
- `smtcheck`, `smt2_proofcheck`: ground [SMT-LIB](glossary.md#acr-SMTLIB) scripts for checking with an Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) solver.
- `property`: statistics about the proof, for developers.
- `off`: no proof.

A known problem: native Boolean satisfiability ([SAT](glossary.md#acr-SAT)) derivation lines can leak into the `smtcheck` and `property` outputs.

[`--proof_extra`](29-option-reference.md#opt-proof_extra) (`off`, `free`, `full`) adds detail to proof steps, such as the substitution used. [`--print_clausifier_premises`](29-option-reference.md#opt-print_clausifier_premises) shows how each clause was derived from the input. [`--print_proofs_to_file`](29-option-reference.md#opt-print_proofs_to_file) writes the proof to a file (portfolio mode only). [`--statistics`](29-option-reference.md#opt-statistics) (`brief`, `full`, `none`) controls the block at the end. For finite models, [`--replace_domain_elements`](29-option-reference.md#opt-replace_domain_elements) prints input constants instead of domain elements where possible.

<a name="sec-op-modes"></a>
## 28.3 Modes and portfolio

Reference: [Global options](29-option-reference.md#sec-op-ref-global), [Portfolio options](29-option-reference.md#sec-op-ref-portfolio).

[`--mode`](29-option-reference.md#opt-mode) decides what Vampire does with the problem.

| **Value** | **What it does** |
| --- | --- |
| `vampire` (default) | One strategy, set by the other options. The mode for experiments and debugging. |
| `portfolio` | Runs the schedule named by [`--schedule`](29-option-reference.md#opt-schedule), one strategy after another, in child processes. |
| `casc` | `portfolio` with the CADE ATP System Competition ([CASC](glossary.md#acr-CASC)) presets: schedule `casc` (or `casc_sat` with [`--intent sat`](29-option-reference.md#opt-intent)), Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) output, Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) proofs, missing options ignored with a warning. |
| `smtcomp` | `portfolio` with Satisfiability Modulo Theories Competition ([SMT-COMP](glossary.md#acr-SMTCOMP)) presets: schedule `smtcomp`, all cores, output `sat`/`unsat`/`unknown`, no proof, normalised input. |
| `clausify`, `tclausify` | Print the clauses ([Section 27.4.8](27-capabilities.md#sec-op-task-transform)). |
| `preprocess`, `preprocess2`, `tpreprocess` | Print the preprocessed problem. |
| `output`, `profile` | Print the parsed problem, or its category. |
| `model_check` | Check a finite model given in the input. |
| `spider` | Run for the developers' test infrastructure with a machine-readable result. |
| `consequence_elimination` | Unmaintained: remove axioms that follow from others. |

[`--schedule`](29-option-reference.md#opt-schedule) (`casc`) chooses the schedule: `casc` and `casc_sat` (the latest competition versions, with `casc_2024`, `casc_2025` and the `_sat` variants kept), `smtcomp`, `snake_tptp_uns` and `snake_tptp_sat`, the induction schedules (`induction`, `struct_induction`, `struct_induction_tip` for Tons of Inductive Problems ([TIP](glossary.md#acr-TIP)), `integer_induction`, `intind_oeis` for On-Line Encyclopedia of Integer Sequences ([OEIS](glossary.md#acr-OEIS))), the old Large Theory Batch ([LTB](glossary.md#acr-LTB)) schedules, and `file`, which reads one encoded strategy per line from [`--schedule_file`](29-option-reference.md#opt-schedule_file).

[`--cores`](29-option-reference.md#opt-cores) (1) sets how many strategies run in parallel; 0 means all cores. [`--slowness`](29-option-reference.md#opt-slowness) (1) multiplies every slice. When the schedule is exhausted before the time limit, it restarts with doubled limits; [`--shuffle_on_schedule_repeats`](29-option-reference.md#opt-shuffle_on_schedule_repeats) (on) then also shuffles the input so the repeats differ. [`--randomize_seed_for_portfolio_workers`](29-option-reference.md#opt-randomize_seed_for_portfolio_workers) (on) gives each child its own random seed.

[`--intent`](29-option-reference.md#opt-intent) (`unsat`, `sat`) only matters in `casc` mode, where `sat` selects the satisfiability schedule.

<a name="sec-op-limits-opts"></a>
## 28.4 Limits

Reference: [Global options](29-option-reference.md#sec-op-ref-global), [LRS Specific options](29-option-reference.md#sec-op-ref-lrs-specific).

**Takeaway (the unit of the time limit)**

[`--time_limit`](29-option-reference.md#opt-time_limit) ([`-t`](29-option-reference.md#opt-time_limit)) reads a number with an optional suffix: `d` deciseconds, `s` seconds, `m` minutes, `h` hours, `D` days; no suffix means seconds. The default `600d` is therefore 60 seconds, not 600 days. 0 means no limit.

[`--instruction_limit`](29-option-reference.md#opt-instruction_limit) ([`-i`](29-option-reference.md#opt-instruction_limit), in millions, 0 = none) bounds the work done instead of the wall clock, which makes runs reproducible across machines. It needs Linux performance counters. [`--memory_limit`](29-option-reference.md#opt-memory_limit) ([`-m`](29-option-reference.md#opt-memory_limit), megabytes) defaults to 131072 in Release builds. [`--activation_limit`](29-option-reference.md#opt-activation_limit) ([`-al`](29-option-reference.md#opt-activation_limit)) stops after that many given clauses: it is the most reproducible bound, and the right one for differential testing on a machine without performance counters. [`--parsing_does_not_count`](29-option-reference.md#opt-parsing_does_not_count) extends the instruction limit by the instructions spent parsing.

<a name="sec-op-prepro"></a>
## 28.5 Preprocessing and clausification

Reference: [Preprocessing options](29-option-reference.md#sec-op-ref-preprocessing). Theory: [Chapter 4](04-normal.md#ch-normal); implementation: [Chapter 16](16-preprocessing.md#ch-preprocessing).

### 28.5.1 Clausification

[`--newcnf`](29-option-reference.md#opt-newcnf) (off) selects the clausifier. Off is the classical pipeline: Extended Negation Normal Form ([ENNF](glossary.md#acr-ENNF)), naming, Skolemisation, distribution. On is NewCNF, which clausifies in one pass and handles first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) constructs natively. The old clausifier serves as a differential oracle for [`--newcnf`](29-option-reference.md#opt-newcnf) on problems with Boolean `let`.

[`--naming`](29-option-reference.md#opt-naming) ([`-nm`](29-option-reference.md#opt-naming), 8) controls definitional clausification: a subformula is replaced by a fresh predicate when clausifying it directly would produce more than this many clauses. 0 turns naming off, which can blow up the clause set exponentially. [`--inline_let`](29-option-reference.md#opt-inline_let) (on) expands `$let` bindings before clausification.

### 28.5.2 Simplifying the clause set

- [`--unused_predicate_definition_removal`](29-option-reference.md#opt-unused_predicate_definition_removal) (on): removes a definition $`p(\bar x) \Leftrightarrow F`$ whose predicate is used only once or with one polarity; pure predicates disappear.
- [`--function_definition_elimination`](29-option-reference.md#opt-function_definition_elimination) ([`-fde`](29-option-reference.md#opt-function_definition_elimination), `all`): unit clauses $`f(\bar x) = t`$ that define $`f`$ are used to remove $`f`$ everywhere. `unused` removes only unused definitions.
- [`--predicate_elimination`](29-option-reference.md#opt-predicate_elimination) ([`-pel`](29-option-reference.md#opt-predicate_elimination), off): resolves away predicates that occur at most once per clause (Khasidashvili and Korovin), if the clause count stays below [`--predicate_elimination_total_limit`](29-option-reference.md#opt-predicate_elimination_total_limit).
- [`--blocked_clause_elimination`](29-option-reference.md#opt-blocked_clause_elimination) ([`-bce`](29-option-reference.md#opt-blocked_clause_elimination), off): removes blocked clauses, which is called Blocked Clause Elimination ([BCE](glossary.md#acr-BCE)); this preserves satisfiability, not equivalence.
- [`--equality_resolution_with_deletion`](29-option-reference.md#opt-equality_resolution_with_deletion) (on): removes literals $`x \neq t`$ by substituting $`t`$ for $`x`$.
- [`--general_splitting`](29-option-reference.md#opt-general_splitting) ([`-gsp`](29-option-reference.md#opt-general_splitting), off): splits a clause $`C[\bar x] \lor D[\bar y]`$ into two clauses linked by a fresh predicate over the shared variables, to reduce the number of variables per clause.
- [`--equality_proxy`](29-option-reference.md#opt-equality_proxy) ([`-ep`](29-option-reference.md#opt-equality_proxy), off): replaces equality by a fresh predicate $`E`$ with the chosen axioms (`R` reflexivity, `S` symmetry, `T` transitivity, `C` congruence). Without all of them the transformation is incomplete.
- [`--inequality_splitting`](29-option-reference.md#opt-inequality_splitting) ([`-ins`](29-option-reference.md#opt-inequality_splitting), 0): replaces large ground disequalities by fresh predicates.
- [`--theory_flattening`](29-option-reference.md#opt-theory_flattening) (off): separates theory and non-theory parts of clauses.
- [`--twee_goal_transformation`](29-option-reference.md#opt-twee_goal_transformation) (experimental): adds definitions for ground subterms of the goal, a goal-directed idea from the Twee prover.

### 28.5.3 Goal direction and noise

[`--sos`](29-option-reference.md#opt-sos) (off, `on`, `theory`, `type_classes`) is the set-of-support strategy: the selected clauses (by default the axioms) are put among active clauses without inferences between them, so every inference involves the goal side. It is incomplete. [`--normalize`](29-option-reference.md#opt-normalize), [`--shuffle_input`](29-option-reference.md#opt-shuffle_input), [`--random_polarities`](29-option-reference.md#opt-random_polarities) and [`--randomized_preprocessing`](29-option-reference.md#opt-randomized_preprocessing) reorder or perturb the input; portfolios use them to make repeated strategies behave differently, and `smtcomp` mode normalises so that results do not depend on input order.

<a name="sec-op-sine"></a>
## 28.6 SInE axiom selection

Reference: [Preprocessing options](29-option-reference.md#sec-op-ref-preprocessing). SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) is the standard answer to large theories, where thousands of axioms are irrelevant to the goal.

**Definition (SInE trigger relation)**

A symbol $`s`$ triggers an axiom $`A`$ if $`s`$ occurs in $`A`$ and $`s`$ is among the least general symbols of $`A`$, where the generality of a symbol is the number of axioms it occurs in. Starting from the goal's symbols, [SInE](glossary.md#acr-SInE) selects every axiom triggered by a selected symbol, adds that axiom's symbols, and repeats.

[`--sine_selection`](29-option-reference.md#opt-sine_selection) ([`-ss`](29-option-reference.md#opt-sine_selection), off) turns it on. [`--sine_tolerance`](29-option-reference.md#opt-sine_tolerance) ([`-st`](29-option-reference.md#opt-sine_tolerance), 1) relaxes "least general": a symbol triggers an axiom if its generality is at most $`t`$ times that of the least general symbol in the axiom; higher values select more axioms. [`--sine_depth`](29-option-reference.md#opt-sine_depth) ([`-sd`](29-option-reference.md#opt-sine_depth), 0 = unlimited) bounds the number of iterations. [`--sine_generality_threshold`](29-option-reference.md#opt-sine_generality_threshold) ([`-sgt`](29-option-reference.md#opt-sine_generality_threshold)) makes rare symbols always trigger. [`--sine_affinity_threshold`](29-option-reference.md#opt-sine_affinity_threshold) ([`-ssat`](29-option-reference.md#opt-sine_affinity_threshold)) sets what counts as the goal side.

Dropping axioms keeps proofs sound but can lose the one axiom a proof needs, so [SInE](glossary.md#acr-SInE) is a heuristic. Its levels can also be used without dropping anything: [`--sine_to_age`](29-option-reference.md#opt-sine_to_age) makes distant axioms enter the search later, [`--sine_level_split_queue`](29-option-reference.md#opt-sine_level_split_queue) gives them a separate selection queue, [`--sine_to_pred_levels`](29-option-reference.md#opt-sine_to_pred_levels) turns levels into a predicate ordering.

<a name="sec-op-sa"></a>
## 28.7 Saturation algorithm

Reference: [Saturation options](29-option-reference.md#sec-op-ref-saturation), [LRS Specific options](29-option-reference.md#sec-op-ref-lrs-specific). Theory: [Chapter 7](07-superposition.md#ch-superposition); implementation: [Chapter 17](17-saturation-impl.md#ch-saturation-impl).

[`--saturation_algorithm`](29-option-reference.md#opt-saturation_algorithm) ([`-sa`](29-option-reference.md#opt-saturation_algorithm)) selects the main loop:

- `lrs` (default): the Limited Resource Strategy ([LRS](glossary.md#acr-LRS)). Like Otter, but it estimates how many clauses it can still process before the limit and deletes passive clauses that are too heavy or too young to be reached. This makes it strong under a time limit and incomplete.
- `otter`: active and passive clauses both take part in simplification.
- `discount`: only active clauses simplify; passive clauses are simplified when selected. Cheaper per step.
- `fmb`: finite model building instead of saturation ([Section 28.17](28-key-options.md#sec-op-fmb)).
- `z3`: give a ground problem to Z3.

[LRS](glossary.md#acr-LRS) parameters: [`--lrs_first_time_check`](29-option-reference.md#opt-lrs_first_time_check) (5, percent of the time limit at which the first estimate is made), [`--lrs_estimate_correction_coef`](29-option-reference.md#opt-lrs_estimate_correction_coef) (1; below 1 is more aggressive), [`--lrs_weight_limit_only`](29-option-reference.md#opt-lrs_weight_limit_only), [`--lrs_retroactive_deletes`](29-option-reference.md#opt-lrs_retroactive_deletes), [`--lrs_preemptive_deletes`](29-option-reference.md#opt-lrs_preemptive_deletes). [`--simulated_time_limit`](29-option-reference.md#opt-simulated_time_limit) and [`--simulated_instruction_limit`](29-option-reference.md#opt-simulated_instruction_limit) make [LRS](glossary.md#acr-LRS) plan for a limit other than the real one; portfolio strategies use this. [`--lrs_save_trace_file`](29-option-reference.md#opt-lrs_save_trace_file) and [`--lrs_load_trace_file`](29-option-reference.md#opt-lrs_load_trace_file) record and replay the [LRS](glossary.md#acr-LRS) decisions so a lucky run can be reproduced.

<a name="sec-op-cs"></a>
## 28.8 Clause selection

Reference: [Saturation options](29-option-reference.md#sec-op-ref-saturation). Theory and implementation: [Chapter 17](17-saturation-impl.md#ch-saturation-impl).

The given-clause loop must choose which passive clause to process next. The choice does not affect soundness or completeness, as long as every clause is eventually chosen (fairness), but it decides whether a proof is found in time.

[`--age_weight_ratio`](29-option-reference.md#opt-age_weight_ratio) ([`-awr`](29-option-reference.md#opt-age_weight_ratio), `1:1`) alternates two queues: by age (oldest first, which guarantees fairness) and by weight (smallest first, which finds short proofs). `1:4` takes one clause by age for every four by weight. Either side may be 0, not both.

[`--nongoal_weight_coefficient`](29-option-reference.md#opt-nongoal_weight_coefficient) ([`-nwc`](29-option-reference.md#opt-nongoal_weight_coefficient), 10) multiplies the weight of clauses that do not descend from the goal, making goal-related clauses preferred. [`--nongoal_weight_affinity_threshold`](29-option-reference.md#opt-nongoal_weight_affinity_threshold) decides what counts as goal.

Split queues refine this. Each one divides the passive clauses by a feature and picks from the parts by weighted round robin; the companion options ending in `_cutoffs` and `_ratios` define the parts.

- [`--theory_split_queue`](29-option-reference.md#opt-theory_split_queue): by the share of theory reasoning in the clause's derivation.
- [`--avatar_split_queue`](29-option-reference.md#opt-avatar_split_queue): by the size of the clause's Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) split set.
- [`--positive_literal_split_queue`](29-option-reference.md#opt-positive_literal_split_queue): by the number of positive literals.
- [`--sine_level_split_queue`](29-option-reference.md#opt-sine_level_split_queue): by the SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) level of the clause.
- [`--ho_split_queue`](29-option-reference.md#opt-ho_split_queue): by the amount of higher-order features.

Smaller knobs: [`--increased_numeral_weight`](29-option-reference.md#opt-increased_numeral_weight) weighs large numerals more; [`--nonliterals_in_clause_weight`](29-option-reference.md#opt-nonliterals_in_clause_weight) adds the split history to the weight; [`--random_awr`](29-option-reference.md#opt-random_awr) picks the queue at random in the given ratio; [`--manual_cs`](29-option-reference.md#opt-manual_cs) lets a person choose the given clauses by hand.

<a name="sec-op-ls"></a>
## 28.9 Literal selection

Reference: [Saturation options](29-option-reference.md#sec-op-ref-saturation). Theory: [Chapter 5](05-resolution.md#ch-resolution), [Chapter 7](07-superposition.md#ch-superposition).

**Definition (selection function)**

A **selection function** marks some negative literals of a clause as selected. Inferences are then only done on selected literals, or on maximal literals if none is selected. Completeness is preserved when the selected literals are negative or maximal.

[`--selection`](29-option-reference.md#opt-selection) ([`-s`](29-option-reference.md#opt-selection), 10) chooses the function by number:

| **Value** | **Rule (applied in order until one literal is left)** |
| --- | --- |
| 0 | Total: select every literal. |
| 1 | Maximal: all maximal literals. |
| 2 | Coloured first, maximal size, then lexicographic. |
| 3 | Coloured first, no positive equality, fewest top-level variables, fewest distinct variables, then lexicographic. |
| 4 | Coloured first, no positive equality, fewest top-level variables, fewest variables, maximal size, then lexicographic. |
| 10 | Coloured first, negative equality, maximal size, negative, then lexicographic (default). |
| 11 | Lookahead: select the literal with the fewest inference partners in the current active set. |
| 666 | Random. |
| 1002, 1003, 1004, 1010, 1011, 1666 | Incomplete versions of 2, 3, 4, 10, 11, 666: they may select a literal that is not maximal. |

A negative value reverses polarity for non-equality literals: negative literals are treated as positive and vice versa. Values 2, 3, 4, 10 and 11 are complete because they choose among maximal literals. The incomplete ones are often stronger in practice; portfolios use them a lot (the strategy `lrs+1011_32_...` above uses 1011). [`--lookahaed_delay`](29-option-reference.md#opt-lookahaed_delay) (spelled this way) postpones lookahead selection for a number of selections.

<a name="sec-op-order"></a>
## 28.10 Term ordering and precedence

Reference: [Saturation options](29-option-reference.md#sec-op-ref-saturation). Theory: [Chapter 6](06-equality.md#ch-equality).

[`--term_ordering`](29-option-reference.md#opt-term_ordering) ([`-to`](29-option-reference.md#opt-term_ordering), `auto_kbo`) chooses the simplification ordering that orients equations and decides which literals are maximal. `kbo` is the Knuth--Bendix Ordering ([KBO](glossary.md#acr-KBO)), `lpo` the Lexicographic Path Ordering ([LPO](glossary.md#acr-LPO)), `qkbo` and `lakbo` serve Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) arithmetic, and `auto_kbo` is resolved as in [Section 28.1](28-key-options.md#sec-op-how). The option text says [ALASCA](glossary.md#acr-ALASCA) is "on by default"; in this build [`--abstracting_linear_arithmetic_superposition_calculus`](29-option-reference.md#opt-abstracting_linear_arithmetic_superposition_calculus) defaults to off, so `auto_kbo` gives plain `kbo` unless [ALASCA](glossary.md#acr-ALASCA) is switched on.

[`--symbol_precedence`](29-option-reference.md#opt-symbol_precedence) ([`-sp`](29-option-reference.md#opt-symbol_precedence), `frequency`) builds the symbol precedence that both orderings use: `frequency` makes rare symbols large; `arity`, `reverse_arity`, `occurrence`, `reverse_occurrence` (puts Skolem functions and names at the bottom), `unary_first`, `const_max`, `const_min` and their variants follow other rules, several taken from the E prover. [`--introduced_symbol_precedence`](29-option-reference.md#opt-introduced_symbol_precedence) puts symbols introduced during the search at the top (default) or bottom.

[KBO](glossary.md#acr-KBO) also needs symbol weights: [`--kbo_weight_scheme`](29-option-reference.md#opt-kbo_weight_scheme) (experimental, `const`) or a file given with [`--function_weights`](29-option-reference.md#opt-function_weights). [`--function_precedence`](29-option-reference.md#opt-function_precedence), [`--predicate_precedence`](29-option-reference.md#opt-predicate_precedence) and [`--type_con_precedence`](29-option-reference.md#opt-type_con_precedence) read a precedence from a file. [`--literal_comparison_mode`](29-option-reference.md#opt-literal_comparison_mode) (`standard`) decides how literals with different predicates compare; `reverse` makes the calculus incomplete. [`--literal_maximality_aftercheck`](29-option-reference.md#opt-literal_maximality_aftercheck) re-checks maximality after unification. [`--show_ordering`](29-option-reference.md#opt-show_ordering) prints the precedence and weights in use.

<a name="sec-op-infer"></a>
## 28.11 Generating inference rules

Reference: [Inferences options](29-option-reference.md#sec-op-ref-inferences). Theory: [Chapter 5](05-resolution.md#ch-resolution), [Chapter 7](07-superposition.md#ch-superposition); implementation: [Chapter 18](18-inferences.md#ch-inferences).

- [`--superposition`](29-option-reference.md#opt-superposition) ([`-sup`](29-option-reference.md#opt-superposition), on) and [`--binary_resolution`](29-option-reference.md#opt-binary_resolution) ([`-br`](29-option-reference.md#opt-binary_resolution), on): the core rules. Turning either off makes the calculus incomplete for the problems that need it.
- [`--superposition_from_variables`](29-option-reference.md#opt-superposition_from_variables) ([`-sfv`](29-option-reference.md#opt-superposition_from_variables), on): allows superposition from an equation whose larger side is a variable; needed for completeness.
- [`--simultaneous_superposition`](29-option-reference.md#opt-simultaneous_superposition) ([`-sims`](29-option-reference.md#opt-simultaneous_superposition), on): rewrites every occurrence of the term in the target clause, not only the one in the target literal.
- [`--unit_resulting_resolution`](29-option-reference.md#opt-unit_resulting_resolution) ([`-urr`](29-option-reference.md#opt-unit_resulting_resolution), off): Unit-Resulting Resolution ([URR](glossary.md#acr-URR)); `ec_only` only derives empty clauses, `on` and `full` derive units too.
- [`--extensionality_resolution`](29-option-reference.md#opt-extensionality_resolution) ([`-er`](29-option-reference.md#opt-extensionality_resolution), off): a rule for extensionality axioms such as set or array extensionality, which otherwise generate many useless inferences. `filter` recognises them by shape, `known` only the standard ones.
- [`--fool_paramodulation`](29-option-reference.md#opt-fool_paramodulation) ([`-foolp`](29-option-reference.md#opt-fool_paramodulation), off): replaces a Boolean subterm $`s`$ by `$true` and adds $`s = \texttt{\$false}`$, for first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) reasoning.
- [`--function_definition_introduction`](29-option-reference.md#opt-function_definition_introduction) ([`-fdi`](29-option-reference.md#opt-function_definition_introduction), 0): introduces names for frequent compound terms during the search.

<a name="sec-op-simp"></a>
## 28.12 Simplification and redundancy

Reference: [Inferences options](29-option-reference.md#sec-op-ref-inferences). Theory: [Chapter 8](08-simplification.md#ch-simplification).

**Takeaway (forward and backward)**

*Forward* simplification simplifies a new clause using the clauses already kept. *Backward* simplification simplifies the kept clauses using the new one. Forward is cheap and always worth it; backward is expensive and its defaults are more conservative.

- [`--forward_demodulation`](29-option-reference.md#opt-forward_demodulation) ([`-fd`](29-option-reference.md#opt-forward_demodulation), `all`) and [`--backward_demodulation`](29-option-reference.md#opt-backward_demodulation) ([`-bd`](29-option-reference.md#opt-backward_demodulation), `off`): rewriting by unit equalities oriented by the ordering. `preordered` uses only equations already oriented ($`s \succ t`$) without checking instances.
- [`--demodulation_redundancy_check`](29-option-reference.md#opt-demodulation_redundancy_check) ([`-drc`](29-option-reference.md#opt-demodulation_redundancy_check), `encompass`): some demodulations make the result non-redundant and break completeness; `ordering` checks and skips them, `encompass` uses encompassment demodulation (Duarte and Korovin, International Joint Conference on Automated Reasoning ([IJCAR](glossary.md#acr-IJCAR)) 2022), `off` skips the check and is incomplete.
- [`--forward_demodulation_term_ordering_diagrams`](29-option-reference.md#opt-forward_demodulation_term_ordering_diagrams) ([`-fdtod`](29-option-reference.md#opt-forward_demodulation_term_ordering_diagrams), on): precompiles the ordering checks of each rewrite rule into a Term Ordering Diagram ([TOD](glossary.md#acr-TOD)).
- [`--forward_subsumption`](29-option-reference.md#opt-forward_subsumption) ([`-fs`](29-option-reference.md#opt-forward_subsumption), on), [`--forward_subsumption_resolution`](29-option-reference.md#opt-forward_subsumption_resolution) ([`-fsr`](29-option-reference.md#opt-forward_subsumption_resolution), on), [`--backward_subsumption`](29-option-reference.md#opt-backward_subsumption) ([`-bs`](29-option-reference.md#opt-backward_subsumption), off), [`--backward_subsumption_resolution`](29-option-reference.md#opt-backward_subsumption_resolution) ([`-bsr`](29-option-reference.md#opt-backward_subsumption_resolution), off): subsumption deletes a clause that an existing one generalises; subsumption resolution deletes one literal.
- [`--forward_subsumption_demodulation`](29-option-reference.md#opt-forward_subsumption_demodulation) and [`--backward_subsumption_demodulation`](29-option-reference.md#opt-backward_subsumption_demodulation) (off): demodulation with a non-unit equation whose other literals are subsumed by the target clause.
- [`--condensation`](29-option-reference.md#opt-condensation) ([`-cond`](29-option-reference.md#opt-condensation), off): replaces a clause by a smaller instance of itself that subsumes it.
- [`--global_subsumption`](29-option-reference.md#opt-global_subsumption) ([`-gs`](29-option-reference.md#opt-global_subsumption), off): keeps a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver over ground instances of the generated clauses and removes literals whose deletion the ground abstraction justifies.
- [`--inner_rewriting`](29-option-reference.md#opt-inner_rewriting) ([`-irw`](29-option-reference.md#opt-inner_rewriting)), [`--subsumption_equality_resolution`](29-option-reference.md#opt-subsumption_equality_resolution) ([`-ser`](29-option-reference.md#opt-subsumption_equality_resolution)), [`--equational_tautology_removal`](29-option-reference.md#opt-equational_tautology_removal) ([`-etr`](29-option-reference.md#opt-equational_tautology_removal), by congruence closure), [`--forward_ground_joinability`](29-option-reference.md#opt-forward_ground_joinability) ([`-fgj`](29-option-reference.md#opt-forward_ground_joinability)), [`--forward_literal_rewriting`](29-option-reference.md#opt-forward_literal_rewriting) ([`-flr`](29-option-reference.md#opt-forward_literal_rewriting), incomplete): further simplifications, all off.
- [`--partial_redundancy_check`](29-option-reference.md#opt-partial_redundancy_check) ([`-prc`](29-option-reference.md#opt-partial_redundancy_check), off) and its three variants skip generating inferences on clause instances already simplified.

<a name="sec-op-avatar"></a>
## 28.13 AVATAR

Reference: [AVATAR options](29-option-reference.md#sec-op-ref-avatar), [SAT Solving options](29-option-reference.md#sec-op-ref-sat-solving). Implementation: [Chapter 20](20-avatar.md#ch-avatar).

Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) splits clauses into variable-disjoint components and lets a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver choose which components hold. [`--avatar`](29-option-reference.md#opt-avatar) ([`-av`](29-option-reference.md#opt-avatar), on) turns it on. The options that matter:

- [`--sat_solver`](29-option-reference.md#opt-sat_solver) ([`-sas`](29-option-reference.md#opt-sat_solver), `minisat`): the [SAT](glossary.md#acr-SAT) solver, `minisat`, `cadical` or `z3`. With `z3` the solver understands theories, so [AVATAR](glossary.md#acr-AVATAR) can reason modulo arithmetic; [`--sat_fallback_for_smt`](29-option-reference.md#opt-sat_fallback_for_smt) keeps a [SAT](glossary.md#acr-SAT) solver as backup when Z3 answers unknown.
- [`--avatar_congruence_closure`](29-option-reference.md#opt-avatar_congruence_closure) ([`-acc`](29-option-reference.md#opt-avatar_congruence_closure), off): adds a congruence closure decision procedure so the [SAT](glossary.md#acr-SAT) model also respects equality between ground components.
- [`--avatar_minimize_model`](29-option-reference.md#opt-avatar_minimize_model) ([`-amm`](29-option-reference.md#opt-avatar_minimize_model), on): turns component assignments that do not matter into don't-cares, so fewer components are asserted.
- [`--avatar_nonsplittable_components`](29-option-reference.md#opt-avatar_nonsplittable_components) ([`-anc`](29-option-reference.md#opt-avatar_nonsplittable_components), `known`): learns [SAT](glossary.md#acr-SAT) clauses also from clauses that cannot be split.
- [`--avatar_add_complementary`](29-option-reference.md#opt-avatar_add_complementary) ([`-aac`](29-option-reference.md#opt-avatar_add_complementary), `ground`): adds the complement of ground components.
- [`--avatar_delete_deactivated`](29-option-reference.md#opt-avatar_delete_deactivated) ([`-add`](29-option-reference.md#opt-avatar_delete_deactivated), `large`): deletes clauses of deactivated components instead of freezing them.
- [`--avatar_literal_polarity_advice`](29-option-reference.md#opt-avatar_literal_polarity_advice) ([`-alpa`](29-option-reference.md#opt-avatar_literal_polarity_advice)): forces the [SAT](glossary.md#acr-SAT) solver's initial polarity for component variables.
- [`--avatar_turn_off_time_frac`](29-option-reference.md#opt-avatar_turn_off_time_frac) ([`-atotf`](29-option-reference.md#opt-avatar_turn_off_time_frac), 1): stops splitting after this fraction of the time.
- [`--split_at_activation`](29-option-reference.md#opt-split_at_activation) ([`-sac`](29-option-reference.md#opt-split_at_activation), off): splits when a clause is activated rather than when it is processed.
- [`--cleave_nonsplittables`](29-option-reference.md#opt-cleave_nonsplittables) ([`-cn`](29-option-reference.md#opt-cleave_nonsplittables), off): tries single-literal strengthenings, which can produce finite saturations.

<a name="sec-op-theory"></a>
## 28.14 Theory reasoning

Reference: [Theories options](29-option-reference.md#sec-op-ref-theories). Theory: [Chapter 9](09-extensions.md#ch-extensions); implementation: [Chapter 21](21-theories.md#ch-theories).

### 28.14.1 Axioms and evaluation

[`--theory_axioms`](29-option-reference.md#opt-theory_axioms) ([`-tha`](29-option-reference.md#opt-theory_axioms), `on`) adds axioms for the interpreted symbols that occur, such as commutativity and associativity of $`+`$ and the order axioms seen in the `tha_...` steps of the proof in [Section 27.4.2](27-capabilities.md#sec-op-task-refute); `some` adds a cheaper subset. [`--evaluation`](29-option-reference.md#opt-evaluation) ([`-ev`](29-option-reference.md#opt-evaluation), `simple`) evaluates ground interpreted terms; `cautious` and `force` normalise more. [`--normalize_inequalities`](29-option-reference.md#opt-normalize_inequalities), [`--push_unary_minus`](29-option-reference.md#opt-push_unary_minus), [`--use_ac_eval`](29-option-reference.md#opt-use_ac_eval), [`--cancellation`](29-option-reference.md#opt-cancellation), [`--arithmetic_subterm_generalizations`](29-option-reference.md#opt-arithmetic_subterm_generalizations) and [`--gaussian_variable_elimination`](29-option-reference.md#opt-gaussian_variable_elimination) are simplification rules from the paper "Making Theory Reasoning Simpler".

### 28.14.2 Unification with abstraction

Plain unification fails on $`p(1)`$ against $`p(a+2)`$. Unification With Abstraction ([UWA](glossary.md#acr-UWA)) ([`--unification_with_abstraction`](29-option-reference.md#opt-unification_with_abstraction), [`-uwa`](29-option-reference.md#opt-unification_with_abstraction)) instead succeeds and adds the constraint $`1 \neq a+2`$ to the conclusion, to be refuted by theory reasoning. The value says when to abstract: `interpreted_only`, `one_side_interpreted`, `one_side_constant`, `all`, `ground`, `func_ext`, the `alasca_*` variants and `hol`; `auto` is resolved per problem ([Section 28.1](28-key-options.md#sec-op-how)). [UWA](glossary.md#acr-UWA) breaks the completeness check ([Section 27.6](27-capabilities.md#sec-op-limits)).

### 28.14.3 Theory instantiation

[`--theory_instantiation`](29-option-reference.md#opt-theory_instantiation) ([`-thi`](29-option-reference.md#opt-theory_instantiation), off) finds, for a clause $`T[\bar x] \lor C[\bar x]`$ whose part $`T`$ is pure theory, values $`\bar t`$ that make $`T`$ false, using Z3, and derives $`C[\bar t]`$. Variants: `all`, `strong`, `neg_eq`, `overlap`, `full`, `new`. [`--instantiation`](29-option-reference.md#opt-instantiation) is an older heuristic instantiation that rarely pays off.

### 28.14.4 ALASCA

[`--abstracting_linear_arithmetic_superposition_calculus`](29-option-reference.md#opt-abstracting_linear_arithmetic_superposition_calculus) ([`-alasca`](29-option-reference.md#opt-abstracting_linear_arithmetic_superposition_calculus), off) switches from axioms to the Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) calculus for linear arithmetic with uninterpreted functions (paper "ALASCA: Reasoning in Quantified Linear Arithmetic", 2023). It brings its own orderings and unification modes. [`--virtual_integer_real_arithmetic_substitution`](29-option-reference.md#opt-virtual_integer_real_arithmetic_substitution) ([`-viras`](29-option-reference.md#opt-virtual_integer_real_arithmetic_substitution), on) enables Virtual Integer-Real Arithmetic Substitution ([VIRAS](glossary.md#acr-VIRAS)) quantifier elimination inside it, published at International Conference on Logic for Programming, Artificial Intelligence and Reasoning ([LPAR](glossary.md#acr-LPAR)) 2024.

### 28.14.5 Datatypes

[`--term_algebra_rules`](29-option-reference.md#opt-term_algebra_rules) ([`-tar`](29-option-reference.md#opt-term_algebra_rules), on) adds rules for constructor distinctness and injectivity. [`--term_algebra_acyclicity`](29-option-reference.md#opt-term_algebra_acyclicity) ([`-tac`](29-option-reference.md#opt-term_algebra_acyclicity), off) enforces that a term is never a proper subterm of itself: `axiom` adds a subterm relation, `rule` uses a dedicated rule, `light` a cheaper check; `off` is sound and incomplete. [`--term_algebra_exhaustiveness_axiom`](29-option-reference.md#opt-term_algebra_exhaustiveness_axiom) (on) says every value is built by a constructor.

<a name="sec-op-ind"></a>
## 28.15 Induction

Reference: [Induction options](29-option-reference.md#sec-op-ref-induction). Implementation: [Chapter 21](21-theories.md#ch-theories).

[`--induction`](29-option-reference.md#opt-induction) ([`-ind`](29-option-reference.md#opt-induction), `none`) turns on `struct` (datatypes), `int` (integers) or `both`. Induction is applied as an inference: when a suitable literal $`\neg L[t]`$ appears, Vampire adds the clauses of an induction axiom for $`L[x]`$ and resolves them with the literal (step 12 in [Section 27.4.5](27-capabilities.md#sec-op-task-induction)).

- Which literals: [`--induction_neg_only`](29-option-reference.md#opt-induction_neg_only) (on, negative literals only), [`--induction_unit_only`](29-option-reference.md#opt-induction_unit_only) (on, unit clauses only), [`--non_unit_induction`](29-option-reference.md#opt-non_unit_induction), [`--induction_goal_clauses_only`](29-option-reference.md#opt-induction_goal_clauses_only), [`--induction_ground_only`](29-option-reference.md#opt-induction_ground_only) (on).
- Which terms: [`--induction_on_complex_terms`](29-option-reference.md#opt-induction_on_complex_terms) (off: constants only), [`--induction_skolem_only`](29-option-reference.md#opt-induction_skolem_only), [`--induction_on_active_occurrences`](29-option-reference.md#opt-induction_on_active_occurrences).
- Which axiom: [`--structural_induction_kind`](29-option-reference.md#opt-structural_induction_kind) ([`-sik`](29-option-reference.md#opt-structural_induction_kind), `one`, also `two`, `three`, `recursion`, `all`) and [`--int_induction_kind`](29-option-reference.md#opt-int_induction_kind) ([`-iik`](29-option-reference.md#opt-int_induction_kind)); [`--int_induction_interval`](29-option-reference.md#opt-int_induction_interval) (finite and infinite intervals) and the three `int_induction_strictness_*` filters.
- Strength: [`--induction_gen`](29-option-reference.md#opt-induction_gen) (generalise over occurrences, bounded by [`--max_induction_gen_subset_size`](29-option-reference.md#opt-max_induction_gen_subset_size)), [`--induction_strengthen_hypothesis`](29-option-reference.md#opt-induction_strengthen_hypothesis), [`--induction_max_depth`](29-option-reference.md#opt-induction_max_depth) (0 = unlimited nesting of inductions).

[`--show_induction`](29-option-reference.md#opt-show_induction) prints every induction step. The portfolio has dedicated induction schedules ([Section 28.3](28-key-options.md#sec-op-modes)).

<a name="sec-op-hol"></a>
## 28.16 Higher-order logic

Reference: [Higher-order options](29-option-reference.md#sec-op-ref-higher-order). Implementation: [Chapter 22](22-hol.md#ch-hol).

- Expand a lambda definition with [`--hol_fo_definitions on`](29-option-reference.md#opt-hol_fo_definitions) ([Section 22.3.1](22-hol.md#sec-hol-expand)).
- Adjust clause weights with [`--hol_fo_weight`](29-option-reference.md#opt-hol_fo_weight). For type-class problems, compare [`--type_guard_selection`](29-option-reference.md#opt-type_guard_selection) and [`--sos type_classes`](29-option-reference.md#opt-sos) ([Section 22.5](22-hol.md#sec-hol-guards)).
- [`--cnf_on_the_fly`](29-option-reference.md#opt-cnf_on_the_fly) ([`-cnfonf`](29-option-reference.md#opt-cnf_on_the_fly), `eager`): higher-order formulas can hide Boolean structure inside terms; this decides whether it is clausified eagerly or lazily during the search (`lazy_gen`, `lazy_simp`, ...).
- [`--hol_unif_depth`](29-option-reference.md#opt-hol_unif_depth) ([`-hud`](29-option-reference.md#opt-hol_unif_depth), 2) and [`--hol_unif_max_weight`](29-option-reference.md#opt-hol_unif_max_weight) (1000): bounds on higher-order unification; what is left becomes constraints.
- [`--func_ext`](29-option-reference.md#opt-func_ext) ([`-fe`](29-option-reference.md#opt-func_ext), off, `axiom`, `abstraction`): how functional extensionality is handled; [`--pos_ext`](29-option-reference.md#opt-pos_ext) adds positive extensionality.
- [`--complex_bool_reasoning`](29-option-reference.md#opt-complex_bool_reasoning) ([`-cbe`](29-option-reference.md#opt-complex_bool_reasoning), on): primitive instantiation (guessing the shape of predicate variables, set by [`--prim_inst_set`](29-option-reference.md#opt-prim_inst_set)) and elimination of Leibniz equality.
- [`--choice_ax`](29-option-reference.md#opt-choice_ax), [`--choice_reasoning`](29-option-reference.md#opt-choice_reasoning): Hilbert's choice operator.
- [`--cases`](29-option-reference.md#opt-cases), [`--cases_simp`](29-option-reference.md#opt-cases_simp), [`--bool_eq_trick`](29-option-reference.md#opt-bool_eq_trick), [`--iff_xor_rewriter`](29-option-reference.md#opt-iff_xor_rewriter), [`--new_taut_del`](29-option-reference.md#opt-new_taut_del): Boolean handling.
- [`--injectivity`](29-option-reference.md#opt-injectivity), [`--heur_inst`](29-option-reference.md#opt-heur_inst): heuristics.
- [`--pretty_hol_printing`](29-option-reference.md#opt-pretty_hol_printing) (`pretty`): how terms are printed.

Higher-order inferences assume every literal is an equality, so [`--question_answering plain`](29-option-reference.md#opt-question_answering), whose answer literals are not equalities, is skipped with a warning on higher-order input.

<a name="sec-op-fmb"></a>
## 28.17 Finite model building

Reference: [Finite Model Building options](29-option-reference.md#sec-op-ref-finite-model-building). Theory: [Chapter 10](10-models.md#ch-models); implementation: [Chapter 23](23-fmb.md#ch-fmb).

[`--saturation_algorithm fmb`](29-option-reference.md#opt-saturation_algorithm) replaces saturation with Models And CounterExamples ([MACE](glossary.md#acr-MACE))-style model search: flatten the clauses, fix a domain size per sort, ground everything over the domain, and ask a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver ([`--sat_solver`](29-option-reference.md#opt-sat_solver)). Sizes grow from [`--fmb_start_size`](29-option-reference.md#opt-fmb_start_size) (1).

- [`--fmb_enumeration_strategy`](29-option-reference.md#opt-fmb_enumeration_strategy) ([`-fmbes`](29-option-reference.md#opt-fmb_enumeration_strategy), `sbeam`): how size vectors for several sorts are enumerated. Only `smt` and `contour` are complete and can answer unsatisfiable.
- [`--fmb_adjust_sorts`](29-option-reference.md#opt-fmb_adjust_sorts) ([`-fmbas`](29-option-reference.md#opt-fmb_adjust_sorts), `group`): uses monotonicity of sorts to merge or expand them.
- [`--fmb_detect_sort_bounds`](29-option-reference.md#opt-fmb_detect_sort_bounds) ([`-fmbdsb`](29-option-reference.md#opt-fmb_detect_sort_bounds), off): runs a short saturation to find upper bounds on sort sizes (for example from injective functions), within [`--fmb_detect_sort_bounds_time_limit`](29-option-reference.md#opt-fmb_detect_sort_bounds_time_limit).
- [`--fmb_symmetry_ratio`](29-option-reference.md#opt-fmb_symmetry_ratio) and [`--fmb_symmetry_symbol_order`](29-option-reference.md#opt-fmb_symmetry_symbol_order): symmetry breaking, so isomorphic models are not searched twice.
- [`--fmb_size_weight_ratio`](29-option-reference.md#opt-fmb_size_weight_ratio), [`--fmb_keep_sbeam_generators`](29-option-reference.md#opt-fmb_keep_sbeam_generators), [`--fmb_use_simplifying_solver`](29-option-reference.md#opt-fmb_use_simplifying_solver): enumeration and solver details.

[`--show_fmb_sort_info`](29-option-reference.md#opt-show_fmb_sort_info) prints the inferred sorts.

<a name="sec-op-qa"></a>
## 28.18 Question answering

Reference: [Other options](29-option-reference.md#sec-op-ref-other).

[`--question_answering`](29-option-reference.md#opt-question_answering) ([`-qa`](29-option-reference.md#opt-question_answering), `auto`) has three real values. `plain` adds answer literals and reports answers, including disjunctive answers ("$`a`$ or $`b`$"). `synthesis` builds a program from the proof, with conditionals from case splits. `off` disables it. [`--question_answering_avoid_these`](29-option-reference.md#opt-question_answering_avoid_these) lists answers to reject (for example trivial ones), and [`--question_answering_ground_only`](29-option-reference.md#opt-question_answering_ground_only) accepts only ground answers.

<a name="sec-op-dev"></a>
## 28.19 Debugging and development

Reference: [Development options](29-option-reference.md#sec-op-ref-development). Implementation: [Chapter 26](26-testing.md#ch-testing).

- Tracing the search: [`--show_active`](29-option-reference.md#opt-show_active), [`--show_new`](29-option-reference.md#opt-show_new), [`--show_passive`](29-option-reference.md#opt-show_passive), [`--show_reductions`](29-option-reference.md#opt-show_reductions), [`--show_splitting`](29-option-reference.md#opt-show_splitting), [`--show_everything`](29-option-reference.md#opt-show_everything). Tracing preprocessing: [`--show_preprocessing`](29-option-reference.md#opt-show_preprocessing), [`--show_skolemisations`](29-option-reference.md#opt-show_skolemisations), [`--show_definitions`](29-option-reference.md#opt-show_definitions), [`--show_symbol_elimination`](29-option-reference.md#opt-show_symbol_elimination), [`--show_theory_axioms`](29-option-reference.md#opt-show_theory_axioms), [`--show_fool`](29-option-reference.md#opt-show_fool).
- Reproducing a run: [`--random_seed`](29-option-reference.md#opt-random_seed) (1; 0 draws a fresh seed), [`--encode`](29-option-reference.md#opt-encode)/[`--decode`](29-option-reference.md#opt-decode), [`--activation_limit`](29-option-reference.md#opt-activation_limit), Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) trace files.
- Exporting sub-problems: [`--export_avatar`](29-option-reference.md#opt-export_avatar) and [`--export_thi`](29-option-reference.md#opt-export_thi) write the Boolean satisfiability ([SAT](glossary.md#acr-SAT)) and Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) problems of Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) and of theory instantiation in Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)); [`--show_z3`](29-option-reference.md#opt-show_z3) prints what is sent to Z3.
- Crashes: [`--traceback`](29-option-reference.md#opt-traceback) decodes a backtrace into function names.
- Build-dependent options: [`--time_statistics`](29-option-reference.md#opt-time_statistics) and [`--time_statistics_focus`](29-option-reference.md#opt-time_statistics_focus) exist only in builds with time profiling, [`--trace_bwd`](29-option-reference.md#opt-trace_bwd) and [`--trace_fwd`](29-option-reference.md#opt-trace_fwd) only with clause tracing ([How to read the reference](29-option-reference.md)).

[Previous](27-capabilities.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](29-option-reference.md) · [Edit source](../chapters/options/28-key-options.tex)
