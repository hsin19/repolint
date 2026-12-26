# `repolint check --fix`

## Several rules in one file

`.github/workflows/check.yml`:

```yaml
on:    push
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: someone/tool@v1
```

```console
$ git init --quiet ../github/someone/tool && git -C ../github/someone/tool commit --quiet --allow-empty -m v1.0.0 && git -C ../github/someone/tool tag v1.0.0
$ git config url.file://$(realpath ../github)/.insteadOf https://github.com/
$ repolint check --fix --output-format concise
.github/workflows/check.yml:3:3: missing-timeout: Job `check` has no `timeout-minutes`
Found 3 errors (2 fixed, 1 remaining).
[1]
$ cat .github/workflows/check.yml
on: push
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: someone/tool@a82211f10f5fd91ab6a263f3dcbfda6329ba3661 # v1.0.0
```

## A repair that leaves something to repair

Once the import is gone, the script starts with an empty line.

`script.py`:

```python
import os

print("one")
```

```console
$ repolint check --select ruff,ruff-format --output-format concise
script.py:1:8: ruff: [*] F401 `os` imported but unused
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ repolint check --select ruff,ruff-format --fix
Found 1 error (1 fixed, 0 remaining).
$ cat script.py
print("one")
```

## Two rules that undo each other

It stops when the files are back to what they were, and says which rules it is about. The rest is repaired as usual. A
fix that can do nothing is something else: `@main` has no release that it could be pinned to.

`repolint.toml`:

```toml
extend-select = ["drifted-file"]

[drifted-file]
originals = "standard"

[per-file-ignores]
# They are kept the way they come.
"standard/*" = ["oxfmt"]
```

`standard/data.json`:

```json
{"a":    1}
```

`one/data.json`:

```json
{ "a": 1 }
```

`two/data.json`:

```json
{ "a": 1 }
```

`README.md`:

```markdown
*   One
```

`.github/workflows/check.yml`:

```yaml
on: push
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: someone/tool@main
```

```console
$ git config url.file:///nowhere/.insteadOf https://github.com/
$ repolint check --fix --output-format concise
repolint: stopped fixing one/data.json, where each fix makes another one necessary; leave out `drifted-file` or `oxfmt` there, with `per-file-ignores` in `repolint.toml`
repolint: stopped fixing two/data.json, where each fix makes another one necessary; leave out `drifted-file` or `oxfmt` there, with `per-file-ignores` in `repolint.toml`
.github/workflows/check.yml:7:15: unpinned-action: `someone/tool@main` is not pinned to a commit
one/data.json: oxfmt: Not formatted
two/data.json: oxfmt: Not formatted
Found 4 errors (1 fixed, 3 remaining).
[1]
$ cat README.md
- One
```

## A repair that never ends

`bin/npx`:

```bash
#!/bin/bash
# Stands for a formatter that is never content with what it wrote.
case "$*" in
    *--list-different*) echo README.md && exit 1 ;;
    *) echo "One more line" >>README.md ;;
esac
```

`README.md`:

```markdown
One line
```

```console
$ PATH=$PWD/bin:$PATH repolint check --select oxfmt --fix
repolint: stopped fixing README.md, where each fix makes another one necessary; leave out `oxfmt` there, with `per-file-ignores` in `repolint.toml`
oxfmt: Not formatted
 --> README.md

Found 1 error (0 fixed, 1 remaining).
[1]
$ wc -l <README.md | tr -d ' '
11
```

## Nothing to repair

`run.sh`:

```bash
#!/bin/bash
echo $1
```

```console
$ repolint check --fix --output-format concise
run.sh:2:6: shellcheck: SC2086 Double quote to prevent globbing and word splitting.
Found 1 error (0 fixed, 1 remaining).
[1]
$ rm run.sh
$ repolint check --fix
All checks passed!
```
