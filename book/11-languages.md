[Previous](10-models.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](12-vampire-intro.md)

<a name="ch-languages"></a>
# 11. Problem languages, answers and proofs

Provers talk to the world in standard formats: the problem goes in as Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) or Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)), the answer comes out as an Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) status, and the evidence as a Thousands of Solutions from Theorem Provers ([TSTP](glossary.md#acr-TSTP)) derivation or a model. This chapter is a reference for all three.

<a name="sec-lb-tptp"></a>
## 11.1 The TPTP problem library and its languages

**Definition (TPTP)**

Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) is the standard library of test problems for Automated Theorem Proving ([ATP](glossary.md#acr-ATP)) systems, maintained by Geoff Sutcliffe since 1993, with thousands of problems in domains such as group theory (`GRP`), set theory (`SET`) and software verification (`SWV`). It also defines the input languages most provers read.

Each formula is an annotated formula:

```text
language(name, role, formula, source, useful_info).
```

| Language | Content |
| --- | --- |
| `cnf` | Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)): clauses, disjunctions of literals, variables implicitly universal |
| `fof` | First-Order Form ([FOF](glossary.md#acr-FOF)): untyped first-order formulas with quantifiers |
| `tff` | Typed First-order Form ([TFF](glossary.md#acr-TFF)): typed first-order with type declarations and arithmetic; also Typed First-order form, rank-1 polymorphic ([TF1](glossary.md#acr-TF1)) (polymorphic) and Typed eXtended First-order Form ([TXF](glossary.md#acr-TXF)) (with [FOOL](glossary.md#acr-FOOL) constructs) |
| `thf` | Typed Higher-order Form ([THF](glossary.md#acr-THF)): typed higher-order, with lambda and application; also Typed Higher-order Form with rank-1 polymorphism ([TH1](glossary.md#acr-THone)) |

<a name="sec-lb-tptp-syntax"></a>
### 11.1.1 Syntax at a glance

Variables start with an uppercase letter, constants and functions with lowercase. Connectives: `~` (not), `|` (or), `&` (and), `=>`, `<=`, `<=>`, `<~>` (xor); quantifiers `![X]:` and `?[X]:`; equality `=` and `!=`; `$true`, `$false`.

```text
fof(left_inverse, axiom, ![X]: mult(inv(X),X) = e).
tff(nat_type, type, nat: $tType).
tff(succ_type, type, succ: nat > nat).
tff(plus_comm, conjecture, ![X:$int, Y:$int]: $sum(X,Y) = $sum(Y,X)).
thf(id_type, type, id: $i > $i).
thf(id_def, axiom, id = (^[X:$i]: X)).
```

<a name="sec-lb-tptp-roles"></a>
### 11.1.2 Roles

| Role | Meaning |
| --- | --- |
| `axiom` | assumed true |
| `hypothesis` | assumed true, specific to this problem rather than a general theory |
| `definition` | a definition of a symbol, assumed true |
| `lemma`, `theorem` | known consequences, may be used |
| `conjecture` | to be proved; the prover negates it |
| `negated_conjecture` | already negated conjecture, typical in [CNF](glossary.md#acr-CNF) problems |
| `question` | a conjecture whose existential witnesses are wanted as the answer |
| `type` | a type or symbol declaration in typed languages |
| `plain` | a derived formula with no special role, used in derivations |

<a name="sec-lb-tptp-include"></a>
### 11.1.3 Includes and annotations

`include('Axioms/GRP004-0.ax').` reads a shared axiom file, resolved against the `TPTP` environment variable; an optional list selects formulas by name. The fourth and fifth fields of a formula are annotations: in problems they record the source, in derivations they record the inference that produced the formula ([Section 11.5](11-languages.md#sec-lb-tstp)). Problem files start with a comment header giving the domain, the expected Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) status (`% Status: Theorem`) and a difficulty rating.

<a name="sec-lb-smtlib"></a>
## 11.2 SMT-LIB 2

**Definition (SMT-LIB)**

Satisfiability Modulo Theories Library ([SMT-LIB](glossary.md#acr-SMTLIB)) is the standard input language of Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) solvers, a sequence of S-expression commands, with a large benchmark library organised by logic.

[`examples/positive.smt2`](../examples/positive.smt2)

```text
(set-logic UFLIA)
(declare-sort U 0)
(declare-fun f (U) Int)
(declare-fun a () U)
(define-fun pos ((x Int)) Bool (> x 0))
(assert (forall ((u U)) (pos (f u))))
(assert (< (f a) 0))
(check-sat)
```

Vampire answers `unsat` here: the two assertions contradict each other. `declare-datatypes` declares algebraic datatypes; `get-model` and `exit` are also common.

<a name="sec-lb-smt-logics"></a>
### 11.2.1 Logic names

Logic names are built from components: Quantifier-Free ([QF](glossary.md#acr-QF)) (no quantifiers), A (arrays), Uninterpreted Functions ([UF](glossary.md#acr-UF)), DataTypes ([DT](glossary.md#acr-DT)), Linear Integer Arithmetic ([LIA](glossary.md#acr-LIA)), Linear Real Arithmetic ([LRA](glossary.md#acr-LRA)), Nonlinear Integer Arithmetic ([NIA](glossary.md#acr-NIA)), Nonlinear Real Arithmetic ([NRA](glossary.md#acr-NRA)), Bit-Vectors ([BV](glossary.md#acr-BV)). Examples: Uninterpreted Functions and Linear Integer Arithmetic ([UFLIA](glossary.md#acr-UFLIA)), Arrays, Uninterpreted Functions and Linear Integer Arithmetic ([AUFLIA](glossary.md#acr-AUFLIA)), `QF_UF`, `UFDT`. Vampire is strongest on logics *with* quantifiers, where [SMT](glossary.md#acr-SMT) solvers rely on heuristic instantiation; it does not support bit-vectors.

**In Vampire**

[`--input_syntax`](29-option-reference.md#opt-input_syntax) chooses `tptp`, `smtlib2` or `auto` (default: pick a parser from the file name, fall back to the other one on a parse error). With [SMT-LIB](glossary.md#acr-SMTLIB) input Vampire still prints an Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) status by default (`Unsatisfiable` for the example above). Parsers: [`Parse/TPTP.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Parse/TPTP.cpp), [`Parse/SMTLIB2.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Parse/SMTLIB2.cpp). [`--output_mode`](29-option-reference.md#opt-output_mode) `smtcomp` prints only `sat`, `unsat` or `unknown`.

<a name="sec-lb-szs"></a>
## 11.3 The SZS status ontology

**Definition (SZS status)**

The Sutcliffe-Zimmer-Schulz result ontology ([SZS](glossary.md#acr-SZS)) ontology (Sutcliffe, 2008) fixes the words a prover uses to report its result. Let $`Ax`$ be the axioms and $`C`$ the conjecture.

<a name="sec-lb-szs-success"></a>
### 11.3.1 Success statuses

| Status | Meaning |
| --- | --- |
| `Theorem` (THM) | every model of $`Ax`$ is a model of $`C`$: the conjecture follows |
| `ContradictoryAxioms` (CAX) | $`Ax`$ has no models; the conjecture follows trivially. Vampire reports it when the refutation does not use the negated conjecture |
| `CounterSatisfiable` (CSA) | some model of $`Ax`$ is a model of $`\neg C`$: a countermodel exists |
| `CounterTheorem` (CTH) | every model of $`Ax`$ is a model of $`\neg C`$ |
| `Satisfiable` (SAT) | for a problem without conjecture: $`Ax`$ has a model |
| `Unsatisfiable` (UNS) | for a problem without conjecture: $`Ax`$ has no model (typical for Conjunctive Normal Form ([CNF](glossary.md#acr-CNF)) problems) |

The three-letter codes are the ontology's abbreviations.

<a name="sec-lb-szs-nosuccess"></a>
### 11.3.2 No-success statuses

| Status | Meaning |
| --- | --- |
| `GaveUp` (GUP) | the prover stopped without an answer, for example after saturating with an incomplete strategy |
| `Timeout` (TMO) | the time limit was reached |
| `MemoryOut` (MMO) | the memory limit was reached |
| `ResourceOut` (RSO) | some other resource limit was reached |
| `Inappropriate` (IAP) | the problem is outside what the system handles (for example, a logic it does not support) |
| `Unknown` (UNK) | no answer, reason unspecified |
| `Error` (ERR), `InputError` (INE), `SyntaxError` (SYE) | the system or the input failed |

Vampire additionally prints `InstrOut` when its instruction limit ([`--instruction_limit`](29-option-reference.md#opt-instruction_limit)) is reached.

**Takeaway (Theorem versus ContradictoryAxioms)**

A prover that derives $`\square`$ only knows that $`Ax \land \neg C`$ is unsatisfiable. If the proof never uses $`\neg C`$, the axioms alone are inconsistent, and "theorem" would be misleading. The distinction matters in practice: a clausification bug that makes the axioms inconsistent shows up as `ContradictoryAxioms` rather than as extra theorems.

<a name="sec-lb-szs-output"></a>
## 11.4 SZS output forms

The evidence is printed between `% SZS output start` *Form* and `% SZS output end` *Form*:

| Form | Content |
| --- | --- |
| `Proof` | a derivation of the conjecture from the axioms (Vampire's default label for refutations) |
| `Refutation`, `CNFRefutation` | a derivation of $`\square`$, the second entirely in clauses |
| `FiniteModel` | a finite interpretation, in [TPTP](glossary.md#acr-TPTP) syntax |
| `Saturation` | a saturated clause set, evidence of satisfiability |
| `Answers` | witnesses for a `question` (question answering) |

**Example (Question answering)**

Facts `parent(tom,bob)`, `parent(bob,ann)`, the grandparent rule, and `fof(q, question, ?[W]: grandparent(W, ann))`. Vampire answers

```text
% SZS status Theorem for qa
% SZS answers Tuple [[W:=tom]|_] for qa
```

It adds an answer literal $`\mathit{ans}(W)`$ to the negated question and reports the instantiation that reaches a clause containing only answer literals ([`Shell/AnswerLiteralManager.cpp`](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/Shell/AnswerLiteralManager.cpp), option [`--question_answering`](29-option-reference.md#opt-question_answering)).

<a name="sec-lb-tstp"></a>
## 11.5 TSTP derivations

**Definition (TSTP derivation)**

A Thousands of Solutions from Theorem Provers ([TSTP](glossary.md#acr-TSTP)) derivation is a list of annotated formulas where each derived formula records its inference: rule name, logical status, and parent names.

```text
fof(f7,plain,( sK0 != mult(sK0,e) ),
  inference(skolemize,[status(esa),new_symbols(skolem,[sK0])],[f6])).
```

The status says what the step preserves:

- `thm`: the conclusion is a logical consequence of the parents (resolution, superposition, demodulation);
- `esa`: the conclusion is equisatisfiable with the parents but not implied (Skolemization, naming);
- `cth`: the conclusion is the negation of a consequence, used for the negated conjecture.

**Example (Reading Vampire's TSTP proof)**

`vampire -p tptp group.p` prints the proof of [Section 7.4](07-superposition.md#sec-lb-sup-example) as:

```text
fof(f4,conjecture,( ! [X0] : (mult(X0,e) = X0)),
  file('group.p','right_identity')).
fof(f5,negated_conjecture,( ~ ! [X0] : (mult(X0,e) = X0)),
  inference(conjecture_negation,[status(cth)],[f4])).
fof(f13,plain,( (! [X0,X1] : (mult(inv(X0),mult(X0,X1)) = mult(e,X1)))),
  inference(superposition,[],[f10,f9])).
```

Input formulas point to the file and name; derived ones name the rule and their parents. Follow the parent links from `$false` back to the inputs to read the proof as a tree.

<a name="sec-lb-proof-checking"></a>
## 11.6 Proof checking

A proof is only as trustworthy as its weakest step. Steps with status `thm` can be checked one at a time: each step is a small problem "parents imply conclusion" that another prover can solve. Steps with status `esa` cannot be checked that way, because the conclusion does not follow from the parents; they need rules for fresh symbols.

**Definition (GDV)**

the TPTP derivation verifier ([GDV](glossary.md#acr-GDV)) checks a Thousands of Solutions from Theorem Provers ([TSTP](glossary.md#acr-TSTP)) derivation step by step: structural checks (parents exist, the derivation is acyclic) and a semantic check of each `thm` step by trusted provers, with special handling of `esa` steps.

**In Vampire (Proof output and checking)**

[`--proof`](29-option-reference.md#opt-proof) ([`-p`](29-option-reference.md#opt-proof)): `on` (default, Vampire's own format), `tptp` ([TSTP](glossary.md#acr-TSTP) format), `off`, `proofcheck` (each step as a separate Thousands of Problems for Theorem Provers ([TPTP](glossary.md#acr-TPTP)) problem for an external prover), `smt2_proofcheck` and `smtcheck` (steps as Satisfiability Modulo Theories ([SMT](glossary.md#acr-SMT)) obligations), `property` (statistics about the proof). [TSTP](glossary.md#acr-TSTP) proofs use the [TPTP](glossary.md#acr-TPTP) fragment of the input.

[Previous](10-models.md) · [Contents](README.md) · [Glossary](glossary.md) · [Next](12-vampire-intro.md) · [Edit source](../chapters/logic/11-languages.tex)
