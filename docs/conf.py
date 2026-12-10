# Sphinx configuration for the piktime docs.
# Build:  .venv/bin/sphinx-build docs docs/_build/html

import piktime

project = "piktime"
author = "PikTime Systems"
copyright = "2026, PikTime Systems"
release = piktime.__version__

extensions = [
    "sphinx.ext.autodoc",   # pull docstrings from the code
]

autodoc_member_order = "bysource"   # methods in the order they appear in tia.py

html_theme = "sphinx_rtd_theme"
