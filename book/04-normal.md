[Previous](03-metatheory.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](05-resolution.md)

<a name="ch-normal"></a>
# 4. Normal forms and clausification

Resolution and superposition work on clauses. **Clausification** turns arbitrary first-order formulas into an equisatisfiable set of clauses. Its quality matters: a bad clausification can make a problem many times harder.

<a name="sec-la-pipeline"></a>
## 4.1 The pipeline at a glance

1. Negate the conjecture and conjoin it with the axioms ([Section 4.9](04-normal.md#sec-la-negate)).
1. Rename bound variables apart (rectification, [Section 2.6](02-fol.md#sec-la-capture)).
1. Simplify $`\top`$ and $`\bot`$, flatten nested conjunctions and disjunctions.
1. Name subformulas that would blow up ([Section 4.8](04-normal.md#sec-la-naming)).
1. Push negations to the atoms: negation normal form ([Section 4.2](04-normal.md#sec-la-nnf)).
1. Remove existential quantifiers: Skolemization ([Section 4.5](04-normal.md#sec-la-skolem)).
1. Drop universal quantifiers and distribute $`\lor`$ over $`\land`$: clausal form ([Section 4.6](04-normal.md#sec-la-clausal-form)).

Prenex form and miniscoping ([Section 4.3](04-normal.md#sec-la-prenex), [Section 4.4](04-normal.md#sec-la-miniscope)) are classical steps that real clausifiers mostly avoid or replace. [Chapter 16](16-preprocessing.md#ch-preprocessing) gives Vampire's exact order.

<a name="sec-la-nnf"></a>
## 4.2 Negation normal form

**Definition (NNF)**

A formula is in Negation Normal Form ([NNF](glossary.md#acr-NNF)) if it contains no $`\rightarrow`$ and no $`\leftrightarrow`$, and $`\neg`$ is applied only to atoms.

The rewrite rules, applied top-down:

```math
\begin{array}{r@{\;\Rightarrow\;}l@{\qquad}r@{\;\Rightarrow\;}l}
F \rightarrow G & \neg F \lor G & \neg\neg F & F \\
\neg(F \land G) & \neg F \lor \neg G & \neg(F \lor G) & \neg F \land \neg G \\
\neg \forall x\, F & \exists x\, \neg F & \neg \exists x\, F & \forall x\, \neg F \\
F \leftrightarrow G & (\neg F \lor G) \land (F \lor \neg G) & \neg(F \leftrightarrow G) & (F \lor G) \land (\neg F \lor \neg G)
\end{array}
```

The result is equivalent to the input. Expanding $`\leftrightarrow`$ duplicates both sides, so nested equivalences grow exponentially. That is one reason to name subformulas under $`\leftrightarrow`$ before expanding.

**In Vampire (ENNF)**

Vampire first computes an Extended Negation Normal Form ([ENNF](glossary.md#acr-ENNF)), which keeps $`\leftrightarrow`$ and $`\oplus`$ and pushes negations through them ($`\neg(F \leftrightarrow G)`$ becomes $`F \oplus G`$). Naming runs on this form, and only afterwards `NNF::nnf` expands the remaining equivalences. Both are in [`Shell/NNF.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/NNF.cpp) (`NNF::ennf` and `NNF::nnf`).

<a name="sec-la-prenex"></a>
## 4.3 Prenex normal form

**Definition (Prenex form)**

A formula is in **prenex normal form** if it has the shape $`Q_1 x_1 \dots Q_n x_n\, M`$ with quantifiers $`Q_i \in \{\forall, \exists\}`$ and a quantifier-free matrix $`M`$.

Every formula has an equivalent prenex form: rectify, then pull quantifiers out (for example $`(\forall x\, F) \lor G \equiv \forall x\, (F \lor G)`$ when $`x`$ is not free in $`G`$). Textbooks Skolemize prenex formulas. Provers avoid it, because pulling an existential quantifier under extra universal quantifiers gives its Skolem function extra arguments.

**Example (Why prenexing hurts)**

$`\forall x\, P(x) \lor \exists y\, Q(y)`$. In prenex form $`\forall x\, \exists y\, (P(x) \lor Q(y))`$ the Skolem term is $`f(x)`$. Skolemizing the original directly gives the constant $`c`$: $`\forall x\, P(x) \lor Q(c)`$. Constants are cheaper: fewer distinct terms, more unifications succeed.

<a name="sec-la-miniscope"></a>
## 4.4 Miniscoping

**Definition (Miniscoping)**

**Miniscoping** moves quantifiers inward as far as possible: $`\forall x\, (F \land G) \Rightarrow (\forall x\, F) \land (\forall x\, G)`$, $`\exists x\, (F \lor G) \Rightarrow (\exists x\, F) \lor (\exists x\, G)`$, and $`Qx\, (F \circ G) \Rightarrow (Qx\, F) \circ G`$ when $`x`$ does not occur in $`G`$.

It is the opposite of prenexing. Smaller quantifier scopes mean fewer Skolem arguments and clauses that split into independent parts.

**In Vampire**

A separate miniscoping pass exists only as commented-out code in [`Shell/Preprocess.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Preprocess.cpp). Vampire gets the main benefit inside Skolemization instead: a Skolem function takes as arguments only the universal variables that actually occur free in the existential subformula ([`Shell/Skolem.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Skolem.cpp), comment of 14/11/2015).

<a name="sec-la-skolem"></a>
## 4.5 Skolemization

**Definition (Skolemization)**

Let $`F`$ be in Negation Normal Form ([NNF](glossary.md#acr-NNF)) and let $`\exists y\, G`$ be a subformula whose free variables are $`x_1, \dots, x_n`$ (all bound by universal quantifiers above it). **Skolemization** replaces $`\exists y\, G`$ by $`G[y \mapsto f(x_1,\dots,x_n)]`$, where $`f`$ is a fresh function symbol, the **Skolem function**. If $`n = 0`$, $`f`$ is a fresh **Skolem constant**.

**Theorem (Skolemization preserves satisfiability)**

$`F`$ and its Skolemized form $`F_{sk}`$ are equisatisfiable. More precisely, $`F_{sk} \models F`$, and every model of $`F`$ can be expanded, by interpreting the fresh symbols, into a model of $`F_{sk}`$.

The expansion step picks, for each $`x_1, \dots, x_n`$, a witness $`y`$ (this uses the axiom of choice in general). Skolemization is not an equivalence: $`\exists y\, P(y)`$ does not entail $`P(c)`$ for a particular old constant $`c`$; it only guarantees that some interpretation of a *fresh* $`c`$ works.

**Takeaway (Why NNF first)**

An existential quantifier is Skolemized only where it occurs positively. Under a negation $`\exists`$ behaves like $`\forall`$, and $`\neg \exists y\, P(y)`$ must not become $`\neg P(c)`$. Computing [NNF](glossary.md#acr-NNF) first puts every quantifier in positive position, so the rule above applies directly.

**Example (Nested Skolemization)**

$`\forall x\, \exists y\, \forall z\, \exists w\, R(x, y, z, w)`$. The first existential depends on $`x`$: $`y \mapsto f(x)`$. The second depends on $`x`$ and $`z`$: $`w \mapsto g(x, z)`$. Result: $`\forall x\, \forall z\, R(x, f(x), z, g(x,z))`$. If $`w`$ occurred in a subformula without $`x`$, inner Skolemization would give $`g(z)`$.

**Example (The conjecture side)**

Conjecture $`\forall x\, \exists y\, x < y`$. Its negation is $`\exists x\, \forall y\, \neg(x < y)`$. Skolemizing gives the constant $`c`$: $`\forall y\, \neg (c < y)`$. A universal statement to prove becomes, after negation, a claim about one fresh constant. That is why goals with leading universal quantifiers produce Skolem constants in proofs.

<a name="sec-la-clausal-form"></a>
## 4.6 Clausal form

After Negation Normal Form ([NNF](glossary.md#acr-NNF)) and Skolemization only universal quantifiers remain, all positive. Drop them: free variables are read as universally quantified. Distribute $`\lor`$ over $`\land`$ to get a conjunction of clauses.

**Definition (Clause, first-order)**

A first-order clause is a finite multiset of literals $`L_1 \lor \dots \lor L_n`$, read as the universal closure $`\forall \bar x\, (L_1 \lor \dots \lor L_n)`$. Different clauses share no variables: $`\forall x\, (P(x) \land Q(x))`$ becomes the two clauses $`P(x)`$ and $`Q(x)`$, and the $`x`$ of one is unrelated to the $`x`$ of the other.

Clauses are treated as multisets in superposition theory (duplicates matter for the ordering arguments); implementations remove duplicate literals as a simplification.

<a name="sec-la-explosion"></a>
## 4.7 Why naive distribution explodes

Distribution duplicates subformulas. A conjunction of $`k`$ clauses disjoined with a conjunction of $`m`$ clauses yields $`k \cdot m`$ clauses. Nested alternations of $`\land`$ and $`\lor`$ multiply further, as in the $`2^n`$ example of [Section 1.5](01-prop.md#sec-la-cnf). Equivalences make it worse: each $`\leftrightarrow`$ duplicates both of its sides with both polarities. Problems from verification and from translating other logics are full of such structure.

<a name="sec-la-naming"></a>
## 4.8 Naming: definitional clausification

**Definition (Naming a subformula)**

Let $`G`$ be a subformula with free variables $`\bar x = x_1, \dots, x_k`$. **Naming** introduces a fresh predicate symbol $`n/k`$, replaces $`G`$ by the atom $`n(\bar x)`$, and adds a **definition**:

- $`\forall \bar x\, (n(\bar x) \rightarrow G)`$ if $`G`$ occurs only positively;
- $`\forall \bar x\, (G \rightarrow n(\bar x))`$ if $`G`$ occurs only negatively;
- $`\forall \bar x\, (n(\bar x) \leftrightarrow G)`$ if it occurs with both polarities.

This is the Tseitin transformation ([Section 1.6](01-prop.md#sec-la-tseitin)) lifted to first-order logic, with the polarity optimisation of Plaisted and Greenbaum. The result is equisatisfiable, and the number of clauses grows linearly instead of exponentially. The price is a new symbol per name; naming too eagerly produces many small definitions and can slow the search, so provers name only where duplication would otherwise happen.

**Example (Naming one disjunct)**

$`\forall x\, (P(x) \lor (Q(x) \land R(x) \land S(x)))`$ disjoined with more conjunctions would multiply. Name $`G = Q(x) \land R(x) \land S(x)`$ (positive) with $`n(x)`$: the formula becomes $`\forall x\, (P(x) \lor n(x))`$ plus $`\forall x\, (n(x) \rightarrow Q(x) \land R(x) \land S(x))`$, whose clauses are $`\neg n(x) \lor Q(x)`$, $`\neg n(x) \lor R(x)`$, $`\neg n(x) \lor S(x)`$.

**In Vampire (Naming and the two clausifiers)**

[`Shell/Naming.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Naming.cpp) implements naming. Its `introduceDefinition` builds $`n(\bar x) \leftrightarrow G`$ for subformulas under an equivalence and the clause-shaped $`\neg n(\bar x) \lor G`$ otherwise. The option [`--naming`](29-option-reference.md#opt-naming) ([`-nm`](29-option-reference.md#opt-naming), default 8) is a threshold: [`Shell/Naming.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Naming.cpp) estimates how many clauses each subformula would produce and names it when the estimate reaches the threshold (the option's help text puts it as how many times a subformula must be used before it is named); 0 turns naming off. The default clausifier is [`Shell/CNF.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/CNF.cpp). With [`--newcnf on`](29-option-reference.md#opt-newcnf) (default `off`) [`Shell/NewCNF.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/NewCNF.cpp) does naming, Skolemization and clausification in one pass and also handles first-order logic with a first-class Boolean sort ([FOOL](glossary.md#acr-FOOL)) constructs such as if-then-else and let ([Chapter 9](09-extensions.md#ch-extensions), [Chapter 16](16-preprocessing.md#ch-preprocessing)).

<a name="sec-la-negate"></a>
## 4.9 Negating the conjecture

The input of a theorem proving problem is a set of axioms $`A_1, \dots, A_n`$ and a conjecture $`G`$. The clausifier receives $`A_1, \dots, A_n, \neg G`$. All transformations then preserve satisfiability, so a refutation of the clauses is a proof of $`G`$.

**Takeaway**

Skolem symbols from the negated conjecture are the "arbitrary but fixed" objects of an informal proof: proving $`\forall x\, P(x)`$ becomes refuting $`\neg P(c)`$ for a fresh $`c`$.

<a name="sec-la-clausify-example"></a>
## 4.10 A complete clausification example

**Example (From formulas to clauses)**

Axiom: $`\forall x\, (\mathit{bird}(x) \land \neg \mathit{penguin}(x) \rightarrow \mathit{flies}(x))`$.
Axiom: $`\forall x\, (\mathit{penguin}(x) \rightarrow \mathit{bird}(x))`$.
Conjecture: $`\forall x\, (\mathit{bird}(x) \rightarrow \mathit{flies}(x) \lor \exists y\, \mathit{eats}(x, y))`$.

**Negate the conjecture:** $`\neg \forall x\, (\mathit{bird}(x) \rightarrow \mathit{flies}(x) \lor \exists y\, \mathit{eats}(x,y))`$.

**NNF:** the first axiom becomes $`\forall x\, (\neg \mathit{bird}(x) \lor \mathit{penguin}(x) \lor \mathit{flies}(x))`$. The negated conjecture becomes $`\exists x\, (\mathit{bird}(x) \land \neg \mathit{flies}(x) \land \forall y\, \neg \mathit{eats}(x,y))`$.

**Skolemize:** $`x`$ in the negated conjecture becomes a fresh constant $`c`$: $`\mathit{bird}(c) \land \neg \mathit{flies}(c) \land \forall y\, \neg \mathit{eats}(c, y)`$.

**Clauses:**

```math
\begin{array}{ll}
C_1: & \neg \mathit{bird}(x) \lor \mathit{penguin}(x) \lor \mathit{flies}(x) \\
C_2: & \neg \mathit{penguin}(x) \lor \mathit{bird}(x) \\
C_3: & \mathit{bird}(c) \\
C_4: & \neg \mathit{flies}(c) \\
C_5: & \neg \mathit{eats}(c, y)
\end{array}
```

These clauses are satisfiable (make $`c`$ a non-flying penguin), so the conjecture does not follow. A complete prover saturates them without deriving $`\square`$ and answers `CounterSatisfiable`. Adding the axiom $`\forall x\, \neg \mathit{penguin}(x)`$ (clause $`\neg \mathit{penguin}(x)`$) makes the set unsatisfiable: $`C_1, C_3`$ give $`\mathit{penguin}(c) \lor \mathit{flies}(c)`$; with $`C_4`$, $`\mathit{penguin}(c)`$; with the new clause, $`\square`$.

**In Vampire (Seeing the clauses)**

[`--mode clausify`](29-option-reference.md#opt-mode) prints the clauses Vampire produces for a problem, and [`--show_preprocessing on`](29-option-reference.md#opt-show_preprocessing) traces every preprocessing step. The pipeline itself is `Preprocess::preprocess` in [`Shell/Preprocess.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/Preprocess.cpp): rectify, simplify true and false, flatten, Extended Negation Normal Form ([ENNF](glossary.md#acr-ENNF)), naming, Negation Normal Form ([NNF](glossary.md#acr-NNF)), Skolemize, clausify ([Chapter 16](16-preprocessing.md#ch-preprocessing)).

[Previous](03-metatheory.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](05-resolution.md) · [Edit source](../chapters/logic/04-normal.tex)
