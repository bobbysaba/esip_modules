#!/usr/bin/env python3
"""Lint module sources before building. Standard library only.

    python3 tools/check_modules.py            # check everything under modules/
    python3 tools/check_modules.py modules/01-github-basics

Errors fail the check (exit 1). Warnings are advice only.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIRED_INDEX_KEYS = ["title", "description", "authors", "audience", "time", "status"]
STATUSES = {"draft", "review", "published"}
STEPS = ["Explain", "Explore", "Demonstrate", "Check", "Apply"]


def split_front_matter(text):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, flags=re.S)
    return (m.group(1), m.group(2)) if m else (None, text)


def top_keys(fm):
    return {m.group(1): m.group(2).strip() for m in re.finditer(r"(?m)^([A-Za-z_-]+):\s*(.*)$", fm)}


def strip_code(body):
    """Return list of (lineno, line) outside fenced code blocks."""
    out, in_code, fence = [], False, ""
    for n, line in enumerate(body.split("\n"), 1):
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            if not in_code:
                in_code, fence = True, m.group(1)[0]
            elif line.strip().startswith(fence * 3):
                in_code = False
            continue
        if not in_code:
            out.append((n, line))
    return out


def check_divs(lines, report):
    stack = []
    for n, line in lines:
        if re.match(r"^:{3,}\s*$", line):
            if not stack:
                report("error", n, "closing ':::' with no matching opener")
            else:
                stack.pop()
        elif re.match(r"^:{3,}\s*\S", line):
            m = re.search(r"\.([\w-]+)", line)
            stack.append((n, m.group(1) if m else ""))
    for n, name in stack:
        report("error", n, f"div '{name}' opened here is never closed with ':::'")


def div_blocks(lines, cls):
    """Yield (start_line, [lines]) for each ::: {.cls} block (non-nested is enough for our components)."""
    depth, cur, start = 0, None, 0
    for n, line in lines:
        if re.match(r"^:{3,}\s*$", line):
            if cur is not None and depth == 1:
                yield start, cur
                cur = None
            depth = max(0, depth - 1)
        elif re.match(r"^:{3,}\s*\S", line):
            depth += 1
            if depth == 1 and re.search(r"\.%s\b" % re.escape(cls), line):
                cur, start = [], n
        elif cur is not None:
            cur.append(line)


def check_components(lines, report):
    for start, block in div_blocks(lines, "quiz"):
        items = [l for l in block if re.match(r"^\s*[-*]\s+\[[ xX]\]", l)]
        if len(items) < 2:
            report("error", start, "quiz needs at least two '- [ ]' / '- [x]' options")
        if not any(re.match(r"^\s*[-*]\s+\[[xX]\]", l) for l in items):
            report("error", start, "quiz has no correct option (mark one with '- [x]')")
        for l in items:
            if " :: " not in l:
                report("warn", start, "quiz option has no ' :: explanation' (feedback for right AND wrong answers is recommended)")
                break
    for start, block in div_blocks(lines, "sort"):
        for l in block:
            if re.match(r"^\s*[-*]\s+", l) and l.count(" :: ") < 1:
                report("error", start, f"sort item needs 'Item :: Category': {l.strip()[:50]}")
    for start, block in div_blocks(lines, "annotated"):
        if not any(re.search(r"!\[", l) for l in block):
            report("error", start, "annotated block needs an image")
        for l in block:
            if re.match(r"^\s*[-*]\s+", l) and not re.match(r"^\s*[-*]\s+\d+(\.\d+)?\s*,\s*\d+(\.\d+)?\s*\|", l):
                report("error", start, f"annotation must look like 'x,y | Title :: text': {l.strip()[:50]}")


def check_links(path, lines, report):
    for n, line in lines:
        for m in re.finditer(r"!?\[[^\]]*\]\(([^)\s]+)", line):
            target = m.group(1).split("#")[0]
            if not target or re.match(r"^(https?:|mailto:|#)", target):
                continue
            if not (path.parent / target).resolve().exists():
                report("error", n, f"broken relative link: {target}")


def check_page(path, is_index, report_all):
    try:
        rel = path.relative_to(ROOT)
    except ValueError:
        rel = path

    def report(level, line, msg):
        report_all(level, f"{rel}:{line}", msg)

    text = path.read_text(encoding="utf-8")
    fm, body = split_front_matter(text)
    if fm is None:
        report("error", 1, "missing YAML front matter (--- block at top)")
        keys = {}
    else:
        keys = top_keys(fm)
    if "title" not in keys:
        report("error", 1, "front matter needs a title")
    lines = strip_code(body)

    if is_index:
        for k in REQUIRED_INDEX_KEYS:
            if k not in keys:
                report("error", 1, f"module index needs '{k}:' in front matter")
        if keys.get("status") and keys["status"].split("#")[0].strip() not in STATUSES:
            report("error", 1, f"status must be one of {sorted(STATUSES)}")
        if not any(re.match(r"^##\s+Learning objectives", l) for _, l in lines):
            report("error", 1, "module index needs a '## Learning objectives' section")
    else:
        headings = [re.sub(r"^\d+\.\s*", "", l.lstrip("# ").strip()) for _, l in lines if re.match(r"^##\s", l)]
        missing = [s for s in STEPS if not any(h.startswith(s) for h in headings)]
        if missing:
            report("warn", 1, "lesson pages normally have these sections: " + ", ".join(missing))

    if re.search(r"\bTODO\b", text):
        report("warn", 1, "contains TODO placeholders")
    check_divs(lines, report)
    check_components(lines, report)
    check_links(path, lines, report)


def main():
    targets = [Path(a).resolve() for a in sys.argv[1:]] or [ROOT / "modules"]
    problems = []

    def report_all(level, where, msg):
        problems.append((level, where, msg))

    qmd_files = []
    for t in targets:
        qmd_files += sorted(t.rglob("*.qmd")) if t.is_dir() else [t]
    qmd_files = [p for p in qmd_files if p.name != "index.qmd" or p.parent.name != "modules"]
    if not qmd_files:
        print("No .qmd files found.")
        return 1

    quarto_yml = (ROOT / "_quarto.yml").read_text(encoding="utf-8")
    for p in qmd_files:
        check_page(p, p.name == "index.qmd", report_all)
        try:
            rel = p.relative_to(ROOT).as_posix()
        except ValueError:
            continue
        if rel not in quarto_yml:
            report_all("warn", rel, "not listed in the sidebar in _quarto.yml")

    errors = [p for p in problems if p[0] == "error"]
    for level, where, msg in problems:
        print(f"{level.upper():5} {where}: {msg}")
    print(f"\nChecked {len(qmd_files)} files: {len(errors)} error(s), {len(problems) - len(errors)} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
