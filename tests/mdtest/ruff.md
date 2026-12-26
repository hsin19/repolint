# `ruff`

## A script of its own

`script.py`:

```python
"""全形標點，沒問題。"""

import sys
import os

print(os, sys, name)
```

```console
$ repolint check --select ruff
ruff: [*] I001 Import block is un-sorted or un-formatted
 --> script.py:3:1
  |
3 | import sys
  | ^
  |
help: https://docs.astral.sh/ruff/rules/unsorted-imports

ruff: F821 Undefined name `name`
 --> script.py:6:16
  |
6 | print(os, sys, name)
  |                ^^^^
  |
help: https://docs.astral.sh/ruff/rules/undefined-name

Found 2 errors.
[*] 1 fixable with `--fix`.
[1]
$ repolint check --select ruff --fix --output-format concise
script.py:6:16: ruff: F821 Undefined name `name`
Found 2 errors (1 fixed, 1 remaining).
[1]
$ cat script.py
"""全形標點，沒問題。"""

import os
import sys

print(os, sys, name)
```

## A script in a project

A project that configures ruff lints its own.

`project/pyproject.toml`:

```toml
[tool.ruff]
line-length = 100
```

`project/script.py`:

```python
import sys, os
```

`other/ruff.toml`:

```toml
line-length = 100
```

`other/script.py`:

```python
import sys, os
```

`library/pyproject.toml`:

```toml
[project]
name = "library"
```

`library/script.py`:

```python
import sys, os
```

```console
$ repolint check --select ruff --output-format concise
library/script.py:1:1: ruff: [*] I001 Import block is un-sorted or un-formatted
library/script.py:1:8: ruff: [*] F401 `sys` imported but unused
library/script.py:1:13: ruff: [*] F401 `os` imported but unused
Found 3 errors.
[*] 3 fixable with `--fix`.
[1]
```

## Rules of one's own

A config is as seen from the file that names it. What this computer has for all of its projects does not count. Nothing
is left behind.

`script.py`:

```python
import os, sys
```

`home/.config/ruff/ruff.toml`:

```toml
lint.select = []
```

`.github/repolint.toml`:

```toml
[ruff]
config = "ruff.toml"
```

`.github/ruff.toml`:

```toml
lint.select = ["F401"]
```

```console
$ export XDG_CONFIG_HOME=$PWD/home/.config; repolint check --select ruff --output-format concise
script.py:1:8: ruff: [*] F401 `os` imported but unused
script.py:1:12: ruff: [*] F401 `sys` imported but unused
Found 2 errors.
[*] 2 fixable with `--fix`.
[1]
$ repolint check --select ruff --fix
Found 2 errors (2 fixed, 0 remaining).
$ cat script.py
$ find . -name '.ruff_cache'
$ rm -r .github script.py && echo 'import os, sys' >other.py
$ export XDG_CONFIG_HOME=$PWD/home/.config; repolint check --select ruff --output-format concise
other.py:1:1: ruff: [*] I001 Import block is un-sorted or un-formatted
other.py:1:8: ruff: [*] F401 `os` imported but unused
other.py:1:12: ruff: [*] F401 `sys` imported but unused
Found 3 errors.
[*] 3 fixable with `--fix`.
[1]
```

## A script that cannot be read

`script.py`:

```python
def f(:
```

```console
$ repolint check --select ruff --output-format concise
script.py:1:7: ruff: invalid-syntax Expected a parameter or the end of the parameter list
script.py:2:1: ruff: invalid-syntax unexpected EOF while parsing
Found 2 errors.
[1]
```

## A repository that is one project

`ruff.toml`:

```toml
line-length = 100
```

`script.py`:

```python
import sys, os
```

```console
$ repolint check --select ruff,ruff-format
All checks passed!
$ mv ruff.toml .ruff.toml
$ repolint check --select ruff,ruff-format
All checks passed!
$ rm .ruff.toml && printf '[tool.ruff]\nline-length = 100\n' >pyproject.toml
$ repolint check --select ruff,ruff-format
All checks passed!
$ rm pyproject.toml
$ repolint check --select ruff,ruff-format --output-format concise | tail -2
Found 3 errors.
[*] 3 fixable with `--fix`.
[1]
```
