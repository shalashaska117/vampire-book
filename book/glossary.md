[Contents](README.md)

# Glossary

<a name="acr-AC"></a>
## AC

Associativity and Commutativity. The two axioms $`(x \cdot y) \cdot z = x \cdot (y \cdot z)`$ and $`x \cdot y = y \cdot x`$; they cannot both be oriented by a simplification ordering.

<a name="acr-ADT"></a>
## ADT

Algebraic DataType. A type whose values are finite trees built from constructors, such as lists or natural numbers.

<a name="acr-ALASCA"></a>
## ALASCA

Abstracting Linear Arithmetic Superposition Calculus. A superposition-based calculus for first-order reasoning with linear arithmetic, implemented in Vampire.

<a name="acr-ASan"></a>
## ASan

AddressSanitizer. A compiler instrumentation that detects out-of-bounds and use-after-free memory accesses at run time.

<a name="acr-ATP"></a>
## ATP

Automated Theorem Proving. The field, and by extension a program (an automated theorem prover) that searches for proofs without human guidance.

<a name="acr-AUFLIA"></a>
## AUFLIA

Arrays, Uninterpreted Functions and Linear Integer Arithmetic. An SMT-LIB logic with quantifiers.

<a name="acr-AVATAR"></a>
## AVATAR

Advanced Vampire Architecture for Theories And Resolution. Vampire's splitting architecture: a SAT solver chooses which clause components are asserted, the superposition engine reasons under that choice.

<a name="acr-BCE"></a>
## BCE

Blocked Clause Elimination. A preprocessing step that removes clauses that are blocked on some literal; removing them preserves satisfiability.

<a name="acr-BCP"></a>
## BCP

Boolean Constraint Propagation. Another name for unit propagation in SAT solvers.

<a name="acr-BSD"></a>
## BSD

Berkeley Software Distribution. Here the name of a family of permissive open-source licences; Vampire uses a modified 3-clause BSD licence.

<a name="acr-BV"></a>
## BV

Bit-Vectors. SMT-LIB logic component: fixed-width machine integers.

<a name="acr-CADE"></a>
## CADE

Conference on Automated Deduction. The main conference of the automated reasoning community.

<a name="acr-CASC"></a>
## CASC

CADE ATP System Competition. The yearly competition of automated theorem provers held at CADE or IJCAR.

<a name="acr-CAV"></a>
## CAV

International Conference on Computer Aided Verification.

<a name="acr-CDCL"></a>
## CDCL

Conflict-Driven Clause Learning. The modern SAT algorithm: DPLL plus learning clauses from conflicts and non-chronological backjumping.

<a name="acr-CI"></a>
## CI

Continuous Integration. Automatic builds and tests that run on every pull request.

<a name="acr-CNF"></a>
## CNF

Conjunctive Normal Form. A conjunction of clauses; in TPTP also the name of the clause language.

<a name="acr-coNP"></a>
## coNP

complement of NP. The class of problems whose no-answers have polynomial-time checkable certificates; propositional validity is coNP-complete.

<a name="acr-CPP"></a>
## CPP

Conference on Certified Programs and Proofs.

<a name="acr-DNF"></a>
## DNF

Disjunctive Normal Form. A disjunction of conjunctions of literals.

<a name="acr-DPLL"></a>
## DPLL

Davis-Putnam-Logemann-Loveland procedure. The backtracking search procedure for SAT with unit propagation.

<a name="acr-DRAT"></a>
## DRAT

Deletion Resolution Asymmetric Tautology. The standard proof format in which SAT solvers certify an unsatisfiability answer.

<a name="acr-DT"></a>
## DT

DataTypes. SMT-LIB logic component: algebraic datatypes declared with declare-datatypes.

<a name="acr-ENNF"></a>
## ENNF

Extended Negation Normal Form. Negation normal form that also keeps equivalence and exclusive or; Vampire computes it before naming.

<a name="acr-EPR"></a>
## EPR

Effectively Propositional Reasoning. The Bernays-Schönfinkel fragment: clauses without function symbols other than constants; decidable.

<a name="acr-FEQ"></a>
## FEQ

First-order theorems with EQuality. A CASC category: FOF theorems whose problems use equality.

<a name="acr-FMB"></a>
## FMB

Finite Model Building. Vampire's method for finding finite models by encoding the problem for a SAT solver at fixed domain sizes.

<a name="acr-FNV"></a>
## FNV

Fowler-Noll-Vo hash. The FNV-1a variant combines each byte with the running hash by exclusive or, then multiplies by a prime.

<a name="acr-FOF"></a>
## FOF

First-Order Form. The TPTP language for untyped first-order formulas.

<a name="acr-FOL"></a>
## FOL

First-Order Logic. Logic with variables ranging over individuals, function and predicate symbols, and quantifiers over individuals.

<a name="acr-FOOL"></a>
## FOOL

first-order logic with a first-class Boolean sort. An extension of many-sorted first-order logic where formulas can appear as Boolean terms, with if-then-else and let-in (Kotelnikov, Kovács, Reger, Voronkov).

<a name="acr-GCAI"></a>
## GCAI

Global Conference on Artificial Intelligence.

<a name="acr-GDV"></a>
## GDV

the TPTP derivation verifier. Geoff Sutcliffe's tool that checks each inference step of a TSTP derivation with trusted provers.

<a name="acr-GMP"></a>
## GMP

GNU Multiple Precision Arithmetic Library. Library for arbitrary-precision integers and rationals; Vampire bundles its small mini-gmp part.

<a name="acr-HOL"></a>
## HOL

Higher-Order Logic. Logic where variables may range over functions and predicates, with lambda abstraction.

<a name="acr-ID"></a>
## ID

IDentifier.

<a name="acr-IJCAI"></a>
## IJCAI

International Joint Conference on Artificial Intelligence.

<a name="acr-IJCAR"></a>
## IJCAR

International Joint Conference on Automated Reasoning. The joint conference that replaces CADE in some years.

<a name="acr-JAR"></a>
## JAR

Journal of Automated Reasoning.

<a name="acr-KBO"></a>
## KBO

Knuth-Bendix Ordering. A simplification ordering on terms that compares weights first and symbol precedence second.

<a name="acr-LIA"></a>
## LIA

Linear Integer Arithmetic. SMT-LIB logic component: integers with addition and multiplication by constants.

<a name="acr-LIRA"></a>
## LIRA

Linear Integer-Real Arithmetic. Linear arithmetic over both integers and reals in the same problem.

<a name="acr-LPAR"></a>
## LPAR

International Conference on Logic for Programming, Artificial Intelligence and Reasoning.

<a name="acr-LPO"></a>
## LPO

Lexicographic Path Ordering. A simplification ordering on terms defined recursively from a symbol precedence.

<a name="acr-LRA"></a>
## LRA

Linear Real Arithmetic. SMT-LIB logic component: reals with addition and multiplication by constants.

<a name="acr-LRS"></a>
## LRS

Limited Resource Strategy. A saturation strategy that discards clauses that cannot be processed before the time limit.

<a name="acr-LTB"></a>
## LTB

Large Theory Batch. A former CASC division: many problems over very large shared axiom sets, solved in batch.

<a name="acr-MACE"></a>
## MACE

Models And CounterExamples. William McCune's finite model finder; "MACE-style" names the method of grounding a problem over a fixed finite domain and calling a SAT solver.

<a name="acr-MGU"></a>
## MGU

Most General Unifier. The unifier of two terms from which every other unifier can be obtained by further instantiation.

<a name="acr-NIA"></a>
## NIA

Nonlinear Integer Arithmetic. SMT-LIB logic component: integers with multiplication of variables.

<a name="acr-NNF"></a>
## NNF

Negation Normal Form. A formula where negation is applied only to atoms and the only connectives left are conjunction and disjunction.

<a name="acr-NP"></a>
## NP

Nondeterministic Polynomial time. The class of decision problems whose yes-answers can be checked in polynomial time, given a certificate.

<a name="acr-NRA"></a>
## NRA

Nonlinear Real Arithmetic. SMT-LIB logic component: reals with multiplication of variables.

<a name="acr-OEIS"></a>
## OEIS

On-Line Encyclopedia of Integer Sequences. Database of integer sequences; the intind_oeis schedule targets induction problems derived from it.

<a name="acr-QA"></a>
## QA

Question Answering. Extracting witnesses for an existential conjecture from its proof; Vampire's option `--question_answering`.

<a name="acr-QF"></a>
## QF

Quantifier-Free. Prefix of SMT-LIB logic names whose formulas contain no quantifiers.

<a name="acr-QKBO"></a>
## QKBO

Knuth-Bendix ordering variant for linear arithmetic. The term ordering that the ALASCA paper (TACAS 2023) defines for real arithmetic; Vampire's term_ordering value qkbo.

<a name="acr-SAT"></a>
## SAT

Boolean satisfiability. The problem of deciding whether a propositional formula has a satisfying truth assignment; also used for a program that solves it.

<a name="acr-SATconf"></a>
## SAT

International Conference on Theory and Applications of Satisfiability Testing. The conference; not to be confused with the problem SAT.

<a name="acr-SFINAE"></a>
## SFINAE

Substitution Failure Is Not An Error. The C++ template rule that silently discards an overload whose template arguments fail to substitute; the old DefaultHash dispatch was built on it.

<a name="acr-SInE"></a>
## SInE

SUMO Inference Engine (the axiom selection heuristic). Selects axioms related to the goal through shared symbols; used for large theories.

<a name="acr-SMT"></a>
## SMT

Satisfiability Modulo Theories. Satisfiability of formulas whose symbols are interpreted in background theories such as arithmetic or arrays.

<a name="acr-SMTCOMP"></a>
## SMT-COMP

Satisfiability Modulo Theories Competition. The yearly competition of SMT solvers; Vampire has a dedicated smtcomp mode and schedule.

<a name="acr-SMTLIB"></a>
## SMT-LIB

Satisfiability Modulo Theories Library. The standard input language and benchmark library of SMT solvers; Vampire reads its version 2 syntax.

<a name="acr-STL"></a>
## STL

Standard Template Library. The C++ standard containers and algorithms (std::vector, std::unordered_map, ...).

<a name="acr-SZS"></a>
## SZS

Sutcliffe-Zimmer-Schulz result ontology. Named after its authors Geoff Sutcliffe, Jürgen Zimmer and Stephan Schulz. The standard vocabulary of result statuses (Theorem, CounterSatisfiable, Timeout, ...) and output kinds used by ATP systems.

<a name="acr-TACAS"></a>
## TACAS

International Conference on Tools and Algorithms for the Construction and Analysis of Systems.

<a name="acr-TCF"></a>
## TCF

Typed Clause Form. The TPTP language for typed first-order clauses (tcf), printed by Vampire's tclausify mode.

<a name="acr-TF1"></a>
## TF1

Typed First-order form, rank-1 polymorphic. The TPTP extension of TFF with type variables and polymorphic symbols.

<a name="acr-TFF"></a>
## TFF

Typed First-order Form. The TPTP language for typed (many-sorted) first-order formulas, with arithmetic.

<a name="acr-THone"></a>
## TH1

Typed Higher-order Form with rank-1 polymorphism. The polymorphic extension of the TPTP THF language.

<a name="acr-THF"></a>
## THF

Typed Higher-order Form. The TPTP language for typed higher-order formulas.

<a name="acr-TIP"></a>
## TIP

Tons of Inductive Problems. A benchmark library of problems that need induction; the struct_induction_tip schedule targets it.

<a name="acr-TOD"></a>
## TOD

Term Ordering Diagram. A data structure that precompiles the ordering checks needed for a rewrite rule, so forward demodulation can test them quickly at run time.

<a name="acr-TPTP"></a>
## TPTP

Thousands of Problems for Theorem Provers. The standard problem library for ATP systems, and the family of input languages it defines.

<a name="acr-TRS"></a>
## TRS

Term Rewriting System. A set of oriented equations $`l \to r`$ used to replace instances of $`l`$ by instances of $`r`$.

<a name="acr-TSTP"></a>
## TSTP

Thousands of Solutions from Theorem Provers. The companion library of solutions to TPTP problems, and the TPTP-based format for proofs and models.

<a name="acr-TXF"></a>
## TXF

Typed eXtended First-order Form. The TPTP language that adds FOOL constructs (formulas as terms, if-then-else, let) to TFF.

<a name="acr-UB"></a>
## UB

Undefined Behaviour. A C++ program state the language standard gives no meaning to; the compiler may assume it never happens.

<a name="acr-UBSan"></a>
## UBSan

UndefinedBehaviorSanitizer. A compiler instrumentation that detects undefined behaviour such as signed overflow at run time.

<a name="acr-UEQ"></a>
## UEQ

Unit EQuality. Problems whose clauses are all unit equalities or disequalities; also a CASC division.

<a name="acr-UF"></a>
## UF

Uninterpreted Functions. SMT-LIB logic component: function and predicate symbols with no fixed meaning.

<a name="acr-UFLIA"></a>
## UFLIA

Uninterpreted Functions and Linear Integer Arithmetic. An SMT-LIB logic with quantifiers.

<a name="acr-UIP"></a>
## UIP

Unique Implication Point. A node of the CDCL implication graph through which every path from the current decision to the conflict passes.

<a name="acr-URR"></a>
## URR

Unit-Resulting Resolution. A resolution rule that resolves a clause with n literals against n-1 unit clauses at once and produces a unit clause.

<a name="acr-UWA"></a>
## UWA

Unification With Abstraction. Unification that, instead of failing on interpreted terms, returns constraints to be solved by theory reasoning.

<a name="acr-VIRAS"></a>
## VIRAS

Virtual Integer-Real Arithmetic Substitution. A conflict-driven quantifier elimination method for integer-real arithmetic used inside ALASCA (option name virtual_integer_real_arithmetic_substitution).

<a name="acr-VSIDS"></a>
## VSIDS

Variable State Independent Decaying Sum. The CDCL branching heuristic that prefers variables that took part in recent conflicts.

<a name="acr-WSL"></a>
## WSL

Windows Subsystem for Linux. Runs Linux binaries on Windows; it gives no access to hardware performance counters, so Vampire's instruction limits are not enforced there.
