"""Lexer for ``bitbake -c pydevshell`` sessions.

The development manual shows a session in BitBake's Python development
shell: expressions typed at a ``pydevshell> `` prompt with their results
beneath. No existing lexer reads it. ``console`` is a shell session and
wants a prompt ending in ``$``, ``#``, or ``%``; ``pycon`` wants ``>>>``.
Both mark the whole block as program output, which the theme renders in
grey, so the block ends up dimmer than the prose around it and no better
told apart.

The prompt is not ours to change: ``devshell.bbclass`` sets
``ps1 = "pydevshell> "``, so what the manual shows is what the reader
sees. That leaves teaching a lexer the prompt as the only way to render
one of these correctly.

``ShellSessionBaseLexer`` does the work once ``_ps1rgx`` matches: it
splits the typed line from its output and hands the typed part to an inner
lexer, which here is Python.
"""
import re

from pygments.lexers.python import PythonLexer
from pygments.lexers.shell import ShellSessionBaseLexer

__version__ = '1.0'


class PyDevShellSessionLexer(ShellSessionBaseLexer):
    """A session in BitBake's Python development shell."""

    name = 'BitBake pydevshell session'
    aliases = ['pydevshell']
    filenames = []
    mimetypes = []
    url = 'https://docs.yoctoproject.org/dev-manual/python-development-shell.html'

    _innerLexerCls = PythonLexer
    _ps1rgx = re.compile(r'^(pydevshell> )(.*\n?)')
    # devshell.bbclass prompts "... " while a statement is incomplete, as
    # Python's own console does, without a backslash on the line before.
    _ps2 = '... '
    _bare_continuation = True


def setup(app):
    app.add_lexer('pydevshell', PyDevShellSessionLexer)
    return {
        'version': __version__,
        'parallel_read_safe': True,
        'parallel_write_safe': True,
    }
