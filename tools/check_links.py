"""Verify local Markdown links and the generated book's structure."""
from pathlib import Path
import re
from markdown import Book, OUT, ROOT, read

book = Book()
pages = {OUT / p for p in book.pages.values()} | {OUT / "README.md", OUT / "glossary.md"}
stale = set(OUT.glob("*.md")) - pages
if stale:
    raise SystemExit(f"Remove obsolete pages: {stale}")
pages |= {ROOT / "README.md", ROOT / "CONTRIBUTING.md"}
anchors = {}
for path in pages:
    text = read(path)
    if text.count("```") % 2:
        raise SystemExit(f"Unclosed code block in {path.name}")
    names = re.findall(r'<a name="([^"]+)"></a>', text)
    if len(names) != len(set(names)):
        raise SystemExit(f"Duplicate anchor in {path.name}")
    anchors[path] = set(names)
    for title in re.findall(r"^#+ (.+)$", text, re.M):
        anchors[path].add(re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-"))

count = 0
for path in pages:
    text = re.sub(r"```.*?```", "", read(path), flags=re.S)
    for link in re.findall(r"\]\(([^) ]+)\)", text):
        if "://" in link:
            continue
        file, _, name = link.partition("#")
        dest = (path.parent / file).resolve() if file else path
        if not dest.exists() or (name and name not in anchors.get(dest, set())):
            raise SystemExit(f"Broken link in {path.name}: {link}")
        count += 1
for key, (_, url) in book.refs.items():
    page, _, name = url.partition("#")
    if name and name not in anchors[OUT / page]:
        raise SystemExit(f"Missing anchor for {key}")
if len(book.options) != len(re.findall(r"^### `--", read(OUT / book.reference), re.M)):
    raise SystemExit("Option reference is incomplete")
print(f"Verified {count} local links, {len(book.refs)} labels and {len(book.options)} options.")
