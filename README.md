# ESIP Learning Modules

Source for a collection of short, interactive, web-based learning modules on open Earth science practices.
Modules are written in Markdown (or Word/Google Docs), built with [Quarto](https://quarto.org), and published
to GitHub Pages automatically.

```
modules/                   one folder per module, one .qmd page per lesson
templates/module-template/ copy this to start a module (Markdown route)
templates/word/            Word template for non-Markdown authors
assets/                    shared CSS and the JavaScript for interactive components
tools/                     docx converter, module checker, Word-template builder
.github/workflows/         publish on merge to main; build check on pull requests
```

**Want to contribute?** See [CONTRIBUTING.md](CONTRIBUTING.md).

**Quick start**

```bash
pip install -r requirements.txt
python3 tools/check_modules.py
quarto preview
```

Module 1, *GitHub for Earth Scientists*, is included as a working example of every component.
