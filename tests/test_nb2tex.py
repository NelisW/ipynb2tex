"""Tests for nb2tex.py. Run from the repo root: python -m pytest tests

test_expected_output compares the export of tests/fixture.ipynb with the reviewed files in
tests/expected/. After an intended change, run python tests/update_expected.py and review
the diff.
"""
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import nb2tex  # noqa: E402

# house-style template folder (report.tex, tex/, pic/) for the build test
TEMPLATE = os.environ.get('NB2TEX_TEMPLATE') or \
    os.path.expanduser('~/.claude/skills/latex-house-style/assets')


@pytest.fixture
def exported(tmp_path):
    for name in ('fixture.ipynb', 'fixture-figure.png'):
        shutil.copy(os.path.join(HERE, name), tmp_path)
    conv = nb2tex.Converter(str(tmp_path / 'fixture.ipynb'), None, 'tex', 'pic')
    conv.convert()
    conv.write()
    return tmp_path


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def test_expected_output(exported):
    expected = sorted(os.listdir(os.path.join(HERE, 'expected')))
    assert sorted(os.listdir(exported / 'tex')) == expected
    for name in expected:
        assert read(exported / 'tex' / name) == read(os.path.join(HERE, 'expected', name)), name


def test_known_defects_of_ipnb2tex_are_gone(exported):
    text = read(exported / 'tex' / 'c03.tex')
    assert r'{\bfseries After a change to \lstinline{environment.yml}:}' in text   # code in bold kept
    assert r'\lstinline{-std=c++17}' in text                     # no clash with a + delimiter
    assert r'\lstinline{__init__.py}' in text                    # no \_ inside verbatim
    assert '\\begin{itemize}\n\\item \\emph{Windows:}' in text   # 2-space nested list kept
    assert r'\textless{}name\textgreater{}' in text
    assert r'\cite{Smith2020}' in text and r'Figure~\ref{fig:Plotted}' in text
    assert r'\Verb{a_b}' in text                                 # \Verb in a table cell

def test_first_comment_line_convention(exported):
    text = read(exported / 'tex' / 'c03.tex')
    code = read(exported / 'tex' / 'c05.tex')
    assert 'See Listing~\\ref{code:Cell9} for the code quiet cell.' in text    # '# purpose'
    assert 'See Listing~\\ref{code:Cell11} for the code.' in text              # no comment line
    assert 'code:Cell3}' not in text and 'setup cell' in code                # '##': listed, no sentence
    assert 'hidden cell' not in code                                         # '###': not listed
    # '#|' lines after the comment line and after a %% magic; lst: labels become code:
    assert 'See Listing~\\ref{code:Ordered} for the code to show the option order.' in text
    assert 'caption={Options after the comment line},label=code:Ordered]\n%%time\n# to show' in code
    assert 'Listing~\\ref{code:Ordered}' in read(exported / 'tex' / 'c04.tex')


def test_cell_options(tmp_path):
    for name in ('fixture.ipynb', 'fixture-figure.png'):
        shutil.copy(os.path.join(HERE, name), tmp_path)
    conv = nb2tex.Converter(str(tmp_path / 'fixture.ipynb'), None, 'tex', 'pic')
    conv.convert()
    conv.write()
    text = read(tmp_path / 'tex' / 'c03.tex')
    code = read(tmp_path / 'tex' / 'c05.tex')
    assert '\\begin{figure}[t]' not in text and '\\begin{figure}[tb]' in text   # house style
    assert any('placement ignored' in n for n in conv.notices)
    assert 'width=0.4\\textwidth' in text                        # #| fig-width
    assert ('\\includegraphics[width=0.43\\textwidth]{pic/fixture_7_0}\n'
            '\\includegraphics[width=0.43\\textwidth]{pic/fixture_7_1}\n'
            '\\caption{Side by side\\label{fig:Side}}') in text     # layout-ncol: 2
    assert '\\caption{Left plot\\label{fig:Pair}}' in text       # #| wins over metadata caption
    assert '\\caption{Right plot\\label{fig:Pair-1}}' in text    # list caption, label per figure
    assert '#|' not in code and 'caption={Two plots from one cell}' in code
    assert any('tex/extra.tex' in n for n in conv.notices)       # written .tex never included


def test_table_widths_sum(exported):
    import re
    for name in os.listdir(exported / 'tex'):
        for spec in re.findall(r'\\begin\{(?:tabular|longtable)\}\{([^\n]*)\}\n', read(
                exported / 'tex' / name)):
            widths = [float(w) for w in re.findall(r'\{([0-9.]+)\\textwidth\}', spec)]
            assert abs(sum(widths) - nb2tex.WIDTH_SUM) < 1e-9, spec


def test_refuses_to_overwrite_foreign_file(tmp_path):
    for name in ('fixture.ipynb', 'fixture-figure.png'):
        shutil.copy(os.path.join(HERE, name), tmp_path)
    (tmp_path / 'tex').mkdir()
    (tmp_path / 'tex' / 'c03.tex').write_text('hand written\n', encoding='utf-8')
    conv = nb2tex.Converter(str(tmp_path / 'fixture.ipynb'), None, 'tex', 'pic')
    conv.convert()
    with pytest.raises(SystemExit):
        conv.write()


@pytest.mark.skipif(not shutil.which('pdflatex') or not os.path.isfile(os.path.join(TEMPLATE, 'report.tex')),
                    reason='needs pdflatex and the house-style template (set NB2TEX_TEMPLATE)')
def test_root_and_pdflatex_build(tmp_path):
    for name in ('fixture.ipynb', 'fixture-figure.png'):
        shutil.copy(os.path.join(HERE, name), tmp_path)
    rc = nb2tex.main([str(tmp_path / 'fixture.ipynb'), '--root', '--template', TEMPLATE, '--build'])
    assert rc == 0
    root = read(tmp_path / 'fixture.tex')
    lines = root.split('\n')
    assert lines[0] == nb2tex.MODE_LINE and lines[1] == '' and lines[2].startswith('% REQUIRES:')
    assert '\\include{tex/c01}' in root and '\\chapter{Introduction}' not in root
    assert '\\include{tex/c02} %\n' in root and '\\include{tex/c03}\n' in root
    assert '\\prepareAppendix{}\n\\include{tex/c04}\n\\include{tex/c05}' in root
    intro = read(tmp_path / 'tex' / 'c01.tex')                  # Chapter 1 with Document structure
    assert '\\chapter{Overview}\n\\label{chap:overview}' in intro
    assert 'before the first chapter' in intro
    assert 'Chapter~\\ref{sec:FixtureChapterExporter}' in intro
    with open(tmp_path / 'fixture.log', encoding='latin-1') as f:
        log = f.read()
    assert '\n! ' not in log                                     # no LaTeX errors
    assert 'LaTeX Warning: Reference' not in log                 # every \ref resolves
    # a second run never overwrites the root the author now owns
    (tmp_path / 'fixture.tex').write_text(root + '% edited\n', encoding='utf-8')
    nb2tex.main([str(tmp_path / 'fixture.ipynb'), '--root', '--template', TEMPLATE])
    assert read(tmp_path / 'fixture.tex').endswith('% edited\n')


def test_root_include_lines_kept_in_step(tmp_path):
    """An existing root gets the include lines of this run, in order, with no template."""
    for name in ('fixture.ipynb', 'fixture-figure.png'):
        shutil.copy(os.path.join(HERE, name), tmp_path)
    (tmp_path / 'tex').mkdir()
    mark = nb2tex.GEN_MARK.format('fixture.ipynb')
    (tmp_path / 'tex' / 'c09.tex').write_text(f'%\n\n{mark}\n', encoding='utf-8')   # stale
    root = tmp_path / 'fixture.tex'
    root.write_text('\n'.join([
        '\\begin{document}', '\\include{tex/c00} %', '\\prepareBodyLayout{}',
        '%  chapter 1 is reserved for use in this file', '\\chapter{Introduction}', '',
        '\\section{Document structure}', 'Old text.', '%  chapter 2 is reserved for tex/c02, don\'t use',
        '\\include{tex/c02} %', '', '\\include{tex/c03}', '\\include{tex/mine}', '',
        '\\prepareAppendix{}', '\\include{tex/c09}', '', '\\end{document}', '']), encoding='utf-8')
    assert nb2tex.main([str(tmp_path / 'fixture.ipynb')]) == 0
    text = read(root)
    assert 'Introduction' not in text and 'Old text.' not in text
    assert ('\\prepareBodyLayout{}\n%  chapter 1 is reserved for use in this file\n\\include{tex/c01}\n'
            '%  chapter 2 is reserved for tex/c02, don\'t use\n\\include{tex/c02} %') in text
    assert '\\include{tex/c02} %\n\n\\include{tex/c03}\n\\include{tex/mine}' in text
    assert '\\prepareAppendix{}\n\\include{tex/c04}\n\\include{tex/c05}\n' in text
    assert '\\include{tex/c09}' not in text
    # a second run changes nothing
    nb2tex.main([str(tmp_path / 'fixture.ipynb')])
    assert read(root) == text


def test_fences_and_output_text_are_tiny(exported):
    """Code listings, fenced markdown blocks and the text of cell outputs are set in \\tiny."""
    text = read(exported / 'tex' / 'c03.tex')
    code = read(exported / 'tex' / 'c05.tex')
    assert '\\begin{lstlisting}[basicstyle=\\ttfamily\\tiny' in text
    assert '\\begin{lstlisting}[style=outcellstyle,basicstyle=\\ttfamily\\tiny]' in text
    assert '\\begin{lstlisting}[style=incellstyle,basicstyle=\\ttfamily\\tiny,caption=' in code


def test_markdown_cell_options(tmp_path):
    """'#|' lines at the top of a markdown cell caption and label its tables, one list
    entry per table; a sentence that already refers to the table gets no second ref."""
    import nbformat
    source = ('#| tbl-cap: ["First table", "Second table"]\n'
              '#| tbl-label: [tbl-first, tab:second]\n\n'
              '# 1.1 Tables\n\n'
              'Sizes are in Table~\\ref{tab:first}:\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n'
              'More sizes:\n\n| c | d |\n|---|---|\n| 3 | 4 |\n')
    nb = nbformat.v4.new_notebook(cells=[nbformat.v4.new_markdown_cell(source)])
    nbformat.write(nb, str(tmp_path / 'md.ipynb'))
    conv = nb2tex.Converter(str(tmp_path / 'md.ipynb'), None, 'tex', 'pic')
    conv.convert()
    conv.write()
    text = ''.join(read(p) for p in sorted((tmp_path / 'tex').glob('c*.tex')))
    assert '#|' not in text and 'tbl-cap' not in text
    assert '\\caption{First table\\label{tab:first}}' in text
    assert '\\caption{Second table\\label{tab:second}}' in text
    assert 'Sizes are in Table~\\ref{tab:first}:' in text            # no second reference
    assert 'More sizes (Table~\\ref{tab:second}):' in text            # reference added
    assert 'no caption in the source' not in text
