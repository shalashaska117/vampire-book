[Previous](16-preprocessing.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](18-inferences.md)

<a name="ch-saturation-impl"></a>
# 17. The saturation loop in Vampire

This chapter follows one clause through Vampire's main loop, from the moment it is derived to the moment it becomes an active partner for inferences, and explains what the loop does when it stops. The theory behind it (the given-clause algorithm, fairness, redundancy) is in [Chapter 7](07-superposition.md#ch-superposition); follow the implementation below.

<a name="sec-sb-mainloop"></a>
## 17.1 From MainLoop to SaturationAlgorithm

**Definition (Main loop)**

The **main loop** is the object that receives the clausified problem and searches for a refutation or a model. In Vampire it is an instance of `Kernel::MainLoop`; its `run()` method returns a `MainLoopResult` that carries a termination reason and, on success, the refutation or the saturated set.

`MainLoop::createFromOptions` ([`Kernel/MainLoop.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/MainLoop.cpp)) picks the implementation from [`--saturation_algorithm`](29-option-reference.md#opt-saturation_algorithm) ([`-sa`](29-option-reference.md#opt-saturation_algorithm)):

- [`--saturation_algorithm fmb`](29-option-reference.md#opt-saturation_algorithm) creates a `FMB::FiniteModelBuilder` ([Chapter 23](23-fmb.md#ch-fmb)). It is rejected with a user error on polymorphic or higher-order problems and with unsat-core output.
- `z3` would create `SAT::Z3MainLoop`, but in this revision the code sets `isComplete = false` on purpose, so choosing it always ends in the user error "Z3 saturation algorithm is only appropriate where preprocessing produces a ground problem". Treat it as disabled.
- `discount`, `otter` and `lrs` (the default) create a subclass of `Saturation::SaturationAlgorithm` through `SaturationAlgorithm::createFromOptions`, which also registers every inference engine ([Chapter 18](18-inferences.md#ch-inferences)).

`MainLoop::run` calls `init()` and then `runImpl()`. The search does not return normally when it succeeds: it throws. The catch blocks translate exceptions into termination reasons:

| **Thrown inside the loop** | **Termination reason** |
| --- | --- |
| `RefutationFoundException` | `REFUTATION`, with the empty clause attached |
| `TimeLimitExceededException` | `TIME_LIMIT` |
| `ActivationLimitExceededException` | `ACTIVATION_LIMIT` (set by [`--activation_limit`](29-option-reference.md#opt-activation_limit), [`-al`](29-option-reference.md#opt-activation_limit)) |
| `MainLoopFinishedException` | whatever result it carries, for example `SATISFIABLE` or `REFUTATION_NOT_FOUND` |

**Takeaway**

A clause counts as a refutation only if it is empty *and* has no Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) split dependencies: `isRefutation(cl)` is `cl->isEmpty() && cl->noSplits()`. An empty clause that depends on splits closes one branch of the [AVATAR](glossary.md#acr-AVATAR) search, not the whole problem ([Chapter 20](20-avatar.md#ch-avatar)).

<a name="sec-sb-containers"></a>
## 17.2 The clause containers

A clause object records where it currently lives in its `store()` field ([`Kernel/Clause.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Clause.hpp)). There are five values, and every transition in the loop is a change of this field.

| **Store** | **Meaning** |
| --- | --- |
| `NONE` | In no container: just derived and still on the new-clause stack, or deleted, or removed by backtracking. |
| `UNPROCESSED` | Waiting in the unprocessed queue for forward simplification. |
| `PASSIVE` | Survived forward simplification; waits to be selected. |
| `SELECTED` | Popped from passive, not yet active. Some simplification still happens here. |
| `ACTIVE` | In the active set; indexed as a partner for generating inferences. |

The containers themselves are in [`Saturation/ClauseContainer.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/ClauseContainer.hpp):

- `_newClauses`: a stack of freshly derived clauses. `SaturationAlgorithm::addNewClause` pushes onto it; nothing is simplified yet.
- `UnprocessedClauseContainer`: a queue fed by `newClausesToUnprocessed()` after immediate simplification.
- `PassiveClauseContainer`: the priority structure from which the next given clause is chosen ([Section 17.7](17-saturation-impl.md#sec-sb-clause-selection)).
- `ActiveClauseContainer`: the active set.

Two further roles matter for indexing. The **generating clause container** is the active set in all three algorithms (`getGeneratingClauseContainer()` returns `_active`). The **simplifying clause container** differs: it is the active set in DISCOUNT and active plus passive in Otter and Limited Resource Strategy ([LRS](glossary.md#acr-LRS)). Indexes attach to one of these two containers and update themselves when clauses enter or leave it ([Section 19.5](19-indexing.md#sec-sb-index-manager)).

<a name="sec-sb-one-step"></a>
## 17.3 One step of the loop

`SaturationAlgorithm::runImpl` repeats `doOneAlgorithmStep` until something is thrown, checking the activation limit and the soft time limit after each step. One step, in the order the code executes it ([`Saturation/SaturationAlgorithm.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/SaturationAlgorithm.cpp)):

```text
doOneAlgorithmStep():
  doUnprocessedLoop()                        # drain new and unprocessed clauses
  if passive is empty:
      reason = isComplete() ? SATISFIABLE : REFUTATION_NOT_FOUND
      throw MainLoopFinishedException(reason)
  if activations == 0: record LRS start time and instruction count
  cl = passive.popSelected()                 # clause selection
  cl.store = SELECTED; activations++
  if not handleClauseBeforeActivation(cl): return   # DISCOUNT simplifies here
  for each expensive forward simplifier:      # e.g. ground joinability
      if it deletes cl: removeSelected(cl); return
  activate(cl)

doUnprocessedLoop():
  repeat:
    newClausesToUnprocessed()                # immediate simplification on each
    while unprocessed is not empty:
      c = unprocessed.pop()
      if forwardSimplify(c): addToPassive(c)  # retained (Otter: backward simplify)
      else: c.store = NONE
      newClausesToUnprocessed()
    afterUnprocessedLoop(pops)               # LRS limit update hook
    onAllProcessed()                         # AVATAR recomputes its SAT model
  until no new and no unprocessed clauses

activate(cl):
  if splitting at activation and the clause splits: return
  select literals of cl                      # LiteralSelector
  cl.store = ACTIVE; add cl to active        # indexes see it now
  generate inferences with cl and active partners
  push each conclusion with addNewClause
  perform the removals postponed during generation
```

Read the trace with these details in mind.

- Generated clauses are not simplified at once `activate` only pushes conclusions onto `_newClauses`. They are simplified in the next `doUnprocessedLoop`, so a clause can be derived and immediately deleted by forward subsumption without ever reaching passive.
- Removals during activation are postponed While generating inferences the indexes are being traversed, so they cannot be modified. A backward simplification that wants to delete a clause in that window goes onto `_postponedClauseRemovals` and is executed at the end of `activate`.
- A clause is added to active before it generates This lets a clause make inferences with itself, for example self-superposition.

**Example (A trace of the loop)**

On the three-formula problem $`\forall x\,(p(x)\to q(x))`$, $`p(a)`$, conjecture $`q(a)`$, the options [`--show_new`](29-option-reference.md#opt-show_new) and [`--show_active`](29-option-reference.md#opt-show_active) print every new and every activated clause:

```text
[SA] new: 7. q(X0) | ~p(X0) [cnf_transformation 6]
[SA] new: 8. p(a) [cnf_transformation 2]
[SA] new: 9. ~q(a) [cnf_transformation 5]
[SA] active: 9. ~q(a) [cnf_transformation 5]
[SA] active: 8. p(a) [cnf_transformation 2]
[SA] active: 7. ~p(X0) | q(X0) [cnf_transformation 6]
[SA] new: 10. q(a) [resolution 7,8]
[SA] new: 11. $false [forward_subsumption_resolution 10,9]
```

Clause 10 is generated when 7 is activated. In the next unprocessed loop, forward subsumption resolution with the active unit 9 turns it into the empty clause 11, which is a refutation. Clause 10 itself never becomes passive.

<a name="sec-sb-simplification-kinds"></a>
## 17.4 Immediate, forward and backward simplification

Vampire splits simplification into three kinds by *what the rule needs to look at*. The theory of why each is allowed is redundancy ([Chapter 7](07-superposition.md#ch-superposition), [Chapter 8](08-simplification.md#ch-simplification)).

**Definition (The three kinds of simplification)**

An **immediate simplification** looks only at the clause itself (tautology deletion, duplicate literal removal, evaluation of ground arithmetic). A **forward simplification** simplifies or deletes the *incoming* clause using clauses already stored (forward subsumption, forward demodulation). A **backward simplification** uses the incoming clause to simplify or delete clauses *already stored* (backward subsumption, backward demodulation).

**In Vampire (Where each kind runs)**

- Immediate simplifications form one `CompositeISE` built by `SaturationAlgorithm::createISE`. They run in `doImmediateSimplification`, called by `addUnprocessedClause`, before a clause enters unprocessed. A variant, `ImmediateSimplificationEngineMany`, may replace one clause by several (eager clausification of higher-order formulas, answer-literal processing).
- Forward simplifiers form the list `_fwSimplifiers`; `forwardSimplify` runs them in order and stops at the first that succeeds. The list `_simplifiers` holds rules that replace a clause by several clauses. `_expensiveFwSimplifiers` runs only on the selected clause, just before activation.
- Backward simplifiers form `_bwSimplifiers`; `backwardSimplify` runs all of them with the new clause as the premise and removes every clause they report as redundant.

Engines are registered with `addFront`, so the engine registered *last* runs *first*. [Section 18.4](18-inferences.md#sec-sb-forward-table) lists the resulting order.

When a forward simplifier succeeds it returns a replacement (or none, for a deletion) and the premises it used. `onClauseReduction` receives this information. It matters for Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)): if the premises depend on split assumptions that the simplified clause does not, the deletion is only conditional, and [AVATAR](glossary.md#acr-AVATAR) records it so it can undo it on backtracking ([Section 20.5](20-avatar.md#sec-sb-avatar-conditional)).

<a name="sec-sb-discount-otter"></a>
## 17.5 DISCOUNT and Otter

The three saturation algorithms share `SaturationAlgorithm`. They differ in which clauses simplify and when. The difference is small in code and large in behaviour.

**Definition (DISCOUNT and Otter loops)**

In the **DISCOUNT loop** only active clauses take part in simplification; passive clauses are inert until selected. In the **Otter loop** passive clauses also simplify, and every newly retained clause immediately backward-simplifies both active and passive clauses.

**In Vampire (The code of the difference)**

[`Saturation/Discount.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/Discount.cpp) is 41 lines. `getSimplifyingClauseContainer()` returns `_active`, and `Discount::handleClauseBeforeActivation` forward-simplifies the selected clause again (the active set may have grown since it entered passive) and then backward-simplifies with it.

[`Saturation/Otter.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/Otter.cpp) keeps a separate `_simplCont` that mirrors active plus passive through the add and remove events. `Otter::onClauseRetained` calls `backwardSimplify` on every clause that enters passive.

|  | **DISCOUNT** ([`-sa discount`](29-option-reference.md#opt-saturation_algorithm)) | **Otter** ([`-sa otter`](29-option-reference.md#opt-saturation_algorithm)) |
| --- | --- | --- |
| Simplifying set | active only | active and passive |
| Backward simplification | when a clause is selected | when a clause enters passive |
| Cost per new clause | low | high: backward simplification over a large passive set |
| Passive set | can grow very large, with many redundant clauses | kept cleaner |
| Strategy prefix | `dis` | `ott` |

<a name="sec-sb-lrs"></a>
## 17.6 The Limited Resource Strategy

**Definition (Limited Resource Strategy)**

The Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) is a variant of the Otter loop that estimates how many more clauses can be activated before the time limit, and discards clauses that would be selected too late to matter. It was introduced by Riazanov and Voronkov (Journal of Symbolic Computation, 2003) and is Vampire's default saturation algorithm.

The idea: with a fixed time limit, a clause that would be selected after the deadline is useless. Keeping it costs memory and simplification time. [LRS](glossary.md#acr-LRS) drops such clauses, which makes the search incomplete (it may miss a proof that a run without limits would find), but on a fixed budget it usually finds more proofs.

### 17.6.1 The reachability estimate

`LRS` is a subclass of `Otter` ([`Saturation/LRS.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/LRS.cpp)). Its only override of the loop is `afterUnprocessedLoop`, the hook called at the end of every unprocessed loop. When an update is due, `estimatedReachableCount()` computes

```math
\textit{reachable} \;=\; c \cdot \textit{activations} \cdot \frac{\textit{timeLeft}}{\textit{timeSpent}},
```

where $`c`$ is [`--lrs_estimate_correction_coef`](29-option-reference.md#opt-lrs_estimate_correction_coef) ([`-lecc`](29-option-reference.md#opt-lrs_estimate_correction_coef), default 1; below 1 is more aggressive), *activations* is the number of clauses selected so far, *timeSpent* counts only saturation time (parsing and preprocessing are excluded), and *timeLeft* is the time to the limit. If an instruction limit is also set, the same formula is computed with instructions and the smaller estimate wins.

No estimate is made before [`--lrs_first_time_check`](29-option-reference.md#opt-lrs_first_time_check) percent of the time limit has passed ([`-lftc`](29-option-reference.md#opt-lrs_first_time_check), default 5), and none before the eleventh activation. After that an update fires when more than 500 unprocessed clauses have been popped since the last one, or more than 50 once limits are already active.

### 17.6.2 From an estimate to age and weight limits

The estimate goes to `PassiveClauseContainer::updateLimits`. The passive container *simulates* its own future: it walks its age and weight queues in the same interleaving that clause selection would use, for *reachable* steps, and records the age and weight of the last clause the simulation reaches (`setLimitsFromSimulation` in [`Saturation/AWPassiveClauseContainers.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/AWPassiveClauseContainers.cpp)). Those become the limits. A clause exceeds the limits when it would come after that point in both queues.

Clauses over the limits are removed in two ways:

- Preemptive deletes ([`--lrs_preemptive_deletes`](29-option-reference.md#opt-lrs_preemptive_deletes), [`-lpd`](29-option-reference.md#opt-lrs_preemptive_deletes), default on.) `forwardSimplify` first checks `_passive->exceedsAllLimits(cl)` and discards a new clause that is already too old and too heavy. Some generating inferences also skip conclusions that are known to exceed the limits before building them.
- Retroactive deletes ([`--lrs_retroactive_deletes`](29-option-reference.md#opt-lrs_retroactive_deletes), [`-lrd`](29-option-reference.md#opt-lrs_retroactive_deletes), default off.) When limits tighten, passive (and active) clauses that now exceed them are removed.

[`--lrs_weight_limit_only`](29-option-reference.md#opt-lrs_weight_limit_only) ([`-lwlo`](29-option-reference.md#opt-lrs_weight_limit_only)) drops the age limit and keeps only the weight limit.

**Takeaway (Why LRS can only answer GaveUp on a saturated set)**

Every discarded clause increments `discardedNonRedundantClauses`. `SaturationAlgorithm::isComplete` then returns false, so if passive runs empty the result is `REFUTATION_NOT_FOUND` (reported as `GaveUp`), not `SATISFIABLE`. A satisfiability claim from saturation requires that nothing non-redundant was thrown away.

### 17.6.3 Maintenance budget and replay

Each update simulates the passive set, and the cost of that grows with the run. This revision caps it: `withinMaintenanceBudget()` allows limit maintenance at most 5 % of the binding resource (time, or instructions when the instruction limit is the one that will run out first), checked cumulatively. When the budget is exceeded the update waits.

To replay limit updates, record a trace with [`--lrs_save_trace_file`](29-option-reference.md#opt-lrs_save_trace_file) ([`-lstf`](29-option-reference.md#opt-lrs_save_trace_file)). Each line stores the ordinal of the unprocessed loop and the estimate. Two successive loops can remove the same total number of clauses if the second loop is empty. The loop number distinguishes those update points.

Load the trace with [`--lrs_load_trace_file`](29-option-reference.md#opt-lrs_load_trace_file) ([`-lltf`](29-option-reference.md#opt-lrs_load_trace_file)). Replay follows the recorded loop numbers without consulting the maintenance budget or the clock. Once the trace ends, updates stop. Record a fresh trace after changing Vampire versions. The former pop counts have a different meaning even though both formats contain two numbers per line. See [`Saturation/LRS.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Saturation/LRS.cpp) and [Section 26.4](26-testing.md#sec-sb-sanity).

**Takeaway (Instruction limits on this machine)**

[`--instruction_limit`](29-option-reference.md#opt-instruction_limit) ([`-i`](29-option-reference.md#opt-instruction_limit)) needs hardware performance counters. Under Windows Subsystem for Linux ([WSL](glossary.md#acr-WSL)) they are not available, so the limit is not enforced and every run is bounded by wall-clock time. Portfolio slices given only in instructions then print "time unlimited strategy and instruction limiting not in place - attempting to translate instructions to time" and use roughly 200 mega-instructions per decisecond. For reproducible experiments on such a machine, bound runs with [`--activation_limit`](29-option-reference.md#opt-activation_limit) instead of time.

<a name="sec-sb-clause-selection"></a>
## 17.7 Clause selection

**Definition (Clause selection)**

**Clause selection** chooses the next given clause from passive. The choice does not affect soundness, and it affects completeness only through fairness: every clause must eventually be selected or become redundant. It is the most important heuristic for performance.

### 17.7.1 Age and weight

Two numbers drive the basic heuristic.

- The **age** of a clause is its generation depth. Input clauses have age 0; a generating inference gives its conclusion one more than the oldest premise (`max(parent ages)+1`); a simplification keeps the age of the main premise ([`Kernel/Inference.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Inference.cpp)).
- The **weight** of a clause is its number of symbol occurrences (`Clause::computeWeight` sums literal weights). For selection Vampire uses `Clause::weightForClauseSelection`, which may add the size of the Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) split set ([`--nonliterals_in_clause_weight`](29-option-reference.md#opt-nonliterals_in_clause_weight), [`-nicw`](29-option-reference.md#opt-nonliterals_in_clause_weight)), a logarithmic weight for numerals ([`--increased_numeral_weight`](29-option-reference.md#opt-increased_numeral_weight), [`-inw`](29-option-reference.md#opt-increased_numeral_weight)), and a goal-directed multiplier.

**Takeaway (The default goal bias)**

In this revision [`--nongoal_weight_coefficient`](29-option-reference.md#opt-nongoal_weight_coefficient) ([`-nwc`](29-option-reference.md#opt-nongoal_weight_coefficient)) defaults to 10 and [`--nongoal_weight_affinity_threshold`](29-option-reference.md#opt-nongoal_weight_affinity_threshold) ([`-nwat`](29-option-reference.md#opt-nongoal_weight_affinity_threshold)) to `conjecture`. So, by default, a clause that does not descend from the negated conjecture has its selection weight multiplied by 10. Strategies in the schedules often set `nwc=1` or `nwc=1.5` explicitly.

The `AWPassiveClauseContainer` keeps every passive clause in two queues: an `AgeQueue` ordered by (age, weight) and a `WeightQueue` ordered by (weight, age). [`--age_weight_ratio`](29-option-reference.md#opt-age_weight_ratio) ([`-awr`](29-option-reference.md#opt-age_weight_ratio), default `1:1`) sets how often each is used: with ratio $`A{:}W`$, out of every $`A+W`$ selections $`A`$ come from the age queue and $`W`$ from the weight queue. The implementation is a balance counter: picking by weight subtracts $`A`$, picking by age adds $`W`$, and the sign decides the next pick. [`--random_awr`](29-option-reference.md#opt-random_awr) ([`-rawr`](29-option-reference.md#opt-random_awr)) makes the choice random with the same proportions. A ratio with a zero side uses only one queue (`AgeBasedPassiveClauseContainer` or `WeightBasedPassiveClauseContainer`).

**Takeaway**

The age queue guarantees fairness: every clause eventually becomes the oldest. A pure weight strategy (`awr=0:1`) is unfair and therefore incomplete in principle, though often strong in practice.

### 17.7.2 Split queues

On top of age and weight, Vampire can divide passive clauses by a *feature* into several queues and pick between queues with weighted round robin. `SaturationAlgorithm`'s constructor builds the passive container as up to five nested levels (`makeLevel0` to `makeLevel4`):

| **Level** | **Container** | **Feature and switch** |
| --- | --- | --- |
| 4 (outer) | `PositiveLiteralMultiSplitPassiveClauseContainer` | number of positive literals; [`--positive_literal_split_queue`](29-option-reference.md#opt-positive_literal_split_queue) ([`-plsq`](29-option-reference.md#opt-positive_literal_split_queue)) |
| 3 | `SineLevelMultiSplitPassiveClauseContainer` | SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) level of the clause; [`--sine_level_split_queue`](29-option-reference.md#opt-sine_level_split_queue) ([`-slsq`](29-option-reference.md#opt-sine_level_split_queue)) |
| 2 | `AvatarMultiSplitPassiveClauseContainer` | size of the split set; [`--avatar_split_queue`](29-option-reference.md#opt-avatar_split_queue) ([`-avsq`](29-option-reference.md#opt-avatar_split_queue)) |
| 1 | `HoFeaturesMultiSplitPassiveClauseContainer` or `TheoryMultiSplitPassiveClauseContainer` | higher-order features ([`-hsq`](29-option-reference.md#opt-ho_split_queue)) or share of theory axioms in the derivation ([`-thsq`](29-option-reference.md#opt-theory_split_queue)) |
| 0 (inner) | age/weight container | as above |

Each family has `_cutoffs` (feature thresholds), `_ratios` (round-robin weights) and a `_layered_arrangement` switch. In the **layered arrangement** a clause is added to its best queue and to every queue after it, so later queues are supersets. In the **Tammet arrangement** (the other setting) each clause lives in exactly one queue. Options [`-thsqr`](29-option-reference.md#opt-theory_split_queue_ratios), [`-thsqc`](29-option-reference.md#opt-theory_split_queue_cutoffs), [`-thsqd`](29-option-reference.md#opt-theory_split_queue_expected_ratio_denom) and the analogous ones for the other families tune this. [`--manual_cs`](29-option-reference.md#opt-manual_cs) replaces the whole structure with `ManCSPassiveClauseContainer`, which prompts for manual clause selection.

### 17.7.3 Set of support

[`--sos`](29-option-reference.md#opt-sos) ([`-sos`](29-option-reference.md#opt-sos)) puts some input clauses directly into active without letting them interact with each other. With `on` these are the clauses below [`--sos_affinity_threshold`](29-option-reference.md#opt-sos_affinity_threshold) (by default those not derived from hypotheses or the conjecture); with `theory` they are the theory axioms Vampire added. For `type_classes`, see [Section 22.5](22-hol.md#sec-hol-guards). `SaturationAlgorithm::addInputSOSClause` immediate-simplifies them, selects their literals (all of them with [`--sos_total_selection`](29-option-reference.md#opt-sos_total_selection)) and adds them to active. Set of support is incomplete in general and `Options::complete` reports it so.

<a name="sec-sb-literal-selection"></a>
## 17.8 Literal selection

**Definition (Literal selection function)**

A **literal selection function** marks, in each clause, the literals that may take part in generating inferences. Superposition remains complete if every clause either has a negative literal selected or has all its maximal literals selected ([Chapter 7](07-superposition.md#ch-superposition)).

`LiteralSelector::getSelector` ([`Kernel/LiteralSelector.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/LiteralSelector.cpp)) maps the number given to [`--selection`](29-option-reference.md#opt-selection) ([`-s`](29-option-reference.md#opt-selection), default 10) to a selector. Literals are first restricted to the eligible ones; the selector then chooses among them and moves the selected literals to the front of the clause.

| **Value** | **Selector** |
| --- | --- |
| 0 | `TotalLiteralSelector`: select every literal. |
| 1 | `MaximalLiteralSelector`: select all maximal literals. |
| 2, 3, 4, 10 | `CompleteBestLiteralSelector` with a comparator chain (below). Complete. |
| 11 | `LookaheadLiteralSelector`: prefer the literal with the fewest possible inferences. Complete. |
| 20-22 | `SpassLiteralSelector`: selection as in SPASS 3.7 (off, if several maximal, always). |
| 30-35 | `ELiteralSelector`: selection functions modelled on E 1.9. |
| 666 | `RndLiteralSelector`: random among complete choices. |
| 1002, 1003, 1004, 1010, 1011, 1666 | The same as 2, 3, 4, 10, 11, 666 without the completeness restriction (`BestLiteralSelector`). |
| negative $`n`$ | The selector for $`\|n\|`$ with reversed polarity: negative non-equality literals are treated as positive and vice versa. |

The comparator chains read left to right, the first one that distinguishes two literals decides:

- 2: ColoredFirst, MaximalSize, Lexicographic.
- 3: ColoredFirst, NoPositiveEquality, LeastTopLevelVariables, LeastDistinctVariables, Lexicographic.
- 4: ColoredFirst, NoPositiveEquality, LeastTopLevelVariables, LeastVariables, MaximalSize, Lexicographic.
- 10 (default): ColoredFirst, NegativeEquality, MaximalSize, Negative, Lexicographic.

ColoredFirst matters only for interpolation (symbol colours); for ordinary problems the chain starts at the second element.

**In Vampire (How the complete selector decides)**

`CompleteBestLiteralSelector::doSelection` sorts the eligible literals best first and computes the maximal literals under the term ordering. If the best literal is negative it is selected alone. Otherwise the selector walks down the ranking: if it meets a negative literal before it has passed every maximal literal, that negative literal is selected alone; if not, all maximal literals are selected. Either outcome satisfies the completeness condition above.

Lookahead selection asks the generating indexes how many inferences each candidate literal would produce and picks the cheapest. Because it needs a running saturation algorithm, it can behave erratically at the start; [`--lookahaed_delay`](29-option-reference.md#opt-lookahaed_delay) ([`-lsd`](29-option-reference.md#opt-lookahaed_delay); the option name really is spelled that way) uses a plain selector for the first $`n`$ selections. Lookahead is not compatible with higher-order problems and is silently replaced by 10 there. [`--literal_comparison_mode`](29-option-reference.md#opt-literal_comparison_mode) ([`-lcm`](29-option-reference.md#opt-literal_comparison_mode)) changes how literals are compared; `reverse` makes the strategy incomplete.

<a name="sec-sb-termination"></a>
## 17.9 When the loop stops and what Vampire reports

The loop ends in one of four ways:

1. **An empty clause without splits** is derived. `handleEmptyClause` throws `RefutationFoundException`.
1. **Passive becomes empty** after an unprocessed loop. The set of active clauses is saturated. If `isComplete` holds the result is `SATISFIABLE` and, with proofs on, the saturated set is the certificate; otherwise the result is `REFUTATION_NOT_FOUND`.
1. **A limit** is reached: time ([`--time_limit`](29-option-reference.md#opt-time_limit), [`-t`](29-option-reference.md#opt-time_limit), default 60 seconds, written `600d`), instructions, memory ([`--memory_limit`](29-option-reference.md#opt-memory_limit), [`-m`](29-option-reference.md#opt-memory_limit), in MB) or activations.
1. **AVATAR's Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver reports unknown**, which can happen with Z3 as the solver; the result is `REFUTATION_NOT_FOUND`.

**In Vampire (When is a run complete?)**

`SaturationAlgorithm::isComplete` requires three things: the option settings are complete for this problem (`Options::complete`, computed once in the constructor), no inference was skipped because of symbol colours, and no non-redundant clause was discarded (this is how Limited Resource Strategy ([LRS](glossary.md#acr-LRS)) deletions count). `Options::complete` returns false, among other cases, for higher-order problems, any Unification With Abstraction ([UWA](glossary.md#acr-UWA)) mode other than `off`, interpreted operations or arithmetic sorts, arrays, non-finite datatypes, answer literals, distinct groups, set of support, forward literal rewriting, equality without superposition, selection values of 1000 or more (except on unit-equality problems), [`--demodulation_redundancy_check`](29-option-reference.md#opt-demodulation_redundancy_check) set to `off`, and superposition from variables switched off.

`UIHelper::outputResult` ([`Shell/UIHelper.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/UIHelper.cpp)) turns the termination reason into the printed status:

| **Termination reason** | **Printed status** |
| --- | --- |
| `REFUTATION` | `Theorem` if the problem had a conjecture and the refutation's goal affinity is at least "conjecture"; `ContradictoryAxioms` if it had a conjecture but the refutation does not use it; `Unsatisfiable` if there was no conjecture. Then the proof. |
| `SATISFIABLE` | `CounterSatisfiable` with a conjecture, `Satisfiable` without; then the saturated set or the finite model. |
| `REFUTATION_NOT_FOUND` | `GaveUp`, with an explanation of why the run was incomplete. |
| `TIME_LIMIT` | "Time limit reached!"; the timer prints `Timeout` (`InstrOut` for the instruction limit). |
| `INAPPROPRIATE` | "Terminated due to inappropriate strategy." (for example Finite Model Building ([FMB](glossary.md#acr-FMB)) on arithmetic). |

With [`--output_mode smtcomp`](29-option-reference.md#opt-output_mode) the same reasons print `unsat`, `sat` or `unknown`.

**Takeaway (ContradictoryAxioms is decided after the proof is found)**

Before printing, `minimizeAncestorsAndUpdateSelectedStats()` recomputes the goal affinity along the actual proof. A proof that never uses the negated conjecture means the axioms alone are inconsistent, and Vampire says `ContradictoryAxioms`. When comparing two configurations, an extra "proof" in one of them may be a refutation of the axioms caused by a clausification bug, so the status must be checked.

**Example (A saturation as a satisfiability certificate)**

For the satisfiable set $`a\neq b`$, $`f(f(x))=x`$, $`f(x)\neq x`$ the default strategy saturates almost immediately and prints:

```text
% SZS status Satisfiable for sat
% SZS output start Saturation.
cnf(u5,axiom, (f(f(X0)) = X0)).
cnf(u4,axiom, (a != b)).
cnf(u6,axiom, (f(X0) != X0)).
% SZS output end Saturation.
```

The three clauses are closed under all inferences up to redundancy, and the strategy was complete for this problem, so they witness satisfiability.

[Previous](16-preprocessing.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](18-inferences.md) · [Edit source](../chapters/implementation/17-saturation-impl.tex)
