[Previous](08-simplification.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](10-models.md)

<a name="ch-extensions"></a>
# 9. Beyond plain first-order logic

Real problems come from program verification, mathematics libraries and interactive provers. They use types, Booleans as values, arithmetic, datatypes, arrays, induction and functions as values. This chapter defines each extension, says what it does to decidability and completeness, and points to how Vampire handles it.

<a name="sec-lb-sorts"></a>
## 9.1 Many-sorted logic

**Definition (Many-sorted logic)**

In **many-sorted** (typed) first-order logic, every term has a **sort**. Each function symbol has a type $`f : \tau_1 \times \dots \times \tau_n \to \tau`$, each predicate $`p : \tau_1 \times \dots \times \tau_n \to o`$, and each variable is bound with a sort. A structure has a separate non-empty domain for each sort. Equality is only between terms of the same sort.

Sorts do not add expressive power: a sorted problem can be translated to an unsorted one with sort predicates. They do help the search: ill-sorted terms are never built, unification fails early on sort clashes, and variables of a sort with few elements can be reasoned about separately. The Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) Typed First-order Form ([TFF](glossary.md#acr-TFF)) language is many-sorted, with the predefined sorts `$i` (individuals), `$o` (Booleans), `$int`, `$rat` and `$real`.

**Takeaway (Sorts and domain sizes)**

Different sorts may have different domain sizes. A model can make one sort finite and another infinite. Finite model building uses this heavily ([Section 10.5](10-models.md#sec-lb-mace)); it even infers sorts in unsorted problems.

<a name="sec-lb-polymorphism"></a>
## 9.2 Rank-1 polymorphism

**Definition (Rank-1 polymorphism)**

In **rank-1 polymorphic** logic, types may contain type variables, and a symbol is declared with type variables quantified at the top of its type: $`\mathit{cons} : \Pi \alpha.\ \alpha \times \mathit{list}(\alpha) \to \mathit{list}(\alpha)`$. Formulas may quantify over type variables only at the outermost level. A use of the symbol instantiates the type variables.

Polymorphism lets one axiomatise generic libraries once (lists, sets, maps) instead of once per element type. For the calculus, types become part of terms and unification also unifies types. The Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) languages Typed First-order form, rank-1 polymorphic ([TF1](glossary.md#acr-TF1)) and Typed Higher-order Form with rank-1 polymorphism ([TH1](glossary.md#acr-THone)) are the polymorphic variants of Typed First-order Form ([TFF](glossary.md#acr-TFF)) and Typed Higher-order Form ([THF](glossary.md#acr-THF)).

**In Vampire**

Vampire supports polymorphic first-order and higher-order input (Bhayat and Reger, "A Polymorphic Vampire", 2020). Sorts are terms of a special kind, so type variables are ordinary variables in sort position and are unified with the rest. Note that finite model building rejects polymorphic problems.

<a name="sec-lb-fool"></a>
## 9.3 FOOL: Booleans as first-class values

**Definition (FOOL)**

first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) (Kotelnikov, Kovács, Reger and Voronkov, 2016) extends many-sorted logic so that the Boolean sort is an ordinary sort:

- formulas can occur as terms, for example $`f(p \land q)`$ or $`x \simeq (y \lor z)`$ for Boolean $`x`$;
- there are variables of Boolean sort, and $`\forall x{:}o`$ quantifies over truth values;
- if-then-else: $`\mathit{ite}(\varphi, s, t)`$ is $`s`$ when $`\varphi`$ holds and $`t`$ otherwise, for terms and for formulas;
- let-in: $`\mathit{let}\ f(\bar x) = s\ \mathit{in}\ t`$ binds a local function or predicate definition inside $`t`$.

The semantics adds two axioms: $`\top \not\simeq \bot`$ and $`\forall x{:}o\,(x \simeq \top \lor x \simeq \bot)`$.

These constructs appear naturally in program semantics (conditional expressions, local variables) and in Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)), where Booleans were always first-class. In Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) they are written `$ite` and `$let` in the Typed eXtended First-order Form ([TXF](glossary.md#acr-TXF)) language.

<a name="sec-lb-fool-elim"></a>
### 9.3.1 Eliminating FOOL

A formula of [FOOL](glossary.md#acr-FOOL) can be translated to an equisatisfiable first-order one. Each formula in term position is named by a fresh Boolean constant or function with a defining formula; each $`\mathit{ite}`$ term is replaced by a fresh function defined by two conditional equations; each $`\mathit{let}`$ is inlined or replaced by a fresh symbol with its definition. Clausification can do this on the fly instead of as a separate pass.

<a name="sec-lb-languages-fool-example"></a>
**Example (FOOL elimination in Vampire)**

Problem: $`p : o`$, $`f : o \to \iota`$, axiom $`f(p) \not\simeq f(\top)`$, conjecture $`\neg p`$. Vampire's proof:

```text
1.  f(p) != f($true)                    [input a1]
5.  p <=> (bG0 = $true)                 [fool_formula_definition]
6.  f(bG0) != f($true)                  [fool_elimination 4,5]
10. bG0 = $true | ~p                    [cnf_transformation 9]
12. p                                   [cnf_transformation 7]
15. bG0 = $true                         [forward_subsumption_resolution 10,12]
16. f($true) != f($true)                [superposition 11,15]
17. $false                              [trivial_inequality_removal 16]
```

The formula $`p`$ in argument position is replaced by a Boolean constant `bG0` with the definition $`p \Leftrightarrow \mathtt{bG0} \simeq \top`$ (step 5).

**In Vampire (FOOL)**

[`Shell/FOOLElimination.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/FOOLElimination.cpp) does the translation; [`Shell/NewCNF.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/NewCNF.cpp) (option [`--newcnf`](29-option-reference.md#opt-newcnf), default off) clausifies [FOOL](glossary.md#acr-FOOL) formulas directly with naming. [`--fool_paramodulation`](29-option-reference.md#opt-fool_paramodulation) ([`-foolp`](29-option-reference.md#opt-fool_paramodulation)) replaces the axiom $`x \simeq \top \lor x \simeq \bot`$ by a dedicated inference, which avoids the axiom's explosion.

<a name="sec-lb-theories"></a>
## 9.4 Theories and interpreted symbols

**Definition (Theory, interpreted symbol)**

A **theory** fixes the meaning of some symbols, its **interpreted symbols**: for example $`+`$, $`<`$ and the numerals $`0, 1, 2, \dots`$ on the integers. A formula is valid *modulo* the theory if it holds in every structure that interprets those symbols as intended. The other symbols are uninterpreted.

A theory can be given by axioms (a set of first-order formulas) or by a class of intended structures ("the integers"). The second is the common case for arithmetic and the source of the difficulty: the intended structure is usually not axiomatisable in first-order logic.

<a name="sec-lb-arithmetic"></a>
## 9.5 Arithmetic

<a name="sec-lb-arith-decidability"></a>
### 9.5.1 Which arithmetic theories are decidable

| Theory | Content | Status |
| --- | --- | --- |
| Presburger arithmetic | integers with $`+`$, $`<`$, constants (linear integer arithmetic), full quantifiers | decidable (Presburger 1929) |
| Linear real arithmetic | reals or rationals with $`+`$, $`<`$, constants | decidable (Fourier-Motzkin, quantifier elimination) |
| Real closed fields | reals with $`+`$, $`\cdot`$, $`<`$ | decidable (Tarski) |
| Peano arithmetic | naturals with $`+`$, $`\cdot`$ | undecidable, incomplete (Gödel) |
| Nonlinear integer equations | existence of integer solutions to polynomial equations | undecidable even without $`\forall`$ (Matiyasevich, Hilbert's tenth problem) |
| Linear integer arithmetic + uninterpreted symbols | Presburger plus free functions or predicates | not even semi-decidable: $`\Pi^1_1`$-complete (Halpern 1991) |

**Takeaway (Why provers are incomplete with arithmetic)**

The last row is the typical verification problem: quantifiers, uninterpreted functions and integers together. Validity in that combination is not recursively enumerable, so *no* sound proof procedure can prove all valid formulas. A first-order prover can still prove many of them; it just cannot be complete, and it can never conclude satisfiability from saturation, because the arithmetic axioms it uses do not characterise the integers.

<a name="sec-lb-arith-methods"></a>
### 9.5.2 How a superposition prover does arithmetic

- Evaluation: ground interpreted terms and literals are computed: $`2+3`$ becomes $`5`$, $`3 < 2`$ becomes false.
- Theory axioms: add a finite set of valid axioms, such as commutativity and associativity of $`+`$, $`x + 0 \simeq x`$, transitivity and totality of $`<`$, and on integers $`\neg(x < y) \lor \neg(y < x+1)`$ (no integer lies strictly between $`x`$ and $`x+1`$). Sound and incomplete.
- Theory instantiation: use an Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) solver to find instances of variables that make theory literals false, then simplify.
- Unification with abstraction: let unification succeed on terms like $`x + 1`$ and $`a`$ by producing a constraint $`x+1 \not\simeq a`$ instead of failing.
- A dedicated calculus: Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) integrates linear arithmetic into superposition, with normalised linear terms, inequality rules (a Fourier-Motzkin step built into the calculus) and its own ordering.

**In Vampire (Arithmetic)**

[`--theory_axioms`](29-option-reference.md#opt-theory_axioms) ([`-tha`](29-option-reference.md#opt-theory_axioms): `on` default, `some`, `off`) in [`Shell/TheoryAxioms.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/TheoryAxioms.cpp); evaluation in [`Kernel/InterpretedLiteralEvaluator.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/InterpretedLiteralEvaluator.cpp); theory instantiation in [`Inferences/TheoryInstAndSimp.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/TheoryInstAndSimp.cpp); [ALASCA](glossary.md#acr-ALASCA) in [`Kernel/ALASCA`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/Kernel/ALASCA) and [`Inferences/ALASCA`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/Inferences/ALASCA). [Chapter 21](21-theories.md#ch-theories) covers all of these.

<a name="sec-lb-arrays"></a>
## 9.6 Arrays

**Definition (Theory of arrays)**

The **theory of arrays** has sorts for indices, elements and arrays, and two functions: $`\mathit{select}(a, i)`$ reads, $`\mathit{store}(a, i, v)`$ writes. Its axioms:

```math
\begin{aligned}
&\mathit{select}(\mathit{store}(a,i,v), i) \simeq v && \text{(read over write, same index)}\\
&i \simeq j \lor \mathit{select}(\mathit{store}(a,i,v), j) \simeq \mathit{select}(a,j) && \text{(read over write, other index)}\\
&(\forall i\ \mathit{select}(a,i) \simeq \mathit{select}(b,i)) \to a \simeq b && \text{(extensionality)}
\end{aligned}
```

The first two axioms are equations that superposition handles well. Extensionality is the hard one: in clause form it needs a Skolem function $`\mathit{diff}(a,b)`$, giving $`\mathit{select}(a, \mathit{diff}(a,b)) \not\simeq \mathit{select}(b, \mathit{diff}(a,b)) \lor a \simeq b`$, which superposes with almost everything.

**In Vampire**

Array axioms are added in [`Shell/TheoryAxioms.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/TheoryAxioms.cpp) (`addArrayWriteAxioms`, `addArrayExtensionalityAxioms`). [`--extensionality_resolution`](29-option-reference.md#opt-extensionality_resolution) replaces the extensionality axiom by a dedicated rule (Gupta, Kovács, Kragl and Voronkov, 2014): it resolves a disequality $`a \not\simeq b`$ between arrays directly with the extensionality clause.

<a name="sec-lb-datatypes"></a>
## 9.7 Algebraic datatypes and term algebras

**Definition (Algebraic datatype)**

An Algebraic DataType ([ADT](glossary.md#acr-ADT)) is a sort whose values are finite trees built from **constructors**. Example: $`\mathit{nat}`$ with $`\mathit{zero}`$ and $`\mathit{succ}(\mathit{nat})`$; $`\mathit{list}`$ with $`\mathit{nil}`$ and $`\mathit{cons}(\mathit{elem}, \mathit{list})`$. Each constructor argument has a destructor (selector), such as $`\mathit{head}`$ and $`\mathit{tail}`$.

The intended model is the **term algebra**: the set of ground constructor terms. It satisfies:

- distinctness: $`c(\bar x) \not\simeq d(\bar y)`$ for different constructors $`c, d`$;
- injectivity: $`c(x_1,\dots,x_n) \simeq c(y_1,\dots,y_n) \to x_i \simeq y_i`$;
- exhaustiveness: every value is built by some constructor: $`\forall x\,(\exists \bar y\ x \simeq c_1(\bar y) \lor \dots \lor \exists \bar y\ x \simeq c_k(\bar y))`$;
- acyclicity: no term equals one of its proper subterms: $`x \not\simeq \mathit{succ}(x)`$, $`x \not\simeq \mathit{succ}(\mathit{succ}(x))`$, and so on.

Acyclicity is an infinite schema. It can be expressed finitely with a subterm predicate and transitivity, or built into an inference rule. Without it the axioms admit non-standard models with cyclic elements, but no first-order axiomatisation captures *induction* over the datatype ([Section 9.8](09-extensions.md#sec-lb-induction)).

**Definition (Codatatype)**

A **codatatype** has the same constructors but its values may be infinite trees, such as infinite streams. Acyclicity no longer holds (a stream can equal its own tail); instead, two values are equal when they are bisimilar, that is, they cannot be distinguished by any finite sequence of destructor applications.

**In Vampire (Term algebras)**

Kovács, Robillard and Voronkov, "Coming to terms with quantified reasoning" (2017), added term algebras and codatatypes to Vampire. [`--term_algebra_rules`](29-option-reference.md#opt-term_algebra_rules) ([`-tar`](29-option-reference.md#opt-term_algebra_rules), default on) enables distinctness and injectivity as rules; [`--term_algebra_acyclicity`](29-option-reference.md#opt-term_algebra_acyclicity) ([`-tac`](29-option-reference.md#opt-term_algebra_acyclicity)) chooses `off` (default; sound but incomplete), `axiom`, `rule` or `light`. Code: [`Shell/TermAlgebra.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/TermAlgebra.cpp), [`Inferences/TermAlgebraReasoning.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/TermAlgebraReasoning.cpp).

<a name="sec-lb-induction"></a>
## 9.8 Induction

**Definition (Induction principle)**

The **induction principle** for natural numbers states, for every property $`P`$:

```math
P(0) \land \forall n\,(P(n) \to P(n+1)) \to \forall n\,P(n).
```

For a datatype, **structural induction** has one premise per constructor: for lists, $`P(\mathit{nil}) \land \forall x, l\,(P(l) \to P(\mathit{cons}(x,l))) \to \forall l\,P(l)`$.

<a name="sec-lb-induction-not-fo"></a>
### 9.8.1 Why induction is not first-order

Quantifying over all properties $`P`$ is second-order. In first-order logic one can only add an **induction schema**: one axiom for each formula $`P`$, infinitely many. Even the full schema does not characterise the natural numbers (compactness gives non-standard models), and, more practically, a prover cannot add infinitely many axioms. Properties such as $`x + y \simeq y + x`$, which follow from the recursive definition of $`+`$ by induction, are *not* consequences of the finite first-order axioms: there are non-standard models where they fail. A saturation prover alone will never prove them.

<a name="sec-lb-induction-saturation"></a>
### 9.8.2 Induction in saturation

The method of Reger and Voronkov (2019) adds induction as an inference rule. When a clause contains a ground literal $`\neg L[a]`$ where $`a`$ is a constant of an inductive sort (typically a Skolem constant from the negated goal), the rule adds the clausified induction axiom for the property $`L[x]`$:

```math
\frac{\neg L[a] \lor C}{\operatorname{clausify}\big(L[\mathit{zero}] \land \forall x(L[x] \to L[\mathit{succ}(x)]) \to \forall x\, L[x]\big)}
```

Superposition then refutes the instance together with $`\neg L[a]`$. Extensions: induction with generalisation (several occurrences of $`a`$), multiple variables, integer induction with bounds (Hozzová, Kovács and Voronkov, 2021), and induction on recursive function definitions.

**In Vampire (Induction)**

[`--induction`](29-option-reference.md#opt-induction) ([`-ind`](29-option-reference.md#opt-induction)): `none` (default), `struct`, `int`, `both`. [`--structural_induction_kind`](29-option-reference.md#opt-structural_induction_kind) ([`-sik`](29-option-reference.md#opt-structural_induction_kind)) and [`--int_induction_kind`](29-option-reference.md#opt-int_induction_kind) ([`-iik`](29-option-reference.md#opt-int_induction_kind)) choose the schema. Code: [`Inferences/Induction.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/Induction.cpp), [`Inferences/InductionHelper.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/InductionHelper.cpp).

<a name="sec-lb-hol"></a>
## 9.9 Higher-order logic

<a name="sec-lb-hol-types"></a>
### 9.9.1 Simple types and lambda terms

**Definition (Simply typed lambda calculus)**

**Simple types** are built from base types ($`\iota`$ for individuals, $`o`$ for Booleans) with the arrow: $`\tau \to \sigma`$ is the type of functions from $`\tau`$ to $`\sigma`$. **Terms** are variables, constants, applications $`s\,t`$ and **lambda abstractions** $`\lambda x{:}\tau.\, s`$. Higher-Order Logic ([HOL](glossary.md#acr-HOL)) formulas are terms of type $`o`$, with $`\forall`$, $`\exists`$ and the connectives as constants.

Functions are values: variables may range over functions and predicates, a predicate may take a predicate as argument, and $`\lambda x.\, f(x, a)`$ is a term.

<a name="sec-lb-beta-eta"></a>
### 9.9.2 Beta and eta

**Definition (Beta and eta)**

**$`\beta`$-reduction**: $`(\lambda x.\, s)\, t \to_\beta s[x := t]`$, substitution avoiding capture. **$`\eta`$-conversion**: $`\lambda x.\, s\, x =_\eta s`$ when $`x`$ does not occur free in $`s`$.

In the simply typed calculus, $`\beta\eta`$-reduction terminates and is confluent, so every term has a unique $`\beta\eta`$-normal form. Provers keep terms in this normal form.

<a name="sec-lb-henkin"></a>
### 9.9.3 Semantics: standard and Henkin

**Definition (Standard and Henkin semantics)**

In **standard semantics**, the domain of type $`\tau \to \sigma`$ is the set of *all* functions from $`D_\tau`$ to $`D_\sigma`$. In **Henkin semantics** (general models), it can be any subset that is closed enough to interpret every lambda term.

**Theorem (Completeness depends on semantics)**

For standard semantics, the set of valid higher-order formulas is not recursively enumerable, so no complete proof system exists (a consequence of Gödel's incompleteness theorem). For Henkin semantics, complete calculi exist (Henkin, 1950): [HOL](glossary.md#acr-HOL) with Henkin semantics behaves like a many-sorted first-order logic.

Higher-order provers are complete, when they are, with respect to Henkin semantics. They usually also assume extensionality: $`(\forall x\, f\,x \simeq g\,x) \to f \simeq g`$, and $`(p \Leftrightarrow q) \to p \simeq q`$ for Booleans.

<a name="sec-lb-ho-unification"></a>
### 9.9.4 Higher-order unification

**Takeaway**

Higher-order unification is undecidable (Huet 1973; Goldfarb 1981 already for second order), and there may be infinitely many most general unifiers: $`F\,a \simeq a`$ is solved by both $`F \mapsto \lambda x.\, x`$ and $`F \mapsto \lambda x.\, a`$, and neither is an instance of the other. Provers therefore enumerate unifiers lazily, bound the depth, or postpone hard flex-flex pairs (both sides headed by variables), as in Huet's pre-unification.

<a name="sec-lb-applicative"></a>
### 9.9.5 Encodings into first-order logic

**Definition (Applicative encoding)**

The **applicative encoding** writes every application with an explicit binary symbol: $`f(a, b)`$ becomes $`\mathit{app}(\mathit{app}(f, a), b)`$. Function symbols become constants and partial application is expressible.

Lambda abstractions can be removed by **combinators** (S, K, I, B, C, with $`\mathrm{K}\,x\,y = x`$ and $`\mathrm{S}\,x\,y\,z = x\,z\,(y\,z)`$) or by lambda lifting into fresh named functions. Encodings let a first-order prover handle [HOL](glossary.md#acr-HOL), but they hide structure from the ordering and indexing, so native higher-order calculi are stronger.

**In Vampire (Higher-order Vampire)**

Vampire reads Typed Higher-order Form ([THF](glossary.md#acr-THF)). Earlier versions translated lambdas to combinators (Bhayat and Reger, 2020); the current code represents lambda terms with de Bruijn indices ([`Kernel/HOL/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/Kernel/HOL/)) and has native rules: argument congruence, positive and negative extensionality, primitive instantiation, choice, and bounded imitation/projection unification ([`Inferences/HOL/ImitateProject.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/HOL/ImitateProject.cpp), depth [`--hol_unif_depth`](29-option-reference.md#opt-hol_unif_depth), default 2). Clausification of Boolean subterms happens during search ([`--cnf_on_the_fly`](29-option-reference.md#opt-cnf_on_the_fly)). [Chapter 22](22-hol.md#ch-hol) gives the details.

[Previous](08-simplification.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](10-models.md) · [Edit source](../chapters/logic/09-extensions.tex)
