"""The language that documents and comments are written in."""

import re
from collections.abc import Iterator
from pathlib import PurePosixPath

from pygments.lexer import Lexer
from pygments.lexers import find_lexer_class_for_filename
from pygments.lexers.data import JsonLexer
from pygments.lexers.html import HtmlLexer, XmlLexer
from pygments.lexers.python import PythonLexer
from pygments.lexers.shell import BashLexer
from pygments.token import Comment, Name, String, is_token_subtype

from repolint.diagnostic import Diagnostic
from repolint.parse import prose
from repolint.repository import Repository
from repolint.rule import optional_rule

# A letter of another script than the Latin one. Not the Greek ones, which are for quantities, nor signs such as ℝ.
FOREIGN = re.compile(r"[^\W\d_\u0000-\u03ff\u1d00-\u214f\U0001d400-\U0001d7ff]")
# What is named and not said. An address ends before the punctuation of Chinese, which has no space in front of it.
QUOTED = re.compile(
    r"""(`+)(?!`).*?(?<!`)\1(?!`)|"[^"]*"|(?<!\w)'[^']*'(?!\w)|“[^”]*”|‘[^’]*’|「[^」]*」|『[^』]*』"""
    r"""|<(c|code)>.*?</\2>|\]\([^)]*\)|https?://[^\s\u3000-\u303f\uff00-\uffef]+"""
)
# The raw strings of C#. Pygments takes what is in them for code, and then loses track of what is a string.
RAW_STRING = re.compile(r'(?<!@)("{3,}).*?\1', re.DOTALL)
# Those that Pygments does not know by their name.
LEXERS: dict[str, type[Lexer]] = {".svelte": HtmlLexer, ".vue": HtmlLexer, ".astro": HtmlLexer, ".jsonc": JsonLexer}


def blank(text: str) -> str:
    return re.sub(r"[^\n]", " ", text)


def lexer(file: str, text: str) -> Lexer:
    """What tells the comments of a file from the rest."""
    known = LEXERS.get(PurePosixPath(file).suffix) or find_lexer_class_for_filename(file)
    if known:
        return known()
    if text.lstrip().startswith("<"):
        return XmlLexer()
    # Most others, such as .gitignore, have the comments of the shell.
    return PythonLexer() if re.match(r"#!.*python", text) else BashLexer()


def comments(file: str, text: str) -> str:
    """A file with nothing but the comments in it, each where it was."""
    left = list(blank(text))
    if file.endswith(".cs"):
        text = RAW_STRING.sub(lambda raw: blank(raw[0]), text)
    for start, kind, value in lexer(file, text).get_tokens_unprocessed(text):
        if is_token_subtype(kind, String.Doc):
            # Its own quotes would make a quote of it.
            value = re.sub(r'"""|\'\'\'', "   ", value)
        # In YAML, a line of a longer text. This one is a comment in a script.
        elif not is_token_subtype(kind, Comment) and not (kind is Name.Constant and value.startswith("#")):
            continue
        left[start : start + len(value)] = value
    return "".join(left)


@optional_rule
def non_english_text(repo: Repository) -> Iterator[Diagnostic]:
    """
    ## What it does
    Checks that documents and comments are in English. It goes by the script: it finds Chinese, Japanese or Russian,
    but takes French for English. Strings and code blocks can be in any language, and so can what is in quotes or
    backticks.

    ## Why is this bad?
    Who finds the repository can read the code, but not what it is for or why it is like that.

    ## Example
    ```python
    # 沒有餘額的帳戶不列入
    ```

    Use instead:
    ```python
    # Accounts without a balance (`餘額`) are left out.
    ```
    """
    for file in repo.written:
        text = repo.text(file)
        if not FOREIGN.search(text):
            continue
        # A comment can have code blocks too.
        for number, line in enumerate(prose(text if file.endswith((".md", ".mdx")) else comments(file, text)), 1):
            if found := list(FOREIGN.finditer(QUOTED.sub(lambda quoted: blank(quoted[0]), line))):
                first, last = found[0].start(), found[-1].end()
                yield Diagnostic(
                    "Not in English",
                    file,
                    number,
                    first + 1,
                    last - first,
                    "Write it in English. What has to stay, such as a name, goes in quotes or backticks.",
                )
