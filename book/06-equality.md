[Previous](05-resolution.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](07-superposition.md)

<a name="ch-equality"></a>
# 6. Equality, rewriting and term orderings

Equality is the hardest predicate for a prover. It occurs in almost every real problem, and its naive treatment makes the search explode. This chapter builds the tools that make equality reasoning efficient: rewriting and the orderings that decide in which direction an equation may be used. [Chapter 7](07-superposition.md#ch-superposition) turns these tools into a complete calculus.

<a name="sec-lb-eq-predicate"></a>
## 6.1 Equality as a predicate

**Definition (Equality)**

**Equality** is the binary predicate $`\simeq`$ whose interpretation in every structure is the identity relation on the domain: $`s \simeq t`$ is true exactly when $`s`$ and $`t`$ denote the same element.

Write $`s \simeq t`$ for a positive equality literal and $`s \not\simeq t`$ for its negation, so that the symbol $`=`$ stays free for identity of syntax. A literal $`s \simeq t`$ is symmetric: $`s \simeq t`$ and $`t \simeq s`$ are the same literal.

Logics *with* equality fix this interpretation. A prover for first-order logic with equality must find proofs that hold in all such normal structures, not in structures where $`\simeq`$ is some arbitrary relation.

<a name="sec-lb-eq-axioms"></a>
## 6.2 The equality axioms

**Definition (Equality axioms)**

For a signature $`\Sigma`$, the **equality axioms** are:

- reflexivity: $`x \simeq x`$;
- symmetry: $`x \not\simeq y \lor y \simeq x`$;
- transitivity: $`x \not\simeq y \lor y \not\simeq z \lor x \simeq z`$;
- function congruence, one clause for each $`n`$-ary function symbol $`f`$:
$`x_1 \not\simeq y_1 \lor \dots \lor x_n \not\simeq y_n \lor f(x_1,\dots,x_n) \simeq f(y_1,\dots,y_n)`$;
- predicate congruence, one clause for each $`n`$-ary predicate symbol $`p`$:
$`x_1 \not\simeq y_1 \lor \dots \lor x_n \not\simeq y_n \lor \neg p(x_1,\dots,x_n) \lor p(y_1,\dots,y_n)`$.

**Theorem (Reduction of equality to a predicate)**

A set of clauses $`S`$ is satisfiable in a structure where $`\simeq`$ is identity if and only if $`S`$ together with the equality axioms is satisfiable when $`\simeq`$ is treated as an ordinary predicate symbol.

The reason: in any model of the axioms, $`\simeq`$ is a congruence relation, and the quotient of the model by that congruence is a normal model of $`S`$. So plain resolution plus the axioms is complete for equality.

<a name="sec-lb-eq-hopeless"></a>
### 6.2.1 Why adding the axioms is hopeless

The axioms are complete but useless in practice:

- Symmetry and transitivity resolve with every equality literal in every clause, in both directions, producing endless chains $`a \simeq b`$, $`b \simeq a`$, $`a \simeq c`$, ...
- Congruence clauses have one variable per argument and match any term at any position. With $`k`$ equations and a term of depth $`d`$, the number of derivable equal terms grows exponentially.
- None of these inferences is ever ruled out: the search has no notion of a "useful direction" for an equation.

**In Vampire (Equality proxy)**

Vampire can still do this transformation, for experiments and for some strategies: [`--equality_proxy`](29-option-reference.md#opt-equality_proxy) ([`-ep`](29-option-reference.md#opt-equality_proxy)) replaces $`s \simeq t`$ by a fresh predicate $`E(s,t)`$ and adds reflexivity plus the axioms selected by the value: `R`, `RS`, `RST` or `RSTC` (`C` adds congruence). The default is `off`: equality is handled natively by superposition. Implementation: [`Shell/EqualityProxy.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/EqualityProxy.cpp).

<a name="sec-lb-paramodulation"></a>
## 6.3 Paramodulation

**Definition (Paramodulation)**

*Paramodulation* (Robinson and Wos, 1969) replaces a subterm using an equation, after unification:

```math
\frac{l \simeq r \lor C \qquad L[u] \lor D}{(L[r] \lor C \lor D)\sigma}\qquad \sigma = \operatorname{mgu}(l,u).
```

Paramodulation builds congruence and transitivity into one rule, so the congruence axioms are no longer needed (only reflexivity, as $`x \simeq x`$, or the rule of equality resolution). It is complete, but it has no restrictions: it rewrites in both directions ($`l`$ by $`r`$ and $`r`$ by $`l`$), into every subterm, including variables. The search space is still huge. *Superposition* is paramodulation restricted by an ordering, and the ordering is what makes it practical.

<a name="sec-lb-trs"></a>
## 6.4 Term rewriting systems

**Definition (Rewrite rule, rewrite relation)**

A **rewrite rule** is an oriented equation $`l \to r`$ where $`l`$ is not a variable and every variable of $`r`$ occurs in $`l`$. A Term Rewriting System ([TRS](glossary.md#acr-TRS)) $`R`$ is a set of rewrite rules. A term $`s`$ **rewrites** to $`t`$, written $`s \to_R t`$, if $`s`$ contains an instance $`l\sigma`$ of the left side of some rule at some position, and $`t`$ is $`s`$ with that occurrence replaced by $`r\sigma`$.

A term is in **normal form** if no rule applies to it. Write $`\to^*`$ for zero or more steps and $`\leftrightarrow^*`$ for the equivalence generated by the rules used in both directions. By Birkhoff's theorem, $`s \leftrightarrow^*_E t`$ holds exactly when the equation $`s \simeq t`$ follows from the equations $`E`$.

<a name="sec-lb-termination"></a>
### 6.4.1 Termination

**Definition (Termination)**

A [TRS](glossary.md#acr-TRS) is **terminating** if there is no infinite rewrite sequence $`t_0 \to t_1 \to t_2 \to \cdots`$.

Termination guarantees that every term has at least one normal form, reachable by rewriting greedily. It is undecidable in general, so in practice it is proved with a reduction ordering ([Section 6.6](06-equality.md#sec-lb-reduction-orderings)): if $`l \succ r`$ for every rule, the system terminates.

<a name="sec-lb-confluence"></a>
### 6.4.2 Confluence

**Definition (Confluence)**

A [TRS](glossary.md#acr-TRS) is **confluent** if whenever $`t \to^* t_1`$ and $`t \to^* t_2`$, there is a term $`t'`$ with $`t_1 \to^* t'`$ and $`t_2 \to^* t'`$. A system that is terminating and confluent is **convergent**.

In a convergent system, every term has exactly one normal form, and $`s \leftrightarrow^* t`$ holds if and only if $`s`$ and $`t`$ have the same normal form. The word problem "does $`E \models s \simeq t`$?" becomes: rewrite both sides to normal form and compare. This is the ideal that completion and superposition approximate.

<a name="sec-lb-critical-pairs"></a>
### 6.4.3 Critical pairs

**Definition (Critical pair)**

Let $`l_1 \to r_1`$ and $`l_2 \to r_2`$ be rules with disjoint variables, and let $`u`$ be a non-variable subterm of $`l_1`$ at position $`p`$ such that $`\sigma = \operatorname{mgu}(u, l_2)`$ exists. The term $`l_1\sigma`$ can be rewritten in two ways: to $`r_1\sigma`$ and to $`l_1\sigma[r_2\sigma]_p`$. The pair $`\langle r_1\sigma,\ l_1\sigma[r_2\sigma]_p\rangle`$ is a **critical pair**.

**Theorem (Critical pair lemma, Knuth and Bendix)**

A terminating [TRS](glossary.md#acr-TRS) is confluent if and only if every critical pair is joinable, that is, both terms of the pair rewrite to a common term.

Since a finite system has finitely many critical pairs, confluence of a terminating finite system is decidable.

**Example (A critical pair in group theory)**

Take the rules

```math
(1)\ e \cdot x \to x \qquad (2)\ i(x) \cdot x \to e \qquad (3)\ (x \cdot y) \cdot z \to x \cdot (y \cdot z).
```

The left side of (2), $`i(x)\cdot x`$, unifies with the subterm $`x' \cdot y'`$ of the left side of (3), $`(x' \cdot y') \cdot z`$. The overlap term is $`(i(x) \cdot x) \cdot z`$. Rule (3) gives $`i(x) \cdot (x \cdot z)`$; rule (2) gives $`e \cdot z`$, then rule (1) gives $`z`$. The critical pair is $`\langle i(x)\cdot(x \cdot z),\ z\rangle`$. Neither side rewrites further, so the system is not confluent, and completion adds the new rule $`i(x)\cdot(x\cdot z) \to z`$. This is exactly the step Vampire performs in clause 13 and clause 16 of the proof in [Section 7.4](07-superposition.md#sec-lb-sup-example).

<a name="sec-lb-completion"></a>
## 6.5 Knuth-Bendix completion

**Definition (Completion)**

**Knuth-Bendix completion** takes a set of equations $`E`$ and a reduction ordering $`\succ`$ and tries to build a convergent Term Rewriting System ([TRS](glossary.md#acr-TRS)) $`R`$ with the same equational theory. It repeats:

1. orient each equation $`s \simeq t`$ into $`s \to t`$ if $`s \succ t`$, or $`t \to s`$ if $`t \succ s`$; **fail** if neither holds;
1. compute critical pairs of $`R`$, rewrite both sides to normal form, and add the non-trivial ones as new equations;
1. simplify: rewrite rules by other rules and delete the ones that become trivial or redundant.

Completion has three possible outcomes: it terminates with a convergent system (the word problem is now decidable), it fails on an equation it cannot orient, or it runs forever.

Commutativity, $`x \cdot y \simeq y \cdot x`$, cannot be oriented by any reduction ordering, because both sides are variants of each other. **Unfailing completion** (Bachmair, Dershowitz and Plaisted, 1989) removes the failure case: unorientable equations are kept and used only for ordered rewriting, where an instance $`l\sigma \to r\sigma`$ is applied only when $`l\sigma \succ r\sigma`$ holds for that particular instance. With a ground-total ordering, unfailing completion is a complete semi-decision procedure for unit equational problems. Superposition is the extension of unfailing completion from equations to clauses.

<a name="sec-lb-reduction-orderings"></a>
## 6.6 Reduction and simplification orderings

**Definition (Reduction ordering)**

A strict partial order $`\succ`$ on terms is a **reduction ordering** if it is

- well-founded: there is no infinite chain $`t_0 \succ t_1 \succ t_2 \succ \cdots`$;
- stable under substitution: $`s \succ t`$ implies $`s\sigma \succ t\sigma`$ for every substitution $`\sigma`$;
- monotone (compatible with contexts): $`s \succ t`$ implies $`u[s] \succ u[t]`$ for every context $`u[\,]`$.

Stability lets one check $`l \succ r`$ once for a rule and use it for every instance. Monotonicity lets one rewrite inside any context and still go down. Together with well-foundedness they give: if $`l \succ r`$ for all rules, rewriting terminates.

**Definition (Simplification ordering)**

A reduction ordering is a **simplification ordering** if it also has the subterm property: $`t[s] \succ s`$ for every proper subterm $`s`$ of $`t`$.

For finite signatures, every monotone ordering with the subterm property is well-founded (Kruskal's tree theorem), so simplification orderings are reduction orderings for free. The superposition calculus needs a simplification ordering that is total on ground terms: any two distinct ground terms are comparable. Knuth--Bendix Ordering ([KBO](glossary.md#acr-KBO)) and Lexicographic Path Ordering ([LPO](glossary.md#acr-LPO)) both satisfy this when the precedence is total.

**Takeaway**

On non-ground terms the ordering is only partial: $`x \cdot y`$ and $`y \cdot x`$ are incomparable, and so are $`x`$ and $`f(y)`$. Every side condition of the form "$`l\sigma \not\preceq r\sigma`$" in [Chapter 7](07-superposition.md#ch-superposition) is checked on the actual instance, and incomparable pairs are allowed through.

<a name="sec-lb-precedence"></a>
## 6.7 Symbol precedence

**Definition (Precedence)**

A **precedence** is a strict order $`>`$ on the function symbols of the signature. In practice it is total.

Both Knuth--Bendix Ordering ([KBO](glossary.md#acr-KBO)) and Lexicographic Path Ordering ([LPO](glossary.md#acr-LPO)) are built on a precedence. Choosing it is a heuristic decision with large effects on the search, because it fixes which side of each equation is "big" and therefore which direction rewriting goes.

**In Vampire (Precedence)**

[`--symbol_precedence`](29-option-reference.md#opt-symbol_precedence) ([`-sp`](29-option-reference.md#opt-symbol_precedence)) chooses how the precedence is generated. The default is `frequency`: rare symbols are large. Other values include `arity`, `reverse_arity`, `occurrence`, `unary_first`, `const_max`, `const_min` and `scramble`. [`--introduced_symbol_precedence`](29-option-reference.md#opt-introduced_symbol_precedence) places Skolem functions and naming predicates at the top (default) or bottom. [`--literal_comparison_mode`](29-option-reference.md#opt-literal_comparison_mode) ([`-lcm`](29-option-reference.md#opt-literal_comparison_mode)) controls the order of predicate symbols, with equality first by default.

<a name="sec-lb-kbo"></a>
## 6.8 The Knuth-Bendix ordering

**Definition (Weights)**

A Knuth--Bendix Ordering ([KBO](glossary.md#acr-KBO)) **weight function** assigns a non-negative integer $`w(f)`$ to each function symbol and a positive weight $`w_0`$ to all variables. It is admissible if every constant has weight at least $`w_0`$, and at most one unary symbol $`f`$ has $`w(f)=0`$, in which case $`f`$ is the greatest symbol in the precedence. The weight of a term is the sum over its symbol occurrences: $`w(x) = w_0`$ and $`w(f(t_1,\dots,t_n)) = w(f) + \sum_i w(t_i)`$.

Write $`|t|_x`$ for the number of occurrences of variable $`x`$ in $`t`$.

**Definition (Knuth-Bendix ordering)**

$`s \succ_{\mathrm{kbo}} t`$ holds if $`|s|_x \ge |t|_x`$ for every variable $`x`$ (the **variable condition**), and one of the following holds:

1. $`w(s) > w(t)`$; or
1. $`w(s) = w(t)`$ and

    1. $`s = f^n(x)`$ and $`t = x`$ for some $`n \ge 1`$, where $`f`$ is the unary symbol of weight $`0`$; or
    1. $`s = f(s_1,\dots,s_n)`$, $`t = g(t_1,\dots,t_m)`$ and $`f > g`$ in the precedence; or
    1. $`s = f(s_1,\dots,s_n)`$, $`t = f(t_1,\dots,t_n)`$, and for the first $`i`$ with $`s_i \ne t_i`$ the comparison gives $`s_i \succ_{\mathrm{kbo}} t_i`$.

The variable condition is what makes [KBO](glossary.md#acr-KBO) stable under substitution: without it, $`f(x) \succ g(y,y)`$ could become false after instantiating $`y`$ with a large term.

**Example (KBO on the group axioms)**

Take all weights $`1`$ (so $`w_0 = 1`$) and precedence $`i > \cdot > e`$.

- $`e \cdot x`$ against $`x`$: weight $`3 > 1`$, variable condition holds. So $`e \cdot x \succ x`$.
- $`i(x)\cdot x`$ against $`e`$: weight $`4 > 1`$; $`e`$ has no variables. So $`i(x)\cdot x \succ e`$.
- $`(x\cdot y)\cdot z`$ against $`x \cdot (y \cdot z)`$: both weigh $`5`$, each variable occurs once on each side. Same head $`\cdot`$, so compare arguments left to right: $`x \cdot y`$ against $`x`$ gives weight $`3 > 1`$. So associativity is oriented left to right.
- $`x \cdot y`$ against $`y \cdot x`$: equal weight and head; first arguments $`x`$ and $`y`$ are incomparable. Commutativity is unorientable.
- $`i(x \cdot y)`$ against $`i(y) \cdot i(x)`$: weights $`4`$ and $`5`$, so $`i(y)\cdot i(x) \succ i(x \cdot y)`$. [KBO](glossary.md#acr-KBO) with these weights orients the "inverse of a product" law right to left.

**In Vampire (KBO)**

[KBO](glossary.md#acr-KBO) is the default: [`--term_ordering`](29-option-reference.md#opt-term_ordering) ([`-to`](29-option-reference.md#opt-term_ordering)) is `auto_kbo`, which means plain [KBO](glossary.md#acr-KBO) unless Abstracting Linear Arithmetic Superposition Calculus ([ALASCA](glossary.md#acr-ALASCA)) is active, where the arithmetic-aware value `qkbo` is used. Weights come from [`--kbo_weight_scheme`](29-option-reference.md#opt-kbo_weight_scheme) (default `const`: every symbol has the same weight) or from [`--function_weights`](29-option-reference.md#opt-function_weights); [`--kbo_max_zero`](29-option-reference.md#opt-kbo_max_zero) gives weight $`0`$ to the greatest symbol. Code: [`Kernel/KBO.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/KBO.cpp), with the shared interface in [`Kernel/Ordering.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Ordering.hpp).

<a name="sec-lb-lpo"></a>
## 6.9 The lexicographic path ordering

**Definition (Lexicographic path ordering)**

$`s \succ_{\mathrm{lpo}} t`$ holds if $`s = f(s_1,\dots,s_n)`$ and one of the following holds:

1. $`s_i \succeq_{\mathrm{lpo}} t`$ for some $`i`$ (some argument of $`s`$ is $`t`$ or bigger than $`t`$); or
1. $`t = g(t_1,\dots,t_m)`$, $`f > g`$ in the precedence, and $`s \succ_{\mathrm{lpo}} t_j`$ for all $`j`$; or
1. $`t = f(t_1,\dots,t_n)`$, $`(s_1,\dots,s_n)`$ is lexicographically greater than $`(t_1,\dots,t_n)`$, and $`s \succ_{\mathrm{lpo}} t_j`$ for all $`j`$.

A variable is smaller than every term that properly contains it, and is never greater than anything.

Lexicographic Path Ordering ([LPO](glossary.md#acr-LPO)) ignores sizes: a single big symbol at the top dominates everything below. That makes it good for definitions where a defined function should disappear, even if its expansion is larger.

**Example (LPO on the inverse of a product)**

With precedence $`i > \cdot`$, compare $`i(x\cdot y)`$ with $`i(y) \cdot i(x)`$. Case 2 applies because $`i > \cdot`$, provided $`i(x\cdot y)`$ is bigger than both $`i(y)`$ and $`i(x)`$. For $`i(y)`$: same head $`i`$, compare arguments $`x \cdot y \succ y`$ by case 1, and $`i(x\cdot y) \succ y`$ by case 1 twice. The same works for $`i(x)`$. So $`i(x \cdot y) \succ_{\mathrm{lpo}} i(y)\cdot i(x)`$: [LPO](glossary.md#acr-LPO) orients the law left to right, the opposite of Knuth--Bendix Ordering ([KBO](glossary.md#acr-KBO)) with unit weights. Completion of group theory needs this direction, which is why the textbook run uses [LPO](glossary.md#acr-LPO) or [KBO](glossary.md#acr-KBO) with $`w(i) = 0`$.

**In Vampire (LPO)**

Select with [`--term_ordering lpo`](29-option-reference.md#opt-term_ordering). Code: [`Kernel/LPO.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/LPO.cpp). Vampire also compiles ordering checks that it repeats many times into term ordering diagrams ([`Kernel/TermOrderingDiagram.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/TermOrderingDiagram.cpp)), used for example by ordered demodulation and [`--forward_ground_joinability`](29-option-reference.md#opt-forward_ground_joinability).

<a name="sec-lb-multiset"></a>
## 6.10 Orderings on literals and clauses

**Definition (Multiset extension)**

Given a strict order $`\succ`$, its **multiset extension** $`\succ_{\mathrm{mul}}`$ is defined by: $`M \succ_{\mathrm{mul}} N`$ if $`M \ne N`$ and for every element $`n`$ that occurs more often in $`N`$ than in $`M`$, there is an element $`m \succ n`$ that occurs more often in $`M`$ than in $`N`$.

In words: $`N`$ is obtained from $`M`$ by replacing some elements with any finite number of smaller ones. The extension of a well-founded order is well-founded (Dershowitz and Manna).

**Definition (Literal and clause ordering)**

Map each literal to a multiset of terms:

```math
s \simeq t \mapsto \{s, t\}, \qquad s \not\simeq t \mapsto \{s, s, t, t\}.
```

A non-equality atom $`A`$ is treated as $`A \simeq \top`$, so $`A \mapsto \{A, \top\}`$ and $`\neg A \mapsto \{A, A, \top, \top\}`$, where $`\top`$ is a new minimal constant. Literals are compared by the multiset extension of the term ordering; clauses, as multisets of literals, by the multiset extension of the literal ordering.

Consequences worth remembering:

- a literal's biggest term decides first: $`f(a) \simeq b \succ a \simeq b`$ when $`f(a) \succ a`$;
- with the same biggest term, the negative literal is bigger: $`s \not\simeq t \succ s \simeq t`$;
- a clause is bigger than every proper sub-multiset of itself.

**Definition (Maximal literal)**

A literal $`L`$ is **maximal** in clause $`C`$ if no literal of $`C`$ is greater than $`L`$, and **strictly maximal** if, in addition, no other occurrence in $`C`$ is equal to $`L`$.

<a name="sec-lb-orienting"></a>
## 6.11 Orienting equations

For an equation $`s \simeq t`$ with a given ordering, exactly one of four cases holds: $`s \succ t`$, $`t \succ s`$, $`s = t`$ (a tautology), or $`s`$ and $`t`$ are incomparable. An **oriented** equation is used as a rewrite rule from its bigger side. An incomparable equation is used in both directions, but each instance is checked: $`l\sigma`$ is replaced by $`r\sigma`$ only when $`l\sigma \not\preceq r\sigma`$ for superposition, and only when $`l\sigma \succ r\sigma`$ for demodulation.

**In Vampire (Orientation is cached)**

Vampire computes, for each equality literal, the comparison of its two sides (`Ordering::getEqualityArgumentOrder`). Indexes use the result: an oriented equation is inserted as a rewriting candidate under its larger side only, an incomparable one under each side that contains all variables of the other (`EqHelper::getDemodulationLHSIterator`). The equation $`(x\cdot y)\cdot z \simeq x\cdot(y\cdot z)`$ enters the demodulation index under $`(x\cdot y)\cdot z`$ only; commutativity enters under $`x \cdot y`$ once, since its reverse is a variant of itself.

[Previous](05-resolution.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](07-superposition.md) · [Edit source](../chapters/logic/06-equality.tex)
