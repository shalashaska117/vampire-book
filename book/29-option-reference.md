[Previous](28-key-options.md) · [Contents](README.md) · [Glossary](glossary.md)

<a name="ch-option-reference"></a>
# 29. Complete option reference

## How to read the reference

This reference lists all 292 options declared in [`Shell/Options.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Options.cpp) at commit `0314140bd`. 288 come from the option listing of the Release build used for this book (`vampire --show_options on --show_experimental_options on`); 31 of them are marked experimental. The other 4 exist only in builds compiled with a special flag and are recovered from the source. Options are grouped exactly as Vampire groups them (the `OptionTag` of each option) and sorted alphabetically inside each group. Use two dashes for a long name and one for a short alias where available. For example, [`--saturation_algorithm lrs`](29-option-reference.md#opt-saturation_algorithm) and [`-sa lrs`](29-option-reference.md#opt-saturation_algorithm) are the same. Boolean options take `on` or `off`. The *Values* column lists the allowed values when the option has a fixed set; otherwise the value is a number, a ratio such as `1:4`, a file name or free text, as the description says. Descriptions are Vampire's own text. [Chapter 28](28-key-options.md#ch-key-options) explains the options that matter in plain words.

Descriptions follow [Vampire's licence](../THIRD_PARTY/Vampire-LICENCE.txt).

- [Global](#sec-op-ref-global)
- [Higher-order](#sec-op-ref-higher-order)
- [Help](#sec-op-ref-help)
- [Input](#sec-op-ref-input)
- [Preprocessing](#sec-op-ref-preprocessing)
- [Saturation](#sec-op-ref-saturation)
- [LRS Specific](#sec-op-ref-lrs-specific)
- [Theories](#sec-op-ref-theories)
- [Induction](#sec-op-ref-induction)
- [Inferences](#sec-op-ref-inferences)
- [AVATAR](#sec-op-ref-avatar)
- [SAT Solving](#sec-op-ref-sat-solving)
- [Finite Model Building](#sec-op-ref-finite-model-building)
- [Portfolio](#sec-op-ref-portfolio)
- [Output](#sec-op-ref-output)
- [Development](#sec-op-ref-development)
- [Other](#sec-op-ref-other)

<a name="sec-op-ref-global"></a>
## Global

<a name="opt-equality_to_equiv"></a>
### `--equality_to_equiv` (`-e2e`)

Default `off`

Equality between boolean terms changed to equivalence
t1 : \$o = t2 : \$o is changed to t1 &lt;=> t2

<a name="opt-function_precedence"></a>
### `--function_precedence` (`-fp`)

Default `<empty>` · Experimental

A name of a file with an explicit user specified precedence on function symbols.

<a name="opt-function_weights"></a>
### `--function_weights` (`-fw`)

Default `<empty>` · Experimental

Path to a file that defines weights for KBO for function symbols.

Each line in the file is expected to contain a function name, followed by the functions arity, and a positive integer, that specifies symbols weight.

Additionally there are special values that can be specified:
- `\$default    &lt;number>` specifies the default symbol weight, that is used for all symbols not present in the file (if not specified 0 is used)
- `\$introduced &lt;number>` specifies the weight used for symbols introduced during preprocessing or proof search
- `\$var        &lt;number>` specifies the weight used for variables
- `\$int        &lt;number>` specifies the weight used for integer constants
- `\$rat        &lt;number>` specifies the weight used for rational constants
- `\$real       &lt;number>` specifies the weight used for real constants

===== example ============
\$add 2 2
\$mul 2 7
f    1 2
\$default 2
\$var     2
===== end of example =====

If this option is empty all weights default to 1.

<a name="opt-instruction_limit"></a>
### `--instruction_limit` (`-i`)

Default `0`

Limit the number (in millions) of executed instructions (excluding the kernel ones).

<a name="opt-intent"></a>
### `--intent` (`-intent`)

Default `unsat` · Values `unsat, sat`

Describes what the system should be striving to show. By default a prover tries to show `unsat` and find a refutation (a proof of the negated conjecture). Discovering a finite saturations while using a complete strategy and thus testifying satisfiability is a nice bonus in that case. On the other hand, with the intent `sat` the main focus is on finding models. (Please use `--mode casc --intent sat` to achieve what was previously triggered via `--mode CASC_SAT`).

<a name="opt-interactive"></a>
### `--interactive`

Default `off` · Experimental

An experimental interactive mode (commands to use: load &lt;file to parse>, read &lt;line to parse>, pop (to drop the last added set of formulas), run [options to supply], exit).

<a name="opt-memory_limit"></a>
### `--memory_limit` (`-m`)

Default `131072`

Attempt to limit memory use (in MB). Limits less than 20MB are ignored to allow Vampire to start. Known not to work on MacOS for mysterious reasons: https://forums.developer.apple.com/forums/thread/702803

<a name="opt-mode"></a>
### `--mode`

Default `vampire` · Values `casc, clausify, consequence_elimination, model_check, output, portfolio, preprocess, preprocess2, profile, smtcomp, spider, tclausify, tpreprocess, vampire`

Select the mode of operation. Choices are:
-vampire: the standard mode of operation for first-order theorem proving
-portfolio: a portfolio mode running a specified schedule (see schedule)
-casc, smtcomp - like portfolio mode, with competition-specific presets for other options, including output. If you wish to use e.g. the CASC portfolio without the presets, use --mode portfolio --schedule casc.
-preprocess,clausify: modes for producing output
for other solvers.
-tpreprocess,tclausify: output modes for theory input (clauses are quantified
with sort information; tclausify outputs TPTP tcf).
-output,profile: output information about the problem
Some modes are not currently maintained (get in touch if interested):
-consequence_elimination: perform consequence elimination

<a name="opt-predicate_precedence"></a>
### `--predicate_precedence` (`-pp`)

Default `<empty>` · Experimental

A name of a file with an explicit user specified precedence on predicate symbols.

<a name="opt-test_id"></a>
### `--test_id`

Default `unspecified_test` · Experimental

<a name="opt-thanks"></a>
### `--thanks`

Default `Tanya` · Experimental

<a name="opt-time_limit"></a>
### `--time_limit` (`-t`)

Default `600d`

Time limit in wall clock seconds, you can use d,s,m,h,D suffixes also i.e. 60s, 5m. Setting it to 0 effectively gives no time limit.

<a name="opt-type_con_precedence"></a>
### `--type_con_precedence` (`-tcp`)

Default `<empty>` · Experimental

A name of a file with an explicit user specified precedence on type constructor symbols.

<a name="sec-op-ref-higher-order"></a>
## Higher-order

<a name="opt-bool_eq_trick"></a>
### `--bool_eq_trick` (`-bet`)

Default `off`

Replace an equality between boolean terms such as: t = s with a disequality t != vnot(s) The theory is that this can help with EqRes

<a name="opt-cases"></a>
### `--cases` (`-c`)

Default `off`

Alternative to FOOL Paramodulation that replaces all Boolean subterms in one step

<a name="opt-cases_simp"></a>
### `--cases_simp` (`-cs`)

Default `off`

FOOL Paramodulation with two conclusion as a simplification

<a name="opt-choice_ax"></a>
### `--choice_ax` (`-cha`)

Default `off`

Adds the cnf form of the Hilbert choice axiom

<a name="opt-choice_reasoning"></a>
### `--choice_reasoning` (`-chr`)

Default `off`

Reason about choice by adding relevant instances of the axiom

<a name="opt-cnf_on_the_fly"></a>
### `--cnf_on_the_fly` (`-cnfonf`)

Default `eager` · Values `eager, lazy_gen, lazy_simp, lazy_not_gen, lazy_pi_sigma_gen, lazy_not_gen_be_off, lazy_not_be_gen, conj_eager, off`

Various options linked to clausification on the fly

<a name="opt-complex_bool_reasoning"></a>
### `--complex_bool_reasoning` (`-cbe`)

Default `on`

Switches on primitive instantiation and elimination of leibniz equality

<a name="opt-func_ext"></a>
### `--func_ext` (`-fe`)

Default `off` · Values `off, axiom, abstraction`

Deal with extensionality using abstraction, axiom or neither

<a name="opt-heur_inst"></a>
### `--heur_inst` (`-hi`)

Default `off`

Heuristically instantiates universally quantified variables with abstractions of literals from negated conjecture

<a name="opt-hol_fo_definitions"></a>
### `--hol_fo_definitions` (`-hfd`)

Default `off`

Give lambda-definitions a first-order-like form: an input formula that is, under its universal prefix, a positive equality c = ^[X1,...,Xn]: t between a constant c (possibly with type arguments) and a lambda (either side) is changed to ![X1,...,Xn]: c @ X1 @ ... @ Xn = t, which is equivalent under extensionality. If t is itself a lambda, its variables are added to the same quantifier, and so on until the body is not a lambda. Together with equality_to_equiv, a Boolean body then becomes ![X1,...,Xn]: c @ X1 @ ... @ Xn &lt;=> t. Applies both to genuine definitions and to eta-reduced facts such as times = ^[A,B]: times @ B @ A. Runs before function_definition_elimination, which then neither inlines nor removes the expanded definitions. Not applied under the lazy variants of cnf_on_the_fly, which proxify input formulas instead.

<a name="opt-hol_unif_depth"></a>
### `--hol_unif_depth` (`-hud`)

Default `2`

Set the maximum depth (in terms of projections and imitations) that higher-order unification can descend to.Once limit is reached, remaining pairs are returned as constraints.

<a name="opt-hol_unif_max_weight"></a>
### `--hol_unif_max_weight` (`-humw`)

Default `1000`

Set the maximum weight a non-zero depth higher-order unification can have, otherwise it is returned as constraints.

<a name="opt-iff_xor_rewriter"></a>
### `--iff_xor_rewriter` (`-ixr`)

Default `on`

Rewrites p &lt;=> q = \$true to p &lt;=> q and the like. It does this as an immediate simplification.

<a name="opt-injectivity"></a>
### `--injectivity` (`-inj`)

Default `off`

Attempts to identify injective functions and postulates a left-inverse

<a name="opt-new_taut_del"></a>
### `--new_taut_del` (`-ntd`)

Default `off`

Delete clauses with literals of the form false != true or t = true \/ t = false

<a name="opt-pos_ext"></a>
### `--pos_ext` (`-pe`)

Default `off`

```text
Enables the following inference
C \/ t X = s X
----------------
  C \/ t = s
where X doesn't occur in t,s or C
```

<a name="opt-pretty_hol_printing"></a>
### `--pretty_hol_printing` (`-php`)

Default `pretty` · Values `raw, db, pretty, tptp`

Various methods of printing higher-order terms:
-raw : prints the internal representation of terms
-pretty : converts internal representation to something resembling textbook notation
-tptp : matches tptp standards
-db : same as tptp, except that De Bruijn indices printed instead of named variables

<a name="opt-prim_inst_set"></a>
### `--prim_inst_set` (`-piset`)

Default `pragmatic` · Values `all, all_but_not_eq, not, small_set, pragmatic, and, or, equals, pi_sigma`

Controls the set of equations to use in primitive instantiation

<a name="sec-op-ref-help"></a>
## Help

<a name="opt-bad_option"></a>
### `--bad_option`

Default `soft` · Values `hard, forced, off, soft`

What should be done if a bad option value (wrt hard and soft constraints) is encountered:
- hard: will cause a user error
- soft: will only report the error (unless it is unsafe)
- forced: &lt;under development>
- off: will ignore safe errors
Note that unsafe errors will always lead to a user error

<a name="opt-explain_option"></a>
### `--explain_option` (`-explain`)

Default `<empty>`

Use to explain a single option i.e. -explain explain

<a name="opt-help"></a>
### `--help` (`-h`)

Default `off`

Display the help message

<a name="opt-show_experimental_options"></a>
### `--show_experimental_options`

Default `off` · Experimental

Include experimental options in showOption

<a name="opt-show_options"></a>
### `--show_options`

Default `off`

List all available options

<a name="opt-show_options_line_wrap"></a>
### `--show_options_line_wrap`

Default `on` · Experimental

Line wrap in show options. Mainly used when options are read by another tool that applies its own line wrap.

<a name="sec-op-ref-input"></a>
## Input

<a name="opt-distinct_group_expansion_limit"></a>
### `--distinct_group_expansion_limit` (`-dgel`)

Default `140`

If a distinct group (defined, e.g., via TPTP's \$distinct) is not larger than this limit, it will be expanded during preprocessing into quadratically many disequalities. (0 means `always expand`)

<a name="opt-forbidden_options"></a>
### `--forbidden_options`

Default `<empty>`

If some of the specified options are set to a forbidden state, vampire will fail to start, or in portfolio modes it will skip such strategies. The expected syntax is &lt;opt1>=&lt;val1>:&lt;opt2>:&lt;val2>:...:&lt;optn>=&lt;valN>

<a name="opt-forced_options"></a>
### `--forced_options`

Default `<empty>`

Options in the format &lt;opt1>=&lt;val1>:&lt;opt2>=&lt;val2>:...:&lt;optn>=&lt;valN> that override the option values set by other means (also inside portfolio mode strategies)

<a name="opt-guess_the_goal"></a>
### `--guess_the_goal` (`-gtg`)

Default `off` · Values `off, all, exists_top, exists_all, exists_sym, position`

Use heuristics to guess formulas that correspond to the goal. Doesn't really make sense if there is already a goal but it will still do something. This is really designed for use with SMTLIB problems that don't have goals

<a name="opt-guess_the_goal_limit"></a>
### `--guess_the_goal_limit` (`-gtgl`)

Default `1`

The maximum number of input units a symbol appears for it to be considered in a goal

<a name="opt-ignore_unrecognized_logic"></a>
### `--ignore_unrecognized_logic` (`-iul`)

Default `off`

Try proof search anyways, if vampire would throw an "unrecognized logic" error otherwise.

<a name="opt-include"></a>
### `--include`

Default `<empty>`

Path prefix for the 'include' TPTP directive

<a name="opt-input_file"></a>
### `--input_file`

Default `none` · Experimental

Problem file to be solved (if not specified, standard input is used)

<a name="opt-input_syntax"></a>
### `--input_syntax`

Default `auto` · Values `smtlib2, tptp, auto`

Input syntax. Historic input syntaxes have been removed as they are not actively maintained. Contact developers for help with these.

<a name="opt-parse_goal_annotations"></a>
### `--parse_goal_annotations`

Default `on`

Enable parsing :goal annotations in smtlib problems.They can be used like this: (assert (! &lt;formula> :goal &lt;goal-name>))

<a name="opt-random_seed"></a>
### `--random_seed`

Default `1`

Some parts of vampire use random numbers. This seed allows for reproducibility of results. By default the seed is not changed. Use the non-default value 0 to have vampire query a random_device for always different behaviour.

<a name="opt-random_strategy_seed"></a>
### `--random_strategy_seed`

Default `0` · Experimental

Sets the seed for generating random strategies. This option is necessary because --random_seed &lt;value> will be included as a fixed value in the generated random strategy, hence won't have any effect on the random strategy generation. Set to non-0 for this to have effect; the default 0 still calls a random_device.

<a name="sec-op-ref-preprocessing"></a>
## Preprocessing

<a name="opt-blocked_clause_elimination"></a>
### `--blocked_clause_elimination` (`-bce`)

Default `off`

Eliminate blocked clauses after clausification.

<a name="opt-equality_proxy"></a>
### `--equality_proxy` (`-ep`)

Default `off` · Values `R, RS, RST, RSTC, off`

Applies the equality proxy transformation to the problem. It works as follows:
- All literals s=t are replaced by E(s,t)
- All literals s!=t are replaced by \~E(s,t)
- If S the symmetry clause \~E(x,y) \/ E(y,x) is added
- If T the transitivity clause \~E(x,y) \/ \~E(y,z) \/ E(x,z) is added
- If C the congruence clauses are added as follows:
for predicates p that are not E or equality add
\~E(x1,y1) \/ ... \/ \~E(xN,yN) \/ \~p(x1,...,xN) \/ p(y1,...,yN)
for non-constant functions f add
\~E(x1,y1) \/ ... \/ \~E(xN,yN) \/ E(f(x1,...,xN),f(y1,...,yN))
R stands for reflexivity.
E is a single polymorphic predicate for a polymorphic problem and one predicate per sort for a monomorphic one

<a name="opt-equality_resolution_with_deletion"></a>
### `--equality_resolution_with_deletion` (`-erd`)

Default `on`

Perform equality resolution with deletion.

<a name="opt-function_definition_elimination"></a>
### `--function_definition_elimination` (`-fde`)

Default `all` · Values `all, none, unused`

Attempts to eliminate function definitions. A function definition is a unit clause of the form f(x1,..,xn) = t where x1,..,xn are the pairwise distinct free variables of t and f does not appear in t. If 'all', definitions are eliminated by replacing every occurrence of f(s1,..,sn) by t{x1 -> s1, .., xn -> sn}. If 'unused' only unused definitions are removed.

<a name="opt-general_splitting"></a>
### `--general_splitting` (`-gsp`)

Default `off`

Splits clauses in order to reduce number of different variables in each clause. A clause C[X] \/ D[Y] with subclauses C and D over non-equal sets of variables X and Y can be split into S(Z) \/ C[X] and \~S(Z) \/ D[Y] where Z is the intersection of X and Y.

<a name="opt-ignore_conjecture_in_preprocessing"></a>
### `--ignore_conjecture_in_preprocessing` (`-icip`)

Default `off`

Make sure we do not delete the conjecture in preprocessing even if it can be deleted.

<a name="opt-inequality_splitting"></a>
### `--inequality_splitting` (`-ins`)

Default `0`

When greater than zero, ins defines a weight threshold w such that any clause C \/ s!=t where s (or conversely t) is ground and has weight greater or equal than w is replaced by C \/ p(s) with the additional unit clause \~p(t) being added for fresh predicate p.

<a name="opt-inline_let"></a>
### `--inline_let` (`-ile`)

Default `on`

Always inline let-expressions.

<a name="opt-naming"></a>
### `--naming` (`-nm`)

Default `8`

Introduce names for subformulas. Given a subformula F(x1,..,xk) of formula G a new predicate symbol is introduced as a name for F(x1,..,xk) by adding the axiom n(x1,..,xk) &lt;=> F(x1,..,xk) and replacing F(x1,..,xk) with n(x1,..,xk) in G. The value indicates how many times a subformula must be used before it is named.

<a name="opt-newcnf"></a>
### `--newcnf` (`-newcnf`)

Default `off`

Use NewCNF algorithm to do naming, preprocessing and clausification.

<a name="opt-normalize"></a>
### `--normalize` (`-norm`)

Default `off`

Normalize the problem so that the ordering of clauses etc does not effect proof search.

<a name="opt-predicate_elimination"></a>
### `--predicate_elimination` (`-pel`)

Default `off` · Values `off, on, multi`

After clausification, eliminate predicates that occur at most once in every clause by replacing their clauses with all pairwise resolvents (cf. Khasidashvili and Korovin, SAT 2016). With multi, also eliminate a predicate P occurring more than once in a clause, provided P never occurs both positively and negatively in a single clause and the multi-occurrence clauses all sit on one polarity side. Instead of pairwise resolvents, the replacement clauses are then all the hyper-resolvents, each occurrence of a multi-occurrence clause being resolved against its own (variable-disjoint) copy of a single-occurrence clause of the opposite polarity. On problems without equality and theories, resolvents are computed with an mgu; otherwise argument disequalities are introduced via (virtual) flattening, which may add equality to a problem previously without it.

<a name="opt-predicate_elimination_subsumption"></a>
### `--predicate_elimination_subsumption` (`-pels`)

Default `on`

Keep the clause set forward-inter-subsumed and subsumption-resolved during predicate elimination.

<a name="opt-predicate_elimination_total_limit"></a>
### `--predicate_elimination_total_limit` (`-peltl`)

Default `2`

A predicate elimination step is only performed if the estimated number of clauses afterwards (current - |S_P| - |S_\~P| + the number of resolvents, which is |S_P|*|S_\~P| unless predicate_elimination is set to multi) does not exceed the number of clauses before predicate elimination started times this factor.

<a name="opt-protected_prefix"></a>
### `--protected_prefix`

Default `<empty>` · Experimental

Symbols with this prefix are immune against elimination during preprocessing

<a name="opt-random_polarities"></a>
### `--random_polarities` (`-rp`)

Default `off`

As part of preprocessing, randomly (though consistently) flip polarities of non-equality predicates in the whole CNF.

<a name="opt-randomized_preprocessing"></a>
### `--randomized_preprocessing` (`-rpr`)

Default `off`

Make selected preprocessing steps "leaky": under a coin toss, some of their operations are randomly skipped, producing a mixture of half-completed (but still sound) results as a source of noise injection.

<a name="opt-shuffle_input"></a>
### `--shuffle_input` (`-si`)

Default `off`

Randomly shuffle the input problem. (Runs after and thus destroys normalize.)

<a name="opt-sine_affinity_threshold"></a>
### `--sine_affinity_threshold` (`-ssat`)

Default `assumption` · Values `axiom, assumption, conjecture`

The goal affinity threshold by which sine_selection decides what to select from. Every unit has a goal affinity, one of distant axiom &lt; axiom &lt; assumption &lt; conjecture: an input unit gets it from its role (e.g. TPTP axiom, hypothesis, conjecture or negated_conjecture), a derived unit gets the highest affinity among its parents. Units whose affinity is at least the threshold are the seeds of the selection and always kept; the selection is performed on the units strictly below the threshold. So 'assumption' selects among the axioms (affinity at most axiom), 'conjecture' also among what derives from hypotheses, and 'axiom' only among distant axioms, i.e. those read from TPTP include files (the behaviour of the original SInE implementation).

<a name="opt-sine_depth"></a>
### `--sine_depth` (`-sd`)

Default `0`

Limit number of iterations of the transitive closure algorithm that selects formulas based on SInE's D-relation (see SInE description). 0 means no limit, 1 is a maximal limit (least selected axioms), 2 allows two iterations, etc...

<a name="opt-sine_generality_threshold"></a>
### `--sine_generality_threshold` (`-sgt`)

Default `0`

Generality of a symbol is the number of input formulas in which a symbol appears. If the generality of a symbol is smaller than the threshold, it is always included into the D-relation with formulas in which it appears. Note that with the default value (0) this actually never happens. (And with 1, there would be no difference, because the 1 is used up on the occurrence in the already included unit.)

<a name="opt-sine_selection"></a>
### `--sine_selection` (`-ss`)

Default `off` · Values `off, on`

SInE axiom selection. The units whose goal affinity is at least sine_affinity_threshold are initially selected, and the SInE selection is performed on the units below it (by default, on the axioms).

<a name="opt-sine_tolerance"></a>
### `--sine_tolerance` (`-st`)

Default `1`

SInE tolerance parameter (sometimes referred to as 'benevolence'). Has special value of -1.0 (which effectively codes +infinity), but otherwise must be greater or equal 1.0. For each unit, only its least general symbol (let's call its generality g_min) and its symbols with generality up to g_min*tolerance trigger the unit to be included.

<a name="opt-sos"></a>
### `--sos` (`-sos`)

Default `off` · Values `off, on, theory, type_classes`

Set of support strategy. The set-of-support clauses are put directly among active clauses, without performing any inferences between them. If on, these are the input clauses below sos_affinity_threshold (by default, those not derived from hypotheses or the conjecture). If theory, these are the input clauses derived from theory axioms introduced by vampire only (see also sos_theory_limit). If type_classes (higher-order), these are the input clauses below conjecture affinity consisting of type guards only, i.e. of literals C(T1,...,Tn) = \$true/\$false with C a \$o-valued symbol with only type arguments, as the type-class axioms of Sledgehammer's TH1 exports.

<a name="opt-sos_affinity_threshold"></a>
### `--sos_affinity_threshold` (`-sosat`)

Default `assumption` · Values `axiom, assumption, conjecture`

The goal affinity threshold by which sos=on decides what goes to the set of support. Every clause has a goal affinity, one of distant axiom &lt; axiom &lt; assumption &lt; conjecture: an input unit gets it from its role (e.g. TPTP axiom, hypothesis, conjecture or negated_conjecture), a derived clause gets the highest affinity among its parents. Input clauses whose affinity is strictly below the threshold go to the set of support. So 'assumption' sets aside the axioms (affinity at most axiom), 'conjecture' also what derives from hypotheses, and 'axiom' only distant axioms (those read from TPTP include files) and their descendants.

<a name="opt-sos_theory_limit"></a>
### `--sos_theory_limit` (`-sstl`)

Default `0`

When sos=theory, limit the depth of descendants a theory axiom can have.

<a name="opt-sos_total_selection"></a>
### `--sos_total_selection` (`-sosts`)

Default `off`

Select all literals of set-of-support clauses, instead of using the default literal selector.

<a name="opt-theory_axioms"></a>
### `--theory_axioms` (`-tha`)

Default `on` · Values `on, off, some`

Include theory axioms for detected interpreted symbols

<a name="opt-theory_flattening"></a>
### `--theory_flattening` (`-thf`)

Default `off`

Flatten clauses to separate theory and non-theory parts in the input. This is often quickly undone in proof search.

<a name="opt-twee_goal_transformation"></a>
### `--twee_goal_transformation` (`-tgt`)

Default `off` · Values `off, ground, full` · Experimental

Add definitions for `ground` subterms in the conjecture, inspired by Twee. This adds a goal-directed flavour to equational reasoning. `full` is a generalization, where also non-ground subterms are considered.

<a name="opt-twee_skip_arrows"></a>
### `--twee_skip_arrows` (`-tsa`)

Default `on` · Experimental

During twee_goal_transformation, when in HOL, don't introduce definitions for arrow-typed subterms.

<a name="opt-unused_predicate_definition_removal"></a>
### `--unused_predicate_definition_removal` (`-updr`)

Default `on`

Attempt to remove predicate definitions. A predicate definition is a formula of the form ![X1,..,Xn] : (p(X1,..,XN) &lt;=> F) where p is not equality and does not occur in F and X1,..,XN are the free variables of F. If p has only positive (negative) occurrences then &lt;=> in the definition can be replaced by => (&lt;=). If p does not occur in the rest of the problem the definition can be removed.

<a name="sec-op-ref-saturation"></a>
## Saturation

<a name="opt-activation_limit"></a>
### `--activation_limit` (`-al`)

Default `0`

Terminate saturation after this many iterations of the main loop. 0 means no limit.

<a name="opt-age_weight_ratio"></a>
### `--age_weight_ratio` (`-awr`)

Default `1:1`

Ratio in which clauses are being selected for activation i.e. A:W means that for every A clauses selected based on age there will be W selected based on weight. (At most one of A and W can be zero, which means that that queue won't be used at all.)

<a name="opt-ho_split_queue"></a>
### `--ho_split_queue` (`-hsq`)

Default `off`

Turn on clause selection using multiple queues containing different clauses (split by amount of higher-order featues)

<a name="opt-ho_split_queue_appvar_weight"></a>
### `--ho_split_queue_appvar_weight` (`-hsqaw`)

Default `1`

How much should app-var occurrences count in the HO features

<a name="opt-ho_split_queue_cutoffs"></a>
### `--ho_split_queue_cutoffs` (`-hsqc`)

Default `0`

The cutoff-values for the split-queues (the cutoff value for the last queue has to be omitted, as it is always infinity). Any split-queue contains all clauses which are assigned a feature-value less or equal to the cutoff-value of the queue. If no custom value for this option is set, the implementation will use cutoffs 0,4*d,10*d,infinity (where d denotes the theory split queue expected ratio denominator).

<a name="opt-ho_split_queue_lambda_weight"></a>
### `--ho_split_queue_lambda_weight` (`-hsqlw`)

Default `1`

How much should lambda occurrences count in the HO features

<a name="opt-ho_split_queue_layered_arrangement"></a>
### `--ho_split_queue_layered_arrangement` (`-hsql`)

Default `on`

If turned on, use a layered arrangement to split clauses into queues. Otherwise use a tammet-style-arrangement.

<a name="opt-hol_fo_weight"></a>
### `--hol_fo_weight` (`-hfw`)

Default `off`

Make the clause weight used for clause selection first-order-like, i.e. closer to the weight of the clause in a first-order encoding: the sort arguments that the higher-order encoding adds (on applications, lambdas, de Bruijn indices, proxies and choice) and the sort of an equality do not count, while the type arguments of (polymorphic) signature symbols still do; moreover, application nodes count 0 along the spine of a term whose head is a symbol, so f @ a @ b weighs like f(a,b) (they still count 1 each when the head is a variable or a de Bruijn index). Only clause selection is affected (not orderings or simplifications); when on, the early weight-limit checks of lrs are disabled.

<a name="opt-increased_numeral_weight"></a>
### `--increased_numeral_weight` (`-inw`)

Default `off`

This option only applies if the problem has interpreted numbers. The weight of integer constants depends on the logarithm of their absolute value (instead of being 1)

<a name="opt-introduced_symbol_precedence"></a>
### `--introduced_symbol_precedence` (`-isp`)

Default `top` · Values `top, bottom`

Decides where to place symbols introduced during proof search in the symbol precedence

<a name="opt-kbo_admissibility_check"></a>
### `--kbo_admissibility_check`

Default `error` · Values `error, warning` · Experimental

Choose to emit a warning instead of throwing an exception if the weight function and precedence ordering for kbo are not compatible.

<a name="opt-kbo_max_zero"></a>
### `--kbo_max_zero` (`-kmz`)

Default `off` · Experimental

Modifies any kbo_weight_scheme by setting the maximal (by the precedence) function symbol to have weight 0.

<a name="opt-kbo_weight_scheme"></a>
### `--kbo_weight_scheme` (`-kws`)

Default `const` · Values `const, random, arity, inv_arity, arity_squared, inv_arity_squared, precedence, inv_precedence, frequency, inv_frequency` · Experimental

Weight generation schemes from KBO inspired by E. This gets overridden by the function_weights option if used.

<a name="opt-literal_comparison_mode"></a>
### `--literal_comparison_mode` (`-lcm`)

Default `standard` · Values `predicate, reverse, standard`

Vampire uses term orderings which use an ordering of predicates. Standard places equality (and certain other special predicates) first and all others second. Predicate depends on symbol precedence (see symbol_precedence). Reverse reverses the order.

<a name="opt-literal_maximality_aftercheck"></a>
### `--literal_maximality_aftercheck` (`-lma`)

Default `on`

Allows to disable a secondary (literal maximality) ordering check (in the superposition calculus) after a substitution is applied. The check costs something but sometimes helps to skip some generating inferences

<a name="opt-lookahaed_delay"></a>
### `--lookahaed_delay` (`-lsd`)

Default `0`

Delay the use of lookahead selection by this many selections the idea is that lookahead selection may behave erratically at the start

<a name="opt-nongoal_weight_affinity_threshold"></a>
### `--nongoal_weight_affinity_threshold` (`-nwat`)

Default `conjecture` · Values `axiom, assumption, conjecture`

The goal affinity threshold by which nongoal_weight_coefficient decides what counts as goal. Every clause has a goal affinity, one of distant axiom &lt; axiom &lt; assumption &lt; conjecture: an input unit gets it from its role (e.g. TPTP axiom, hypothesis, conjecture or negated_conjecture), a derived clause gets the highest affinity among its parents. Clauses whose affinity is at least the threshold count as goal; all the others count as non-goal and have their weight for clause selection multiplied by nongoal_weight_coefficient. So 'conjecture' makes only the (negated) conjecture and its descendants goal, 'assumption' adds what derives from hypotheses, and 'axiom' leaves only distant axioms (those read from TPTP include files) and their descendants on the non-goal side.

<a name="opt-nongoal_weight_coefficient"></a>
### `--nongoal_weight_coefficient` (`-nwc`)

Default `10`

coefficient that will multiply the weight of non-goal clauses (see nongoal_weight_affinity_threshold for what counts as goal)

<a name="opt-positive_literal_split_queue"></a>
### `--positive_literal_split_queue` (`-plsq`)

Default `off`

Turn on experiments: clause selection with multiple queues containing different clauses (split by number of positive literals in clause)

<a name="opt-positive_literal_split_queue_cutoffs"></a>
### `--positive_literal_split_queue_cutoffs` (`-plsqc`)

Default `0`

The cutoff-values for the positive-literal-split-queues (the cutoff value for the last queue is omitted, since it has to be infinity).

<a name="opt-positive_literal_split_queue_layered_arrangement"></a>
### `--positive_literal_split_queue_layered_arrangement` (`-plsql`)

Default `off`

If turned on, use a layered arrangement to split clauses into queues. Otherwise use a tammet-style-arrangement.

<a name="opt-positive_literal_split_queue_ratios"></a>
### `--positive_literal_split_queue_ratios` (`-plsqr`)

Default `1,4`

The ratios for picking clauses from the positive-literal-split-queues using weighted round robin. If a queue is empty, the clause will be picked from the next non-empty queue to the right. Note that this option implicitly also sets the number of queues.

<a name="opt-random_awr"></a>
### `--random_awr` (`-rawr`)

Default `off` · Experimental

Respecting age_weight_ratio, always choose the next clause selection queue probabilistically (rather than deterministically).

<a name="opt-random_traversals"></a>
### `--random_traversals` (`-rtra`)

Default `off` · Experimental

<a name="opt-saturation_algorithm"></a>
### `--saturation_algorithm` (`-sa`)

Default `lrs` · Values `discount, fmb, lrs, otter, z3`

Select the saturation algorithm:
- discount:
- otter:
- limited resource:
- fmb : finite model building for satisfiable problems.
- z3 : pass the preprocessed problem to z3, will terminate if the resulting problem is not ground.
z3 and fmb aren't influenced by options for the saturation algorithm, apart from those under the relevant heading

<a name="opt-selection"></a>
### `--selection` (`-s`)

Default `10`

Selection methods 2,3,4,10,11 are complete by virtue of extending Maximal i.e. they select the best among maximal. Methods 1002,1003,1004,1010,1011 relax this restriction and are therefore not complete.
0     - Total (select everything)
1     - Maximal
2     - ColoredFirst, MaximalSize then Lexicographical
3     - ColoredFirst, NoPositiveEquality, LeastTopLevelVariables,
LeastDistinctVariables then Lexicographical
4     - ColoredFirst, NoPositiveEquality, LeastTopLevelVariables,
LeastVariables, MaximalSize then Lexicographical
10    - ColoredFirst, NegativeEquality, MaximalSize, Negative then Lexicographical
11    - Lookahead
666   - Random
1002  - Incomplete version of 2
1003  - Incomplete version of 3
1004  - Incomplete version of 4
1010  - Incomplete version of 10
1011  - Incomplete version of 11
1666  - Incomplete version of 666
Or negated, which means that reversePolarity is true i.e. for selection we treat all negative non-equality literals as positive and vice versa (can only apply to non-equality literals).

<a name="opt-sine_level_split_queue"></a>
### `--sine_level_split_queue` (`-slsq`)

Default `off`

Turn on experiments: clause selection with multiple queues containing different clauses (split by sine-level of clause)

<a name="opt-sine_level_split_queue_cutoffs"></a>
### `--sine_level_split_queue_cutoffs` (`-slsqc`)

Default `0`

The cutoff-values for the sine-level-split-queues (the cutoff value for the last queue is omitted, since it has to be infinity).

<a name="opt-sine_level_split_queue_layered_arrangement"></a>
### `--sine_level_split_queue_layered_arrangement` (`-slsql`)

Default `on`

If turned on, use a layered arrangement to split clauses into queues. Otherwise use a tammet-style-arrangement.

<a name="opt-sine_level_split_queue_ratios"></a>
### `--sine_level_split_queue_ratios` (`-slsqr`)

Default `1,1`

The ratios for picking clauses from the sine-level-split-queues using weighted round robin. If a queue is empty, the clause will be picked from the next non-empty queue to the right. Note that this option implicitly also sets the number of queues.

<a name="opt-sine_to_age"></a>
### `--sine_to_age` (`-s2a`)

Default `off`

Use SInE levels to postpone introducing clauses more distant from the conjecture to proof search by artificially making them younger (age := sine_level).

<a name="opt-sine_to_age_generality_threshold"></a>
### `--sine_to_age_generality_threshold` (`-s2agt`)

Default `0`

Like sine_generality_threshold but influences sine_to_age, sine_to_pred_levels, and sine_level_split_queue rather than sine_selection.

<a name="opt-sine_to_age_tolerance"></a>
### `--sine_to_age_tolerance` (`-s2at`)

Default `1`

Like sine_tolerance but influences sine_to_age, sine_to_pred_levels, and sine_level_split_queue rather than sine_selection. Has special value of -1.0, but otherwise must be greater or equal 1.0.

<a name="opt-sine_to_pred_levels"></a>
### `--sine_to_pred_levels` (`-s2pl`)

Default `off` · Values `no, off, on`

Assign levels to predicate symbols as they are used to trigger axioms during SInE computation. Then use them as predicateLevels determining the ordering. 'on' means conjecture symbols are larger, 'no' means the opposite. (equality keeps its standard lowest level).

<a name="opt-symbol_precedence"></a>
### `--symbol_precedence` (`-sp`)

Default `frequency` · Values `arity, occurrence, reverse_arity, unary_first, const_max, const_min, scramble, frequency, unary_frequency, const_frequency, reverse_frequency, reverse_occurrence`

Vampire uses term orderings which require a precedence relation between symbols.
Arity orders symbols by their arity (and reverse_arity takes the reverse of this) and occurrence orders symbols by the order they appear in the problem, the first one seen becoming the smallest (reverse_occurrence takes the reverse of this, which notably puts the symbols introduced during preprocessing -- the Skolems and the formula names -- at the bottom rather than above every input symbol). Then we have a few precedence generating schemes adopted from E: frequency - sort by frequency making rare symbols large, reverse does the opposite, (For the weighted versions, each symbol occurrence counts as many times as is the length of the clause in which it occurs.) unary_first is like arity, except that unary symbols are maximal (and ties are broken by frequency), unary_frequency is like frequency, except that unary symbols are maximal, const_max makes constants the largest, then falls back to arity, const_min makes constants the smallest, then falls back to reverse_arity, const_frequency makes constants the smallest, then falls back to frequency.

<a name="opt-term_ordering"></a>
### `--term_ordering` (`-to`)

Default `auto_kbo` · Values `auto_kbo, kbo, qkbo, lakbo, lpo, incomp`

The term ordering used by Vampire to orient equations and order literals.
possible values:
- auto_kbo: boils down to kbo for non-theory problems and to qkbo, whenever alasca (on by default) kicks in
- kbo: Knuth-Bendix Ordering
- qkbo: QKBO ordering as described in the TACAS 2023 paper "ALASCA: Reasoning in Quantified Linear Arithmetic"
- lpo: Lexicographical Path Ordering
- lakbo: similar to QKBO but for mixed integer-real arithmetic. this option is experimental

<a name="opt-theory_split_queue"></a>
### `--theory_split_queue` (`-thsq`)

Default `off`

Turn on clause selection using multiple queues containing different clauses (split by amount of theory reasoning)

<a name="opt-theory_split_queue_cutoffs"></a>
### `--theory_split_queue_cutoffs` (`-thsqc`)

Default `0`

The cutoff-values for the split-queues (the cutoff value for the last queue has to be omitted, as it is always infinity). Any split-queue contains all clauses which are assigned a feature-value less or equal to the cutoff-value of the queue. If no custom value for this option is set, the implementation will use cutoffs 0,4*d,10*d,infinity (where d denotes the theory split queue expected ratio denominator).

<a name="opt-theory_split_queue_expected_ratio_denom"></a>
### `--theory_split_queue_expected_ratio_denom` (`-thsqd`)

Default `8`

The denominator n such that we expect the final proof to have a ratio of theory-axioms to all-axioms of 1/n.

<a name="opt-theory_split_queue_layered_arrangement"></a>
### `--theory_split_queue_layered_arrangement` (`-thsql`)

Default `on`

If turned on, use a layered arrangement to split clauses into queues. Otherwise use a tammet-style-arrangement.

<a name="opt-theory_split_queue_ratios"></a>
### `--theory_split_queue_ratios` (`-thsqr`)

Default `1,1`

The ratios for picking clauses from the split-queues using weighted round robin. If a queue is empty, the clause will be picked from the next non-empty queue to the right. Note that this option implicitly also sets the number of queues.

<a name="opt-type_guard_selection"></a>
### `--type_guard_selection` (`-tgs`)

Default `off`

Postpone the selection of non-ground type guards (higher-order): a literal C(T1,...,Tn) = \$true/\$false with C a \$o-valued symbol with only type arguments (the type-class predicates of Sledgehammer's TH1 exports) and some T_i non-ground is only selected if no other literal of the clause can be. Selecting such a guard instantiates the type through the class axioms, once for every instance of the class. This overrides the selection function and is incomplete.

<a name="sec-op-ref-lrs-specific"></a>
## LRS Specific

<a name="opt-lrs_estimate_correction_coef"></a>
### `--lrs_estimate_correction_coef` (`-lecc`)

Default `1`

Make lrs more (&lt;1.0) or less (>1.0) aggressive by multiplying by this coef its estimate of how many clauses are still reachable.

<a name="opt-lrs_first_time_check"></a>
### `--lrs_first_time_check` (`-lftc`)

Default `5`

Percentage of time limit at which the LRS algorithm will for the first time estimate the number of reachable clauses.

<a name="opt-lrs_load_trace_file"></a>
### `--lrs_load_trace_file` (`-lltf`)

Default `<empty>`

When set, vampire will load a previously saved trace of decistions of the LRS estimate module, which be used instead of the module's logic to guide the estimates.

<a name="opt-lrs_preemptive_deletes"></a>
### `--lrs_preemptive_deletes` (`-lpd`)

Default `on`

If false, LRS will not use limits to delete clauses entering passive. (Only the retroactive deletes might apply.)

<a name="opt-lrs_retroactive_deletes"></a>
### `--lrs_retroactive_deletes` (`-lrd`)

Default `off`

Not only deleted new clauses that exceed current estimated limits in passive, but also visit active and passive and delete clauses that exceed the new limit or would only generate children exceeding the limit.

<a name="opt-lrs_save_trace_file"></a>
### `--lrs_save_trace_file` (`-lstf`)

Default `<empty>`

When set, vampire will output a trace of decistions in the LRS estimate module, which can be used to reproduce a lucky run.

<a name="opt-lrs_weight_limit_only"></a>
### `--lrs_weight_limit_only` (`-lwlo`)

Default `off`

If off, the lrs sets both age and weight limit according to clause reachability, otherwise it sets the age limit to 0 and only the weight limit reflects reachable clauses

<a name="opt-simulated_instruction_limit"></a>
### `--simulated_instruction_limit` (`-sil`)

Default `0`

Instruction limit (in millions) of executed instructions for the purpose of reachability estimations of the LRS saturation algorithm (if 0, the actual instruction limit is used)

<a name="opt-simulated_time_limit"></a>
### `--simulated_time_limit` (`-stl`)

Default `0d`

Time limit in seconds for the purpose of reachability estimations of the LRS saturation algorithm (if 0, the actual time limit is used)

<a name="sec-op-ref-theories"></a>
## Theories

<a name="opt-arithmetic_subterm_generalizations"></a>
### `--arithmetic_subterm_generalizations` (`-asg`)

Default `off` · Values `force, cautious, off`

Enables various generalization rules for arithmetic terms as described in the paper Making Theory Reasoning Simpler ( https://easychair.org/publications/preprint/K2hb ).           In some rare cases the conclusion may be not strictly simpler than the hypothesis. With `force` we ignore these cases, violating the ordering and just simplifying           anyways. With `cautious` we will generate a new clause instead of simplifying in these cases.

<a name="opt-cancellation"></a>
### `--cancellation` (`-canc`)

Default `off` · Values `force, cautious, off`

Enables the rule cancellation around additions as described in the paper Making Theory Reasoning Simpler ( https://easychair.org/publications/preprint/K2hb ).                                 In some rare cases the conclusion may be not strictly simpler than the hypothesis. With `force` we ignore these cases, violating the ordering and just simplifying                                 anyways. With `cautious` we will generate a new clause instead of simplifying in these cases.

<a name="opt-evaluation"></a>
### `--evaluation` (`-ev`)

Default `simple` · Values `off, simple, force, cautious` · Experimental

Chooses the algorithm used to simplify interpreted integer, rational, and real terms.                                      - simple: will only evaluate expressions built from interpreted constants only.    - cautious: will evaluate abstract expressions to a weak polynomial normal form. This is more powerful but may fail in some rare cases where the resulting polynomial is not strictly smaller than the initial one wrt. the simplification ordering. In these cases a new clause with the normal form term will be added to the search space instead of replacing the original clause.      - force: same as `cautious`, but ignoring the simplification ordering and replacing the hypothesis with the normal form clause in any case.

<a name="opt-gaussian_variable_elimination"></a>
### `--gaussian_variable_elimination` (`-gve`)

Default `off` · Values `force, cautious, off`

```text
Enable the immediate simplification "Gaussian Variable Elimination":

s != t \/ C[X]
--------------  if s != t can be rewritten to X != r
    C[r]

Example:

6 * X0 != 2 * X1 | p(X0, X1)
-------------------------------
  p(2 * X1 / 6, X1)

For a more detailed description see the paper Making Theory Reasoning Simpler ( https://easychair.org/publications/preprint/K2hb ).           In some rare cases the conclusion may be not strictly simpler than the hypothesis. With `force` we ignore these cases, violating the ordering and just simplifying           anyways. With `cautious` we will generate a new clause instead of simplifying in these cases.
```

<a name="opt-instantiation"></a>
### `--instantiation` (`-inst`)

Default `off`

Heuristically instantiate variables. Often wastes a lot of effort. Consider using thi instead.

<a name="opt-normalize_inequalities"></a>
### `--normalize_inequalities` (`-norm_ineq`)

Default `off`

Enable normalizing of inequalities like s &lt; t ==> 0 &lt; t - s.

<a name="opt-push_unary_minus"></a>
### `--push_unary_minus` (`-pum`)

Default `off`

Enable the immediate simplifications:
-(t + s) ==> -t + -s
-(-t) ==> t

<a name="opt-term_algebra_acyclicity"></a>
### `--term_algebra_acyclicity` (`-tac`)

Default `off` · Values `off, axiom, rule, light`

Activates the cyclicity rule for term algebras (such as algebraic datatypes in SMT-LIB):
- off : the cyclicity rule is not enforced (this is sound but incomplete)
- axiom : the cyclicity rule is axiomatized with a transitive predicate describing the subterm relation over terms
- rule : the cyclicity rule is enforced by a specific hyper-resolution rule
- light : the cyclicity rule is enforced by rule generating disequality between a term and its known subterms

<a name="opt-term_algebra_exhaustiveness_axiom"></a>
### `--term_algebra_exhaustiveness_axiom` (`-taea`)

Default `on`

Enable term algebra exhaustiveness axiom

<a name="opt-term_algebra_rules"></a>
### `--term_algebra_rules` (`-tar`)

Default `on`

```text
Activates some rules that improve reasoning with term algebras (such as algebraic datatypes in SMT-LIB):
If the problem does not contain any term algebra symbols, activating this options has no effect
- distinctness rule:
f(...) = g(...) \/ A
--------------------
          A
where f and g are distinct term algebra constructors
- distinctness tautology deletion: clauses of the form f(...) ~= g(...) \/ A are deleted
- injectivity rule:
f(s1 ... sn) = f(t1 ... tn) \/ A
--------------------------------
         s1 = t1 \/ A
               ...
         sn = tn \/ A
```

<a name="opt-theory_instantiation"></a>
### `--theory_instantiation` (`-thi`)

Default `off` · Values `off, all, strong, neg_eq, overlap, full, new`

```text

Enables theory instantiation rule:
T[x_1, ..., x_n] \/ C[x_1, ..., x_n]
-------------------------------------
           C[t_1, ..., t_n]
where
 -  T[x_1, ..., x_n] is a pure theory clause
 - ~T[t_1, ...., t_n] is valid

The rule uses an smt solver (i.e. z3 atm) to find t_1...t_n that satisfy the requirement for the rule.

The different option values define the behaviour of which theory literals to select.
- all    : hmmm.. what could that mean?!
- neg_eq : only negative equalities
- strong : interpreted predicates, but no positive equalities
- overlap: all literals that contain variables that are also contained in a strong literal
- new    : deprecated
- full   : deprecated
```

<a name="opt-theory_instantiation_generalisation"></a>
### `--theory_instantiation_generalisation` (`-thigen`)

Default `off` · Experimental

Enable retrieval of generalised instances in theory instantiation. This can help with datatypes but requires thi to call the smt solver twice.

An example of such a generalisation is:
first(x) > 0 \/ P[x]
====================
P[(-1, y)]

instead of the more concrete instance
first(x) > 0 \/ P[x]
====================
P[(-1, 0)]

<a name="opt-theory_instantiation_tautology_deletion"></a>
### `--theory_instantiation_tautology_deletion` (`-thitd`)

Default `off` · Experimental

Enable deletion of tautology theory subclauses detected via theory instantiation.

<a name="opt-unification_with_abstraction"></a>
### `--unification_with_abstraction` (`-uwa`)

Default `auto` · Values `auto, off, interpreted_only, one_side_interpreted, one_side_constant, all, ground, func_ext, alasca_one_interp, alasca_can_abstract, alasca_main, alasca_main_floor, hol`

During unification, if two terms s and t fail to unify we will introduce a constraint s!=t and carry on. For example, resolving p(1) \/ C with \~p(a+2) would produce C \/ 1 !=a+2. This is controlled by a check on the terms. The expected use case is in theory reasoning. The possible values are:- auto: boils down to off for non-theory problems, and to alasca_main whenever alasca (on by default) kicks in (except under alasca_integer_conversion, when it becomes alasca_main_floor)
- off: do not introduce a constraint
- interpreted_only: only if s and t have interpreted top symbols
- one_side_interpreted: only if one of s or t have interpreted top symbols
- one_side_constant: only if one of s or t is an interpreted constant (e.g. a number)
- all: always apply
- ground: only if both s and t are ground
- alasca_one_interp, alasca_can_abstract, alasca_main: strategies used for the real-arithmetic version of alasca. these are described in  the LPAR2023 paper  "Refining Unification with Abstraction"- alasca_main_floor: an extension of the alasca_main strategy to work with mixed integer-real arithmetic. this option is experimental
- hol: introduce constraints for all higher-order parts whose unification is undecidable
See Unification with Abstraction and Theory Instantiation in Saturation-Based Reasoning for further details.

<a name="opt-use_ac_eval"></a>
### `--use_ac_eval` (`-uace`)

Default `off`

Evaluate associative and commutative operators e.g. + and *.

<a name="sec-op-ref-induction"></a>
## Induction

<a name="opt-induction"></a>
### `--induction` (`-ind`)

Default `none` · Values `none, struct, int, both`

Apply structural and/or integer induction on datatypes and integers.

<a name="opt-induction_gen"></a>
### `--induction_gen` (`-indgen`)

Default `off`

Apply induction with generalization (on both all & selected occurrences)

<a name="opt-induction_goal_clauses_only"></a>
### `--induction_goal_clauses_only` (`-indgco`)

Default `off`

Induct only on clauses derived from the goal

<a name="opt-induction_ground_only"></a>
### `--induction_ground_only` (`-indgo`)

Default `on`

Apply induction only on ground literals vs. literals with at most one free variable

<a name="opt-induction_max_depth"></a>
### `--induction_max_depth` (`-indmd`)

Default `0`

Set maximum depth of induction where 0 means no max.

<a name="opt-induction_neg_only"></a>
### `--induction_neg_only` (`-indn`)

Default `on`

Only apply induction to negative literals

<a name="opt-induction_on_active_occurrences"></a>
### `--induction_on_active_occurrences` (`-indao`)

Default `off`

Only use induction terms from active occurrences, generalize over active occurrences

<a name="opt-induction_on_complex_terms"></a>
### `--induction_on_complex_terms` (`-indoct`)

Default `off`

Apply induction on complex (ground) terms vs. only on constants

<a name="opt-induction_skolem_only"></a>
### `--induction_skolem_only` (`-indso`)

Default `off`

Induct only on terms containing Skolems

<a name="opt-induction_strengthen_hypothesis"></a>
### `--induction_strengthen_hypothesis` (`-indstrhyp`)

Default `off`

Strengthen induction formulas with the remaining skolem constants replaced with universally quantified variables in hypotheses

<a name="opt-induction_unit_only"></a>
### `--induction_unit_only` (`-indu`)

Default `on`

Only apply induction to unit clauses

<a name="opt-int_induction_default_bound"></a>
### `--int_induction_default_bound` (`-intinddb`)

Default `off`

Always apply integer induction with bound 0

<a name="opt-int_induction_interval"></a>
### `--int_induction_interval` (`-intindint`)

Default `both` · Values `infinite, finite, both`

Whether integer induction is applied over infinite or finite intervals, or both

<a name="opt-int_induction_kind"></a>
### `--int_induction_kind` (`-iik`)

Default `one` · Values `one, two, all`

The kind of integer induction applied

<a name="opt-int_induction_strictness_comp"></a>
### `--int_induction_strictness_comp` (`-intindstcomp`)

Default `toplevel_not_in_other` · Values `none, toplevel_not_in_other, only_one_occurrence, not_in_both, always`

Exclude induction term t/literal l combinations from integer induction.
Induction is not applied to _comparison_ literals l:
- none: no exclusion
- toplevel_not_in_other: t is a top-level argument of l,
but it does not occur in the other argument of l
- only_one_occurrence: t has only one occurrence in l
- not_in_both: t does not occur in both arguments of l
- always: induction on l is not allowed at all

<a name="opt-int_induction_strictness_eq"></a>
### `--int_induction_strictness_eq` (`-intindsteq`)

Default `none` · Values `none, toplevel_not_in_other, only_one_occurrence, not_in_both, always`

Exclude induction term t/literal l combinations from integer induction.
Induction is not applied to _equality_ literals l:
- none: no exclusion
- toplevel_not_in_other: t is a top-level argument of l,
but it does not occur in the other argument of l
- only_one_occurrence: t has only one occurrence in l
- not_in_both: t does not occur in both arguments of l
- always: induction on l is not allowed at all

<a name="opt-int_induction_strictness_term"></a>
### `--int_induction_strictness_term` (`-intindstterm`)

Default `interpreted_constant` · Values `none, interpreted_constant, no_skolems`

Exclude induction term t/literal l combinations from integer induction.
Induction is not applied to the induction term t:
- none: no exclusion
- interpreted_constant: t is an interpreted constant
- no_skolems: t does not contain a skolem function

<a name="opt-max_induction_gen_subset_size"></a>
### `--max_induction_gen_subset_size` (`-indgenss`)

Default `3`

Set maximum number of occurrences of the induction term to be generalized, where 0 means no max. (Regular induction will be applied without this restriction.)

<a name="opt-non_unit_induction"></a>
### `--non_unit_induction` (`-nui`)

Default `off`

Induction on certain clauses or clause sets instead of just unit clauses

<a name="opt-structural_induction_kind"></a>
### `--structural_induction_kind` (`-sik`)

Default `one` · Values `one, two, three, recursion, all`

The kind of structural induction applied

<a name="sec-op-ref-inferences"></a>
## Inferences

<a name="opt-abstracting_linear_arithmetic_superposition_calculus"></a>
### `--abstracting_linear_arithmetic_superposition_calculus` (`-alasca`)

Default `off`

Enables the Linear Arithmetic Superposition CAlculus, a calculus for linear real arithmetic with uninterpretd functions. It is described in the LPAR2023 paper "ALASCA: Reasoning in Quantified Linear Arithmetic"

<a name="opt-alasca_abstraction"></a>
### `--alasca_abstraction` (`-alascaa`)

Default `off` · Experimental

Enables the alasca abstraction rule. This is an experimental rule not yet finished.

<a name="opt-alasca_demodulation"></a>
### `--alasca_demodulation` (`-alasca_demod`)

Default `off` · Experimental

Enables the linear arithmetic demodulation rule

<a name="opt-alasca_strong_normalziation"></a>
### `--alasca_strong_normalziation` (`-alasca_sn`)

Default `off`

enables stronger normalizations for inequalities:
s >= 0 ==> s > 0 \/  s == 0
s != 0 ==> s > 0 \/ -s  > 0

<a name="opt-backward_demodulation"></a>
### `--backward_demodulation` (`-bd`)

Default `off` · Values `all, off, preordered`

```text
Oriented rewriting of kept clauses by newly derived unit equalities
s = t     L[sθ] \/ C
---------------------   where sθ > tθ (replaces RHS)
 L[tθ] \/ C
```

<a name="opt-backward_subsumption"></a>
### `--backward_subsumption` (`-bs`)

Default `off` · Values `off, on, unit_only`

Perform subsumption deletion of kept clauses by newly derived clauses. Unit_only means that the subsumption will be performed only by unit clauses

<a name="opt-backward_subsumption_demodulation"></a>
### `--backward_subsumption_demodulation` (`-bsd`)

Default `off`

Perform backward subsumption demodulation.

<a name="opt-backward_subsumption_demodulation_max_matches"></a>
### `--backward_subsumption_demodulation_max_matches` (`-bsdmm`)

Default `0`

Maximum number of multi-literal matches to consider in backward subsumption demodulation. 0 means to try all matches (until first success).

<a name="opt-backward_subsumption_resolution"></a>
### `--backward_subsumption_resolution` (`-bsr`)

Default `off` · Values `off, on, unit_only`

Perform subsumption resolution on kept clauses using newly derived clauses. Unit_only means that the subsumption resolution will be performed only by unit clauses

<a name="opt-binary_resolution"></a>
### `--binary_resolution` (`-br`)

Default `on`

```text
Standard binary resolution i.e.
C \/ t     D \/ s
---------------------
(C \/ D)θ
where θ = mgu(t,-s) and t selected
```

<a name="opt-code_tree_subsumption"></a>
### `--code_tree_subsumption` (`-cts`)

Default `on` · Experimental

Use code tree implementation of forward subsumption and subsumption resolution.

<a name="opt-condensation"></a>
### `--condensation` (`-cond`)

Default `off` · Values `fast, off, on`

Perform condensation. If 'fast' is specified, we only perform condensations that are easy to check for.

<a name="opt-demodulation_only_equational"></a>
### `--demodulation_only_equational` (`-doe`)

Default `off` · Experimental

Disables demodulation of non-equational literals. In combination with -ins > 0 simulates the effect of Waldmeister's `Enlarging the Hypothesis` trick.

<a name="opt-demodulation_redundancy_check"></a>
### `--demodulation_redundancy_check` (`-drc`)

Default `encompass` · Values `off, ordering, encompass, labeled`

```text
The following cases of backward and forward demodulation do not preserve completeness:
s = t     s = t1 \/ C 	 s = t     s != t1 \/ C
--------------------- 	 ---------------------
t = t1 \/ C 		 t != t1 \/ C
where t > t1 and s = t > C (RHS replaced)
With `labeled`, we have `encompass` but we also demodulate one equation with another (equally general but incomparable) equation if one was generated earlier (labeled smaller).With `encompass`, we treat demodulations (both forward and backward) as encompassment demodulations (as defined by Duarte and Korovin in 2022's IJCAR paper).
With `ordering`, we check this condition and don't demodulate if we could violate completeness.
With `off`, we skip the checks, save time, but become incomplete.
```

<a name="opt-equational_tautology_removal"></a>
### `--equational_tautology_removal` (`-etr`)

Default `off`

A reduction which uses congruence closure to remove logically valid clauses.

<a name="opt-extensionality_allow_pos_eq"></a>
### `--extensionality_allow_pos_eq` (`-eape`)

Default `on`

If extensionality resolution equals filter, this dictates whether we allow other positive equalities when recognising extensionality clauses

<a name="opt-extensionality_max_length"></a>
### `--extensionality_max_length` (`-erml`)

Default `0`

Sets the maximum length (number of literals) an extensionality clause can have when doing recognition for extensionality resolution. If zero there is no maximum.

<a name="opt-extensionality_resolution"></a>
### `--extensionality_resolution` (`-er`)

Default `off` · Values `filter, known, off`

```text
Turns on the following inference rule:
  x=y \/ C    s != t \/ D
  -----------------------
  C{x → s, y → t} \/ D
Where s!=t is selected in s!=t \/D and x=y \/ C is a recognised as an extensionality clause - how clauses are recognised depends on the value of this option.
If filter we attempt to recognise all extensionality clauses i.e. those that have exactly one X=Y, no inequality of the same sort as X-Y (and optionally no equality except X=Y, see extensionality_allow_pos_eq).
If known we only recognise a known set of extensionality clauses. At the moment this includes the standard and subset-based formulations of the set extensionality axiom, as well as the array extensionality axiom.
```

<a name="opt-fool_paramodulation"></a>
### `--fool_paramodulation` (`-foolp`)

Default `off`

```text
Turns on the following inference rule:
        C[s]
--------------------,
C[true] \/ s = false
where s is a boolean term that is not a variable, true or false, C[true] is the C clause with s substituted by true. This rule is needed for efficient treatment of boolean terms.
```

<a name="opt-forward_demodulation"></a>
### `--forward_demodulation` (`-fd`)

Default `all` · Values `all, off, preordered`

```text
Oriented rewriting of newly derived clauses by kept unit equalities
s = t     L[sθ] \/ C
---------------------  where sθ > tθ
 L[tθ] \/ C
If 'preordered' is set, only equalities s = t where s > t are used for rewriting.
```

<a name="opt-forward_demodulation_term_ordering_diagrams"></a>
### `--forward_demodulation_term_ordering_diagrams` (`-fdtod`)

Default `on`

Use term ordering diagrams (TODs) to runtime specialize post-ordering checks in forward demodulation.

<a name="opt-forward_ground_joinability"></a>
### `--forward_ground_joinability` (`-fgj`)

Default `off`

Perform forward ground joinability.

<a name="opt-forward_literal_rewriting"></a>
### `--forward_literal_rewriting` (`-flr`)

Default `off`

Perform forward literal rewriting.

<a name="opt-forward_subsumption"></a>
### `--forward_subsumption` (`-fs`)

Default `on`

Perform forward subsumption deletion.

<a name="opt-forward_subsumption_demodulation"></a>
### `--forward_subsumption_demodulation` (`-fsd`)

Default `off`

Perform forward subsumption demodulation.

<a name="opt-forward_subsumption_demodulation_max_matches"></a>
### `--forward_subsumption_demodulation_max_matches` (`-fsdmm`)

Default `0`

Maximum number of multi-literal matches to consider in forward subsumption demodulation. 0 means to try all matches (until first success).

<a name="opt-forward_subsumption_resolution"></a>
### `--forward_subsumption_resolution` (`-fsr`)

Default `on`

Perform forward subsumption resolution.

<a name="opt-function_definition_introduction"></a>
### `--function_definition_introduction` (`-fdi`)

Default `0`

If non-zero, introduces function definitions with generalisation for repeated compound terms in the active set. For example, if f(a, g(a)) and f(b, g(b)) occur frequently, we might define d(X) = f(X, g(X)). The parameter value 'n' is a threshold: terms that occur more than n times have a definition created.

<a name="opt-function_definition_rewriting"></a>
### `--function_definition_rewriting` (`-fnrw`)

Default `off`

Use function definitions as rewrite rules with the intended orientation rather than the term ordering one

<a name="opt-global_subsumption"></a>
### `--global_subsumption` (`-gs`)

Default `off`

Perform global subsumption. Use a set of groundings of generated clauses G to replace C \/ L by C if the grounding of C is implied by G. A SAT solver is used for ground reasoning.

<a name="opt-inner_rewriting"></a>
### `--inner_rewriting` (`-irw`)

Default `off`

C[t_1] | t1 != t2 ==> C[t_2] | t1 != t2 when t1>t2

<a name="opt-partial_redundancy_avatar_constraints"></a>
### `--partial_redundancy_avatar_constraints` (`-prac`)

Default `off`

Strengthen partial redundancy with AVATAR constraints.

<a name="opt-partial_redundancy_check"></a>
### `--partial_redundancy_check` (`-prc`)

Default `off`

Skip generating inferences on clause instances on which we already performed a simplifying inference.

<a name="opt-partial_redundancy_literal_constraints"></a>
### `--partial_redundancy_literal_constraints` (`-prlc`)

Default `off`

Strengthen partial redundancy with literals from clauses.

<a name="opt-partial_redundancy_ordering_constraints"></a>
### `--partial_redundancy_ordering_constraints` (`-proc`)

Default `off`

Strengthen partial redundancy with ordering constraints.

<a name="opt-randomized_simplifications"></a>
### `--randomized_simplifications` (`-rsi`)

Default `off`

Make selected saturation-loop simplifications (including AVATAR splitting) "leaky": under a coin toss, some of their candidate operations are randomly skipped, as a source of noise injection.

<a name="opt-simultaneous_superposition"></a>
### `--simultaneous_superposition` (`-sims`)

Default `on`

Rewrite the whole RHS clause during superposition, not just the target literal.

<a name="opt-subsumption_equality_resolution"></a>
### `--subsumption_equality_resolution` (`-ser`)

Default `off`

Similar to subsumption resolution but uses the implicit x = x clause to resolve a literal.

<a name="opt-superposition"></a>
### `--superposition` (`-sup`)

Default `on`

Control superposition. Turning off this core inference leads to an incomplete calculus on equational problems.

<a name="opt-superposition_from_variables"></a>
### `--superposition_from_variables` (`-sfv`)

Default `on`

Perform superposition from variables.

<a name="opt-unification_with_abstraction_fixed_point_iteration"></a>
### `--unification_with_abstraction_fixed_point_iteration` (`-uwa_fpi`)

Default `off`

The order in which arguments are being processed in unification with absraction can yield different results. i.e. unnecessary unifiers. This can be resolved by applying unification with absraction multiple times. This option enables this fixed point iteration. For details have a look at the paper "Refining Unification with Abstraction" from LPAR 2023.

<a name="opt-unit_resulting_resolution"></a>
### `--unit_resulting_resolution` (`-urr`)

Default `off` · Values `ec_only, off, on, full`

Uses unit resulting resolution only to derive empty clauses (may be useful for splitting). 'ec_only' only derives empty clauses, 'on' does everything (but implements a heuristic to skip deriving more than one empty clause), 'full' ignores this heuristic and is thus complete also under AVATAR.

<a name="opt-virtual_integer_real_arithmetic_substitution"></a>
### `--virtual_integer_real_arithmetic_substitution` (`-viras`)

Default `on` · Experimental

Enables the VIRAS quantifier elimination to be used in ALASCA. The VIRAS method is explained in the LPAR2024 paper "VIRAS: Conflict-Driven Quantifier Elimination for Integer-Real Arithmetic"

<a name="sec-op-ref-avatar"></a>
## AVATAR

<a name="opt-avatar"></a>
### `--avatar` (`-av`)

Default `on`

Use AVATAR splitting.

<a name="opt-avatar_add_complementary"></a>
### `--avatar_add_complementary` (`-aac`)

Default `ground` · Values `ground, none`

<a name="opt-avatar_congruence_closure"></a>
### `--avatar_congruence_closure` (`-acc`)

Default `off`

Use a congruence closure decision procedure on top of the AVATAR SAT solver. This ensures that models produced by AVATAR satisfy the theory of uninterpreted functions.

<a name="opt-avatar_delete_deactivated"></a>
### `--avatar_delete_deactivated` (`-add`)

Default `large` · Values `on, large, off`

<a name="opt-avatar_literal_polarity_advice"></a>
### `--avatar_literal_polarity_advice` (`-alpa`)

Default `none` · Values `false, true, none, random`

Override SAT-solver's default polarity/phase setting for variables abstracting clause components.

<a name="opt-avatar_minimize_model"></a>
### `--avatar_minimize_model` (`-amm`)

Default `on`

Minimize the SAT-solver model by replacing concrete values with don't-cares provided the sat clauses remain provably satisfied by the partial model.

<a name="opt-avatar_nonsplittable_components"></a>
### `--avatar_nonsplittable_components` (`-anc`)

Default `known` · Values `all, all_dependent, known, none`

Decide what to do with a nonsplittable component:
-known: SAT clauses will be learnt from non-splittable clauses that have corresponding components (if there is a component C with name SAT l, clause C | {l1,..ln} will give SAT clause \~l1 \/ … \/ \~ln \/ l). When we add the sat clause, we discard the original FO clause C | {l1,..ln} and let the component selection update model, possibly adding the component clause C | {l}.
-all: like known, except when we see a non-splittable clause that doesn't have a name, we introduce the name for it.
-all_dependent: like all, but we don't introduce names for non-splittable clauses that don't depend on any components

<a name="opt-avatar_split_queue"></a>
### `--avatar_split_queue` (`-avsq`)

Default `off`

Turn on experiments: clause selection with multiple queues containing different clauses (split by amount of avatar-split-set-size)

<a name="opt-avatar_split_queue_cutoffs"></a>
### `--avatar_split_queue_cutoffs` (`-avsqc`)

Default `0`

The cutoff-values for the avatar-split-queues (the cutoff value for the last queue is omitted, since it has to be infinity).

<a name="opt-avatar_split_queue_layered_arrangement"></a>
### `--avatar_split_queue_layered_arrangement` (`-avsql`)

Default `off`

If turned on, use a layered arrangement to split clauses into queues. Otherwise use a tammet-style-arrangement.

<a name="opt-avatar_split_queue_ratios"></a>
### `--avatar_split_queue_ratios` (`-avsqr`)

Default `1,1`

The ratios for picking clauses from the split-queues using weighted round robin. If a queue is empty, the clause will be picked from the next non-empty queue to the right. Note that this option implicitly also sets the number of queues.

<a name="opt-avatar_turn_off_time_frac"></a>
### `--avatar_turn_off_time_frac` (`-atotf`)

Default `1`

Stop splitting after the specified fraction of the overall time has passed (the default 1.0 means AVATAR runs until the end).
(the remaining time AVATAR is still switching branches and communicating with the SAT solver,
but not introducing new splits anymore. This fights the theoretical possibility of AVATAR's dynamic incompleteness.)

<a name="opt-cleave_nonsplittables"></a>
### `--cleave_nonsplittables` (`-cn`)

Default `off`

Tentatively propose single-literal component strengthenings. Sometimes useful for bringing about finite saturations.

<a name="opt-ho_split_queue_ratios"></a>
### `--ho_split_queue_ratios` (`-hsqr`)

Default `1,1`

The ratios for picking clauses from the split-queues using weighted round robin. If a queue is empty, the clause will be picked from the next non-empty queue to the right. Note that this option implicitly also sets the number of queues.

<a name="opt-nonliterals_in_clause_weight"></a>
### `--nonliterals_in_clause_weight` (`-nicw`)

Default `off`

Non-literal parts of clauses (such as its split history) will also contribute to the weight

<a name="opt-split_at_activation"></a>
### `--split_at_activation` (`-sac`)

Default `off`

Split a clause when it is activated, default is to split when it is processed

<a name="sec-op-ref-sat-solving"></a>
## SAT Solving

<a name="opt-sat_fallback_for_smt"></a>
### `--sat_fallback_for_smt` (`-sffsmt`)

Default `off`

If using z3 run a sat solver alongside to use if the smt solver returns unknown at any point

<a name="opt-sat_solver"></a>
### `--sat_solver` (`-sas`)

Default `minisat` · Values `minisat, cadical, z3`

Select the SAT solver to be used throughout Vampire. This will be used in AVATAR (for splitting) when the saturation algorithm is discount, lrs or otter. And for finite model finding when the saturation algorithm is fmb.

<a name="sec-op-ref-finite-model-building"></a>
## Finite Model Building

<a name="opt-fmb_adjust_sorts"></a>
### `--fmb_adjust_sorts` (`-fmbas`)

Default `group` · Values `off, expand, group, predicate, function`

Detect monotonic sorts. If &lt;expand> then expand monotonic subsorts into proper sorts. If &lt;group> then collapse monotonic sorts into a single sort. If &lt;predicate> then introduce sort predicates for non-monotonic sorts and collapse all sorts into one. If &lt;function> then introduce sort functions for non-monotonic sorts and collapse all sorts into one

<a name="opt-fmb_detect_sort_bounds"></a>
### `--fmb_detect_sort_bounds` (`-fmbdsb`)

Default `off`

Use a saturation loop to detect sort bounds introduced by (for example) injective functions

<a name="opt-fmb_detect_sort_bounds_time_limit"></a>
### `--fmb_detect_sort_bounds_time_limit` (`-fmbdsbt`)

Default `10d`

The time limit for performing sort bound detection

<a name="opt-fmb_enumeration_strategy"></a>
### `--fmb_enumeration_strategy` (`-fmbes`)

Default `sbeam` · Values `sbeam, smt, contour`

How model sizes assignments are enumerated in the multi-sorted setting. (Only smt and contour are known to be finite model complete and can therefore return UNSAT.)

<a name="opt-fmb_keep_sbeam_generators"></a>
### `--fmb_keep_sbeam_generators` (`-fmbksg`)

Default `off`

A modification of the sbeam enumeration strategy which (for a performance price) makes it more enumeration-complete.

<a name="opt-fmb_size_weight_ratio"></a>
### `--fmb_size_weight_ratio` (`-fmbswr`)

Default `1`

Controls the priority the next sort size vector is given based on a ratio. 0 is size only, 1 means 1:1, 2 means 1:2, etc.

<a name="opt-fmb_start_size"></a>
### `--fmb_start_size` (`-fmbss`)

Default `1`

Set the initial model size for finite model building

<a name="opt-fmb_symmetry_ratio"></a>
### `--fmb_symmetry_ratio` (`-fmbsr`)

Default `1`

Usually we use at most n principal terms for symmetry avoidance where n is the current model size. This option allows us to supply a multiplier for that n. See Symmetry Avoidance in MACE-Style Finite Model Finding.

<a name="opt-fmb_symmetry_symbol_order"></a>
### `--fmb_symmetry_symbol_order` (`-fmbsso`)

Default `occurrence` · Values `occurrence, usage`

The order of symbols considered for symmetry avoidance: either as they come in the signature, or by how often they occur in the clauses finite model building has preprocessed. See Symmetry Avoidance in MACE-Style Finite Model Finding.

<a name="opt-fmb_use_simplifying_solver"></a>
### `--fmb_use_simplifying_solver` (`-fmbuss`)

Default `on`

Allow the SAT solver to internally simplify the instance.

<a name="sec-op-ref-portfolio"></a>
## Portfolio

<a name="opt-cores"></a>
### `--cores`

Default `1`

When running in portfolio modes (including casc or smtcomp modes) specify the number of cores, set to 0 to use maximum

<a name="opt-randomize_seed_for_portfolio_workers"></a>
### `--randomize_seed_for_portfolio_workers`

Default `on`

In portfolio mode, let each worker process start from its own independent random seed.

<a name="opt-schedule"></a>
### `--schedule` (`-sched`)

Default `casc` · Values `casc, casc_2024, casc_2025, casc_sat, casc_sat_2024, casc_sat_2025, file, induction, integer_induction, intind_oeis, ltb_default_2017, ltb_hh4_2017, ltb_hll_2017, ltb_isa_2017, ltb_mzr_2017, smtcomp, smtcomp_2018, snake_tptp_uns, snake_tptp_sat, struct_induction, struct_induction_tip`

Schedule to be run by the portfolio mode. casc and smtcomp usually point to the most recent schedule in that category. file loads the schedule from a file specified in --schedule_file. Note that some old schedules may contain option values that are no longer supported - see ignore_missing.

<a name="opt-schedule_file"></a>
### `--schedule_file`

Default `<empty>`

Path to the input schedule file. Each line contains an encoded strategy. Disabled unless `--schedule file` is set.

<a name="opt-shuffle_on_schedule_repeats"></a>
### `--shuffle_on_schedule_repeats`

Default `on`

In portfolio mode, when we run out of strategies in the selected schedule, we restart from the beginning while doubling the limits, under this option, we also force si=on:rtra=on to increase the chance that the repeated strategies `do something else`.

<a name="opt-slowness"></a>
### `--slowness`

Default `1`

The factor by which is multiplied the time limit of each configuration in casc/smtcomp/portfolio mode

<a name="sec-op-ref-output"></a>
## Output

<a name="opt-ignore_missing_inputs_in_unsat_core"></a>
### `--ignore_missing_inputs_in_unsat_core`

Default `off`

When running in unsat core output mode we will complain if there is an input formula that has no label. Set this on if you don't want this behaviour (which is default in smt-comp).

<a name="opt-minimize_sat_proofs"></a>
### `--minimize_sat_proofs` (`-msp`)

Default `on`

Perform premise minimization when a sat solver finds a clause set UNSAT
(such as with AVATAR proofs or with global subsumption).

<a name="opt-output_mode"></a>
### `--output_mode` (`-om`)

Default `szs` · Values `smtcomp, spider, szs, vampire, ucore`

Change how Vampire prints the final result. SZS uses TPTP's SZS ontology. smtcomp mode suppresses all output and just prints sat/unsat. vampire is the same as SZS just without the SZS. Spider prints out some profile information and extra error reports. ucore uses the smt-lib ucore output.

<a name="opt-print_clausifier_premises"></a>
### `--print_clausifier_premises`

Default `off`

Output how the clausified problem was derived.

<a name="opt-print_proofs_to_file"></a>
### `--print_proofs_to_file` (`-pptf`)

Default `<empty>`

If Vampire finds a proof, it is printed to the here specified file instead of to stdout.
Currently, this option only works in portfolio mode.

<a name="opt-proof"></a>
### `--proof` (`-p`)

Default `on` · Values `off, on, proofcheck, tptp, property, smt2_proofcheck, smtcheck`

Specifies whether proof (or similar e.g. model/saturation) will be output and in which format:
- off gives no proof output
- on gives native Vampire proof output
- proofcheck will output proof as a sequence of TPTP problems to allow for proof-checking by external solvers
- tptp gives TPTP output
- property is a developmental option. It allows developers to output statistics about the proof using a ProofPrinter object (see Kernel/InferenceStore::ProofPropertyPrinter
- smtcheck produces a ground SMT script for proof checking

<a name="opt-proof_extra"></a>
### `--proof_extra`

Default `off` · Values `off, free, full`

Add extra detail to proofs:
- free uses known information only
- full may perform expensive operations to achieve this so may significantly impact on performance.
The option is still under development and the format of extra information (mainly from full) may change between minor releases

<a name="opt-replace_domain_elements"></a>
### `--replace_domain_elements`

Default `off`

When printing a finite model, try hard to look for constants from the original formulation to use instead of domain elements.

<a name="opt-show_fmb_sort_info"></a>
### `--show_fmb_sort_info`

Default `off`

Print information about sorts in FMB

<a name="opt-show_fool"></a>
### `--show_fool`

Default `off`

Reveal the internal representation of FOOL terms

<a name="opt-show_induction"></a>
### `--show_induction`

Default `off`

Print information about induction

<a name="opt-show_ordering"></a>
### `--show_ordering`

Default `off`

Display the used simplification ordering's parameters.

<a name="opt-show_property_dict"></a>
### `--show_property_dict`

Default `off` · Experimental

Display a (python-formatted) dictionary summing up the main properties of the parsed problem.

<a name="opt-statistics"></a>
### `--statistics` (`-stat`)

Default `brief` · Values `brief, full, none`

The level of statistics to report at the end of the run.

<a name="opt-time_statistics"></a>
### `--time_statistics` (`-tstat`)

Default `off` · Requires `VTIME_PROFILING`

Show how much running time was spent in each part of Vampire

<a name="opt-time_statistics_focus"></a>
### `--time_statistics_focus` (`-tstat_focus`)

Default `<empty>` · Requires `VTIME_PROFILING`

focus on some special subtree of the time statistics

<a name="opt-trace_bwd"></a>
### `--trace_bwd`

Default `0` · Requires `VAMPIRE_CLAUSE_TRACING`

The id of a clause you want to see all predecessors (unites used to derive the clause).

<a name="opt-trace_fwd"></a>
### `--trace_fwd`

Default `-1` · Requires `VAMPIRE_CLAUSE_TRACING`

The id of a clause you want to see all consequences of.

<a name="opt-traceback"></a>
### `--traceback`

Default `off`

Try decoding backtrace into a sequence of human readable function names using addr2line/atos/etc.

<a name="sec-op-ref-development"></a>
## Development

<a name="opt-arity_check"></a>
### `--arity_check`

Default `off`

Enforce the condition that the same symbol name cannot be used with multiple arities.This also ensures a symbol is not used as a function and predicate.

<a name="opt-decode"></a>
### `--decode`

Default `none`

Decodes an encoded strategy. Can be used to replay a strategy. To make Vampire output an encoded version of the strategy use the encode option.

<a name="opt-encode"></a>
### `--encode`

Default `off`

Output an encoding of the strategy to be used with the decode option

<a name="opt-export_avatar"></a>
### `--export_avatar`

Default `<empty>`

Export the avatar problems to solve in smtlib syntax.

<a name="opt-export_syntax"></a>
### `--export_syntax`

Default `smtlib` · Values `smtlib, api_calls`

Set the syntax for exporting z3 problems.

<a name="opt-export_thi"></a>
### `--export_thi`

Default `<empty>`

Export the theory instantiation problems to solve in smtlib syntax.

<a name="opt-ignore_missing"></a>
### `--ignore_missing`

Default `off` · Values `on, off, warn`

Ignore any options that have been removed (useful in portfolio modes where this can cause strategies to be skipped). If set to warn this will print a warning when ignoring. This is set to warn in CASC mode.

<a name="opt-manual_cs"></a>
### `--manual_cs`

Default `off`

Run Vampire interactively by manually picking the clauses to be selected

<a name="opt-parsing_does_not_count"></a>
### `--parsing_does_not_count`

Default `off`

Extend the instruction limit by the amount of instructions it took to parse the input problem.

<a name="opt-print_theory_axioms"></a>
### `--print_theory_axioms`

Default `off` · Experimental

Just print all theory axioms and terminate

<a name="opt-sample_strategy"></a>
### `--sample_strategy`

Default `<empty>` · Experimental

Specify a path to a filename (of homemade format) describing how to sample a random strategy.

<a name="opt-show_active"></a>
### `--show_active`

Default `off`

Print activated clauses.

<a name="opt-show_blocked"></a>
### `--show_blocked`

Default `off`

Show generating inferences blocked due to coloring of symbols

<a name="opt-show_definitions"></a>
### `--show_definitions`

Default `off`

Show definition introductions.

<a name="opt-show_everything"></a>
### `--show_everything`

Default `off`

Turn (almost) all of the showX commands on

<a name="opt-show_new"></a>
### `--show_new`

Default `off`

Show new (generated) clauses

<a name="opt-show_nonconstant_skolem_function_trace"></a>
### `--show_nonconstant_skolem_function_trace`

Default `off`

Show introduction of non-constant skolem functions.

<a name="opt-show_passive"></a>
### `--show_passive`

Default `off`

Show clauses added to the passive set.

<a name="opt-show_preprocessing"></a>
### `--show_preprocessing`

Default `off`

Show preprocessing.

<a name="opt-show_reductions"></a>
### `--show_reductions`

Default `off`

Show reductions.

<a name="opt-show_skolemisations"></a>
### `--show_skolemisations`

Default `off`

Show Skolemisations.

<a name="opt-show_splitting"></a>
### `--show_splitting`

Default `off`

Show updates within AVATAR

<a name="opt-show_symbol_elimination"></a>
### `--show_symbol_elimination`

Default `off`

Show symbol elimination.

<a name="opt-show_theory_axioms"></a>
### `--show_theory_axioms`

Default `off`

Show the added theory axioms.

<a name="opt-show_z3"></a>
### `--show_z3`

Default `off`

Print the clauses being added to Z3

<a name="sec-op-ref-other"></a>
## Other

<a name="opt-question_answering"></a>
### `--question_answering` (`-qa`)

Default `auto` · Values `auto, plain, synthesis, off`

Determines whether (and how) we attempt to answer questions: plain - answer-literal-based, supports disjunctive answers; synthesis - designed for synthesising programs from proofs.

<a name="opt-question_answering_avoid_these"></a>
### `--question_answering_avoid_these` (`-qaat`)

Default `<empty>`

A |-separated list of answer literal atoms (e.g., `ans0(sK1)|ans0(f(c))`) that should not be considered as answers to return. The atoms may contain variables. Matching against any of those disqualifies a potential answer.

<a name="opt-question_answering_ground_only"></a>
### `--question_answering_ground_only` (`-qago`)

Default `off`

In qa plain mode: if set, only ground answers will be considered.

<a name="opt-show_interpolant"></a>
### `--show_interpolant`

Default `off` · Values `new_heur, new_opt, off` · Experimental

[Previous](28-key-options.md) · [Contents](README.md) · [Glossary](glossary.md) · [Edit source](../chapters/options/29-option-reference.tex)
