"""Write tests/fixture.ipynb and tests/fixture-figure.png: one case per known exporter problem.

Run it again only when the fixture must change, then review and update tests/expected/.
"""
import base64
import os
import struct
import zlib

import nbformat
from nbformat.v4 import (new_code_cell, new_markdown_cell, new_notebook, new_output,
                         new_raw_cell)

HERE = os.path.dirname(os.path.abspath(__file__))


def tiny_png():
    """A 2 x 2 grey PNG."""
    def chunk(kind, data):
        return (struct.pack('>I', len(data)) + kind + data +
                struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff))
    raw = b''.join(b'\x00' + b'\x80\x80' for _ in range(2))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 2, 2, 8, 0, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b''))


PNG = tiny_png()

cells = [
    new_raw_cell('% -*- TeX -*- -*- UK -*- -*- Soft -*-\n\n\\documentclass{tex/halconrep}'),
    new_markdown_cell(
        'This text comes before the first chapter: it goes to Chapter 1.\n\n'
        '# 1.2 Fixture chapter for the exporter\n\n'
        'Bold with code: **After a change to `environment.yml`:** run it. '
        'Flags `-std=c++17` and `/permissive-`, a file `__init__.py`, a format `%e`, '
        'a brace `{task}-{object}.lut` and a path `K:\\WorkN\\pyradi`.\n\n'
        'Specials _in_ text: 100% & #1 ^ ~ <name> and "quoted" words, a path C:\\temp\\x, '
        'maths $x_1 < 2$, LaTeX kept: \\cite{Smith2020}, see Figure~\\ref{fig:Plotted}, '
        '\\LaTeX{} and \\verb+a_b+.\n\n'
        'A list with a 2-space nested list:\n\n'
        '- **A C++17 compiler.**\n'
        '  - *Windows:* Visual Studio.\n'
        '  - *Linux:* GCC.\n'
        '- CMake.\n\n'
        '3. third\n'
        '4. fourth\n'),
    new_markdown_cell(
        '## Tables and maths\n\n'
        'The sizes:\n\n'
        '| Object | Size (m) | Note |\n'
        '|---|---:|---|\n'
        '| Tank | 2.3 | uses `a_b` in a cell |\n'
        '| Vessel | 24.5 | long text that needs the wider column to wrap nicely |\n\n'
        '$$P = \\text{f}(x)$$\n\n'
        '$$E = mc^2 \\label{eq:energy}$$\n\n'
        '```latex\n\\clearpage\n```\n\n'
        '```python\nprint("hi")  # µ\n```\n\n'
        'Links: [a site](https://example.com/a%20b#frag), https://example.com bare, '
        '[back to the start](#Fixture-chapter-for-the-exporter), x<sup>2</sup>.\n\n'
        '<table><tr><th>H1</th><th>H2</th></tr><tr><td>a</td><td>b</td></tr></table>\n\n'
        '![A figure from a file](fixture-figure.png)\n'),
    new_code_cell('## setup cell\nimport math\nprint("ready")', outputs=[
        new_output('stream', name='stdout', text='ready\n'),
        new_output('display_data', data={'image/png': base64.b64encode(PNG).decode(),
                                         'text/plain': '<Figure size 640x480 with 1 Axes>'}),
    ], metadata={'figureCaption': {'caption': 'A plotted output', 'label': 'fig:Plotted'}}),
    new_code_cell('#| label: fig-Pair\n#| fig-cap: ["Left plot", "Right plot"]\n#| fig-width: 0.4\n'
                  '#| lst-cap: Two plots from one cell\n## plot two figures\nplot()', outputs=[
        new_output('display_data', data={'image/png': base64.b64encode(PNG).decode()}),
        new_output('display_data', data={'image/png': base64.b64encode(PNG).decode()}),
    ], metadata={'figureCaption': {'caption': 'Overridden by the #| caption', 'locator': 't'}}),
    new_code_cell("## write a LaTeX file\nwith open('tex/extra.tex', 'w') as f:\n    f.write('x')"),
    new_code_cell('%%time\n# to show the option order\n#| lst-cap: Options after the comment line\nx = 3',
                  metadata={'listingCaption': {'label': 'lst:Ordered'}}),
    new_code_cell('#| layout-ncol: 2\n#| fig-cap: Side by side\n#| label: fig-Side\n## two panels\npanels()',
                  outputs=[new_output('display_data', data={'image/png': base64.b64encode(PNG).decode()}),
                           new_output('display_data', data={'image/png': base64.b64encode(PNG).decode()})]),
    new_code_cell('### hidden cell\nx = 1', outputs=[
        new_output('execute_result', data={'text/plain': '1'}, execution_count=2)]),
    new_code_cell('# quiet cell\ny = 2', outputs=[
        new_output('stream', name='stdout', text='not shown\n')],
        metadata={'tags': ['remove-output']}),
    new_markdown_cell('This cell is removed.', metadata={'tags': ['remove-cell']}),
    new_code_cell('df', outputs=[
        new_output('execute_result', execution_count=4, data={
            'text/html': '<div><style scoped>.x{}</style><table border="1" class="dataframe">'
                         '<thead><tr><th></th><th>a</th></tr></thead>'
                         '<tbody><tr><th>0</th><td>1.5</td></tr></tbody></table></div>',
            'text/plain': '   a\n0  1.5'})]),
    new_code_cell('1/0', outputs=[
        new_output('error', ename='ZeroDivisionError', evalue='division by zero',
                   traceback=['\x1b[0;31mZeroDivisionError\x1b[0m: division by zero'])]),
    new_markdown_cell('# Appendix A: Extra material\n\nThe end, with an old listing label: '
                      'Listing~\\ref{lst:Ordered}.'),
]

nb = new_notebook(cells=cells, metadata={'kernelspec': {'name': 'python3',
                                                        'display_name': 'Python 3',
                                                        'language': 'python'}})
nbformat.write(nb, os.path.join(HERE, 'fixture.ipynb'))
with open(os.path.join(HERE, 'fixture-figure.png'), 'wb') as f:
    f.write(PNG)
