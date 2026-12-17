"""Regenerate the reference from a Vampire checkout and its Release binary."""
import argparse
import json
import subprocess
import datetime
import re
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "generated"


def run(*args):
    return subprocess.check_output(args, text=True, encoding="utf-8").strip()


GROUP_INTRO = {
    'Global': 'Options that apply to every mode: the mode itself, time and memory limits, the intent (proof or model), and files that fix symbol precedences or weights.',
    'Higher-order': 'Options for higher-order problems (TPTP THF): how Boolean subterms, lambdas, choice and extensionality are handled.',
    'Help': 'Options that print information about Vampire instead of solving a problem.',
    'Input': 'How the problem is read: syntax, include directory, how $distinct groups and the input are interpreted.',
    'Preprocessing': 'Transformations applied before proof search: clausification, naming, SInE axiom selection, predicate elimination, equality proxies, function definitions and similar.',
    'Saturation': 'The saturation loop: algorithm, clause selection (age and weight queues, goal guidance), literal selection, term ordering, and limits on clause size.',
    'LRS Specific': 'Parameters of the Limited Resource Strategy, which discards clauses it estimates it cannot process in the remaining time.',
    'Theories': 'Theory reasoning: arithmetic, theory axioms, theory instantiation, unification with abstraction, ALASCA, term algebras.',
    'Induction': 'Structural and integer induction: when induction is applied, which formulas it generates, and how deep it goes.',
    'Inferences': 'Which generating and simplifying inference rules run, and how: superposition variants, demodulation, subsumption, unit-resulting resolution, and others.',
    'AVATAR': 'The AVATAR splitting architecture: whether to split, which SAT solver to use, and how components are added and removed.',
    'SAT Solving': 'Options of the SAT solvers used inside Vampire.',
    'Finite Model Building': 'The finite model builder: domain-size enumeration, symmetry breaking, sort handling.',
    'Portfolio': 'Portfolio mode: which schedule runs, how many cores, and how slices are timed.',
    'Output': 'What Vampire prints: proofs, statistics, models, SZS status lines, traces of the search.',
    'Development': 'Options for developers: strategy encoding and decoding, random seeds, shuffling, debugging aids.',
    'Other': 'Options not assigned to any other group.',
}

SPECIALS = {'\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '$': r'\$', '&': r'\&', '#': r'\#',
            '%': r'\%', '_': r'\_', '~': r'\textasciitilde{}', '^': r'\textasciicircum{}',
            '<': r'\textless{}', '>': r'\textgreater{}', '|': r'\textbar{}', '"': r'\textquotedbl{}',
            'θ': r'$\theta$', '→': r'$\to$', '…': r'\dots{}'}


def esc(s):
    return ''.join(SPECIALS.get(c, c) for c in s)


def esc_text(s):
    """Escape a description line; `code` becomes typewriter, URLs become \\url."""
    out = []
    pos = 0
    for m in re.finditer(r'`([^`]*)`|(https?://\S+)', s):
        out.append(esc(s[pos:m.start()]))
        if m.group(1) is not None:
            out.append(r'\texttt{' + esc(m.group(1)) + '}')
        else:
            url = m.group(2).rstrip('.,;)')
            tail = m.group(2)[len(url):]
            out.append(r'\url{' + url.replace('%', r'\%').replace('#', r'\#') + '}' + esc(tail))
        pos = m.end()
    out.append(esc(s[pos:]))
    return ''.join(out)


def esc_breakable(s):
    """Escape a value list so that it can break after commas and underscores."""
    return r',\allowbreak{}'.join(esc(p).replace(r'\_', r'\_\allowbreak{}') for p in s.split(','))


def parse_listing(text):
    options = []
    group = None
    cur = None
    in_values = False
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^\*+\s+(.+?)\s+\*+$', line)
        if m:
            group = m.group(1)
            cur = None
            i += 1
            continue
        m = re.match(r'^--([a-z0-9_]+)(?: \(-([^)]+)\))?$', line)
        if m:
            cur = {'name': m.group(1), 'short': m.group(2), 'group': group, 'experimental': False,
                   'desc': [], 'default': None, 'values': None, 'guard': None}
            options.append(cur)
            in_values = False
            i += 1
            continue
        if cur is not None and line.startswith('\t'):
            body = line[1:]
            if body == '[experimental]' and not cur['desc']:
                cur['experimental'] = True
            elif body.startswith('default: '):
                cur['default'] = body[len('default: '):]
                in_values = False
            elif body.startswith('default left: '):
                cur['default'] = body[len('default left: '):]
                in_values = False
            elif body.startswith('default right: ') and cur['default'] is not None:
                cur['default'] += ':' + body[len('default right: '):]
            elif body.startswith('values: '):
                cur['values'] = body[len('values: '):].strip()
                in_values = True
            elif in_values and body.startswith(' '):
                cur['values'] += body.strip()
            elif cur['default'] is None and cur['values'] is None:
                cur['desc'].append(body)
            else:
                # Text after default/values belongs to the description (rare).
                cur['desc'].append(body)
        i += 1
    for o in options:
        while o['desc'] and not o['desc'][-1].strip():
            o['desc'].pop()
        if o['desc'] == ['no description provided!']:
            o['desc'] = []
    return options


def source_names(src_text):
    """Names of all options declared in Options.cpp, with their #if guard if any."""
    names = {}
    pos_guard = []
    for m in re.finditer(r'^\s*#\s*(if|ifdef|else|endif)\b(.*)$', src_text, re.M):
        pos_guard.append((m.start(), m.group(1), m.group(2).strip()))
    events = sorted(pos_guard)
    for m in re.finditer(r'\(\s*"([a-z][a-z0-9_]*)"\s*,\s*this\b', src_text):
        start = m.start()
        stack = []
        for p, kind, cond in events:
            if p > start:
                break
            if kind in ('if', 'ifdef'):
                stack.append(cond)
            elif kind == 'else' and stack:
                stack[-1] = 'not ' + stack[-1]
            elif kind == 'endif' and stack:
                stack.pop()
        names[m.group(1)] = ' and '.join(stack) if stack else None
    return names


def source_record(src_text, name, guard):
    """Build an option record for an option that this build compiles out."""
    m = re.search(r'\(\s*"' + re.escape(name) + r'"\s*,\s*this\s*,\s*([^,{]*)', src_text)
    default = m.group(1).strip() if m else ''
    blk = src_text[m.start(): src_text.find('})', m.start())] if m else ''
    short = re.search(r'\.short_name\s*=\s*"([^"]+)"', blk)
    desc = re.search(r'\.description\s*=\s*"((?:[^"\\]|\\.)*)"', blk)
    tag = re.search(r'OptionTag::([A-Z_]+)', blk)
    tagnames = {'OUTPUT': 'Output', 'DEVELOPMENT': 'Development', 'SATURATION': 'Saturation'}
    return {'name': name, 'short': short.group(1) if short else None,
            'group': tagnames.get(tag.group(1), 'Other') if tag else 'Other',
            'experimental': False, 'desc': [desc.group(1)] if desc else [],
            'default': {'false': 'off', 'true': 'on', '""': '<empty>'}.get(default, default),
            'values': None, 'guard': guard}


def fmt_default(d):
    if d is None:
        return r'\textit{none}'
    if d == '<empty>':
        return r'\textit{empty}'
    return r'\texttt{' + esc_breakable(d) + '}'


def fmt_values(v):
    if not v:
        return ''
    return r'\texttt{' + esc_breakable(v) + '}'


def is_art(line):
    """Lines of ASCII art (rules drawn with dashes, aligned columns) keep their spacing."""
    line = line.rstrip()
    if re.match(r'^\s*\d+\s+-', line):
        return False  # numbered lists such as literal selection codes read better as text
    return ('-----' in line or '\t' in line.strip()
            or (len(line.strip()) < 35 and re.search(r'\S {2,}\S', line) is not None))


def fmt_line(line):
    if is_art(line):
        raw = line.rstrip().replace('\t', '    ')
        size = r'\scriptsize' if len(raw) <= 45 else r'\tiny'
        return '{' + size + r'\texttt{' + ''.join('~' if c == ' ' else esc(c) for c in raw) + '}}'
    return esc_text(line.strip()).replace(r'\textgreater{}:', r'\textgreater{}:\allowbreak{}')


def fmt_desc(o):
    parts = []
    if o['experimental']:
        parts.append(r'\textit{[experimental]} ')
    if o['guard']:
        parts.append(r'\textit{[only in builds with \texttt{' + esc(o['guard']) + r'}; absent from this Release build]} ')
    if not o['desc']:
        parts.append(r'\textit{No description in the source.}')
    else:
        # One output line per source line; runs of empty lines are dropped.
        lines = [fmt_line(l) for l in o['desc'] if l.strip()]
        parts.append(r'\newline{}'.join(lines))
    return ''.join(parts)


def fmt_name(o):
    n = o['name']
    def tt(s):
        return r'\texttt{' + esc(s).replace(r'\_', r'\_\allowbreak{}') + '}'
    cell = (r'\leavevmode\hypertarget{opt:\detokenize{' + n + r'}}{\textcolor{cOption}{' + tt('-' + '-' + n).replace('--', '-{}-', 1) + '}}'
            r'\index{Vampire options!' + n + r'@\optfmt{' + n + r'}}')
    if o['short'] and o['short'] != n:
        cell += (r'\newline\textcolor{cOption}{' + tt('-' + o['short']) + '}'
                 r'\index{Vampire options, short names!' + o['short'] + r'@\soptfmt{' + o['short'] + r'}}')
    return cell


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    version = run(args.binary, "--version")
    commit = run("git", "-C", args.source, "rev-parse", "HEAD")
    match = re.search(r"Vampire (\S+) \(Release build, commit ([a-f0-9]+) ", version)
    if not match or not commit.startswith(match[2]) or "Linked to Z3" not in version:
        parser.error("Use a Release binary with Z3 from the specified commit")
    if run("git", "-C", args.source, "status", "--porcelain", "--untracked-files=no"):
        parser.error("Use a clean checkout")
    date = run("git", "-C", args.source, "show", "-s", "--format=%cs", "HEAD")
    day = datetime.date.fromisoformat(date)
    text = run(args.binary, "--show_options", "on", "--show_experimental_options", "on",
               "--show_options_line_wrap", "off")
    opts = parse_listing(text)
    names_bin = {o['name'] for o in opts}
    assert len(names_bin) == len(opts), 'duplicate option in listing'
    src_path = args.source / 'Shell' / 'Options.cpp'
    src_text = src_path.read_text(encoding='utf-8')
    names_src = source_names(src_text)
    only_bin = sorted(names_bin - set(names_src))
    only_src = sorted(set(names_src) - names_bin)
    assert not only_bin, f'options in the binary but not found in the source: {only_bin}'
    for n in only_src:
        assert names_src[n], f'{n} is in the source without a guard but missing from the binary'
        opts.append(source_record(src_text, n, names_src[n]))

    group_order = []
    for o in opts:
        if o['group'] not in group_order:
            group_order.append(o['group'])

    out = []
    out.append('% Generated by tools/gen_options.py from Vampire and Shell/Options.cpp. Do not edit.')
    total = len(opts)
    n_exp = sum(o['experimental'] for o in opts)
    n_guard = sum(bool(o['guard']) for o in opts)
    out.append(r'\section{How to read the reference}\label{sec:op-ref-howto}')
    out.append(
        f'This reference lists all {total} options declared in \\file{{Shell/Options.cpp}} at commit \\texttt{{{commit[:9]}}}. '
        f'{total - n_guard} come from the option listing of the Release build used for this book '
        r'(\textcolor{cCode}{\texttt{vampire -{}-show\_options on -{}-show\_experimental\_options on}}); '
        f'{n_exp} of them are marked experimental. The other {n_guard} exist only in builds compiled with a special flag and are recovered from the source. '
        r'Options are grouped exactly as Vampire groups them (the \code{OptionTag} of each option) and sorted alphabetically inside each group. '
        r'Use two dashes for a long name and one for a short alias where available. For example, \optval{saturation_algorithm}{lrs} and \soptval{sa}{lrs} are the same. '
        r'Boolean options take \texttt{on} or \texttt{off}. The \emph{Values} column lists the allowed values when the option has a fixed set; '
        r'otherwise the value is a number, a ratio such as \texttt{1:4}, a file name or free text, as the description says. '
        r'Descriptions are Vampire\textquotesingle{}s own text. \Cref{ch:key-options} explains the options that matter in plain words.')
    out.append('')
    out.append(r'\begin{center}\small')
    out.append(r'\begin{tabular}{@{}lrr@{}}\toprule')
    out.append(r'Group & Options & of which experimental \\ \midrule')
    for g in group_order:
        gs = [o for o in opts if o['group'] == g]
        out.append(f'\\hyperref[sec:op-ref-{slug(g)}]{{{esc(g)}}} & {len(gs)} & {sum(o["experimental"] for o in gs)} \\\\')
    out.append(r'\midrule')
    out.append(f'Total & {total} & {n_exp} \\\\')
    out.append(r'\bottomrule\end{tabular}')
    out.append(r'\end{center}')
    out.append('')

    for g in group_order:
        gs = sorted([o for o in opts if o['group'] == g], key=lambda o: o['name'])
        title = g
        out.append(f'\\section{{{esc(title)} options}}\\label{{sec:op-ref-{slug(g)}}}')
        out.append(esc_text(GROUP_INTRO.get(g, '')) + f' This group has {len(gs)} options.')
        out.append('')
        out.append(r'{\footnotesize\setlength{\tabcolsep}{4pt}\renewcommand{\arraystretch}{1.25}\rowcolors{2}{softgray}{white}')
        out.append(r'\begin{longtable}{@{}>{\raggedright\arraybackslash}p{0.225\textwidth}>{\raggedright\arraybackslash}p{0.125\textwidth}>{\raggedright\arraybackslash}p{0.17\textwidth}>{\raggedright\arraybackslash}p{0.42\textwidth}@{}}')
        out.append(r'\toprule\rowcolor{white}\textbf{Option} & \textbf{Default} & \textbf{Values} & \textbf{Description} \\ \midrule\endfirsthead')
        out.append(r'\toprule\rowcolor{white}\textbf{Option} & \textbf{Default} & \textbf{Values} & \textbf{Description} \\ \midrule\endhead')
        out.append(r'\bottomrule\endfoot')
        for o in gs:
            out.append(f'{fmt_name(o)} & {fmt_default(o["default"])} & {fmt_values(o["values"])} & {fmt_desc(o)} \\\\')
        out.append(r'\end{longtable}}')
        out.append('')

    OUT.mkdir(exist_ok=True)
    links = [r"\expandafter\def\csname alias@" + o["short"] + r"\endcsname{" + o["name"] + "}"
             for o in opts if o["short"]]
    (OUT / "aliases.tex").write_text("\n".join(links) + "\n", encoding="utf-8")
    (OUT / "options.json").write_text(json.dumps(opts, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "options.tex").write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")
    fields = dict(Version=match[1], Commit=commit, Revision=commit[:9],
                  Date=f"{day.day} {day:%B %Y}", Options=total - n_guard, Experimental=n_exp)
    (OUT / "version.tex").write_text("".join(
        f"\\newcommand{{\\Vampire{key}}}{{{value}}}\n" for key, value in fields.items()
    ), encoding="utf-8")
    print(f'{total} options ({n_exp} experimental, {n_guard} build-guarded) in {len(group_order)} groups')
    print('source-only:', {n: names_src[n] for n in only_src})


def slug(g):
    return re.sub(r'[^a-z0-9]+', '-', g.lower()).strip('-')


if __name__ == '__main__':
    main()
