#!/usr/bin/env python3
"""Convert a Word (.docx) module, written from templates/word/module-template.md, into Quarto pages.

Usage:
    python3 tools/docx_to_module.py MyModule.docx modules/02-my-module

Google Docs: File > Download > Microsoft Word (.docx), then run this script on the download.

Needs `pandoc` or `quarto` (which bundles pandoc) on your PATH. Standard library only.

Document layout expected:
    Title: ...           <- metadata lines at the top (Title, Subtitle, Description,
    Authors: A (Inst); B (Inst)      Authors, Audience, Time, Status)
    # Overview           <- becomes index.qmd
    # Page title         <- every other Heading 1 becomes its own page (01-..., 02-...)
    ::: quiz ... :::     <- special lines are converted to the site's interactive components
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

META_KEYS = ["Title", "Subtitle", "Description", "Authors", "Audience", "Time", "Status"]


def find_pandoc():
    if shutil.which("pandoc"):
        return ["pandoc"]
    if shutil.which("quarto"):
        return ["quarto", "pandoc"]
    sys.exit("Could not find pandoc or quarto on your PATH. Install Quarto from https://quarto.org/docs/get-started/")


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:50] or "page"


def yaml_quote(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def convert(docx, outdir):
    cmd = find_pandoc() + [
        str(docx), "-t", "markdown-smart", "--wrap=none", "--extract-media=.",
    ]
    res = subprocess.run(cmd, cwd=outdir, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit("pandoc failed:\n" + res.stderr)
    return res.stdout


def clean(md):
    """Undo the escaping pandoc adds to our plain-text conventions."""
    md = md.replace("\\[ \\]", "[ ]").replace("\\[x\\]", "[x]").replace("\\[X\\]", "[x]")
    md = re.sub(r"^(\s*)-\s{2,}", r"\1- ", md, flags=re.M)   # tidy "-   item" bullets
    md = md.replace(" ", " ")
    return md


def convert_fences(md):
    """'::: quiz' -> '::: {.quiz}', and 'Title: x' inside a callout -> title="x"."""
    lines = md.split("\n")
    out = []
    i = 0
    while i < len(lines):
        if lines[i] is None:        # consumed as a callout title
            i += 1
            continue
        m = re.match(r"^:{3,}\s*([A-Za-z][\w-]*)((?:\s+[\w-]+)*)\s*$", lines[i])
        if m:
            name, flags = m.group(1), m.group(2).split()
            attrs = ["." + name] + [f'{f}="true"' for f in flags]
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].lower().startswith("title:"):
                attrs.append('title="%s"' % lines[j].split(":", 1)[1].strip().replace('"', "'"))
                lines[j] = None
            out.append("::: {" + " ".join(attrs) + "}")
        elif lines[i] is not None:
            out.append(lines[i])
        i += 1
    return "\n".join(l for l in out if l is not None)


def split_front_matter(md):
    meta = {}
    lines = md.split("\n")
    k = 0
    while k < len(lines) and not lines[k].startswith("# "):
        m = re.match(r"^(\w+):\s*(.*)$", lines[k].strip())
        if m and m.group(1).title() in META_KEYS:
            meta[m.group(1).title()] = m.group(2).strip()
        k += 1
    return meta, "\n".join(lines[k:])


def front_matter(meta, title=None):
    fm = ["---", f"title: {yaml_quote(title or meta.get('Title', 'TODO: Title'))}"]
    if title is None:
        if meta.get("Subtitle"):
            fm.append(f"subtitle: {yaml_quote(meta['Subtitle'])}")
        if meta.get("Description"):
            fm.append(f"description: {yaml_quote(meta['Description'])}")
        fm.append("authors:")
        for a in re.split(r"\s*;\s*", meta.get("Authors", "TODO Author")):
            m = re.match(r"^(.*?)\s*\((.*)\)\s*$", a)
            name, aff = (m.group(1), m.group(2)) if m else (a, "")
            fm.append(f"  - name: {yaml_quote(name)}")
            if aff:
                fm.append(f"    affiliation: {yaml_quote(aff)}")
        fm.append(f"audience: {yaml_quote(meta.get('Audience', 'TODO'))}")
        fm.append(f"time: {yaml_quote(meta.get('Time', 'TODO'))}")
        fm.append(f"status: {meta.get('Status', 'draft').lower()}")
    fm.append("---\n")
    return "\n".join(fm)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("docx", type=Path)
    ap.add_argument("outdir", type=Path, help="e.g. modules/02-my-module (created if missing)")
    args = ap.parse_args()

    if not args.docx.is_file():
        sys.exit(f"File not found: {args.docx}")
    args.outdir.mkdir(parents=True, exist_ok=True)

    md = convert_fences(clean(convert(args.docx.resolve(), args.outdir)))
    meta, body = split_front_matter(md)
    if "Title" not in meta:
        print("WARNING: no 'Title:' line found at the top of the document.", file=sys.stderr)

    # Split on level-1 headings (pandoc emits '# Heading' for Heading 1).
    chunks = re.split(r"(?m)^# (.+)$", body)   # ['', title1, body1, title2, body2, ...]
    pages = list(zip(chunks[1::2], chunks[2::2]))
    if not pages:
        sys.exit("No Heading 1 sections found. Each page needs a Heading 1.")

    written = []
    n = 0
    for title, text in pages:
        title = title.strip()
        text = text.strip() + "\n"
        if title.lower() == "overview":
            path = args.outdir / "index.qmd"
            content = front_matter(meta) + "\n" + text
        else:
            n += 1
            path = args.outdir / f"{n:02d}-{slugify(title)}.qmd"
            content = front_matter(meta, title=title) + "\n" + text
        path.write_text(content, encoding="utf-8")
        written.append(path)

    print("Wrote:")
    for p in written:
        print("  ", p)
    print("\nNext steps:")
    print("  1. Add this to the sidebar in _quarto.yml:\n")
    print(f'        - section: {yaml_quote(meta.get("Title", "TODO"))}')
    print("          contents:")
    for p in written:
        print(f"            - {p.as_posix()}")
    print("\n  2. python3 tools/check_modules.py")
    print("  3. quarto preview")


if __name__ == "__main__":
    main()
