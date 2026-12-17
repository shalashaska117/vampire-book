[Contents](README.md) · [Glossary](glossary.md) · [Next](01-prop.md)

<a name="first-proof"></a>
# Run a proof and find a countermodel

This is an unofficial, independent guide. The Vampire project has neither published nor endorsed it. The author of this book claims no ownership of Vampire, its name, or its code. Rights in Vampire remain with the respective rights holders. See the project's [author list](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/AUTHORS) and [licence](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/LICENCE).

Suppose every object with property $`p`$ has property $`q`$. Given $`p(a)`$, does $`q(a)`$ follow?
Start with `examples/rule.p`. The first two lines give the premises. The last line asks Vampire to prove the conclusion.

[`examples/rule.p`](../examples/rule.p)

```text
fof(rule, axiom, ![X]: (p(X) => q(X))).
fof(fact, axiom, p(a)).
fof(goal, conjecture, q(a)).
```

Read `![X]` as "for every $`X`$" and `=>` as "implies". Uppercase $`X`$ is a variable. Lowercase $`a`$ names an object.

## Read the proof backwards

Install [Vampire](https://github.com/vprover/vampire/releases) or build it from source ([Section 13.1](13-running.md#sec-sa-build)). Run these commands from the root of the [book repository](https://github.com/shalashaska117/vampire-book), with `vampire` on the executable search path.

```text
vampire examples/rule.p
```

Find `Theorem`. Skip to the last line of the proof and follow its parent numbers. In this build the last five clauses are

```text
7. ~p(X0) | q(X0) [cnf_transformation 6]
8. p(a) [cnf_transformation 2]
9. ~q(a) [cnf_transformation 5]
10. q(a) [resolution 7,8]
11. $false [forward_subsumption_resolution 10,9]
```

Line 11 is the empty clause, the square on the cover. Lines 10 and 9 contradict each other. Where did the negative literal come from? Vampire negated the conjecture. To recover line 10, substitute $`a`$ for $`X0`$ in line 7 and use line 8 to eliminate $`\neg p(a)`$. The only remaining literal is $`q(a)`$.

## Reverse the question

Keep the implication. Exchange the fact and the conjecture, as in `examples/converse.p`.

[`examples/converse.p`](../examples/converse.p)

```text
fof(rule, axiom, ![X]: (p(X) => q(X))).
fof(fact, axiom, q(a)).
fof(goal, conjecture, p(a)).
```

```text
vampire examples/converse.p
```

The result is `CounterSatisfiable`. Check it by hand on a domain containing just $`a`$. Set $`q(a)`$ to true and $`p(a)`$ to false. The implication holds because its premise is false. Both axioms hold, yet the conjecture fails.

## Check what the proof depends on

A proof can succeed for the wrong reason. Before adding more axioms, check whether the current ones are consistent. Remove the conjecture from the first problem and run the two remaining lines.

[`examples/premises.p`](../examples/premises.p)

```text
fof(rule, axiom, ![X]: (p(X) => q(X))).
fof(fact, axiom, p(a)).
```

```text
vampire examples/premises.p
```

Vampire reports `Satisfiable`. Take a one-element domain again. This time set both $`p(a)`$ and $`q(a)`$ to true. This interpretation satisfies the premises. It also explains why the proof needed the negated conjecture to produce a contradiction.

Now introduce a conflicting premise. Predict whether the proof will mention $`q`$.

[`examples/inconsistent.p`](../examples/inconsistent.p)

```text
fof(yes, axiom, p(a)).
fof(no, axiom, ~p(a)).
fof(goal, conjecture, q(a)).
```

```text
vampire examples/inconsistent.p
```

The status is `ContradictoryAxioms`. Read the parents of the empty clause.

```text
7. p(a) [cnf_transformation 1]
8. ~p(a) [cnf_transformation 2]
9. $false [forward_subsumption_resolution 7,8]
```

The refutation uses only the first two lines of the input. Changing the conjecture would leave that contradiction intact. Check the conflicting premises before interpreting the result as evidence for $`q(a)`$.

## Try a variation

Keep the original rule and replace the fact by $`\neg q(a)`$. Can $`\neg p(a)`$ be proved? First find an assignment that makes the premises true and the conjecture false, or explain why none exists.

[`examples/contraposition.p`](../examples/contraposition.p)

```text
fof(rule, axiom, ![X]: (p(X) => q(X))).
fof(fact, axiom, ~q(a)).
fof(goal, conjecture, ~p(a)).
```

**Example (Solution)**

A counterexample would require $`p(a)`$ to hold. The rule would then force $`q(a)`$, contradicting the new fact. This argument by contraposition uses the same implication as the first proof. Reversing the implication, as in the countermodel above, would change the problem.

[Contents](README.md) · [Glossary](glossary.md) · [Next](01-prop.md) · [Edit source](../front/first-proof.tex)
