[Previous](18-inferences.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](20-avatar.md)

<a name="ch-indexing"></a>
# 19. Term indexing

<a name="sec-sb-why-indexing"></a>
## 19.1 Why a prover needs indexes

**Definition (Term index)**

A **term index** is a data structure over a large set of stored terms (or literals, or clauses) that, given a query term, quickly returns the stored terms in a given relation to it, together with the substitution that witnesses the relation.

Each inference needs partners. When a clause is activated, superposition needs every active subterm that unifies with a maximal side of its equations; forward demodulation needs every stored equation whose left side matches a subterm of the new clause. Comparing against all stored clauses one by one is hopeless at hundreds of thousands of clauses. With indexes, the prover spends most of its time on inferences that actually apply.

There are four retrieval problems. For a query $`t`$ and stored terms $`s`$:

| **Retrieval** | **Condition** | **Used by** |
| --- | --- | --- |
| unifiable terms | $`s\sigma = t\sigma`$ for some $`\sigma`$ | superposition, binary resolution, equality factoring |
| instances | $`s = t\sigma`$ | backward demodulation, backward subsumption |
| generalisations | $`s\sigma = t`$ | forward demodulation, forward subsumption |
| variants | $`s\sigma = t`$, $`\sigma`$ a renaming | Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) component lookup, duplicate checks |

**Takeaway (Indexing is part of correctness)**

An index that misses an eligible partner silently loses inferences, and with them completeness. A stale entry can point to a deleted clause. A known case is an example of the first kind: with the `CONSTANT` mode of unification with abstraction, the index failed to return an identical rational constant that direct unification accepts.

<a name="sec-sb-substitution-trees"></a>
## 19.2 Substitution trees

**Definition (Substitution tree)**

A **substitution tree** (Graf, 1995) stores terms as a tree of substitutions. The root binds a special variable to the most general common shape of all stored terms; each child refines it with further bindings; each leaf, composed with the substitutions on its path, gives exactly one stored term.

**Example**

Store $`f(a,x)`$ and $`f(b,c)`$. The root binds $`*_0 \mapsto f(*_1,*_2)`$. One child binds $`*_1 \mapsto a, *_2 \mapsto x`$; the other binds $`*_1 \mapsto b, *_2 \mapsto c`$. A query $`f(y,c)`$ walks the root, then tries both children: unifying $`y`$ with $`a`$ and $`c`$ with $`x`$ succeeds, as does $`y`$ with $`b`$ and $`c`$ with $`c`$. The retrieval returns both terms and their unifiers, and never looks at terms whose top symbol is not $`f`$.

Retrieval is a backtracking traversal that unifies (or matches) the query against the bindings on the way down. The same tree answers unification and instance queries. Vampire's implementation is [`Indexing/SubstitutionTree.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Indexing/SubstitutionTree.hpp) and its `_impl`, `_Nodes` and `_FastInst` companions; the file header says it dates from 2008. Query and stored variables live in different variable banks (`subsTreeQueryBank`, `subsTreeInternalBank`) so a variable `X0` of the query never clashes with `X0` of a stored clause. `TermSubstitutionTree` and `LiteralSubstitutionTree` wrap the tree for terms and literals; the second also handles complementary literals and the symmetry of equality.

<a name="sec-sb-code-trees"></a>
## 19.3 Code trees

**Definition (Code tree)**

A **code tree** (Voronkov, 1995) compiles each stored term into a small matching program. Programs of different terms share their common prefixes, so one run over the tree tests a query against all stored terms at once. Code trees answer *generalisation* queries: which stored terms match the query.

A stored term is flattened into a sequence of instructions. The instruction set in [`Indexing/CodeTree.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Indexing/CodeTree.hpp) is:

| **Instruction** | **Meaning** |
| --- | --- |
| `CHECK_FUN` | the next query position holds this function symbol |
| `ASSIGN_VAR` | bind a stored variable to the query subterm at this position (first occurrence) |
| `CHECK_VAR` | the query subterm here equals the one already bound to this variable (repeated occurrence) |
| `CHECK_GROUND_TERM` | Optional pointer comparison for ground terms. Disabled in this build. |
| `SEARCH_STRUCT` | branch on the symbol at this position instead of trying alternatives one by one |
| `LIT_END` | end of one literal of a stored clause |
| `SUCCESS_OR_FAIL` | success with the stored data, or failure if empty |

Each operation also has an *alternative* pointer: when it fails, execution continues there, which is how one tree encodes many programs.

The query uses a different representation. In [`Kernel/FlatTerm.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/FlatTerm.hpp), each `FlatTerm::Entry` holds the term, its symbol or literal header, a subtree size and an expansion flag. Variables carry `UINT_MAX` in the symbol field. To skip $`h(b)`$ after binding a variable, advance by its size, two entries. To inspect the argument, call `FlatTerm::expand` first. This lets a match skip an entire subtree without filling in all its entries.

**Example (Compiling $`f(x, g(a), x)`$)**

In preorder the term is $`f`$, $`x`$, $`g`$, $`a`$, $`x`$. The program is: `CHECK_FUN f`; `ASSIGN_VAR 0`; `CHECK_FUN g`; `CHECK_FUN a`; `CHECK_VAR 0`; `SUCCESS`. On the query $`f(h(b), g(a), h(b))`$ every step succeeds, and the binding $`x \mapsto h(b)`$ is the matcher. On $`f(c, g(a), d)`$ the `CHECK_VAR` fails, and execution jumps to the alternative.

**In Vampire (Who uses code trees)**

`CodeTreeTIS` (terms) and `CodeTreeLIS` (literals) in [`Indexing/CodeTreeInterfaces.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Indexing/CodeTreeInterfaces.hpp) implement generalisation retrieval. `DemodulationLHSIndex`, the forward demodulation index, is a code tree. `CodeTreeSubsumptionIndex` with `ClauseCodeTree` compiles whole clauses for forward subsumption: a clause program matches literal after literal, with `LIT_END` between them, and backtracks over the order in which query literals are tried. `FwSubsSimplifyingLiteralIndex` and `FSDLiteralIndex` are code-tree literal indexes. Non-generalising indexes (unification and instances) use substitution trees.

<a name="sec-sb-index-list"></a>
## 19.4 The indexes Vampire maintains

All index types are registered in [`Indexing/IndexManager.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Indexing/IndexManager.cpp). "Generating" indexes follow the active set; "simplifying" indexes follow the simplifying container (active in DISCOUNT, active plus passive in Otter and Limited Resource Strategy ([LRS](glossary.md#acr-LRS))).

| **Index** | **Kind** | **Contents and users** |
| --- | --- | --- |
| `SuperpositionSubtermIndex` | generating | non-variable subterms of selected literals; superposition into them |
| `SuperpositionLHSIndex` | generating | maximal sides of selected positive equalities; superposition from them |
| `BinaryResolutionIndex` | generating | selected literals; binary resolution |
| `UnitClauseLiteralIndex`, `NonUnitClauseLiteralIndex` | both | unit and non-unit literals for unit-resulting resolution and subsumption resolution |
| `DemodulationLHSIndex` | simplifying | left sides of unit equations; forward demodulation (code tree) |
| `DemodulationSubtermIndex` | simplifying | subterms of stored clauses; backward demodulation (instances) |
| `CodeTreeSubsumptionIndex` | simplifying | whole clauses; forward subsumption |
| `FwSubsSimplifyingLiteralIndex` | simplifying | literals for Boolean satisfiability ([SAT](glossary.md#acr-SAT))-based forward subsumption |
| `BackwardSubsumptionIndex` | simplifying | literals; backward subsumption |
| `FSDLiteralIndex`, `RewriteRuleIndex` | simplifying | subsumption demodulation, literal rewriting |
| `InductionTermIndex`, `StructInductionTermIndex` | generating | induction terms ([Section 21.10](21-theories.md#sec-sb-induction)) |
| `AcyclicityIndex` | generating | constructor chains for datatype acyclicity |
| `UnitIntegerComparisonLiteralIndex` | generating | integer bounds for integer induction |
| Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) indexes | both | sides of arithmetic literals for [ALASCA](glossary.md#acr-ALASCA) rules |

<a name="sec-sb-index-manager"></a>
## 19.5 IndexManager and index life cycle

`Indexing::IndexManager` hands indexes to inference engines on request. `get<IndexType, isGenerating>()` returns a shared pointer to the one instance of that index, creating it if needed and attaching it to the right container. The manager keeps only a `std::weak_ptr`, so an index lives exactly as long as some engine holds it, and an unused rule costs no index maintenance. Each index type has one static slot, declared with the `GEN_INDEX_IMPL` or `SIMP_INDEX_IMPL` macro.

An attached index subscribes to its container's add and remove events and calls its own `handleClause(c, adding)`, which inserts or removes the relevant terms or literals. This is why clause removal during activation is postponed ([Section 17.3](17-saturation-impl.md#sec-sb-one-step)): removing a clause triggers index updates, which is not allowed while an index is being traversed.

<a name="sec-sb-sat-subsumption"></a>
## 19.6 SAT-based subsumption

**Definition (Subsumption as SAT)**

Deciding whether $`C`$ subsumes $`D`$ is NP-complete (as hard as any problem solvable in nondeterministic polynomial time): one must find a substitution that maps every literal of $`C`$ onto some literal of $`D`$ consistently. **SAT-based subsumption** encodes the choices "literal $`i`$ of $`C`$ maps to literal $`j`$ of $`D`$" as propositional variables, adds clauses for "each literal of $`C`$ is mapped" and "conflicting variable bindings exclude each other", and lets a small Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver decide.

`SATSubsumption::SATSubsumptionAndResolution` ([`SATSubsumption/SATSubsumptionAndResolution.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/SATSubsumption/SATSubsumptionAndResolution.cpp), with the solver in [`SATSubsumption/subsat`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/SATSubsumption/subsat)) implements subsumption and subsumption resolution this way. The method comes from Rath, Biere and Kovács (2022) and was extended to subsumption resolution by Coutelier, Rath, Rawson and Kovács (2023, 2024). It is used by `ForwardSubsumptionAndResolution` and `BackwardSubsumptionAndResolution`. It is unrelated to Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)), which also uses a [SAT](glossary.md#acr-SAT) solver but for a different purpose.

[Previous](18-inferences.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](20-avatar.md) · [Edit source](../chapters/implementation/19-indexing.tex)
