[Previous](11-languages.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](13-running.md)

<a name="ch-vampire-intro"></a>
# 12. What Vampire is

<a name="sec-sa-one-page"></a>
## 12.1 Vampire in one page

**Definition (Vampire)**

Vampire is an Automated Theorem Proving ([ATP](glossary.md#acr-ATP)) for First-Order Logic ([FOL](glossary.md#acr-FOL)) and its extensions. Given axioms and a conjecture, it searches for a proof or a countermodel. In general, neither search is guaranteed to terminate.

Vampire is a **saturation-based** prover. It proves a conjecture $`G`$ from axioms $`A`$ by refutation: it negates $`G`$, turns $`A \land \neg G`$ into clauses, and derives new clauses until it reaches the empty clause, which is false. The derivation uses the superposition calculus for equality, ordered resolution, and aggressive simplification (Part [I](README.md#part-logic) explains the theory).

What it reads:

- Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) problems in the Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)), First-Order Form ([FOF](glossary.md#acr-FOF)), Typed First-order Form ([TFF](glossary.md#acr-TFF)) (with Typed First-order form, rank-1 polymorphic ([TF1](glossary.md#acr-TF1)) polymorphism) and Typed Higher-order Form ([THF](glossary.md#acr-THF)) languages.
- Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) version 2 scripts.

What it supports beyond plain first-order logic: types (sorts), polymorphism, first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) (formulas used as Boolean terms, if-then-else, let-in), arithmetic over integers, rationals and reals, arrays, algebraic datatypes and codatatypes, induction, and higher-order logic.

What it answers: an Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) status such as `Theorem`, `CounterSatisfiable` or `Unsatisfiable`, with a proof or a model when it has one.

How it is organised, in one line each:

- Preprocessing turns formulas into clauses ([Chapter 16](16-preprocessing.md#ch-preprocessing)).
- The saturation loop ([Chapter 17](17-saturation-impl.md#ch-saturation-impl)) runs the calculus, with Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) splitting clauses through a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver ([Chapter 20](20-avatar.md#ch-avatar)).
- Finite Model Building ([FMB](glossary.md#acr-FMB)) is a separate engine that looks for finite models ([Chapter 23](23-fmb.md#ch-fmb)).
- The portfolio mode runs many strategies one after the other or in parallel ([Chapter 25](25-portfolio.md#ch-portfolio)).

It is written in C++20, about 190{,}000 lines in its own directories (excluding unit tests and the bundled SAT and SMT solvers), and released under a modified Berkeley Software Distribution ([BSD](glossary.md#acr-BSD)) 3-Clause licence.

**Takeaway**

Vampire proves by refutation. "Theorem" means it derived a contradiction from the axioms plus the negated conjecture. "CounterSatisfiable" means it showed that the axioms plus the negated conjecture have a model: either it found a finite model, or it saturated the clause set with a complete strategy.

<a name="sec-sa-history"></a>
## 12.2 History

### 12.2.1 Origins in Manchester

Andrei Voronkov started Vampire. The name already appears in his 1995 paper on code trees, *The Anatomy of Vampire* ([Section 12.5](12-vampire-intro.md#sec-sa-papers)). The early system was developed by Voronkov and Alexandre Riazanov at the University of Manchester and is described in their paper *The Design and Implementation of VAMPIRE* (AI Communications, 2002). Many source files still carry Voronkov's dated comments, for example [`Shell/Preprocess.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Preprocess.cpp): "@since 05/01/2004 Manchester".

### 12.2.2 The modern code base

A large part of the code was re-implemented around 2007; the comments mark it as "changed to new datastructures" (for example in [`Shell/Preprocess.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Preprocess.cpp)). Later work added the features of [Section 12.5](12-vampire-intro.md#sec-sa-papers): SInE, AVATAR, FOOL, multi-sorted finite model building, theory reasoning, induction, higher-order logic and ALASCA. Laura Kovács (TU Wien, the Vienna University of Technology) co-authored the standard overview paper with Voronkov in 2013, and today most of the current team is at TU Wien, with others at Manchester and at the Czech Technical University in Prague.

### 12.2.3 Open source

The [`LICENCE`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/LICENCE) file states that since 2020 Vampire is distributed under a modified Berkeley Software Distribution ([BSD](glossary.md#acr-BSD)) 3-Clause licence, which "supersedes all previous licences". The source is on GitHub at `github.com/vprover/vampire`. This book follows Vampire 5.1.2.

<a name="sec-sa-competitions"></a>
## 12.3 Competitions

**Definition (CASC)**

The CADE ATP System Competition ([CASC](glossary.md#acr-CASC)) is the yearly competition of automated theorem provers, held at Conference on Automated Deduction ([CADE](glossary.md#acr-CADE)) or International Joint Conference on Automated Reasoning ([IJCAR](glossary.md#acr-IJCAR)). Geoff Sutcliffe runs it (the [`THANKS`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/THANKS) file thanks him for this and for bug reports).

Vampire has won the main first-order division (First-Order Form ([FOF](glossary.md#acr-FOF))) of [CASC](glossary.md#acr-CASC) in most years since the early 2000s, and has also won other divisions in many years (typed first-order with arithmetic, satisfiability, large theories). The competition shapes the code: [`--mode casc`](29-option-reference.md#opt-mode) runs exactly the competition portfolio, and the [`--schedule`](29-option-reference.md#opt-schedule) values `casc_2024` and `casc_2025` are the schedules of those years. Vampire also has a mode for Satisfiability Modulo Theories Competition ([SMT-COMP](glossary.md#acr-SMTCOMP)), [`--mode smtcomp`](29-option-reference.md#opt-mode).

<a name="sec-sa-people"></a>
## 12.4 The people

The [`AUTHORS`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/AUTHORS) file of the pinned commit lists the team.

| **Current** | **Affiliation (as listed)** |
| --- | --- |
| Ahmed Bhayat | University of Manchester |
| Márton Hajdú | TU Wien |
| Petra Hozzová | TU Wien |
| Laura Kovács | TU Wien |
| Jakob Rath | TU Wien |
| Michael Rawson | TU Wien |
| Giles Reger | University of Manchester |
| Martin Riener | TU Wien |
| Martin Suda | Czech Technical University in Prague |
| Johannes Schoisswohl | TU Wien, University of Manchester |
| Andrei Voronkov | University of Manchester, EasyChair |
| **Alumni** | Ioan Dragan, Bernhard Gleiss, Bernhard Kragl (TU Wien); Kryštof Hoder (Manchester); Evgeny Kotelnikov, Simon Robillard (Chalmers) |

Voronkov is also the creator of the EasyChair conference management system, which is why it appears as his affiliation.

<a name="sec-sa-papers"></a>
## 12.5 The papers behind Vampire

Use these papers to trace the implementation back to the calculus.

- 1995. The Anatomy of Vampire: Implementing Bottom-Up Procedures with Code Trees A. Voronkov, [Journal of Automated Reasoning ([JAR](glossary.md#acr-JAR))](https://doi.org/10.1007/BF00881918). Code trees: compiling indexed clauses into code for fast retrieval (used for forward subsumption and demodulation, [Chapter 19](19-indexing.md#ch-indexing)).
- 2001. Splitting Without Backtracking A. Riazanov, A. Voronkov, International Joint Conference on Artificial Intelligence ([IJCAI](glossary.md#acr-IJCAI)). Splitting clauses into variable-disjoint components with fresh propositional names, without backtracking; the ancestor of AVATAR.
- 2002. The Design and Implementation of VAMPIRE A. Riazanov, A. Voronkov, AI Communications. The original system description.
- 2003. Limited Resource Strategy in Resolution Theorem Proving A. Riazanov, A. Voronkov, Journal of Symbolic Computation. The Limited Resource Strategy ([LRS](glossary.md#acr-LRS)): estimate which clauses can still be processed before the time limit and discard the others. Still Vampire's default saturation algorithm.
- 2011. Sine Qua Non for Large Theory Reasoning K. Hoder, A. Voronkov, Conference on Automated Deduction ([CADE](glossary.md#acr-CADE)). The SUMO Inference Engine (the axiom selection heuristic) ([SInE](glossary.md#acr-SInE)) axiom selection for very large axiom sets.
- 2013. First-Order Theorem Proving and Vampire L. Kovács, A. Voronkov, International Conference on Computer Aided Verification ([CAV](glossary.md#acr-CAV)). The standard reference for Vampire: calculus, saturation algorithms, and the given-clause loop.
- 2014. AVATAR: The Architecture for First-Order Theorem Provers A. Voronkov, [CAV](glossary.md#acr-CAV). Splitting through a Boolean satisfiability ([SAT](glossary.md#acr-SAT)) solver ([Chapter 20](20-avatar.md#ch-avatar)).
- 2016. The Vampire and the FOOL E. Kotelnikov, L. Kovács, G. Reger, A. Voronkov, Conference on Certified Programs and Proofs ([CPP](glossary.md#acr-CPP)). first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)): Boolean terms, if-then-else, let-in.
- 2016. Finding Finite Models in Multi-Sorted First-Order Logic G. Reger, M. Suda, A. Voronkov, [SAT](glossary.md#acr-SATconf) (International Conference on Theory and Applications of Satisfiability Testing). The current Finite Model Building ([FMB](glossary.md#acr-FMB)) engine.
- 2016. Selecting the Selection K. Hoder, G. Reger, M. Suda, A. Voronkov, International Joint Conference on Automated Reasoning ([IJCAR](glossary.md#acr-IJCAR)). Literal selection functions, the numbers behind [`--selection`](29-option-reference.md#opt-selection).
- 2016. New Techniques in Clausal Form Generation G. Reger, M. Suda, A. Voronkov, Global Conference on Artificial Intelligence ([GCAI](glossary.md#acr-GCAI)). The NewCNF clausifier ([`--newcnf`](29-option-reference.md#opt-newcnf)).
- 2018. Unification with Abstraction and Theory Instantiation in Saturation-Based Reasoning G. Reger, M. Suda, A. Voronkov, International Conference on Tools and Algorithms for the Construction and Analysis of Systems ([TACAS](glossary.md#acr-TACAS)). Unification With Abstraction ([UWA](glossary.md#acr-UWA)) and theory instantiation.
- 2019. Induction in Saturation-Based Proof Search G. Reger, A. Voronkov, [CADE](glossary.md#acr-CADE). Structural induction as an inference rule.
- 2016. Predicate Elimination for Preprocessing in First-Order Theorem Proving Z. Khasidashvili, K. Korovin, [SAT](glossary.md#acr-SATconf) conference. Cited by [`--predicate_elimination`](29-option-reference.md#opt-predicate_elimination).
- 2020. A Polymorphic Vampire A. Bhayat, G. Reger, [IJCAR](glossary.md#acr-IJCAR). Rank-1 polymorphism; cited in [`Kernel/OperatorType.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/OperatorType.hpp).
- 2020. Layered Clause Selection for Theory Reasoning B. Gleiss, M. Suda, [IJCAR](glossary.md#acr-IJCAR). Layered clause selection queues.
- 2023. ALASCA: Reasoning in Quantified Linear Arithmetic K. Korovin, L. Kovács, G. Reger, J. Schoisswohl, A. Voronkov, [[TACAS](glossary.md#acr-TACAS)](https://doi.org/10.1007/978-3-031-30823-9_33). The Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) calculus for linear arithmetic.
- 2024. VIRAS: Conflict-Driven Quantifier Elimination for Integer-Real Arithmetic J. Schoisswohl, L. Kovács, K. Korovin, [International Conference on Logic for Programming, Artificial Intelligence and Reasoning ([LPAR](glossary.md#acr-LPAR))](https://easychair.org/publications/preprint/87df). Used inside [ALASCA](glossary.md#acr-ALASCA).

[Previous](11-languages.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](13-running.md) · [Edit source](../chapters/implementation/12-vampire-intro.tex)
