# Contributing a module

Every module is a folder of Markdown-based `.qmd` pages under `modules/`. When a change lands on `main`,
GitHub builds the site and publishes it automatically. There are three ways to contribute; pick whichever
suits you.

| Route | Best for | How |
|-------|----------|-----|
| **A. GitHub + Markdown** | Anyone comfortable with Git | Copy `templates/module-template/` to `modules/NN-your-module/`, edit, open a pull request |
| **B. GitHub web editor** | Small edits and fixes | Click **Edit this page** at the bottom of any page on the site (or the pencil icon on GitHub) |
| **C. Word or Google Docs** | Groups who prefer a word processor | Fill in the Word template, send it to the maintainer (or run the converter yourself) |

## The lesson template

Every lesson page follows the same five steps, so the series feels consistent:

1. **Explain**: one idea, plain language, a relatable Earth science example, why it matters.
2. **Explore**: an interactive example (expand, click, sort, annotate, compare).
3. **Demonstrate**: numbered steps with screenshots or code. Offer **Explore mode** (simulated, no install or account) and/or **Try it yourself** (optional hands-on).
4. **Check**: one or two questions, with feedback for both correct and incorrect answers.
5. **Apply**: a small action or checklist for the learner's own project.

Use one running Earth science example across the module, and write the explanations before designing the interactions.
You do not need a new interaction for every concept.

## Route A: Markdown

```bash
cp -r templates/module-template modules/02-your-module-name
```

1. Edit `modules/02-your-module-name/index.qmd` (title, authors, objectives) and write the pages.
2. Add the module to the sidebar in `_quarto.yml`.
3. Add a row to `modules/index.qmd`.
4. Check and preview (see [Previewing](#previewing-locally)).
5. Open a pull request. CI builds the site and runs the checker.

## Route C: Word or Google Docs

1. Get `templates/word/module-template.docx` (or generate it with `python3 tools/make_word_template.py`). Google Docs users: upload it to Drive and open with Google Docs.
2. Fill in the top lines (Title, Authors, ...). Use **Heading 1** for each page, **Heading 2** for sections. The first Heading 1 must be `Overview`.
3. For interactive pieces, type the special lines described in [Components](#components) as ordinary paragraphs. In the Word template they are written without braces: `::: quiz` ... `:::`.
4. Google Docs: **File > Download > Microsoft Word (.docx)**.
5. Maintainer converts it:

   ```bash
   python3 tools/docx_to_module.py MyModule.docx modules/02-my-module
   python3 tools/check_modules.py
   ```

   The script writes one page per Heading 1, extracts images, and prints the sidebar entry to paste into `_quarto.yml`.
   Review the result in a preview; interactive components are the most likely thing to need a touch-up.

## Components

Components are written as plain Markdown, so the source stays readable even without the site's styling.
A `::: {.name}` line starts a block and a line with only `:::` ends it.

### Collapsible box ("dropdown")

```markdown
::: {.callout-note collapse="true" title="What belongs in a README?"}
- The research question
- How to run the code
:::
```

Other types: `callout-warning`, `callout-tip`, `callout-important`. Remove `collapse="true"` to keep it open.

### Multiple-choice quiz

```markdown
::: {.quiz}
**Which problem would version control help you solve?**

- [ ] Wrong option :: Why it is wrong.
- [x] Right option :: Why it is right.
:::
```

Put ` :: ` (space, two colons, space) between the option and its feedback. More than one `[x]` is allowed.

### Sorting activity

```markdown
::: {.sort}
Optional instruction.

- A Python script :: Yes, commit it :: Optional explanation.
- A multi-GB NetCDF file :: Use a data archive :: Optional explanation.
:::
```

Each line is `Item :: Category :: Explanation`. The categories are collected automatically.

### Annotated image

```markdown
::: {.annotated}
![Alt text describing the image](images/screenshot.png)

- 20,8 | Repository name :: Explanation shown when the marker is clicked.
- 79,19 | Branch selector :: Another explanation.
:::
```

`x,y` are percentages from the top-left corner of the image (50,50 is the center).
Put images in the module folder or `assets/images/`; always include alt text.

### Glossary

```markdown
::: {.glossary}
Commit
: A saved checkpoint describing a set of changes.
:::
```

### Explore-mode / Try-it-yourself tabs

```markdown
::: {.panel-tabset}
## Explore mode
Simulated walk-through here.

## Try it yourself
1. Optional hands-on steps.
:::
```

### Key takeaway and scenario boxes

```markdown
::: {.takeaway}
The one sentence to remember.
:::

::: {.scenario}
**A question to think about.**
:::
```

### Runnable Python

````markdown
```{python}
#| label: fig-example
#| fig-cap: "Caption"
import matplotlib.pyplot as plt
plt.plot([1, 2, 3])
plt.show()
```
````

Code runs when the site is built, and its output is embedded in the page. Add any packages you need to
`requirements.txt`. Keep data small (a few KB to a few MB, open license, cited) and use a fixed random seed
for synthetic data. Use ```` ```python ```` (no braces) for code that is shown but not run. Learners cannot edit
built-in cells; for live in-browser Python, ask the maintainers about adding a Pyodide-based Quarto extension.

## Previewing locally

Install [Quarto](https://quarto.org/docs/get-started/) and Python 3.10+, then:

```bash
pip install -r requirements.txt
python3 tools/check_modules.py
quarto preview
```

The preview refreshes as you save. Python cells use the `python3` on your PATH.

## Style guide

- Plain language, short paragraphs. Define jargon on first use.
- Use the shared Earth science example, not toy data.
- Cite data and software, with DOIs where available.
- Every image needs alt text. Do not rely on color alone to convey meaning.
- Never commit credentials, restricted data, or large data files.

## Maintainer notes

### One-time GitHub Pages setup

1. Push this repository to GitHub.
2. **Settings > Pages > Build and deployment > Source: GitHub Actions**.
3. Update `site-url` and `repo-url` in `_quarto.yml`, and replace `YOUR-ORG` in `index.qmd` and `CONTRIBUTING.md`.
4. Push to `main`. The *Publish site* workflow builds and deploys. The URL appears in the workflow summary.

### Recommended repository settings

Enable branch protection on `main` (require a pull request and a passing *Check pull request* run) so that
modules are reviewed before they are published.
