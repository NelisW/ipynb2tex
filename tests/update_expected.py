"""Regenerate tests/expected/ the same way test_expected_output exports the fixture.

Run after an intended change to nb2tex.py, then review the diff (git diff tests/expected).
"""
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import nb2tex  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    for name in ('fixture.ipynb', 'fixture-figure.png'):
        shutil.copy(os.path.join(HERE, name), tmp)
    conv = nb2tex.Converter(os.path.join(tmp, 'fixture.ipynb'), None, 'tex', 'pic')
    conv.convert()
    conv.write()
    expected = os.path.join(HERE, 'expected')
    os.makedirs(expected, exist_ok=True)
    for name in os.listdir(expected):
        os.remove(os.path.join(expected, name))
    for name in os.listdir(os.path.join(tmp, 'tex')):
        shutil.copy(os.path.join(tmp, 'tex', name), expected)
    print('updated', sorted(os.listdir(expected)))
