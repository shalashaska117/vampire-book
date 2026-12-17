[Previous](04-normal.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](06-equality.md)

<a name="ch-resolution"></a>
# 5. Unification and resolution

Resolution (Robinson 1965) is the first-order calculus that made automated theorem proving practical. Its key ingredient is unification: instead of guessing ground instances as Herbrand's theorem suggests, compute the most general instance that makes a rule applicable. Superposition ([Chapter 7](07-superposition.md#ch-superposition)) keeps this design and adds equality.

<a name="sec-la-substitutions"></a>
## 5.1 Substitutions

**Definition (Substitution)**

A **substitution** $`\sigma`$ is a map from variables to terms that is the identity on all but finitely many variables. It is written $`\{x_1 \mapsto t_1, \dots, x_n \mapsto t_n\}`$. Its **domain** is $`\{x_1, \dots, x_n\}`$. Applying $`\sigma`$ to a term, literal or clause, written $`t\sigma`$, replaces every variable $`x_i`$ simultaneously by $`t_i`$.

**Definition (Composition)**

$`\sigma\tau`$ is the substitution with $`t(\sigma\tau) = (t\sigma)\tau`$ for all $`t`$: first apply $`\sigma`$, then $`\tau`$. A substitution is **idempotent** if $`\sigma\sigma = \sigma`$, which holds when no variable of the domain occurs in the range.

**Example**

$`\sigma = \{x \mapsto f(y)\}`$, $`\tau = \{y \mapsto a\}`$. $`P(x, y)\sigma\tau = P(f(y), y)\tau = P(f(a), a)`$. So $`\sigma\tau = \{x \mapsto f(a), y \mapsto a\}`$.

<a name="sec-la-instances"></a>
## 5.2 Instances, variants and renaming apart

**Definition (Instance and variant)**

$`t\sigma`$ is an **instance** of $`t`$; $`t`$ is **more general** than $`t\sigma`$. A **renaming** is a substitution that maps variables to distinct variables. Two expressions are **variants** if each is a renaming of the other: $`P(x, f(y))`$ and $`P(z, f(w))`$ are variants.

Clause variables are local to their clause ([Section 4.6](04-normal.md#sec-la-clausal-form)). Before two clauses take part in one inference their variables must be made disjoint: **renaming apart**.

**In Vampire (Variable banks)**

Vampire does not copy clauses to rename them apart. `Kernel::RobSubstitution` ([`Kernel/RobSubstitution.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/RobSubstitution.hpp)) pairs each variable with a bank index (the `int index` arguments of `unify(TermList t1, int index1, TermList t2, int index2)`). Variable $`x`$ of the first premise and variable $`x`$ of the second premise are different because their indices differ.

<a name="sec-la-mgu"></a>
## 5.3 Unification and the most general unifier

**Definition (Unifier and MGU)**

A **unifier** of $`s`$ and $`t`$ is a substitution $`\sigma`$ with $`s\sigma = t\sigma`$. A unifier $`\sigma`$ is a Most General Unifier ([MGU](glossary.md#acr-MGU)) if every unifier $`\theta`$ of $`s`$ and $`t`$ factors as $`\theta = \sigma\tau`$ for some $`\tau`$.

**Theorem (Unification theorem (Robinson 1965))**

If two first-order terms are unifiable, they have an [MGU](glossary.md#acr-MGU), unique up to renaming, and an algorithm computes it or reports failure.

**Example**

$`P(x, f(y))`$ and $`P(g(z), f(a))`$: the [MGU](glossary.md#acr-MGU) is $`\{x \mapsto g(z), y \mapsto a\}`$. The unifier $`\{x \mapsto g(b), y \mapsto a, z \mapsto b\}`$ is an instance of it. $`f(x)`$ and $`g(y)`$ do not unify (different head symbols).

<a name="sec-la-unification-algorithm"></a>
## 5.4 A unification algorithm

The rule-based presentation of Martelli and Montanari (1982) works on a set of equations to solve. Start with $`\{s \doteq t\}`$ and apply the rules until none applies.

| Rule | Action |
| --- | --- |
| Delete | remove $`t \doteq t`$ |
| Decompose | replace $`f(s_1,\dots,s_n) \doteq f(t_1,\dots,t_n)`$ by $`s_1 \doteq t_1, \dots, s_n \doteq t_n`$ |
| Conflict | $`f(\dots) \doteq g(\dots)`$ with $`f \neq g`$: fail |
| Swap | replace $`t \doteq x`$, $`t`$ not a variable, by $`x \doteq t`$ |
| Occurs check | $`x \doteq t`$ with $`x`$ occurring in $`t`$ and $`t \neq x`$: fail |
| Eliminate | $`x \doteq t`$ with $`x`$ not in $`t`$: apply $`\{x \mapsto t\}`$ to all other equations, keep $`x \doteq t`$ |

When no rule applies, the equations have the form $`x_1 \doteq t_1, \dots, x_n \doteq t_n`$ with distinct $`x_i`$ not occurring in any $`t_j`$. That set, read as a substitution, is the Most General Unifier ([MGU](glossary.md#acr-MGU)).

**Example (A unification trace)**

Unify $`P(x, f(x), z)`$ with $`P(g(y), f(g(a)), y)`$.

```math
\begin{array}{ll}
\{P(x,f(x),z) \doteq P(g(y),f(g(a)),y)\} & \text{decompose} \\
\{x \doteq g(y),\ f(x) \doteq f(g(a)),\ z \doteq y\} & \text{eliminate } x \\
\{x \doteq g(y),\ f(g(y)) \doteq f(g(a)),\ z \doteq y\} & \text{decompose twice} \\
\{x \doteq g(y),\ y \doteq a,\ z \doteq y\} & \text{eliminate } y \\
\{x \doteq g(a),\ y \doteq a,\ z \doteq a\} & \text{done}
\end{array}
```

[MGU](glossary.md#acr-MGU): $`\{x \mapsto g(a), y \mapsto a, z \mapsto a\}`$.

Complexity: with terms written as strings the [MGU](glossary.md#acr-MGU) can be exponentially large ($`x_1 \doteq f(x_0, x_0), x_2 \doteq f(x_1, x_1), \dots`$). With shared term graphs, unification runs in almost linear time (Martelli-Montanari) and even linear time (Paterson and Wegman 1978). Provers use a Robinson-style algorithm on shared terms with a lazily applied (triangular) substitution, which is fast on real inputs.

**In Vampire**

First-order syntactic unification is `RobSubstitution::unify` in [`Kernel/RobSubstitution.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/RobSubstitution.cpp); the occurs check is `RobSubstitution::occurs`. The substitution is kept in triangular form (bindings may refer to other bound variables) and is undone by backtracking, which the indexes use while they search for partners. [`Kernel/UnificationWithAbstraction.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/UnificationWithAbstraction.cpp) implements Unification With Abstraction ([UWA](glossary.md#acr-UWA)), a variant for theories ([Chapter 21](21-theories.md#ch-theories)).

<a name="sec-la-occurs"></a>
## 5.5 The occurs check

**Definition (Occurs check)**

The **occurs check** rejects an equation $`x \doteq t`$ when $`x`$ occurs in $`t`$ and $`t \neq x`$.

$`x \doteq f(x)`$ has no solution among finite terms: any solution would be a term equal to a proper subterm of itself. Without the check, a prover would "unify" $`P(x, x)`$ with $`P(y, f(y))`$ and derive unsound conclusions. Prolog omits the check for speed; theorem provers never do.

<a name="sec-la-matching"></a>
## 5.6 Matching

**Definition (Matching)**

$`s`$ **matches** $`t`$ if there is $`\sigma`$ with $`s\sigma = t`$; only the variables of $`s`$ are instantiated, and the variables of $`t`$ are treated as constants.

Matching is one-directional: $`f(x, a)`$ matches $`f(g(y), a)`$ with $`\{x \mapsto g(y)\}`$, but $`f(g(y), a)`$ does not match $`f(x, a)`$. Simplification needs matching, not unification: rewriting $`t`$ with an equation $`l = r`$ requires an instance of $`l`$ to be *equal to* a subterm of $`t`$, without instantiating $`t`$. Subsumption ([Chapter 8](08-simplification.md#ch-simplification)) needs matching of a whole clause into another clause.

**In Vampire**

[`Kernel/Matcher.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/Matcher.cpp) matches terms and literals. [`Kernel/MLMatcher.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/MLMatcher.cpp) solves multi-literal matching for subsumption, and [`SATSubsumption/`](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292/SATSubsumption/) solves the same problem with a small Boolean satisfiability ([SAT](glossary.md#acr-SAT)) encoding.

<a name="sec-la-generalization"></a>
## 5.7 Generalization

Unification finds a common instance; **anti-unification** finds a common generalization. The least general generalization of $`f(a, g(a))`$ and $`f(b, g(b))`$ is $`f(x, g(x))`$ (Plotkin 1970, Reynolds 1970). Term indexes store generalizations of the terms they hold, so that one comparison at an inner node rules out many stored terms at once ([Chapter 19](19-indexing.md#ch-indexing)).

<a name="sec-la-binary-resolution"></a>
## 5.8 Binary resolution

**Definition (Binary resolution)**

```math
\frac{C \lor A \qquad D \lor \neg B}{(C \lor D)\sigma}\;(\text{\rul{binary resolution}}),\qquad \sigma = \mathrm{mgu}(A, B),
```

where the premises are renamed apart. $`A`$ and $`\neg B`$ are the literals **resolved upon**.

**Example**

From $`\neg P(x) \lor Q(f(x))`$ and $`P(g(y)) \lor R(y)`$: unify $`P(x)`$ with $`P(g(y))`$, $`\sigma = \{x \mapsto g(y)\}`$. Resolvent: $`Q(f(g(y))) \lor R(y)`$.

<a name="sec-la-factoring"></a>
## 5.9 Factoring

**Definition (Factoring)**

```math
\frac{C \lor A \lor B}{(C \lor A)\sigma}\;(\text{\rul{factoring}}),\qquad \sigma = \mathrm{mgu}(A, B),
```

for two literals $`A, B`$ of the same sign in one clause.

**Example (Why factoring is needed)**

$`S = \{\, P(x) \lor P(y),\ \neg P(u) \lor \neg P(v) \,\}`$ is unsatisfiable. Binary resolution alone only produces two-literal clauses such as $`P(x) \lor \neg P(v)`$, never $`\square`$. Factoring the first clause gives $`P(x)`$, the second gives $`\neg P(u)`$, and one resolution step gives $`\square`$.

<a name="sec-la-resolution-soundness"></a>
## 5.10 Soundness of resolution

Both rules are sound. For resolution: a model of the premises satisfies every instance of them, in particular $`(C \lor A)\sigma`$ and $`(D \lor \neg B)\sigma`$; since $`A\sigma = B\sigma`$, for each assignment one of $`C\sigma`$, $`D\sigma`$ holds. For factoring: $`(C \lor A)\sigma`$ is the instance $`(C \lor A \lor B)\sigma`$ with a duplicate literal removed.

<a name="sec-la-lifting"></a>
## 5.11 The lifting lemma

**Theorem (Lifting lemma)**

Let $`C'`$ and $`D'`$ be ground instances of clauses $`C`$ and $`D`$, and let $`E'`$ be a ground resolvent of $`C'`$ and $`D'`$. Then $`C`$ and $`D`$ (after factoring) have a resolvent $`E`$ of which $`E'`$ is an instance.

Every ground refutation, which exists by Herbrand's theorem, can therefore be lifted step by step to a first-order refutation. The Most General Unifier ([MGU](glossary.md#acr-MGU)) is what makes this work: being most general, it never commits to more than the ground step needs.

<a name="sec-la-resolution-completeness"></a>
## 5.12 Refutational completeness of resolution

**Theorem (Robinson 1965)**

Binary resolution with factoring is sound and refutationally complete: a set of clauses is unsatisfiable if and only if $`\square`$ can be derived from it.

Proof sketch: if $`S`$ is unsatisfiable, Herbrand's theorem gives a finite unsatisfiable set of ground instances; propositional resolution refutes it; the lifting lemma turns that ground refutation into a first-order one.

**Takeaway (Completeness needs fairness)**

The theorem says a refutation exists. A prover finds it only if its search is **fair**: every inference that remains possible is eventually performed (or made unnecessary by redundancy). The given-clause loop guarantees fairness by mixing age-based and weight-based clause selection ([Chapter 7](07-superposition.md#ch-superposition), [Chapter 17](17-saturation-impl.md#ch-saturation-impl)).

<a name="sec-la-ordered-resolution"></a>
## 5.13 Ordered resolution and literal selection

Unrestricted resolution generates a huge number of clauses. Two refinements cut it down and keep completeness.

**Definition (Ordered resolution with selection)**

Fix a well-founded ordering $`\succ`$ on ground atoms, lifted to literals and to non-ground terms. A **selection function** may choose a set of negative literals in each clause. Resolution and factoring are then allowed only on **eligible** literals: a selected literal, or, if nothing is selected, a literal that is maximal in its clause after applying the Most General Unifier ([MGU](glossary.md#acr-MGU)).

**Theorem (Bachmair and Ganzinger)**

Ordered resolution with selection is refutationally complete for any admissible ordering and any selection function that selects only negative literals, and it stays complete when redundant clauses are deleted.

**Example**

Ordering with $`Q \succ P`$. In $`\neg P(x) \lor Q(x)`$ the maximal literal is $`Q(x)`$; with nothing selected, only $`Q(x)`$ may be resolved upon. If the selection function selects $`\neg P(x)`$, then only $`\neg P(x)`$ may be. Either way, one literal per clause takes part instead of two.

**In Vampire (Literal selection)**

[`--selection`](29-option-reference.md#opt-selection) ([`-s`](29-option-reference.md#opt-selection), default 10) chooses the selection function. Value 0 selects everything and 1 selects the maximal literals. Values 2, 3, 4, 10 and 11 (lookahead) are complete, because they pick the best literal among the maximal ones by different criteria. Values 1002, 1003, 1004, 1010, 1011 and 1666 are incomplete versions that drop that restriction; 666 is random. A negated value treats negative non-equality literals as positive and vice versa. Implementations: [`Kernel/LiteralSelector.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/LiteralSelector.cpp), [`Kernel/MaximalLiteralSelector.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/MaximalLiteralSelector.cpp), [`Kernel/LookaheadLiteralSelector.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/LookaheadLiteralSelector.cpp), [`Kernel/BestLiteralSelector.hpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/BestLiteralSelector.hpp), [`Kernel/SpassLiteralSelector.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/SpassLiteralSelector.cpp), [`Kernel/ELiteralSelector.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Kernel/ELiteralSelector.cpp). Binary resolution itself is [`Inferences/BinaryResolution.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/BinaryResolution.cpp), toggled by [`--binary_resolution`](29-option-reference.md#opt-binary_resolution) ([`-br`](29-option-reference.md#opt-binary_resolution), default on); factoring is [`Inferences/Factoring.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/Factoring.cpp).

<a name="sec-la-sos"></a>
## 5.14 Set of support

**Definition (Set of support)**

Split the clauses into a **set of support** $`T`$ and the rest $`S \setminus T`$. Forbid inferences whose premises all come from $`S \setminus T`$. If $`S \setminus T`$ is satisfiable, the strategy remains complete (Wos, Robinson, Carson 1965).

The usual choice: $`T`$ is the clauses from the negated conjecture. The axioms are assumed consistent, so inferences among axioms alone are pointless for a proof of the goal.

**In Vampire**

[`--sos`](29-option-reference.md#opt-sos) ([`-sos`](29-option-reference.md#opt-sos), default `off`) puts axiom clauses directly into the active set without inferences among them. `on` uses the goal-affinity threshold [`--sos_affinity_threshold`](29-option-reference.md#opt-sos_affinity_threshold); `theory` applies it to theory axioms that Vampire itself added. `Options::complete` treats any [`--sos`](29-option-reference.md#opt-sos) other than `off` as incomplete, since Vampire's calculus and simplifications do not satisfy the classical assumptions.

<a name="sec-la-hyper-urr"></a>
## 5.15 Hyperresolution and unit-resulting resolution

**Definition (Hyperresolution)**

**Hyperresolution** resolves a clause with $`n`$ negative literals (the nucleus) against $`n`$ positive clauses (the electrons) in one step, producing a positive clause. Intermediate resolvents are never stored.

**Definition (Unit-resulting resolution)**

Unit-Resulting Resolution ([URR](glossary.md#acr-URR)) resolves a clause with $`n`$ literals against $`n-1`$ unit clauses simultaneously, leaving a single literal: the conclusion is a unit clause (or $`\square`$ if all $`n`$ literals are resolved).

**Example (URR)**

Nucleus $`\neg P(x) \lor \neg Q(x) \lor R(x)`$, units $`P(a)`$ and $`Q(a)`$. One [URR](glossary.md#acr-URR) step gives $`R(a)`$.

**In Vampire**

Vampire implements [URR](glossary.md#acr-URR) in [`Inferences/URResolution.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Inferences/URResolution.cpp), controlled by [`--unit_resulting_resolution`](29-option-reference.md#opt-unit_resulting_resolution) ([`-urr`](29-option-reference.md#opt-unit_resulting_resolution)): `off` (default), `ec_only` (derive only empty clauses), `on`, and `full` (complete also under Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR))). There is no general hyperresolution rule; the name appears only in special places, such as the acyclicity rule for term algebras and multi-occurrence [`--predicate_elimination`](29-option-reference.md#opt-predicate_elimination).

<a name="sec-la-full-refutation"></a>
## 5.16 A complete refutation, as Vampire prints it

**Example (Proof by cases)**

Every $`x`$ satisfies $`p`$ or $`q`$; both $`p(x)`$ and $`q(x)`$ imply $`r(f(x))`$. Conjecture: something satisfies $`r`$.

[`examples/p1a-refute.p`](../examples/p1a-refute.p)

```text
fof(either,    axiom,      ![X] : (p(X) | q(X))).
fof(p_gives_r, axiom,      ![X] : (p(X) => r(f(X)))).
fof(q_gives_r, axiom,      ![X] : (q(X) => r(f(X)))).
fof(goal,      conjecture, ?[Y] : r(Y)).
```

Clauses after negating the conjecture: $`C_9 = q(x) \lor p(x)`$, $`C_{10} = r(f(x)) \lor \neg p(x)`$, $`C_{11} = r(f(x)) \lor \neg q(x)`$, $`C_{12} = \neg r(y)`$. By hand:

1. resolve $`C_{11}`$ with $`C_{12}`$, $`\sigma = \{y \mapsto f(x)\}`$: $`\neg q(x)`$;
1. resolve $`C_{10}`$ with $`C_{12}`$: $`\neg p(x)`$;
1. resolve $`C_9`$ with $`\neg q(x)`$ (renamed apart): $`p(x)`$;
1. resolve $`p(x)`$ with $`\neg p(x)`$: $`\square`$.

Run `vampire p1a-refute.p` with the default settings. Read the proof from the last clause back to its parents.

```text
% SZS status Theorem for p1a-refute
% SZS output start Proof for p1a-refute
1. ! [X0] : (p(X0) | q(X0)) [input either "p1a-refute.p"]
2. ! [X0] : (p(X0) => r(f(X0))) [input p_gives_r "p1a-refute.p"]
3. ! [X0] : (q(X0) => r(f(X0))) [input q_gives_r "p1a-refute.p"]
4. ? [X0] : r(X0) [input_conjecture goal "p1a-refute.p"]
5. ~ ? [X0] : r(X0) [conjecture_negation 4]
6. ! [X0] : (r(f(X0)) | ~p(X0)) [ennf_transformation 2]
7. ! [X0] : (r(f(X0)) | ~q(X0)) [ennf_transformation 3]
8. ! [X0] : ~r(X0) [ennf_transformation 5]
9. q(X0) | p(X0) [cnf_transformation 1]
10. r(f(X0)) | ~p(X0) [cnf_transformation 6]
11. r(f(X0)) | ~q(X0) [cnf_transformation 7]
12. ~r(X0) [cnf_transformation 8]
13. ~q(X0) [forward_subsumption_resolution 11,12]
14. ~p(X0) [forward_subsumption_resolution 10,12]
15. p(X0) [resolution 9,13]
16. $false [forward_subsumption_resolution 15,14]
% SZS output end Proof for p1a-refute
```

How to read it. Each line is a numbered unit, its formula, and in brackets the rule and the parent numbers. Lines 1 to 4 are the input. Line 5 is the negated conjecture ([Section 3.10](03-metatheory.md#sec-la-refutational)). Lines 6 to 8 are the Extended Negation Normal Form ([ENNF](glossary.md#acr-ENNF)) step and lines 9 to 12 the clausification ([Chapter 4](04-normal.md#ch-normal)). Lines 13, 14 and 16 are steps 1, 2 and 4 of the hand proof, done by *subsumption resolution*: when a unit clause such as $`\neg r(x)`$ matches a literal's complement in another clause, that literal can be deleted from the other clause and the shortened clause *replaces* it. This is a simplification, not a generating inference ([Chapter 8](08-simplification.md#ch-simplification)). Line 15 is an ordinary *binary resolution*. `$false` is the empty clause $`\square`$. Proof output is covered in [Chapter 24](24-proofs.md#ch-proofs).

**Example (Factoring in Vampire's output)**

For the clauses $`p(x) \lor p(y)`$ and $`\neg p(u) \lor \neg p(v)`$ of [Section 5.9](05-resolution.md#sec-la-factoring), Vampire (with Advanced Vampire Architecture for Theories And Resolution ([AVATAR](glossary.md#acr-AVATAR)) off, [`-av off`](29-option-reference.md#opt-avatar)) prints:

```text
1. p(X0) | p(X1) [input]
2. ~p(X1) | ~p(X0) [input]
3. p(X0) [factoring 1]
5. ~p(X0) | p(X2) [resolution 2,1]
6. ~p(X0) [forward_subsumption_resolution 5,2]
8. $false [forward_subsumption_resolution 6,3]
```

The answer is `Unsatisfiable`, not `Theorem`: the input is a set of clauses with no conjecture.

<a name="sec-la-equality-bridge"></a>
## 5.17 Why equality needs more than resolution

Resolution treats $`=`$ as an ordinary predicate, so equality must be axiomatised ([Section 2.12](02-fol.md#sec-la-equality)). That works in principle and fails in practice:

- The congruence axioms add one clause per symbol, each with many literals: $`x_1 \neq y_1 \lor \dots \lor x_n \neq y_n \lor f(x_1,\dots,x_n) = f(y_1,\dots,y_n)`$.
- Symmetry and transitivity resolve with everything. Transitivity alone, $`x \neq y \lor y \neq z \lor x = z`$, generates unboundedly many chains: from $`a = b`$, $`b = c`$, $`c = d`$ it derives $`a = c`$, $`b = d`$, $`a = d`$, and so on, in every combination.
- Nothing distinguishes useful directions: replacing $`b`$ by $`a`$ and $`a`$ by $`b`$ are both explored, forever.

**Example (A trivial equality problem made hard)**

From $`a = b`$ and $`P(a)`$ prove $`P(b)`$. With axioms, resolution needs the congruence clause $`x \neq y \lor \neg P(x) \lor P(y)`$: resolving with $`a = b`$ and $`P(a)`$ gives $`P(b)`$. Easy here; but every one of the three clauses can also resolve with symmetry, transitivity and reflexivity, and the search space explodes long before the interesting step on realistic problems.

The fix is to build equality into the calculus: replace equals by equals directly (paramodulation), and only in one direction, from larger to smaller terms, given by a term ordering (superposition). [Chapter 6](06-equality.md#ch-equality), [Chapter 7](07-superposition.md#ch-superposition) develop that calculus, which is the heart of Vampire.

**Takeaway (From this chapter to Vampire)**

Vampire's calculus is superposition, which contains ordered resolution and factoring as its non-equational part. Everything in this chapter carries over: renaming apart, Most General Unifiers ([MGUs](glossary.md#acr-MGU)), matching for simplification, literal selection, fairness and the role of redundancy.

[Previous](04-normal.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](06-equality.md) · [Edit source](../chapters/logic/05-resolution.tex)
