#!/usr/bin/env python3
"""Build templates/word/module-template.docx from templates/word/module-template.md.

Run once (needs pandoc or quarto on PATH), then share the .docx, or upload it to Google Drive
and open it with Google Docs. Edit module-template.md and re-run to change the template.
"""
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
src = root / "templates" / "word" / "module-template.md"
dst = root / "templates" / "word" / "module-template.docx"

if shutil.which("pandoc"):
    cmd = ["pandoc"]
elif shutil.which("quarto"):
    cmd = ["quarto", "pandoc"]
else:
    sys.exit("Install Quarto (https://quarto.org) or pandoc first.")

# Turn off extensions that would swallow our "::: quiz" and "[ ]" lines, so they land in Word exactly as typed.
cmd += [str(src), "-f", "markdown-fenced_divs-smart-task_lists", "-o", str(dst)]
subprocess.run(cmd, check=True)
print("Wrote", dst)
