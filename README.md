ipynb2tex
=========

## nb2tex.py: house-style exporter (branch `house-style`)

`nb2tex.py` converts a Jupyter notebook to a LaTeX report in the house style (memoir-based `halconrep.cls` or `cleanrep.cls`, with `localcommands.tex`). It is the successor of `ipnb2tex.py`. It is an ordinary Python script: it needs no AI agent, no internet access and no other tool than Python and, to build the PDF, MiKTeX or TeX Live.

### What it does

1. **Runs the notebook** (optional, `--execute`), so that every figure and table exists.
2. **Writes the chapter files.** The text before the first `#` heading becomes Chapter 1, `tex/c01.tex`, which ends with the Document structure section. Then one file per top-level `#` heading: `tex/c03.tex`, `tex/c04.tex`, and so on (`tex/c02.tex` is Referenced Documents, from the template). The code listings go to a last appendix chapter. These files are overwritten on every run: change the notebook, never the chapter files.
3. **Writes the output images** to `pic/`.
4. **Writes the root document** (optional, `--root`), once. The root comes from the house-style template's `report.tex`, filled in from the notebook's preamble cell. After that, the root is yours: `nb2tex.py` never rewrites it. On every run, it only keeps the root's `\include{tex/cNN}` lines in step with the chapter files it writes: it adds new ones, removes those of chapters that are gone, and puts them in order. If the root still has a Chapter 1 of its own, that is removed, because `tex/c01.tex` replaces it.
5. **Builds the PDF** (optional, `--build`): pdflatex, biber, pdflatex, pdflatex.

Anything it cannot convert, or had to guess, gets a `% TODO:` comment in the output, and the run ends with a list of notes. Nothing is dropped silently.

### Installation

1. Install Python 3 (tested with Python 3.13).
2. In this folder, install the script and its packages:

   ```
   pip install .
   ```

   This gives the command `nb2tex`. Without installing, run `python nb2tex.py` from this folder after `pip install -r requirements.txt`.
3. To build PDFs: MiKTeX or TeX Live, with `pdflatex` and `biber` on the `PATH`.
4. For SVG figures: Inkscape (`C:\Program Files\Inkscape\bin\inkscape.com` or on the `PATH`).
5. For `--root`: the house-style template folder. It holds `report.tex`, `tex/` (the class files, `localcommands.tex`, `c00.tex`, `c02.tex`) and `pic/` (the logos). Give it with `--template DIR`, or set it once in the environment variable `NB2TEX_TEMPLATE`.

### Usage

```
nb2tex NOTEBOOK [options]
```

| Option | Default | What it does |
|---|---|---|
| `--rootdir DIR` | the notebook folder | Folder of the root document. All paths in the output are relative to it. |
| `--outdir DIR` | `tex` | Folder of the chapter files, relative to the root folder. |
| `--picdir DIR` | `pic` | Folder of the output images, relative to the root folder. |
| `--code appendix\|inline\|none` | `appendix` | Code listings in a last appendix chapter, in place, or not at all. |
| `--first-chapter N` | 3 | Number of the first chapter file. Chapters 0 to 2 are front matter. |
| `--force` | off | Overwrite chapter files that `nb2tex.py` did not write. |
| `--execute` | off | Run all cells first, in the notebook folder. The `.ipynb` file is not changed. |
| `--kernel NAME` | the notebook's kernel | Kernel for `--execute`. |
| `--timeout S` | 1800 | Seconds a cell may run, for `--execute`. |
| `--root` | off | Write the root document `ROOTDIR/NOTEBOOK.tex`, if it does not exist yet. Needs the template folder only then. |
| `--template DIR` | `NB2TEX_TEMPLATE` | The house-style template folder, for `--root`. |
| `--build` | off | Build the PDF from the root document. |

A first run, from a notebook to a PDF:

```
nb2tex detectNVIPM.ipynb --execute --root --build
```

Later runs, after changes to the notebook:

```
nb2tex detectNVIPM.ipynb --execute --build
```

### Preparing a notebook

**Preamble.** Put the document settings in raw cells at the very top of the notebook (cell type Raw, format LaTeX):

```
\documentclass{tex/halconrep}
\input{tex/localcommands.tex}
\DocSubject{\acs{NVIPM} probability lookup}
\DocAuthorOneName{C J Willers}
\addbibresource{../../TechnicalDocs/references/allreferences.bib}
```

`--root` uses these lines: the `\documentclass` line, every `\Doc...` field, and the `\addbibresource` lines (paths relative to the notebook). It also finds `abbrev.tex` and `definitions.tex` next to the first `.bib` file. Other lines are copied into the root before `\begin{document}`, with a note. The preamble ends at a `\begin{document}` line, if there is one. Raw cells after it are front matter, which the house-style root already has: they are not exported.

**Headings.** Each `#` heading starts a chapter, each `##` a section, and so on. Do not number headings: LaTeX numbers them. A `#` heading starting with "Appendix" becomes an appendix. Text before the first `#` heading goes to Chapter 1, `\chapter{Overview}` with the label `chap:overview`.

**Text.** Write Markdown as Jupyter shows it. LaTeX written in a markdown cell passes through unchanged: `\ref{}`, `\cite{}`, `\ac{}`, `\begin{...}` blocks, `\clearpage`. Refer to figures and tables as `Figure~\ref{fig:Name}` and `Table~\ref{tab:Name}`.

**Figures, tables and listings: `#|` cell options.** Put these lines at the top of a code cell. They are comments, so Python ignores them; `nb2tex.py` reads them and removes them from the listing. The form comes from Quarto (https://quarto.org).

```python
#| label: fig-IsoRangeSize
#| fig-cap: ['Iso-probability range against object size', 'Fitted power-law exponent $b$']
#| fig-label: [fig:IsoRangeSize, fig:SizeExponent]
#| fig-width: [0.85, 0.95]
## plot: iso-probability range against size
```

| Option | Value | Default |
|---|---|---|
| `label` | `fig-Name`, `tbl-Name` or `lst-Name` (or with `:`) | from the cell number, such as `fig:Cell45` |
| `fig-label`, `tbl-label`, `lst-label` | a label, or a list of labels | as for `label` |
| `fig-cap` | the figure caption, or a list | `Output of code cell N`, with a TODO |
| `fig-width` | fraction of the text width, or a list | 0.7; with `layout-ncol: n`, 0.86/n |
| `fig-angle` | rotation in degrees | 0 |
| `layout-ncol` | number of images side by side in one figure | 1 |
| `fig-pos` | read, but not used: figures are placed `[tb]` | `[tb]` |
| `tbl-cap` | the table caption, or a list | from the header row, with a TODO |
| `tbl-fontsize` | `small`, `footnotesize` or `scriptsize` | `small` |
| `lst-cap` | the code listing caption | the first comment line, else `Code cell N` |
| `out-cap` | the caption of the text-output listing | none |

- Captions are LaTeX. Put a caption in single quotes if it holds a colon, a `#` or a backslash.
- A list gives one value per figure, in output order. A single label gives the later figures the label with `-1`, `-2`, ... appended.
- Labels come out with the house-style prefixes: `fig:`, `tab:` (for `tbl-`) and `code:` (for `lst-`).
- `fig-width` is a fraction of the text width; in Quarto it is in inches.
- Unknown options, labels without a known prefix, and lines that are not valid YAML are reported, and ignored.

The cell metadata of `ipnb2tex.py` still works: `figureCaption`, `tableCaption` and `listingCaption`, with the fields `caption`, `label`, `width`, `angle`, `fontsize` and `outputCaption`. Where a cell has both, the `#|` value wins for that setting, and the metadata gives the rest. A markdown cell can also have `#|` lines, for its tables (`tbl-cap`, `tbl-label`, `tbl-fontsize`). They must be the first lines of the cell, and `nb2tex.py` removes them from the text. With more than one table in the cell, give a list with one entry per table, in order. This is not Quarto: Quarto reads `#|` only in code cells.

If the text just before a table ends with `:`, `nb2tex.py` adds `(Table~\ref{...})` to it, unless the text already refers to that table.

**The first comment line** of a code cell (the second line after a `%%` cell magic; `#|` lines do not count) decides what happens to the listing:

| First comment line | Code listing | Text at the cell's place |
|---|---|---|
| `# purpose` | in the appendix, captioned `Purpose` | "See Listing N for the code purpose." |
| `## ...` | in the appendix | none |
| `### ...` | not shown | none |
| no comment line | in the appendix, captioned `Code cell N` | "See Listing N for the code." |

The outputs are exported in all four cases. With `--code inline` the listings stay in place and no sentence is added. The cell tags `remove-cell`, `remove-input`/`hide-input` and `remove-output`/`hide-output` work as in Jupyter Book.

**Tables.** Markdown tables, HTML tables and pandas DataFrames (show the DataFrame itself) become house-style tables: caption above, shaded header, column widths that fill the text width. LaTeX that a cell prints itself, such as `df.to_latex()`, passes through unchanged, with a TODO.

**Files a cell writes.** A cell that writes a `.tex` file which no `\input` in the notebook includes is reported: that content would be missing from the report. Prefer `#|` captions on the cell's own figures.

### House-style rules the output follows

Chapter files start with the mode line and hold no preamble. Figures are `[tb]` floats with the caption below the image; tables are `[tbh]` floats with the caption above, `\tmh` headers, `L`/`C` columns summing to 0.87 of the text width, and `longtable` above 25 rows. Code listings, fenced blocks in markdown cells and the text of cell outputs are listings in `\tiny`. Inline code is `\lstinline` in text, `\Verb` in table cells and `\texttt` in headings and captions; `\verb` written in a markdown cell becomes `\lstinline`. Labels use the prefixes `sec:`, `fig:`, `tab:`, `eq:` and `code:`. A floated table gets a reference in the sentence before it, if that sentence ends with a colon. LaTeX that the author wrote (raw cells, LaTeX blocks in markdown) passes through unchanged; where it defines macros, loads packages or holds a table without house-style columns, a TODO says so.

What the script cannot do: write good captions, summaries or prose. The Document structure section at the end of `tex/c01.tex` is filled from the chapter titles, with a TODO, unless the text before the first `#` heading ends with its own `## Document structure` section; spelling is not changed.

### Tests

```
python -m pytest tests
```

The build test needs `pdflatex` and the template folder (`NB2TEX_TEMPLATE`); without them it is skipped. After an intended change to the output, run `python tests/update_expected.py` and review the differences.

## ipnb2tex.py (original)

Yet another IPython notebook to LaTeX converter - this one exports clean code in the user-required style, or can easily be absorbed in other reports.

The LaTeX converters supplied with IPython 2 used Pygments to colour the Python code, as well as several other features which do not fit my requirement. 

## Features
  
-  Reads and converts IPython 2.x and 3.x files (nbformats 3 and 4).
-  Code is formatted as a LaTeX `lstlistings` environment, which looks neater to my eye.  
-  Pictures,  graphs and tables can be formatted as LaTeX floats, or in line with the text.  
-  Floating figures and tables can have LaTeX captions.  
-  Raw NBConvert cells are passed through to LaTeX with no change. 
-  References and hyperlinks are treated as first-class LaTeX references.  
-  HTML tables are reformatted as LaTeX tables.  
-  The header template interface allows the user to add his own style file.
-  Supports Pandas `to_latex()` dataframe exports as inline or floating tables
-  Supports `IPython.core.display.Latex object` in the output cell.

## Known deficiencies

1. Some complex cell-merged HTML tables may not render correctly in LaTeX (let me know if you have such a table).     
1. The following HTML elements are not currently processed, these elements are simply ignored: `div`,  `img`. 
1. The `iframe` HTML element is tested for embedded PDF files which are then included as an image.
1. <font color="red">Coloured text in HTML</font> is not exported as coloured text in LaTeX.
1. Many reserved LaTeX symbols such as hash, caret, underscore and dollar are 'legal' in normal markdown.  When rendering to LaTeX these symbols cause errors unless escaped with backslash.  In many cases these symbols are escaped, but not always because of context.  If the symbols are escaped, they render incorrectly in normal Markdown. Therefore, choose your target renderer and enter the symbols accordingly, accepting problems in the alternative renderer.
3. IPython notebook names must not have spaces in the filename.
4. This notebook is not kept current with the latest Jupyter developments.

## Instructions

The instructions on how to set up the notebook is given in the example notebook `test2LaTeX.ipynb`, please study it carefully. Someday when I have more time, I will write better instructions :-).

The most important (and most difficult) is to use the cell meta data to control LaTeX output such as:

- captions for figures, tables and listings.
- LaTeX citations and references.

See the example notebook for more information.

