"""Run the book's examples against the pinned Release build."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BINARY = Path(sys.argv[1]).resolve()
VERSION = (ROOT / "generated/version.tex").read_text(encoding="utf-8")
REVISION = re.search(r"\\VampireRevision}{(\w+)}", VERSION)[1]
RUNS = []


def check(name, expected, flags="", evidence="", exit_code=0):
    args = [BINARY, *flags.split(), name]
    result = subprocess.run(args, cwd=ROOT / "examples", text=True, capture_output=True,
                            timeout=20, encoding="utf-8")
    output = result.stdout
    if result.returncode != exit_code or expected not in output or evidence not in output:
        raise SystemExit(f"{name} {flags} expected {expected} {evidence}\n{output}\n{result.stderr}")
    print(name, flags, expected)
    RUNS.append(name)


if REVISION not in subprocess.check_output([BINARY, "--version"], text=True):
    raise SystemExit(f"Use Vampire built from {REVISION}")

for stem in "rule contraposition function list p1a-refute prepro involution identity".split():
    check(stem + ".p", "SZS status Theorem")
for stem in "arrays fx_gt_x parity positive".split():
    check(stem + ".smt2", "SZS status Unsatisfiable")
for stem in "swap nontheorem converse".split():
    check(stem + ".p", "SZS status CounterSatisfiable")
check("premises.p", "SZS status Satisfiable")
check("inconsistent.p", "SZS status ContradictoryAxioms")
check("parent.p", "SZS status Theorem", evidence="X:=john")
check("grandparent.p", "SZS status Theorem", evidence="G:=ann")
check("swap.p", "SZS status CounterSatisfiable", "-sa fmb", "Finite Model Found!")
check("identity.p", "(id @ X0) = X0", "--mode clausify -hfd on")
check("identity.p", "SZS status Theorem", "-hfw on -hfd on -tgs on -sos type_classes -uwa off")
check("plus.smt2", "SZS status Unsatisfiable", "-ind struct", "structural_induction")
check("bound.smt2", "Termination reason: Time limit", "-t 2", exit_code=1)
settings = "-sa discount -av off -al 500 -stat full"
check("inverse.p", "SZS status Theorem", settings, "Final passive clauses")
for flags in (" -fd off", " -fd off -fs off -fsr off"):
    check("inverse.p", "Termination reason: Activation limit", settings + flags, exit_code=1)
missing = {p.name for p in (ROOT / "examples").iterdir() if p.suffix in (".p", ".smt2")} - set(RUNS)
if missing:
    raise SystemExit(f"Missing test cases for {sorted(missing)}")
print(f"{len(RUNS)} runs on {len(set(RUNS))} problems passed.")
