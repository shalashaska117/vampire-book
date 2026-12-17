[Previous](01-prop.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](03-metatheory.md)

<a name="ch-fol"></a>
# 2. First-order logic: syntax and semantics

First-Order Logic ([FOL](glossary.md#acr-FOL)) adds individuals, functions, relations and quantifiers to propositional logic. It is the logic of almost all Vampire input: the Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) languages Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)), First-Order Form ([FOF](glossary.md#acr-FOF)) and Typed First-order Form ([TFF](glossary.md#acr-TFF)) are first-order, and so is most of Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)).

<a name="sec-la-signature"></a>
## 2.1 Signatures

**Definition (Signature)**

A **signature** $`\Sigma`$ is a set of **function symbols** and **predicate symbols**, each with a fixed **arity** (number of arguments). A function symbol of arity 0 is a **constant**. A predicate symbol of arity 0 is a propositional variable.

Write $`f/2`$ for a binary function symbol $`f`$. Equality, $`=`$, is a binary predicate with a fixed meaning and is not part of $`\Sigma`$ ([Section 2.12](02-fol.md#sec-la-equality)). Besides $`\Sigma`$ there is a countably infinite set of **variables** $`x, y, z, \dots`$

**In Vampire**

The signature is a single global object of class `Kernel::Signature` ([`Kernel/Signature.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Signature.hpp)), reached as `env.signature`. Each symbol is a `Signature::Symbol` with its name, arity and type. Functions and predicates are numbered separately; terms and literals refer to symbols by number. See [Chapter 15](15-datastructures.md#ch-datastructures).

<a name="sec-la-terms"></a>
## 2.2 Terms

**Definition (Term)**

The **terms** over $`\Sigma`$ are: every variable; and $`f(t_1, \dots, t_n)`$ whenever $`f/n \in \Sigma`$ and $`t_1, \dots, t_n`$ are terms. A constant $`c`$ is the term $`c()`$. A term without variables is **ground**.

A term is a tree. A **position** is a path from the root, written as a sequence of argument indices: in $`f(g(x), a)`$ the subterm at position $`1`$ is $`g(x)`$, at position $`1.1`$ is $`x`$, at position $`2`$ is $`a`$, and at the empty position $`\varepsilon`$ is the whole term. $`t|_p`$ is the subterm at $`p`$ and $`t[s]_p`$ is $`t`$ with that subterm replaced by $`s`$. Superposition and demodulation rewrite at positions ([Chapter 6](06-equality.md#ch-equality)).

**Example (Terms over a small signature)**

With $`\Sigma = \{\, 0/0,\ s/1,\ +/2 \,\}`$: $`0`$, $`s(0)`$, $`x + s(y)`$ and $`s(s(0)) + 0`$ are terms; the first, second and fourth are ground.

<a name="sec-la-atoms"></a>
## 2.3 Atoms and literals

**Definition (Atom and literal)**

An **atom** is $`P(t_1, \dots, t_n)`$ for a predicate symbol $`P/n`$, or an equation $`s = t`$. A **literal** is an atom or a negated atom. $`s \neq t`$ abbreviates $`\neg (s = t)`$.

<a name="sec-la-formulas"></a>
## 2.4 Formulas

**Definition (First-order formula)**

```math
F ::= A \mid \top \mid \bot \mid \neg F \mid F \land F \mid F \lor F \mid F \rightarrow F \mid F \leftrightarrow F \mid \forall x\, F \mid \exists x\, F
```

where $`A`$ ranges over atoms and $`x`$ over variables. $`\forall`$ is the **universal quantifier**, $`\exists`$ the **existential quantifier**.

**Example (Formalising a sentence)**

"Every natural number has a successor greater than itself": $`\forall x\, (N(x) \rightarrow \exists y\, (y = s(x) \land x < y))`$.

**In Vampire**

Formulas are objects of class `Kernel::Formula` ([`Kernel/Formula.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Formula.hpp)) with subclasses for atoms (`AtomicFormula`), negation (`NegatedFormula`), $`n`$-ary conjunction and disjunction (`JunctionFormula`), binary connectives (`BinaryFormula`) and quantifiers (`QuantifiedFormula`). The connectives are the enum `Connective` in [`Kernel/Connective.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Connective.hpp): `LITERAL`, `AND`, `OR`, `IMP`, `IFF`, `XOR`, `NOT`, `FORALL`, `EXISTS`, plus Boolean terms and the constants true and false.

<a name="sec-la-free-vars"></a>
## 2.5 Free and bound variables

**Definition (Free variable, sentence)**

An occurrence of $`x`$ in $`F`$ is **bound** if it lies inside a subformula $`\forall x\, G`$ or $`\exists x\, G`$, and **free** otherwise. A formula without free variables is a **sentence** (or closed formula). The **universal closure** of $`F`$ with free variables $`x_1, \dots, x_n`$ is $`\forall x_1 \dots \forall x_n\, F`$.

In $`\forall x\, P(x, y) \lor Q(x)`$ the first $`x`$ is bound, the $`x`$ in $`Q(x)`$ is free, and $`y`$ is free. Axioms and conjectures are sentences. Clauses have free variables, read as universally quantified ([Section 4.6](04-normal.md#sec-la-clausal-form)).

<a name="sec-la-capture"></a>
## 2.6 Substitution into formulas and variable capture

Replacing a free variable by a term is the basic operation of instantiation. Done naively, it can change the meaning of a formula.

**Definition (Capture-avoiding substitution)**

$`F[x \mapsto t]`$ replaces every free occurrence of $`x`$ in $`F`$ by $`t`$. It is **capture-avoiding** if no variable of $`t`$ becomes bound by a quantifier of $`F`$; when that would happen, the bound variable is renamed first.

**Example (Capture)**

$`F = \exists y\, (y \neq x)`$ says "something differs from $`x`$". Substituting $`x \mapsto y`$ naively gives $`\exists y\, (y \neq y)`$, which is false. Rename first: $`\exists z\, (z \neq x)`$, then substitute: $`\exists z\, (z \neq y)`$, which keeps the meaning.

**In Vampire (Rectification)**

Vampire avoids capture once and for all by rectification: [`Shell/Rectify.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Rectify.cpp) renames bound variables so that no variable is bound twice and no variable is both free and bound. It is the first transformation applied to every formula in preprocessing ([Chapter 16](16-preprocessing.md#ch-preprocessing)).

<a name="sec-la-structures"></a>
## 2.7 Structures and interpretations

**Definition (Structure)**

A **structure** (or interpretation) $`\mathcal{M}`$ for $`\Sigma`$ consists of a non-empty set $`D`$, the **domain**, and for each symbol an interpretation: a function $`f^{\mathcal{M}} : D^n \to D`$ for each $`f/n`$, an element $`c^{\mathcal{M}} \in D`$ for each constant, and a relation $`P^{\mathcal{M}} \subseteq D^n`$ for each $`P/n`$.

**Example (Two structures for one signature)**

Take $`\Sigma = \{\, 0/0,\ s/1,\ </2 \,\}`$. The standard structure has $`D = \mathbb{N}`$, $`0`$ as zero, $`s`$ as $`n \mapsto n+1`$, $`<`$ as the usual order. Another one has $`D = \{a, b\}`$, $`0^{\mathcal{M}} = a`$, $`s^{\mathcal{M}}(a) = b`$, $`s^{\mathcal{M}}(b) = a`$, $`<^{\mathcal{M}} = \{(a,b)\}`$. Both interpret every symbol; the formulas they satisfy differ.

The domain must be non-empty. This convention makes $`\forall x\, P(x) \rightarrow \exists x\, P(x)`$ valid and is assumed by all standard provers.

<a name="sec-la-evaluation"></a>
## 2.8 Variable assignments and evaluation

**Definition (Assignment and term value)**

A **variable assignment** is a map $`\alpha`$ from variables to $`D`$. The value of a term is $`x^{\mathcal{M},\alpha} = \alpha(x)`$ and $`f(t_1,\dots,t_n)^{\mathcal{M},\alpha} = f^{\mathcal{M}}(t_1^{\mathcal{M},\alpha}, \dots, t_n^{\mathcal{M},\alpha})`$. $`\alpha[x \mapsto d]`$ is $`\alpha`$ changed to send $`x`$ to $`d`$.

<a name="sec-la-satisfaction"></a>
## 2.9 The satisfaction relation

**Definition (Satisfaction (Tarski))**

$`\mathcal{M}, \alpha \models F`$ is defined by induction on $`F`$:

- $`\mathcal{M}, \alpha \models P(t_1,\dots,t_n)`$ iff $`(t_1^{\mathcal{M},\alpha}, \dots, t_n^{\mathcal{M},\alpha}) \in P^{\mathcal{M}}`$;
- $`\mathcal{M}, \alpha \models s = t`$ iff $`s^{\mathcal{M},\alpha}`$ and $`t^{\mathcal{M},\alpha}`$ are the same element;
- the connectives follow the truth tables of [Section 1.2](01-prop.md#sec-la-assignment);
- $`\mathcal{M}, \alpha \models \forall x\, F`$ iff $`\mathcal{M}, \alpha[x \mapsto d] \models F`$ for every $`d \in D`$;
- $`\mathcal{M}, \alpha \models \exists x\, F`$ iff $`\mathcal{M}, \alpha[x \mapsto d] \models F`$ for some $`d \in D`$.

For a sentence the assignment does not matter, so write $`\mathcal{M} \models F`$.

**Example**

In the two-element structure of [Section 2.7](02-fol.md#sec-la-structures), $`\forall x\, s(s(x)) = x`$ holds ($`s`$ swaps $`a`$ and $`b`$), and $`\forall x\, \neg(x < x)`$ holds. In $`\mathbb{N}`$ the first fails.

<a name="sec-la-models"></a>
## 2.10 Models, validity, satisfiability and consequence

**Definition (Model, validity, consequence)**

$`\mathcal{M}`$ is a **model** of a sentence $`F`$ (or of a set $`\Gamma`$) if $`\mathcal{M} \models F`$ (for all members). $`F`$ is satisfiable if it has a model, valid if every structure is a model, and unsatisfiable if it has no model. $`\Gamma \models F`$, "$`F`$ is a **logical consequence** of $`\Gamma`$", if every model of $`\Gamma`$ is a model of $`F`$.

The refutation principle of [Section 1.4](01-prop.md#sec-la-entailment) carries over unchanged: $`\Gamma \models F`$ iff $`\Gamma \cup \{\neg F\}`$ has no model. The difference from propositional logic is that there are infinitely many structures, many of them infinite, so they cannot be enumerated. That is why first-order validity is undecidable ([Section 3.5](03-metatheory.md#sec-la-undecidability)).

<a name="sec-la-theories"></a>
## 2.11 Theories

**Definition (Theory)**

A **theory** is a set of sentences. The theory of a structure $`\mathcal{M}`$ is the set of all sentences true in $`\mathcal{M}`$. A theory is **axiomatised** by a set of axioms $`A`$ when it consists of the consequences of $`A`$.

**Example (Group theory)**

Axioms over $`\{e/0, \cdot/2, {}^{-1}/1\}`$: $`\forall x\,\forall y\,\forall z\, (x \cdot y) \cdot z = x \cdot (y \cdot z)`$, $`\forall x\, e \cdot x = x`$, $`\forall x\, x^{-1} \cdot x = e`$. A typical conjecture is $`\forall x\, x \cdot e = x`$. The Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) library ships such axiom sets as files in its `Axioms/` directory, which problems include.

Some theories, such as integer arithmetic, cannot be finitely axiomatised in a way a prover can use completely. Vampire handles them with built-in (interpreted) symbols, theory axioms and dedicated rules ([Chapter 9](09-extensions.md#ch-extensions), [Chapter 21](21-theories.md#ch-theories)).

<a name="sec-la-equality"></a>
## 2.12 Equality

In first-order logic with equality the symbol $`=`$ is always interpreted as identity on the domain. An alternative is to treat $`=`$ as an ordinary predicate and add the **equality axioms**:

- reflexivity $`\forall x\, x = x`$, symmetry $`\forall x\, \forall y\, (x = y \rightarrow y = x)`$, transitivity $`\forall x\, \forall y\, \forall z\, (x = y \land y = z \rightarrow x = z)`$;
- congruence for each $`f/n`$: $`x_1 = y_1 \land \dots \land x_n = y_n \rightarrow f(x_1,\dots,x_n) = f(y_1,\dots,y_n)`$, and for each $`P/n`$: $`x_1 = y_1 \land \dots \land x_n = y_n \land P(x_1,\dots,x_n) \rightarrow P(y_1,\dots,y_n)`$.

A set of sentences has a model with true identity if and only if it has a model of these axioms. The axioms make resolution provers very slow, which is the reason for superposition ([Chapter 6](06-equality.md#ch-equality), [Chapter 7](07-superposition.md#ch-superposition)).

**In Vampire (Equality proxy)**

The option [`--equality_proxy`](29-option-reference.md#opt-equality_proxy) ([`-ep`](29-option-reference.md#opt-equality_proxy), default `off`) implements the axiom approach: it replaces $`s = t`$ by a fresh predicate $`E(s,t)`$ and adds reflexivity (`R`), symmetry (`S`), transitivity (`T`) and congruence (`C`) clauses according to the value `R`, `RS`, `RST` or `RSTC`. Some strategies in the portfolio use it.

<a name="sec-la-sorts-pointer"></a>
## 2.13 Sorts, briefly

The logic above is unsorted: one domain for everything. Real inputs are typed: Typed First-order Form ([TFF](glossary.md#acr-TFF)) and Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) have sorts such as integers, lists or user-declared types, each with its own domain. Many-sorted logic, polymorphism, Boolean terms and higher-order logic are covered in [Chapter 9](09-extensions.md#ch-extensions). All definitions of this chapter generalise directly, with one domain per sort.

[Previous](01-prop.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](03-metatheory.md) · [Edit source](../chapters/logic/02-fol.tex)
