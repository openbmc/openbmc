# Configuration file for the Sphinx documentation builder.
#
# SPDX-License-Identifier: CC-BY-SA-2.0-UK
#
# This file only contains a selection of the most common options. For a full
# list see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import datetime
import importlib.util
import os
import re
import subprocess
import sys

from pathlib import Path
from sphinx.builders.epub3 import Epub3Builder
from sphinx.search import SearchEnglish
from sphinx.search import languages

try:
    import yaml
except ImportError:
    sys.stderr.write("The Yocto Project Sphinx documentation requires PyYAML.\
    \nPlease make sure to install pyyaml Python package.\n")
    sys.exit(1)

# -- Project information -----------------------------------------------------

project = 'The Yocto Project \xae'
copyright = '2010-%s, The Linux Foundation, CC-BY-SA-2.0-UK license' % datetime.datetime.now().year
author = 'The Linux Foundation'

# -- Path setup --------------------------------------------------------------

# If extensions (or modules to document with autodoc) are in another directory,
# add these directories to sys.path here. If the directory is relative to the
# documentation root, use os.path.abspath to make it absolute, like shown here.

sys.path.insert(0, os.path.abspath('sphinx'))

# We require openembedded-core's library to auto-document utilities and such,
# which itself requires bitbake's library. We assume their default location is
# next to the yocto-docs repository, but can be overridden with environment
# variables.
yocto_docs_parent_dir = Path(__file__).resolve().parent.parent.parent
bitbake_dir = os.getenv("BITBAKE_REPO_PATH", str(yocto_docs_parent_dir / 'bitbake'))
oecore_dir = os.getenv("OECORE_REPO_PATH", str(yocto_docs_parent_dir / 'openembedded-core'))
sys.path.insert(0, os.path.join(bitbake_dir, 'lib'))
sys.path.insert(0, os.path.join(oecore_dir, 'meta/lib'))

# Check that we can import the oe module. If we can, show some information about
# the repositories (useful for debugging in case of version mismatch).
if not importlib.util.find_spec('oe'):
    print("NOTE: bitbake and/or openembedded-core not found next to yocto-docs, "
          "auto-documenting oe.* functions will not work")
    if os.getenv('AUTOBUILDER_BUILD', '0') == '1':
        sys.exit(1)
else:
    bitbake_rev = subprocess.check_output(["git", "-C", bitbake_dir, "describe"], encoding="utf-8").strip()
    oecore_rev = subprocess.check_output(["git", "-C", oecore_dir, "describe"], encoding="utf-8").strip()
    print("Found bb and oe modules:\n"
          f"{bitbake_dir} ({bitbake_rev})\n"
          f"{oecore_dir} ({oecore_rev})")

# -- General configuration ---------------------------------------------------

# Prevent building with an outdated version of sphinx
needs_sphinx = "4.0"

# Add any Sphinx extension module names here, as strings. They can be
# extensions coming with Sphinx (named 'sphinx.ext.*') or your custom
# ones.
extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.autosectionlabel',
    'sphinx.ext.extlinks',
    'sphinx.ext.intersphinx',
    'sphinx_copybutton',
    'sphinxcontrib.rsvgconverter',
    'yocto-vars',
    'wks-lexer',
    'pydevshell-lexer'
]

# current_version = "dev"
# bitbake_version = "" # Leave empty for development branch
# Obtain versions from poky.yaml instead
with open("poky.yaml") as data:
    buff = data.read()
    subst_vars = yaml.safe_load(buff)
    if "DOCCONF_VERSION" not in subst_vars:
        sys.stderr.write("Please set DOCCONF_VERSION in poky.yaml")
        sys.exit(1)
    current_version = subst_vars["DOCCONF_VERSION"]
    if "BITBAKE_SERIES" not in subst_vars:
        sys.stderr.write("Please set BITBAKE_SERIES in poky.yaml")
        sys.exit(1)
    bitbake_version = subst_vars["BITBAKE_SERIES"]

# String used in sidebar
version = 'Version: ' + current_version
if current_version == 'dev':
    version = 'Version: Current Development'
# Version seen in documentation_options.js and hence in js switchers code
release = current_version

# Add any paths that contain templates here, relative to this directory.
templates_path = ['_templates']

# List of patterns, relative to source directory, that match files and
# directories to ignore when looking for source files.
# This pattern also affects html_static_path and html_extra_path.
# Code blocks are BitBake unless they say otherwise.
highlight_language = 'bitbake'

exclude_patterns = ['_build', 'Thumbs.db', '.DS_Store', 'boilerplate.rst']

# master document name. The default changed from contents to index. so better
# set it ourselves.
master_doc = 'index'

# create substitution for project configuration variables
rst_prolog = """
.. |project_name| replace:: %s
.. |copyright| replace:: %s
.. |author| replace:: %s
""" % (project, copyright, author)

# To be able to use :manpage:`<something>` in the docs.
manpages_url = 'https://manpages.debian.org/{path}'

# Suppress "WARNING: unknown mimetype for ..."
suppress_warnings = ['epub.unknown_project_files']

# Unless, we're building the docs with the Autobuilder, suppress warnings from
# the autodoc module, as it assumes openembedded-core and bitbake are cloned
# in yocto-docs.
if not os.getenv('AUTOBUILDER_BUILD', '0') == '1':
    suppress_warnings.append('autodoc.import_object')

# We need XeTeX to process special unicode character, sometimes the contributor
# list from the release note contains those.
# See https://docs.readthedocs.io/en/stable/guides/pdf-non-ascii-languages.html.
latex_engine = 'xelatex'
latex_use_xindy = False
latex_elements = {
    'passoptionstopackages': '\\PassOptionsToPackage{bookmarksdepth=5}{hyperref}',
    'preamble': '\\usepackage[UTF8]{ctex}\n\\setcounter{tocdepth}{2}',
}

class DashFriendlySearchEnglish(SearchEnglish):

    # Accept words that can include 'inner' hyphens or dots
    _word_re = re.compile(r'[\w]+(?:[\.\-][\w]+)*')

    js_splitter_code = r"""
function splitQuery(query) {
    return query
        .split(/[^\p{Letter}\p{Number}_\p{Emoji_Presentation}\-\.]+/gu)
        .filter(term => term.length > 0);
}
"""

languages['en'] = DashFriendlySearchEnglish

# Make the EPUB builder prefer PNG to SVG because of issues rendering Inkscape SVG
Epub3Builder.supported_image_types = ['image/png', 'image/gif', 'image/jpeg']

# -- Options for HTML output -------------------------------------------------

# The theme to use for HTML and HTML Help pages.  See the documentation for
# a list of builtin themes.

if not importlib.util.find_spec('sphinx_rtd_theme'):
    sys.stderr.write("The Sphinx sphinx_rtd_theme HTML theme was not found.\
    \nPlease make sure to install the sphinx_rtd_theme Python package.\n")
    sys.exit(1)

html_theme = 'sphinx_rtd_theme'
html_theme_options = {
    'sticky_navigation': False,
}

html_logo = 'sphinx-static/YoctoProject_Logo_RGB.jpg'
html_favicon = 'sphinx-static/favicon.ico'

# Add any paths that contain custom static files (such as style sheets) here,
# relative to this directory. They are copied after the builtin static files,
# so a file named "default.css" will overwrite the builtin "default.css".
html_static_path = ['sphinx-static']

html_context = {
    'current_version': current_version,
}

# Add customm CSS and JS files
html_css_files = ['theme_overrides.css']
html_js_files = ['switchers.js']

# Hide 'Created using Sphinx' text
html_show_sphinx = False

# Add 'Last updated' on each page
html_last_updated_fmt = '%b %d, %Y'

# Remove the trailing 'dot' in section numbers
html_secnumber_suffix = " "

# -- linkcheck configuration -------------------------------------------------

# Don't check self-references to yocto-docs since they are already
# checked when building.
linkcheck_ignore = [r'https?://docs\.yoctoproject\.org.*']

# When using the linkcheck builder, ignore the following links which are too
# frequent in the docs, unless the LINKCHECK_NOT_NICE environment variable is set
# to 1.
if os.environ.get('LINKCHECK_NOT_NICE') != "1":
    linkcheck_ignore.extend([
        r'https?://nvd\.nist\.gov.*',
        r'https?://git\.yoctoproject\.org.*',
        r'https?://git\.openembedded\.org.*',
        r'https?://downloads\.yoctoproject\.org.*',
        r'https?://mirrors\.kernel\.org.*',
        r'https?://mirrors\.edge\.kernel\.org.*',
    ])

# -- sphinx.ext.autosectionlabel configuration -------------------------------

autosectionlabel_prefix_document = True

# -- sphinx.ext.extlinks configuration ---------------------------------------

# base url definitions
oe_git_server = "https://git.openembedded.org"
oecore_git = f"{oe_git_server}/openembedded-core"
bitbake_git = f"{oe_git_server}/bitbake"
yocto_git_server = "https://git.yoctoproject.org"
meta_yocto_git = f"{yocto_git_server}/meta-yocto"
bugzilla_server = "https://bugzilla.yoctoproject.org"

# external links and substitutions
extlinks = {
    'bitbake_git': (f'{bitbake_git}%s', None),
    'bitbake_path': (f'{bitbake_git}/tree/%s', '%s'),
    'bitbake_rev': (f'{bitbake_git}/commit/?id=%s', '%.7s'),
    'cve_mitre': ('https://cve.mitre.org/cgi-bin/cvename.cgi?name=CVE-%s', 'CVE-%s'),
    'cve_nist': ('https://nvd.nist.gov/vuln/detail/CVE-%s', 'CVE-%s'),
    'yocto_home': ('https://www.yoctoproject.org%s', None),
    'yocto_wiki': ('https://wiki.yoctoproject.org/wiki%s', None),
    'yocto_dl': ('https://downloads.yoctoproject.org%s', None),
    'yocto_lists': ('https://lists.yoctoproject.org%s', None),
    'yocto_bugs': (f'{bugzilla_server}%s', None),
    'yocto_bug': (f'{bugzilla_server}/show_bug.cgi?id=%s', '%s'),
    'yocto_ab': ('https://autobuilder.yoctoproject.org%s', None),
    'yocto_docs': ('https://docs.yoctoproject.org%s', None),
    'yocto_git': (f'{yocto_git_server}%s', None),
    'meta_yocto_path': (f'{meta_yocto_git}/tree/%s', '%s'),
    'meta_yocto_rev': (f'{meta_yocto_git}/commit/?id=%s', '%.7s'),
    'yocto_sstate': ('http://sstate.yoctoproject.org%s', None),
    'oe_home': ('https://www.openembedded.org%s', None),
    'oe_lists': ('https://lists.openembedded.org%s', None),
    'oe_git': (f'{oe_git_server}%s', None),
    'oecore_path': (f'{oecore_git}/tree/%s', '%s'),
    'oecore_rev': (f'{oecore_git}/commit/?id=%s', '%.7s'),
    'oe_wiki': ('https://www.openembedded.org/wiki%s', None),
    'oe_layerindex': ('https://layers.openembedded.org%s', None),
    'oe_layer': ('https://layers.openembedded.org/layerindex/branch/master/layer%s', None),
    'wikipedia': ('https://en.wikipedia.org/wiki/%s', None),
}

# -- sphinx.ext.intersphinx configuration ------------------------------------

# Intersphinx config to use cross reference with BitBake user manual
intersphinx_mapping = {
    'bitbake': ('https://docs.yoctoproject.org/bitbake/' + bitbake_version, None)
}

# -- sphinx_copybutton configuration -----------------------------------------

# sphinx-copybutton configuration
# Applies to the copy button only; a mouse selection is untouched.
# Not scoped to console blocks, so every alternative has to be safe in a
# BitBake or configuration example too.
# No rule for a bare "#": it opens a comment, a root prompt, and a
# line of program output alike.
copybutton_prompt_text = "|".join((
    r"^(?:\S+[@:]\S*)?\$\s+",   # "$ ", and "user@host:~$ "
    r"^\S+[@:]\S*#\s+",         # "root@machine:~# ", a root prompt
    r"^[A-Za-z]:\\[^>]*>\s*",   # "C:\WINDOWS\system32>", cmd.exe
    r"^DISKPART>\s*",           # diskpart prints a prompt of its own
    r"^pydevshell>\s+",         # bitbake -c pydevshell
    r"^>>> ",                   # a Python interpreter session
    r"^\(gdb\)\s+",             # a gdb session
))
copybutton_prompt_is_regexp = True
copybutton_only_copy_prompt_lines = True
copybutton_remove_prompts = True
copybutton_line_continuation_character = "\\"
