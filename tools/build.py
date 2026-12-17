"""Compile the PDF, including the index and chapter contents."""
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "_build"
NAME = "vampire-book"


def build():
    os.chdir(ROOT)
    OUT.mkdir(exist_ok=True)
    for i in range(3):
        if i:
            subprocess.run(["makeindex", "-q", f"{NAME}.idx"], cwd=OUT, check=True)
        with (OUT / "pass.txt").open("wb") as log:
            result = subprocess.run(["pdflatex", "-no-shell-escape", "-interaction=nonstopmode",
                                     "-halt-on-error", "-output-directory=_build", NAME + ".tex"],
                                    stdout=log, stderr=subprocess.STDOUT)
        output = (OUT / "pass.txt").read_text(encoding="utf-8", errors="replace")
        if result.returncode:
            raise SystemExit(output[-1800:])
    log = (OUT / (NAME + ".log")).read_text(encoding="utf-8", errors="replace")
    errors = re.findall(r"^.*(?:Undefined acronym|undefined references|multiply defined|"
                        r"has been referenced but does not exist|Overfull \\[hv]box|"
                        r"destination with the same identifier|Missing character:).*$", log, re.M)
    if errors:
        raise SystemExit("\n".join(errors))
    shutil.copyfile(OUT / (NAME + ".pdf"), NAME + ".pdf")
    print("Built", NAME + ".pdf")


if __name__ == "__main__":
    build()
