# Vampire

*How a first-order theorem prover works* by Pietro Pellegrino

[Read on GitHub](book/README.md) · [Download the PDF](https://github.com/shalashaska117/vampire-book/releases/latest/download/vampire-book.pdf) · [Run the first example](book/first-proof.md) · [Look up an option](book/29-option-reference.md)

This unofficial guide follows a proof from the input file to the empty clause. It explains the logic behind each inference and points to the C++ code that implements it.

The guide is independent of the [Vampire project](https://github.com/vprover/vampire). The project has neither published nor endorsed it. The author claims no ownership of Vampire, its name, or its code. Rights in Vampire remain with the respective rights holders. See [Credits and rights](#credits-and-rights).

## Start with a question

Suppose every object with property `p` has property `q`. If `p(a)` holds, does `q(a)` follow? What happens if the fact and the conjecture change places?

Install [Vampire](https://github.com/vprover/vampire/releases) and run these commands from the repository root.

```sh
vampire examples/rule.p
vampire examples/converse.p
```

The first run reports `Theorem`. The second reports `CounterSatisfiable`. [Read the proof backwards](book/first-proof.md) and check the countermodel by hand.

## Choose a reading path

| Goal | Start here | Continue with |
| --- | --- | --- |
| Understand a proof | [Unification and resolution](book/05-resolution.md) | [Equality](book/06-equality.md) and [superposition](book/07-superposition.md) |
| Use the prover | [Running Vampire](book/13-running.md) | [Worked problems](book/27-capabilities.md) and [strategy settings](book/28-key-options.md) |
| Follow the code | [Source map](book/14-architecture.md) | [Preprocessing](book/16-preprocessing.md) and [the saturation loop](book/17-saturation-impl.md) |
| Investigate a result | [Proof output](book/24-proofs.md) | [Finite models](book/23-fmb.md) and [debugging](book/26-testing.md) |

See the [full contents](book/README.md) for all 29 chapters and the [glossary](book/glossary.md) for abbreviations.

## Edit the book

Edit a chapter in [chapters/](chapters/) or a problem in [examples/](examples/). The PDF and the GitHub edition use the same LaTeX sources. Run `python tools/markdown.py` to preview the Markdown with Python 3.10 or later. Run `python tools/build.py` to build the PDF with LaTeX.

GitHub Actions regenerates the Markdown on pushes to `master` and uploads a PDF for each successful build. The download link above points to the latest published edition. See the [editing guide](CONTRIBUTING.md) for build dependencies and instructions for updating Vampire.

## Credits and rights

The book covers [Vampire 5.1.2 at commit 0314140bd](https://github.com/vprover/vampire/tree/0314140bdf4324c248957927267d24d96bcfa292), dated 17 December 2026. The examples use a Release build with Z3 4.14 and CaDiCaL 2.1.3.

Vampire belongs to its [authors, contributors and affiliated institutions](https://github.com/vprover/vampire/blob/0314140bdf4324c248957927267d24d96bcfa292/AUTHORS). Vampire's source excerpts and option descriptions retain the [Vampire licence](THIRD_PARTY/Vampire-LICENCE.txt). That licence applies to the material from Vampire. It does not license the original text of this book.
