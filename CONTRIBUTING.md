# Edit the book

Run commands from the repository root with Python 3.10 or later. The scripts use the standard library.

## Change a chapter

1. Open the corresponding file in `chapters/logic/`, `chapters/implementation/` or `chapters/options/`. Each Markdown chapter ends with a link to its source.
2. Keep existing labels so links from other chapters continue to work. To add a chapter, create a file and add one `\input` line in [vampire-book.tex](vampire-book.tex). The order of these lines sets the chapter numbers.
3. Run `python tools/markdown.py` and `python tools/check_links.py`. Preview the page in `book/`. The workflow refreshes those pages on `master`. Direct changes to generated pages disappear on the next build.
4. Run `python tools/build.py`. Open `vampire-book.pdf` and check the changed pages. On GitHub, download the build artifact from the Actions run.

Use a full TeX Live installation or MiKTeX with pdfLaTeX, MakeIndex, New PX fonts and the packages in [style/preamble.tex](style/preamble.tex). Logs and intermediate files stay in `_build/`.

## Write for both editions

Give instructions in the imperative. State what the prover does and show how to check the result. Distinguish results about a calculus from observations about a particular run.

```tex
\chapter{Read a proof}\label{ch:read-proof}
\chaptertoc

\section{Find the contradiction}\label{sec:find-contradiction}
Run \code{vampire rule.p}. Look for \szs{Theorem}.
\lstinputlisting{examples/rule.p}
Follow the parents of the empty clause (\cref{ch:resolution}).
```

- Define a term with `\kwdef{...}`. Use `\kw{...}` for later occurrences and `\rul{...}` for inference rules.
- Add an abbreviation to [glossary.tex](glossary.tex) in alphabetical order. Use `\ac{SAT}` for its first expansion in each section.
- Link to a setting with `\opt{mode}` or `\optval{mode}{clausify}`. Use `\file{Shell/Options.cpp}` for a file and `\folder{Shell/}` for a directory.
- Keep one table row per line. Put each listing and environment delimiter on its own line. Use `$...$` for inline mathematics and `\[...\]` for a display.
- Put runnable inputs in `examples/` and add their expected results to `tools/check_examples.py`. Preserve raw solver output in listings.
- The Markdown converter supports the conventions in this book. For a new macro, update the corresponding handler in `tools/markdown.py` and check both editions.

## Update the Vampire revision

Use a clean checkout of [Vampire](https://github.com/vprover/vampire) and a Release binary built from the same commit with Z3 enabled. Pass the checkout and binary paths explicitly.

```sh
python tools/gen_options.py ../vampire ../vampire/build/vampire
python tools/check_examples.py ../vampire/build/vampire
python tools/markdown.py
python tools/check_links.py
python tools/build.py
```

The generator compares the binary's option list with `Shell/Options.cpp`. Review the diff in `generated/`, especially options available only in special builds. Keep the four generated files together. Update the version and links in the README, review the chapters against upstream changes, and check the example output. The generator cannot revise prose or interpret a change in the calculus.

To report an error, include a chapter or section link. For a different solver result, include the input, the command and the output of `vampire --version`.
