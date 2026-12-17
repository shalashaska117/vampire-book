[Previous](14-architecture.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](16-preprocessing.md)

<a name="ch-datastructures"></a>
# 15. Core data structures

<a name="sec-sa-termlist"></a>
## 15.1 TermList: a term in one machine word

**Definition (TermList)**

`Kernel::TermList` is a 64-bit word that holds either a variable or a pointer to a compound `Term`. Its two lowest bits are a tag saying which.

| **Tag** | **Value** | **Meaning** |
| --- | --- | --- |
| `REF` | 0 | Pointer to a `Term` (terms are 8-byte aligned, so the low bits of the pointer are free). |
| `ORD_VAR` | 1 | Ordinary variable; variable $`n`$ is stored as $`4n+1`$. |
| `FUN` | 2 | Not a term: marks the end of an argument list (an empty `TermList`). |
| `SPEC_VAR` | 3 | Special variable, used internally by indexes and substitutions. |

Comparing two `TermList`s is one integer comparison of the content word. A variable needs no allocation at all. The same word, when used as the header of a term's argument array, stores cached metadata as a bit field: the term's IDentifier ([ID](glossary.md#acr-ID)), the number of distinct variables, the ordering result of its two equality arguments, flags for lambdas and redexes (higher-order), and whether it is a sort, a literal, shared, and the literal's polarity. This is an explicit, portable bit field ([`Lib/BitUtils.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Lib/BitUtils.hpp)).

**Takeaway**

The sort of a variable is not stored in the variable. It is recovered from the context (the symbol whose argument the variable is), which is why `SortHelper` exists and why two-variable equalities $`X = Y`$ store their sort explicitly.

<a name="sec-sa-term"></a>
## 15.2 Term

**Definition (Term)**

`Kernel::Term` is an application $`f(t_1,\dots,t_n)`$ of a function symbol (the **functor**, an index into the signature) to arguments, which are `TermList`s.

Layout: a header with the functor, the arity, the weight (number of symbol and variable occurrences), the number of variable occurrences, a cached Knuth--Bendix Ordering ([KBO](glossary.md#acr-KBO)) weight and a few flags; then the arguments in a flexible array at the end of the object (`FlexibleTail`). The arguments are stored *backwards*: `args()` points at the first argument, and `next()` moves to the previous memory slot, until the `FUN`-tagged header word ends the list.

- Type arguments come first. In a polymorphic problem a term is $`f(\sigma_1,\dots,\sigma_k, t_1,\dots,t_n)`$: `typeArg(i)` and `termArg(i)` index the two parts, and most inferences must skip the type arguments.
- Special terms carry formulas or binders: if-then-else, let-in, a formula used as a term, lambda, and match (`SpecialFunctor`). They occur only before first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) elimination or in higher-order problems.

<a name="sec-sa-sharing"></a>
## 15.3 Perfect sharing

**Definition (Perfect sharing)**

Every term built from shared arguments is stored exactly once. Two shared terms are equal if and only if they are the same pointer.

`Indexing::TermSharing` (`env.sharing`) keeps three hash sets, of terms, literals and sorts. `Term::create` computes the hash of the candidate from its functor and argument words, looks it up, and allocates a new object only if none exists (`rawFindOrInsert`). For a new shared term it computes the cached data once: groundness, weight, variable count, and a well-sortedness check.

Why it matters:

- Equality of shared terms is $`O(1)`$; this is what makes subsumption and indexing fast.
- Cached data is computed once per distinct term, not once per occurrence.
- Hash functions must agree with equality. The term hash is computed from the content words of the arguments, which are pointers for compound arguments; this is sound only because of sharing.

Terms whose arguments are not safe to share (special terms holding formulas) are allocated unshared.

Use `TermList::term()` to obtain a `const Term*`. To rewrite $`f(a)`$ into $`f(b)`$, construct a term with the new argument and let `TermSharing` look it up. Changing the shared node in place would also change every clause that refers to it.

<a name="sec-sa-literal"></a>
## 15.4 Literal

`Kernel::Literal` is a subclass of `Term`: the functor is a predicate number, plus a polarity bit.

- Equality is predicate number 0 (`isEquality()` is `functor() == 0`). Its two arguments can be stored in either order; the ordering result between them is cached in the header.
- The `header()` is $`2 \cdot \mathit{functor} + \mathit{polarity}`$, one number that indexes literal tables by predicate and sign; `complementaryHeader()` flips the sign.
- Literals are shared too, and `TermSharing::tryGetOpposite` finds the complementary literal if it already exists.

<a name="sec-sa-sorts"></a>
## 15.5 Sorts are terms

`Kernel::AtomicSort` is a `Term` built from a type constructor. `$i` (the default sort of untyped problems), `$o` (Booleans), `$int`, `$rat` and `$real` are nullary type constructors; `list($int)` is a sort built with a unary constructor; arrow sorts $`\sigma \to \tau`$ exist for higher-order problems; and type variables are ordinary variables in sort position. Since sorts are shared terms, comparing sorts is a pointer comparison.

**Definition (OperatorType)**

`Kernel::OperatorType` is the type of a function or predicate symbol: argument sorts and result sort (`$o` for predicates), possibly quantified over type variables: $`\Pi\alpha_1\dots\alpha_m.\ \sigma_1 \times\dots\times \sigma_n \to \tau`$. Operator types are perfectly shared as well. The design follows *A Polymorphic Vampire* (Bhayat and Reger, 2020).

<a name="sec-sa-signature"></a>
## 15.6 The signature

`Kernel::Signature` (`env.signature`) keeps three stacks of `Signature::Symbol`: functions, predicates and type constructors, each with a name map. The symbol number is the functor stored in terms.

Each symbol records its name, arity, `OperatorType`, and flags: interpreted (arithmetic), introduced by preprocessing, Skolem function, answer predicate, datatype constructor, destructor or discriminator, and others. Fresh symbols have recognisable prefixes:

| `sK` | Skolem functions and predicates (`addSkolemFunction`). |
| --- | --- |
| `sP` | Names introduced for subformulas (`addNamePredicate`). |
| `sF` | Function definitions introduced during search or by the Twee goal transformation. |
| `sQ` | The equality proxy predicate. |

Interpreted symbols (arithmetic operations, numerals) are created on demand.

<a name="sec-sa-units"></a>
## 15.7 Units: formulas and clauses

**Definition (Unit)**

`Kernel::Unit` is anything that can appear in a problem or a proof: a `FormulaUnit` (holding a `Formula`) or a `Clause`. Every unit has a unique, increasing **unit number** (the numbers printed in proofs) and an `Inference` record saying how it was obtained.

`Kernel::Formula` is a tree of connectives ([`Kernel/Connective.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Connective.hpp)): `LITERAL`, `AND`, `OR` (any number of arguments, `JunctionFormula`), `IMP`, `IFF`, `XOR` (`BinaryFormula`), `NOT` (`NegatedFormula`), `FORALL`, `EXISTS` (`QuantifiedFormula`), `TRUE`, `FALSE`, and `BoolTermFormula` for a Boolean term used as a formula (first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL))). Formulas exist only during parsing and preprocessing; saturation works on clauses.

<a name="sec-sa-clause"></a>
## 15.8 Clause

**Definition (Clause)**

`Kernel::Clause` is a `Unit` holding an array of `Literal` pointers in a flexible tail. Its variables are implicitly universally quantified.

- Store Where the clause currently lives in the saturation loop: `UNPROCESSED`, `PASSIVE`, `SELECTED` (taken from passive, not yet active), `ACTIVE`, or `NONE`. Containers set it; inferences check it ([Chapter 17](17-saturation-impl.md#ch-saturation-impl)).
- Age Stored in the inference record. A generated clause gets $`1 + \max`$ of its parents' ages; a simplified clause keeps the age of its main premise. Clause selection alternates between old and light clauses ([`--age_weight_ratio`](29-option-reference.md#opt-age_weight_ratio)).
- Weight The number of symbol occurrences, computed once and cached. A separate `weightForClauseSelection` adds the configured penalties (split weight, numerals, goal affinity).
- Selected literals The first `numSelected()` literals of the array are the selected ones; literal selection reorders the array.
- Splits The set of Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) split names the clause depends on (a `SplitSet`, stored in the inference). A clause with splits is conditional; only the empty clause without splits is a refutation.
- Reference count Clauses are shared by containers, indexes and proofs. A clause has no usable destructor; it is released by `destroy()` when its count drops to zero and no proof needs it.
- Reduction timestamp [AVATAR](glossary.md#acr-AVATAR) uses it to tell whether a record of the clause's reduction is still valid after backtracking.

<a name="sec-sa-inference"></a>
## 15.9 Inference records

`Kernel::Inference` sits inside every unit and stores:

- the `InferenceRule` (an enumeration of about two hundred rules, from `INPUT` and `CONJECTURE_NEGATION` through `SUPERPOSITION` to theory axioms), which gives the rule name printed in proofs;
- the premises: up to two pointers, or a list for more (`INFERENCE_012`, `INFERENCE_MANY`), or a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) clause for Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) refutations;
- the age, the [AVATAR](glossary.md#acr-AVATAR) splits, the SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) level, the induction depth, and the goal affinity.

Constructors encode the rules for propagating these values: `GeneratingInference2` computes the age as one plus the maximum of the parents, `SimplifyingInference2` copies the age of the main premise, `FromInput` and `TheoryAxiom` start at zero. The proof is the transitive closure of the premises of the empty clause, which is why a unit used in a proof must stay alive until the proof is printed.

**In Vampire (adding an inference rule)**

A comment in [`Kernel/Inference.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Inference.hpp) gives the recipe: add the enumeration value, give it a name in `ruleName`, implement it in `Inferences/` as one of the five engine kinds of [`Inferences/InferenceEngine.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/InferenceEngine.hpp) (immediate simplification, simplification, forward simplification, backward simplification, generating), register it in `SaturationAlgorithm::createFromOptions`, and request an index in `attach` and release it in `detach` if it needs one.

<a name="sec-sa-affinity"></a>
## 15.10 Goal affinity

**Definition (Goal affinity)**

Every unit has one of four ordered levels: `DISTANT_AXIOM` $`<`$ `AXIOM` $`<`$ `ASSUMPTION` $`<`$ `CONJECTURE`. An input unit gets it from its role; a derived unit gets the maximum over its parents (`childAffinity`).

| `DISTANT_AXIOM` | Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) axioms from an `include`d file. |
| --- | --- |
| `AXIOM` | Axioms of the problem file, Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) `assert`, theory axioms, most definitions. |
| `ASSUMPTION` | [TPTP](glossary.md#acr-TPTP) hypotheses, theorems and lemmas. |
| `CONJECTURE` | Conjectures and questions (negated by the parser), negated conjectures, [SMT-LIB](glossary.md#acr-SMTLIB) goals, units picked by goal guessing. |

It decides `Theorem` versus `ContradictoryAxioms`, which units seed SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) ([`--sine_affinity_threshold`](29-option-reference.md#opt-sine_affinity_threshold)), and the goal-directed clause-selection heuristics.

<a name="sec-sa-subst"></a>
## 15.11 Substitutions and variable banks

**Definition (Variable bank)**

An integer index that tags the variables of one clause. $`X_0`$ in bank 0 and $`X_0`$ in bank 1 are different variables, so two clauses can be unified without first renaming one of them apart.

`Kernel::RobSubstitution` is Vampire's unifier (Robinson-style). It maps `VarSpec`s (a variable with its bank) to `TermSpec`s (a term with its bank). Bindings are kept in triangular form: a binding may mention other bound variables, and `apply` resolves them at the end. The substitution is `Backtrackable`: a failed unification attempt undoes its bindings. `unify` and `match` are the two entry points; `match` only binds variables of the base term.

`Kernel::Renaming` normalises variable numbers (so that a clause's variables are $`X_0, X_1, \dots`$); `Kernel::Matcher` and the result substitutions of the indexes ([`Indexing/ResultSubstitution.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Indexing/ResultSubstitution.hpp)) handle the cases where one side comes from an index ([Chapter 19](19-indexing.md#ch-indexing)).

<a name="sec-sa-containers"></a>
## 15.12 Library containers

Vampire uses its own containers far more than the Standard Template Library ([STL](glossary.md#acr-STL)).

| **Container** | **What it is** |
| --- | --- |
| `Stack` | Growable array with push, pop and top; the workhorse. |
| `List` | Singly linked list with a static `push`; used for unit lists (`UnitList`). |
| `DHMap`, `DHSet`, `DHMultiset` | Hash tables with double hashing: `Hash1` gives the slot, `Hash2` the probe step after a collision. Keys are compared with `==`. |
| `Map`, `Set` | Hash tables with one hash and an `Equal` predicate, for keys that are not simply comparable with `==`. |
| `SharedSet` | Immutable, shared sorted sets (used for Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) split sets). |
| `BiMap`, `Deque`, `BinaryHeap`, `SkipList` | As the names say. |
| `Recycled` | A smart pointer that returns its object to a pool on destruction, to avoid repeated allocation of temporary stacks and maps. |
| `Coproduct` | A tagged union (sum type). |
| `VirtualIterator` and metaiterators | Vampire's iterator protocol (`hasNext()`, `next()`), with combinators in [`Lib/Metaiterators.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Lib/Metaiterators.hpp) and the fluent `iterTraits(...)`. |

<a name="sec-sa-hashing"></a>
## 15.13 Hashing after the DefaultHash removal

Choose the hash explicitly when declaring a container. See [`Forwards.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Forwards.hpp) for the template parameters. Earlier versions inferred a default through Substitution Failure Is Not An Error ([SFINAE](glossary.md#acr-SFINAE)).

| **Functor** | **Hashes** |
| --- | --- |
| `FnvHash` | Use `hashWord` for pointers and scalars up to 64 bits. Strings and larger scalar values use byte-wise Fowler--Noll--Vo hash ([FNV](glossary.md#acr-FNV))-1a. |
| `IdentityHash` | The value itself; good for small dense numbers, or as secondary hash. |
| `UnitHash`, `UnitNumberHash` | Units by their number (primary, through `FnvHash`) or the number itself (secondary). |
| `PtrIdentityHash` | A pointer's address as a number; cheap secondary hash. |
| `LengthHash` | Strings and containers by length; cheap secondary hash. |
| `StackHash`, `VectorHash`, `PairHash`, `TupleHash` | Compose element hashes, one functor per element. |
| `DerefPtrHash`, `StlHash` | Hash the pointee; wrap `std::hash`. |
| `TermListHash`, `TermListHash2` | Next to `TermList` in [`Kernel/Term.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Term.hpp): `hashWord` of the content word, and the word itself. |

**Takeaway**

`FnvHash` and `PtrIdentityHash` refuse `Unit` pointers with a `static_assert`: units must be hashed by number, so iteration order does not depend on addresses. `DHMap` needs two hash functors and no equality; `Map` and `Set` need a hash and an equality, given separately from the hash parameter.

Keep hashing separate from slot selection. [`Lib/FastMod.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Lib/FastMod.hpp) computes a remainder using a constant derived from the table capacity. Resizing changes that constant, even when the hash of each key stays the same.

<a name="sec-sa-memory"></a>
## 15.14 Memory allocation

[`Lib/Allocator.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Lib/Allocator.hpp) implements, since 2023, a small-object allocator: fixed-size chunk allocators that take large blocks from the system and hand out equal-sized pieces. Classes opt in with `USE_ALLOCATOR`. Defining `INDIVIDUAL_ALLOCATIONS` sends every allocation to the system allocator, which makes Valgrind and leak checkers useful. The memory limit is set with `Lib::setMemoryLimit`; running out raises `std::bad_alloc`, which the proving code turns into the `MEMORY_LIMIT` termination reason.

Vampire does not free everything at exit; the `CHECK_LEAKS` build option frees more (for example the signature) so that real leaks stand out.

<a name="sec-sa-assertions"></a>
## 15.15 Assertions and debug builds

[`Debug/Assertion.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Debug/Assertion.hpp) defines the checks:

| **Macro** | **Debug build** | **Release build** |
| --- | --- | --- |
| `ASS(c)`, `ASS_EQ`, `ASS_L`, ... | Check, report and abort if false. | Nothing (an empty block). |
| `ALWAYS(c)` | Check `c`. | Evaluate `c`; if false, `__builtin_unreachable()`. |
| `NEVER(c)` | Check that `c` is false. | The same, negated. |
| `ASSERTION_VIOLATION` | Abort. | `__builtin_unreachable()`. |
| `DEBUG_CODE(x)`, `RELEASE_CODE(x)` | Keep `x` only in the named build. |  |

**Takeaway**

In Release, `ALWAYS`, `NEVER` and `ASSERTION_VIOLATION` are optimisation hints: reaching them is Undefined Behaviour ([UB](glossary.md#acr-UB)). Use `ALWAYS` when the expression has a side effect that must also happen in Release; use `ASS` for a pure check. A Debug build turns many wrong-answer bugs into assertion failures, which makes it the first tool for reproducing them. In gdb, `catch throw` stops where a user error or another exception is thrown.

User-facing errors use `USER_ERROR(...)` (bad input, bad options), which `main()` reports without a crash; `INVALID_OPERATION` marks internal misuse.

[Previous](14-architecture.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](16-preprocessing.md) · [Edit source](../chapters/implementation/15-datastructures.tex)
