"""Render the book's LaTeX conventions as GitHub Markdown, without a TeX installation."""
import json
import re
import unicodedata
from pathlib import Path

from gen_options import slug

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "book"
UPSTREAM = "https://github.com/vprover/vampire"
BOXES = {"definition": "Definition", "example": "Example", "invampire": "In Vampire",
         "keypoint": "Takeaway", "theorem": "Theorem"}


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def code(s):
    if not s:
        return ""
    tick = "``" if "`" in s else "`"
    return tick + s + tick


def anchor(label):
    return f'<a name="{slug(label)}"></a>'


def literal(s):
    for a, b in [(r"\textasciicircum", "^"), (r"\textasciitilde", "~"),
                 (r"\dots", "..."), (r"\quad", " "), (r"\,", " "), ("-{}-", "--")]:
        s = s.replace(a, b)
    return re.sub(r"\\([_$%&{}#])", r"\1", s)


def accents(s):
    marks = {"'": "\u0301", '"': "\u0308", "v": "\u030c"}
    s = re.sub(r"""\\(['"])([a-zA-Z])|\\(v)\{([a-zA-Z])\}""",
               lambda m: (m[2] or m[4]) + marks[m[1] or m[3]], s)
    return unicodedata.normalize("NFC", s)


class Book:
    def __init__(self):
        main = read("vampire-book.tex")
        self.sources = ["front/first-proof"] + re.findall(r"\\input{(chapters/[^}]+)}", main)
        self.parts = {path: (name, label) for name, label, path in re.findall(
            r"\\part{([^}]+)}\\label{([^}]+)}\s*\\input{([^}]+)}", main)}
        self.version = dict(re.findall(r"\\newcommand{\\(\w+)}{([^}]+)}", read("generated/version.tex")))
        self.commit = self.version["VampireCommit"]
        self.glossary = {}
        for line in read("glossary.tex").splitlines():
            if line.startswith(r"\DefAcr"):
                key, short, long, note = line[8:-1].split("}{", 3)
                self.glossary[key] = (short, long, note)
        self.options = json.loads(read("generated/options.json"))
        self.aliases = {o["short"]: o["name"] for o in self.options if o["short"]}
        self.names = {o["name"] for o in self.options}
        self.refs = {}
        self.titles = {}
        self.pages = {}
        self.seen = set()
        for n, path in enumerate(self.sources):
            name = Path(path).name + ".md"
            self.pages[path] = name
            text = read(path + ".tex")
            title = re.search(r"\\chapter\*?{([^}]+)}", text)[1]
            self.titles[path] = (f"{n}. " if n else "") + title
            if path in self.parts:
                part, label = self.parts[path]
                self.refs[label] = (part, "README.md#" + slug(label))
            section = sub = 0
            for line in text.splitlines():
                if line.startswith(r"\section{"):
                    section, sub = section + 1, 0
                if line.startswith(r"\subsection{"):
                    sub += 1
                for label in re.findall(r"\\label{([^}]+)}", line):
                    title = f"Chapter {n}" if not section else f"Section {n}.{section}"
                    if sub:
                        title += f".{sub}"
                    if label in self.refs:
                        raise ValueError(f"Duplicate label {label}")
                    self.refs[label] = (title, name + "#" + slug(label))
        self.reference = self.refs["ch:option-reference"][1].split("#")[0]
        self.refs["sec:op-ref-howto"] = ("How to read the reference", self.reference)
        for option in self.options:
            group = option["group"]
            key = "sec:op-ref-" + slug(group)
            self.refs[key] = (group + " options", self.reference + "#" + slug(key))

    def macro(self, name, arg, second):
        if name in ("code", "texttt", "cls", "szs", "pIIIcmd"):
            return code(literal(arg))
        if name in ("file", "folder"):
            mode = "tree" if name == "folder" else "blob"
            return f"[{code(arg)}]({UPSTREAM}/{mode}/{self.commit}/{arg})"
        if name in ("opt", "optval", "sopt", "soptval"):
            short = name.startswith("s")
            opt = self.aliases.get(arg, arg) if short else arg
            flag = ("-" if short else "--") + arg + (" " + second if second else "")
            if opt not in self.names:
                raise ValueError("Unknown option " + flag)
            return f"[{code(flag)}]({self.reference}#opt-{opt})"
        if name in ("cref", "Cref", "ref"):
            links = []
            for key in arg.split(","):
                title, url = self.refs[key]
                if name == "ref":
                    title = {"part:logic": "I", "part:software": "II", "part:options": "III"}[key]
                links.append(f"[{title}]({url})")
            return ", ".join(links)
        if name in ("ac", "acs", "acf", "acp", "acl"):
            short, long, _ = self.glossary[arg]
            if name == "acl":
                return long
            plural = "s" if name == "acp" else ""
            link = f"[{short}{plural}](glossary.md#acr-{arg})"
            if name == "acs" or (arg in self.seen and name != "acf"):
                return link
            self.seen.add(arg)
            return f"{long}{plural} ({link})"
        if name == "textcolor":
            return second
        if name == "href":
            return f"[{second}]({arg})"
        if name == "label":
            return anchor(arg)
        if name in ("kwdef", "textbf"):
            return "**" + arg + "**"
        if name in ("rul", "emph", "textit"):
            return "*" + arg + "*"
        if name == "kw":
            return arg
        raise ValueError(f"Unknown macro {name} in {arg}")

    def inline(self, text):
        # Protect math and nested commands so their TeX does not become Markdown.
        saved = []

        def hold(value):
            saved.append(value)
            return f"\x01{len(saved)-1}\x02"

        text = re.sub(r"(?<!\\)\$(.+?)(?<!\\)\$", lambda m: hold("$`" + m[1].strip() + "`$"), text)
        for key, value in self.version.items():
            text = text.replace("\\" + key + "{}", value).replace("\\" + key, value)
        text = text.replace(r"\textquotesingle{}", "'")
        text = accents(text).replace("``", '"').replace("''", '"')
        text = text.replace(r"\dots{}", "...").replace("-{}-", "--")
        text = text.replace(r"\textasciitilde{}", "~").replace(r"\textasciicircum{}", "^")
        arg = r"\{((?:\\[{}]|[^{}])*)\}"
        command = re.compile(r"\\(href|textcolor|s?optval)" + arg + arg +
                             r"|\\(?!(?:textcolor|href|s?optval)\{)([A-Za-z]+)(?:\[[^\]]*\])?" + arg)
        while m := command.search(text):
            value = self.macro(m[1] or m[4], m[2] if m[1] else m[5], m[3])
            text = text[:m.start()] + hold(value) + text[m.end():]
        text = literal(text.replace("~", " ")).replace("--", "-")
        if re.search(r"\\[a-zA-Z]+", text):
            raise ValueError("Unconverted markup: " + text)
        for i in reversed(range(len(saved))):
            text = text.replace(f"\x01{i}\x02", saved[i])
        return text

    def render(self, path):
        text = read(path + ".tex")
        lines = iter(text.splitlines())
        out = []
        lists = []
        in_table = row = False
        self.seen.clear()
        section = sub = 0
        chapter = self.sources.index(path)
        for raw in lines:
            line = raw.strip()
            if not line:
                out.append("")
                continue
            if line.startswith(("%", r"\chaptermark", r"\chaptertoc", r"\sloppy", r"\addcontentsline",
                                r"\markboth", r"\renewcommand", r"\begin{center}", r"\end{center}",
                                r"\toprule", r"\midrule", r"\bottomrule", r"\endhead",
                                r"\fbox{\begin{minipage}", r"\end{minipage}")) or line in (r"{\small", "}"):
                continue
            if line.startswith(r"\begin{lstlisting}"):
                out.extend(["", "```text"])
                for body in lines:
                    if body.strip().startswith(r"\end{lstlisting}"):
                        break
                    out.append(body.replace(r"(*\VampireRevision*)", self.version["VampireRevision"]))
                out.extend(["```", ""])
                continue
            if m := re.match(r"\\lstinputlisting{([^}]+)}", line):
                out.extend(["", f"[{code(m[1])}](../{m[1]})", "", "```text",
                            read(m[1]).strip(), "```", ""])
                continue
            if line.startswith(r"\[") or line.startswith(r"\begin{align*}"):
                align = line.startswith(r"\begin")
                end = r"\end{align*}" if align else r"\]"
                while end not in line:
                    line += "\n" + next(lines)
                eq = line.replace(r"\begin{align*}", r"\begin{aligned}").replace(
                    r"\end{align*}", r"\end{aligned}") if align else line[2:line.index(end)]
                out.extend(["", "```math", eq.strip(), "```", ""])
                continue
            if line == r"\input{generated/options}":
                out.append(self.option_reference())
                continue
            if m := re.match(r"\\(chapter|section|subsection|subsubsection)\*?{(.*)}$", line.split(r"\label")[0]):
                depth = ["chapter", "section", "subsection", "subsubsection"].index(m[1]) + 1
                if depth <= 2:
                    self.seen.clear()
                title = self.titles[path] if depth == 1 else self.inline(m[2])
                out.extend([""] + [anchor(k) for k in re.findall(r"\\label{([^}]+)}", line)])
                if depth == 2 and chapter:
                    section, sub = section + 1, 0
                    title = f"{chapter}.{section} {title}"
                if depth == 3 and chapter:
                    sub += 1
                    title = f"{chapter}.{section}.{sub} {title}"
                out.extend(["#" * depth + " " + title, ""])
                continue
            if m := re.match(r"\\begin{(\w+)}", line):
                env = m[1]
                if env in BOXES:
                    title = BOXES[env]
                    if label := re.search(r"\[(.*)\]", line):
                        title += " (" + self.inline(label[1]) + ")"
                    out.extend([""] + [anchor(k) for k in re.findall(r"\\label{([^}]+)}", line)])
                    out.extend(["**" + title + "**", ""])
                elif env in ("tabular", "tabularx", "longtable"):
                    in_table, row = True, False
                    out.append("")
                elif env in ("itemize", "enumerate", "description"):
                    lists.append(env)
                    out.append("")
                else:
                    raise ValueError(line)
                continue
            if m := re.match(r"\\end{(\w+)}", line):
                if m[1] in ("itemize", "enumerate", "description"):
                    assert lists.pop() == m[1]
                if m[1] in ("tabular", "tabularx", "longtable"):
                    in_table = False
                out.append("")
                continue
            if in_table:
                if line.startswith(r"\multicolumn"):
                    line = line.split(r"\itshape ")[1].split("}")[0] + " & & &"
                cells = re.split(r"(?<!\\)&", line.removesuffix(r"\\"))
                if row and len(cells) != row:
                    raise ValueError((path, line, row))
                cols = [self.inline(cell.strip()).replace("|", r"\|") for cell in cells]
                out.append("| " + " | ".join(cols) + " |")
                if not row:
                    row = len(cells)
                    out.append("|" + " --- |" * row)
                continue
            prefix = ""
            if line.startswith(r"\item"):
                prefix = "    " * (len(lists)-1) + ("1. " if lists[-1] == "enumerate" else "- ")
                line = line[5:].strip()
                if line.startswith("["):
                    label, line = line[1:].split("]", 1)
                    prefix += self.inline(label) + " "
            line = re.sub(r"\\\\(?:\[2pt\])?$", "", line)
            out.append(prefix + self.inline(line.strip()))
        assert not in_table and not lists
        return "\n".join(out)

    def option_reference(self):
        intro = read("generated/options.tex").splitlines()[2]
        out = ["## How to read the reference", "", self.inline(intro), "",
               "Descriptions follow [Vampire's licence](../THIRD_PARTY/Vampire-LICENCE.txt).", ""]
        groups = list(dict.fromkeys(o["group"] for o in self.options))
        for group in groups:
            out.append(f"- [{group}](#sec-op-ref-{slug(group)})")
        for group in groups:
            out.extend(["", anchor("sec-op-ref-" + slug(group)), "## " + group, ""])
            for o in sorted(self.options, key=lambda x: x["name"]):
                if o["group"] != group:
                    continue
                title = "### " + code("--" + o["name"])
                if o["short"]:
                    title += " (" + code("-" + o["short"]) + ")"
                out.extend([f'<a name="opt-{o["name"]}"></a>', title, ""])
                info = ["Default " + code(o["default"] or "none")]
                if o["values"]:
                    info.append("Values " + code(o["values"].replace(",", ", ")))
                if o["experimental"]:
                    info.append("Experimental")
                if o["guard"]:
                    info.append("Requires " + code(o["guard"]))
                out.extend([" · ".join(info), ""])
                if any("-----" in line for line in o["desc"]):
                    out.extend(["```text", *[line.rstrip() for line in o["desc"]], "```"])
                else:
                    for line in o["desc"]:
                        out.append(line.strip().replace("<", "&lt;").replace("$", r"\$").replace("~", r"\~"))
                out.append("")
        return "\n".join(out)

    def write(self, name, text):
        content = re.sub(r"\n{3,}", "\n\n", text.strip()) + "\n"
        (OUT / name).write_text(content, encoding="utf-8", newline="\n")

    def build(self):
        OUT.mkdir(exist_ok=True)
        index = ["# Vampire", "", "How a first-order theorem prover works · Pietro Pellegrino", "",
                 self.inline(read("front/notice.tex").strip()), "",
                 f'Vampire {self.version["VampireVersion"]} · {self.version["VampireDate"]}', ""]
        for i, path in enumerate(self.sources):
            if path in self.parts:
                part, key = self.parts[path]
                index.extend(["", anchor(key), "## " + part, ""])
            index.append(f"- [{self.titles[path]}]({self.pages[path]})")
            nav = ["[Contents](README.md)", "[Glossary](glossary.md)"]
            if i:
                nav.insert(0, f"[Previous]({self.pages[self.sources[i-1]]})")
            if i + 1 < len(self.sources):
                nav.append(f"[Next]({self.pages[self.sources[i+1]]})")
            links = " · ".join(nav)
            body = self.render(path)
            if path == self.sources[0]:
                body = body.replace("\n\n", "\n\n" + self.inline(read("front/notice.tex").strip()) + "\n\n", 1)
            self.write(self.pages[path], f"{links}\n\n{body}\n\n{links} · [Edit source](../{path}.tex)")
        self.write("README.md", "\n".join(index + ["", "[Glossary](glossary.md)"]))
        items = ["[Contents](README.md)", "", "# Glossary"]
        for key, (short, long, note) in self.glossary.items():
            items.extend(["", f'<a name="acr-{key}"></a>', f"## {short}", "",
                          self.inline(long + ". " + note).strip()])
        self.write("glossary.md", "\n".join(items))


if __name__ == "__main__":
    Book().build()
