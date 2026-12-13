# Quarto Cell Options in nb2tex.py: Feasibility and Advice

<!-- Flavour: LaTeX-conversion-safe (ASCII, LF). No PDF front matter. Written 2026-12-13. -->

## Summary

Implementing all of the Quarto Jupyter cell options does not take much work:
- Most of the options that matter for LaTeX are straightforward.
- About a third are HTML or slide options and do not apply.
- Two Quarto rules conflict with the house style (figure placement and caption position). The house style wins.

There are two real costs:

1. **Changed meaning, not missing options.** Three features in nb2tex.py today use Quarto names but not Quarto meanings:
    - `layout-ncol` with a caption list makes one figure per group of images. In Quarto, each image is its own figure.
    - The label suffixes for the second and later figures of a cell start at `-1` on the second figure. In Quarto, `-1` is the first subfigure.
    - `fig-width` is a fraction of the text width. In Quarto, it is inches, and only at document level.

    Becoming compliant means undoing these. Cell 11 of `detectNVIPM.ipynb` uses all three and must change.
2. **Markdown cells.** Quarto also defines how markdown cells caption tables and refer to figures (`: Caption {#tbl-x}`, `@fig-x`). Without that, a markdown table can get a caption only from metadata. A "Quarto only" converter therefore needs the markdown part too.

Recommendation:

- Make Quarto the only caption system inside nb2tex.py.
- Convert old notebooks with a separate one-off migration script, so that nb2tex.py has no metadata path.
- Keep `test2LaTeX.ipynb` as the manual for the old `ipnb2tex.py`, and write a new example notebook for nb2tex.py.

The details follow.

## Sources

- Quarto cell options for Jupyter: <https://quarto.org/docs/reference/cells/cells-jupyter.html>
- Cross-references: <https://quarto.org/docs/authoring/cross-references.html>
- Figures: <https://quarto.org/docs/authoring/figures.html>
- Tables: <https://quarto.org/docs/authoring/tables.html>
- Execution options: <https://quarto.org/docs/computations/execution-options.html>
- nb2tex.py at its current, uncommitted state on branch `house-style`. Line numbers below refer to that file.

The Quarto pages were read on 2026-12-13.

## How nb2tex.py Handles Options Today

- **Reading the options.** `apply_cell_options` reads the `#|` lines anywhere in the leading comment block of a code cell, after an optional `%%` magic line (nb2tex.py:363-404). It parses them as YAML and copies them into the old metadata groups `figureCaption`, `tableCaption` and `listingCaption`. The table `CELL_OPTIONS` maps the names (nb2tex.py:337-345). Everything downstream reads only the metadata, through `get_meta` (nb2tex.py:319-330).
- **Removing the lines.** The `#|` lines are removed from the cell before the listing is made, so the first-comment-line rule never sees them (nb2tex.py:403, nb2tex.py:633-634).
- **The first-comment-line rule.** `###` hides the listing. `##` lists it without a sentence. `# purpose`, or no comment line, adds "See Listing N ..." (nb2tex.py:1305-1315).
- **Chapters.** Every level-1 markdown heading starts a chapter (nb2tex.py:747-752).
- **The `remove-cell` tag.** It is read before the `#|` lines are parsed (nb2tex.py:599). A cell option that removes a cell therefore needs that check moved later.

## Option-by-Option Assessment

Effort codes:

- **done**: works now with Quarto meaning;
- **S**: under about 30 lines;
- **M**: 30 to 150 lines;
- **skip**: not relevant to LaTeX; accept the option silently;
- **house**: conflicts with the house style; accept it, ignore it and give a notice.

### Attributes

| Option | Quarto meaning | nb2tex.py now | Plan | Effort |
|---|---|---|---|---|
| `label` | cross-reference id, `fig-`/`tbl-` prefix | done; also accepts `lst-` and `fig:` | keep; `lst-` in `label` is an nb2tex extension, see Deviations | done |
| `classes` | CSS classes | unknown-option notice | accept silently | skip |
| `renderings` | light/dark variants | unknown-option notice | accept silently | skip |
| `tags` | cell tags | not read | merge with the cell's tags (`remove-input` and so on) | S |
| `id` | cell id | unknown-option notice | accept silently | skip |

### Code Output

| Option | Quarto meaning | nb2tex.py now | Plan | Effort |
|---|---|---|---|---|
| `eval` | `false`: show code, do not run | not read | with `--execute`, skip the cell; always drop stored outputs | M |
| `echo` | `false`: hide code; `fenced`: show the fence | not read | `false` = `###`; `fenced` adds a `{python}` first line | S |
| `code-fold`, `code-summary` | HTML collapsible code | not read | accept silently | skip |
| `code-overflow` | `wrap` or `scroll` | not read | `wrap`: `breaklines=true` on the listing; `scroll`: no PDF meaning | S |
| `code-line-numbers` | line numbers | not read | `true`: `numbers=left` on the listing; string form is revealjs only | S |
| `lst-label` | listing label, must start `lst-` | done, maps to `code:` | keep | done |
| `lst-cap` | listing caption | done | keep | done |

### Cell Output

| Option | Quarto meaning | nb2tex.py now | Plan | Effort |
|---|---|---|---|---|
| `output` | `false` drops outputs; `asis` treats output as raw markdown | not read | `false` = `remove-output`; `asis` passes text output through the markdown converter | M |
| `warning` | include warnings | not read | `false` drops `stderr` stream outputs | S |
| `error` | include errors, do not stop | not read | with `--execute`, allow errors in that cell; `false` drops error outputs | S |
| `include` | `false` hides code and output | not read | = `remove-cell`; the tag check must move after option parsing | S |
| `panel` | HTML panels | not read | accept silently | skip |
| `output-location` | revealjs only | not read | accept silently | skip |

`output: asis` is worth having. A cell can print markdown (or LaTeX inside markdown), and the converter treats it as if a markdown cell held it. This is the clean form of the "code writes LaTeX" practice in `detectNVIPM.ipynb`.

### Figures

| Option | Quarto meaning | nb2tex.py now | Plan | Effort |
|---|---|---|---|---|
| `fig-cap` | caption; a list gives one caption per plot | done, but see layout below | keep; change the list meaning with `layout-ncol` | M |
| `fig-subcap` | subcaptions; `fig-cap` becomes the main caption | not read | subfigures in one float, labels `fig-x-1`, `fig-x-2` | M |
| `fig-link` | figure links to a URL | not read | `\href` around `\includegraphics` | S |
| `fig-align` | left, right, center | not read | `center` (house default); others with a notice | S |
| `fig-alt` | alt text | not read | accept silently (pdflatex has no alt text) | skip |
| `fig-env` | LaTeX environment, e.g. `figure*` | not read | ignore with a notice (single column) | house |
| `fig-pos` | LaTeX placement, default `H` when code shows | read, ignored with a notice | keep: house style is `[tb]` | house |
| `fig-scap` | short caption for the List of Figures | not read; a short caption is made automatically for long captions (nb2tex.py:1104-1112) | `fig-scap` wins over the automatic one | S |

### Tables

| Option | Quarto meaning | nb2tex.py now | Plan | Effort |
|---|---|---|---|---|
| `tbl-cap` | caption; a list for several tables | done | keep | done |
| `tbl-subcap` | subcaptions, one per table | not read | sub-tables in one float | M |
| `tbl-colwidths` | relative column widths, e.g. `[40, 30, 30]` | not read; widths are automatic | scale the list to the house total of 0.87 of `\textwidth` | S |
| `html-table-processing` | `none` leaves HTML tables raw | not read | accept silently | skip |

### Panel Layout

| Option | Quarto meaning | nb2tex.py now | Plan | Effort |
|---|---|---|---|---|
| `layout-ncol` | outputs in n columns | done, with a non-Quarto caption meaning | change the meaning, see below | M |
| `layout-nrow` | outputs in n rows | not read | columns = ceil(outputs / rows) | S |
| `layout` | 2-D list of relative widths, negative = space | not read | minipage widths from each row, negative values as `\hspace` | M |
| `layout-align` | left, right, center | not read | center only, others with a notice | S |
| `layout-valign` | top, center, bottom | not read | the `[t]`, `[c]`, `[b]` argument of each minipage | S |

### Page Columns

| Option | Quarto meaning | nb2tex.py now | Plan | Effort |
|---|---|---|---|---|
| `column`, `fig-column`, `tbl-column` | margin and page-wide layouts | not read | accept silently | skip |
| `cap-location`, `fig-cap-location`, `tbl-cap-location` | caption top, bottom, margin | not read | house style fixes figure captions below and table captions above; notice when different | house |

## What Must Change, and What Must Be Undone

### Captions with `layout-ncol`

In Quarto, `layout-ncol: 2` with a list of captions places each plot in its own figure, with its own caption and number. The figures are arranged in two columns. To get one figure with several panels, Quarto uses `fig-subcap`: then `fig-cap` is the one main caption, and each panel gets a subcaption, `(a)`, `(b)`, and so on.

nb2tex.py does something else today. It groups `ncol` images into one figure with one caption per group (nb2tex.py:1409-1434). This is what cell 11 of `detectNVIPM.ipynb` uses: 8 plots, 4 captions, 4 figures of 2 panels each. Quarto has no form for "4 figures of 2 panels from one cell": one cell with a `label` gives one figure.

The compliant options for cell 11 are:

1. Split cell 11 into 4 cells (one per object), each with `fig-cap`, `fig-subcap: [Recognition, Identification]` and `layout-ncol: 2`. This makes 4 figures with subfigures, as now, and is the closest to today's report.
1. Keep one cell, with `fig-cap` as a list of 8 and `layout-ncol: 2`. This makes 8 numbered figures in 4 rows.

### Subfigures and the Class File

Subcaptions need subfloats. The house rules forbid loading `subcaption`, `subfig` and `subfigure` because memoir includes its own subfloat commands (latex-house-style rules.md:190-195).

memoir provides `\subbottom` after `\newsubfloat{figure}` (and `{table}` for sub-tables). Neither `halconrep.cls` nor `localcommands.tex` declares these today (searched; no match).

TODO-VERIFY: that `\newsubfloat{figure}` and `\subbottom` work under `halconrep.cls`; a test build is needed. Adding `\newsubfloat` to `localcommands.tex` is a change to the latex-house-style skill, which needs your approval. The alternative is for nb2tex.py to write it into the root preamble.

### Label Suffixes

Quarto gives subfigures `fig-x-1`, `fig-x-2`, starting at 1, and the main figure keeps `fig-x`. nb2tex.py now gives the first figure `fig:x` and the second `fig:x-1` (README, "A list gives one value per figure"). Under Quarto rules, a single label with several captions (and no `fig-subcap`) has no defined suffix rule. The plan is to require a `fig-label` list there (nb2tex extension, see Deviations) and give a notice otherwise.

### `fig-width`

In Quarto, `fig-width` is in inches and sets the matplotlib figure size. For the Jupyter engine it is accepted only at document or project level, not per cell (execution-options page, Caution box).

The nb2tex.py `fig-width` (a fraction of `\textwidth`) must therefore be renamed. The closest Quarto option is the knitr `out-width` (e.g. `out-width: 80%`).

TODO-VERIFY: that Quarto lists `out-width` as a cell option. It is not on the Jupyter page; the pages read did not mention it.

If it is not a Quarto option, keep a clearly marked nb2tex extension name. The default width (0.7, or 0.86/n side by side) stays.

## Deviations from Quarto That Should Stay

These are documented as nb2tex extensions or house rules, not bugs:

| Item | Reason |
|---|---|
| `fig-pos`, `fig-env`, `cap-location` ignored | house style: figures `[tb]` with caption below, tables `[tbh]` with caption above |
| `lst-` accepted in `label`, `fig-label`/`tbl-label` lists | one cell can make a listing, figures and tables; Quarto has `lst-label` but no list form |
| `out-cap` (caption on text output) | no Quarto equivalent; useful for printed results |
| `tbl-fontsize`, `fig-angle` | no Quarto equivalent; candidates to drop if unused |
| `#|` lines accepted after a `#` comment line | Quarto expects options at the very top; accepting both orders keeps the `#`/`##`/`###` rule free to sit first. Recommend writing `#|` first in documentation, as Quarto does |
| labels written as `fig:`, `tab:`, `code:` in the `.tex` | house-style prefixes; `tbl-` maps to `tab:` and `lst-` to `code:` |

TODO-VERIFY: whether Quarto accepts `#|` lines after a `%%` cell magic. nb2tex.py accepts them there (nb2tex.py:372), and the pages read do not say.

## The `#`, `##`, `###` Rule with `#|` Lines

The rule survives unchanged, because the `#|` lines are removed before the first comment line is read (nb2tex.py:633-634, nb2tex.py:1305-1307). Two Quarto options overlap with it and need a defined order:

| Cell | Result |
|---|---|
| `echo: false` | listing hidden, as `###`, whatever the comment line says |
| `echo: true` (default) | the comment line decides: `#` sentence, `##` silent, `###` hidden |
| `include: false` | cell removed, outputs too, as the `remove-cell` tag |
| `output: false` | listing per the comment line, outputs removed |

A test cell for each row belongs in `tests/make_fixture.py`.

## Chapters

Quarto also makes each level-1 heading a chapter in book output, so the house rule and Quarto agree. Quarto adds two markdown heading forms that nb2tex.py should read rather than print:

- `# Title {#sec-name}`: a label (house `sec:name`, as now generated automatically).
- `{.unnumbered}`: an unnumbered chapter (`\chapter*`).

Effort S. Today these attributes would appear in the title text.

## Markdown Cells: the Other Half of Quarto

| Quarto form | Meaning | nb2tex.py now | Effort |
|---|---|---|---|
| `@fig-x`, `@tbl-x`, `@lst-x`, `@sec-x`, `@eq-x` | reference, "Figure 1" | not read; `\ref` in LaTeX is used | M |
| `: Caption {#tbl-x}` after a pipe table | table caption and label | not read; only `tableCaption` metadata | M |
| `![Caption](file.png){#fig-x width=50%}` | figure with label and width | caption from the alt text, no attributes | S |
| `$$ ... $$ {#eq-x}` | numbered equation | not read | S |

Without the table-caption form, a markdown table can be captioned only by metadata. "Quarto only" therefore requires at least that row.

LaTeX written in markdown (`\ref`, `\cite`, `\ac`) keeps passing through, so the `@` forms are optional for authors.

## Keep the Metadata, or Quarto Only

| | Keep both | Quarto only, with a migration script |
|---|---|---|
| Old notebooks | work unchanged | converted once by the script, then reviewed |
| Code | metadata translated into the new Quarto model; two caption meanings to keep apart | one path; metadata code removed (`get_meta` users, `legacy_zero`) |
| Documentation | two systems, and the differences between them | one system, pointing at the Quarto pages |
| Tests | both paths, and their mixing | one path, plus migration tests |
| Risk | mixed cells with different list meanings give surprising captions | migration of unusual metadata (string lists, `locator`, `format`) |

Today there are at least 54 notebooks under `K:\Work` and `K:\WorkN` with `figureCaption`, `tableCaption` or `listingCaption` metadata, excluding checkpoints (the search was time-limited, so there may be more). For example: `K:\Work\NVIPM\DemoVisIR\NVIPMDemoVisIR.ipynb` and `K:\Work\projects\classifyTmaps\analyseRio.ipynb`.

That number is why a migration script is better than dropping the metadata outright. The script would:

- write `#|` lines from the code-cell metadata;
- write `: Caption {#tbl-x}` lines under captioned markdown tables;
- report anything it cannot map (`locator`, `tableCaption.format`, `bibtexentry`);
- write a new notebook file, never the original.

Effort M (about 150 lines plus tests).

Recommendation: Quarto only in nb2tex.py, plus the migration script.

## test2LaTeX.ipynb and a New Example Notebook

The split you propose fits the recommendation:

- `test2LaTeX.ipynb` documents `ipnb2tex.py` and its metadata.

  It has two changes from this session that do not belong there under the split:
    - the chapter "Quarto-Style Cell Options for `nb2tex.py`";
    - the house-style preamble that replaced the work-package preamble and title cell.

  Both are uncommitted, so restoring the file with `git checkout test2LaTeX.ipynb` undoes them. Only you commit or restore in this repository.
- A new notebook, for example `quarto2LaTeX.ipynb`, documents nb2tex.py:
    - a house-style preamble;
    - one chapter per Quarto option group, each with a demo cell;
    - the `#`/`##`/`###` rule;
    - the markdown forms;
    - the deviations table.

  This chapter can reuse the text and demo cells written this session, after the changes above.

## Conversion Behaviour Otherwise

Apart from captions and labels, the converter stays as it is. These differences from `ipnb2tex.py` were made on purpose and are in the README "Changed" list:

- CommonMark parsing;
- `\href` instead of invented `@MISC` entries;
- `bibtexentry` reported, not written;
- `tableCaption.format` replaced by house widths;
- no default preamble;
- figures always `[tb]`.

None of these depends on the Quarto decision. Known open points unrelated to Quarto:

- Raw LaTeX tables and macro definitions pass through with a TODO, not converted.
- The title-case rule changed `nb2tex.py` to `Nb2tex.py` in a heading. It is avoided by writing the name as code.

## Proposed Order of Work

1. Decide the open questions below.
1. Internal model: one option dictionary per cell in Quarto names. It replaces `CELL_OPTIONS` and `get_meta` (M to L; touches the figure, table, listing and output code).
1. Cell options in the tables above, with tests per option (M).
1. Subfigures and sub-tables (`fig-subcap`, `tbl-subcap`, `layout`) after the `\newsubfloat` test build (M).
1. Markdown forms: table captions first, then `@` references, heading attributes, image attributes, equation labels (M).
1. Migration script, run on `test2LaTeX.ipynb` and two or three of the 54 notebooks to check it (M).
1. Rework `detectNVIPM.ipynb` cell 11 to the chosen compliant form.
1. New example notebook and README.

Rough size: 700 to 1000 changed lines in nb2tex.py and the tests, plus the migration script. This is an estimate from the option tables, not a measurement.

## Decisions Needed

1. **Quarto only plus migration script, or keep both?** Recommended: Quarto only.
1. **Cell 11 of `detectNVIPM.ipynb`:** 4 cells with subfigures, or one cell with 8 figures?
1. **Subfloats:** may `\newsubfloat{figure}` and `\newsubfloat{table}` go into `localcommands.tex` (a skill change), or should nb2tex.py add them to the root preamble?
1. **The display width:** `out-width` (if Quarto lists it) or an nb2tex name?
1. **`fig-angle` and `tbl-fontsize`:** keep as extensions, or drop?
1. **test2LaTeX.ipynb:** restore it with `git checkout`, so it documents only `ipnb2tex.py`?
