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
