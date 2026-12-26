# The files that repolint looks at

## Those that git has, or would add

`.gitignore`:

```text
/build/
```

`build/notes.md`:

```markdown
[gone](gone.md)
```

`added.md`:

```markdown
[gone](gone.md), [deleted](deleted.md), [a link](link.md)
```

`new.md`:

```markdown
[gone](gone.md)
```

`deleted.md`:

```markdown
[gone](gone.md)
```

```console
$ git add added.md deleted.md && rm deleted.md && ln -s added.md link.md
$ repolint check --select broken-path --output-format concise
added.md:1:8: broken-path: `gone.md` is not there
added.md:1:28: broken-path: `deleted.md` is not there
new.md:1:8: broken-path: `gone.md` is not there
Found 3 errors.
[1]
```

## None at all

```console
$ repolint check
All checks passed!
```

## Broken ones

The tool that a file belongs to reports it. The other rules take what they cannot read as not said.

`.github/workflows/broken.yml`:

```yaml
on: pull_request
jobs: [
```

`.github/workflows/empty.yml`:

```yaml

```

`.github/workflows/odd.yml`:

```yaml
on: [{ pull_request: null }, pull_request]
jobs:
  list: [runs-on]
  step:
    runs-on: ubuntu-latest
    steps: { uses: someone/tool@v1 }
  steps:
    runs-on: ubuntu-latest
    steps:
      - text
      - uses: [someone/tool@v1]
      - run: { task: lint }
  ? [a, b]
  : c
```

`.github/dependabot.yml`:

```yaml
updates:
  - text
  - package-ecosystem: github-actions
    groups:
      text: text
      list-manual: [text]
      odd-manual:
        patterns: [{ a: b }]
```

`Taskfile.yml`:

```yaml
tasks:
  check:slim: repolint run task 'lint
  check: 3
  fix:
```

`pyproject.toml`:

```toml
[tool.ruff
```

`tsconfig.json`:

```json
{ "compilerOptions": {
```

`web/pyproject.toml`:

```toml
tool = { ruff = {}, mypy = 1 }
```

`web/tsconfig.json`:

```json
{ "compilerOptions": {} }
```

`repolint.toml`:

```toml
extend-select = [
    "automerged-security-update",
    "ci-only-check",
    "drifted-setting",
    "local-only-check",
    "misplaced-test",
    "missing-command",
    "orphan-readme",
    "untested-automerge",
]
missing-command = { commands = { check = "", fix = "" } }
drifted-setting = { required = "." }

[untested-automerge]
workflow = "*/dependabot-automerge.yml"
manual = "*-manual"

[automerged-security-update]
workflow = "*/dependabot-automerge.yml"
manual = "*-manual"
```

```console
$ repolint check --ignore actionlint,oxfmt --output-format concise
.github/workflows/odd.yml:4:3: missing-timeout: Job `step` has no `timeout-minutes`
.github/workflows/odd.yml:7:3: missing-timeout: Job `steps` has no `timeout-minutes`
Taskfile.yml:3:3: local-only-check: No pull request runs `check`
Found 3 errors.
[1]
$ repolint check --select actionlint,oxfmt --output-format concise | grep broken
.github/workflows/broken.yml:2:1: actionlint: could not parse as YAML: did not find expected node content [syntax-check]
.github/workflows/broken.yml:3:1: oxfmt: Syntax error: expected a node
[1]
```

## One that is no text

```console
$ printf '\377\376' >logo.png && printf '#!/bin/bash\n\377\n' >run
$ repolint check
All checks passed!
```

## Workflows that call each other

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  more:
    uses: ./.github/workflows/more.yml
```

`.github/workflows/more.yml`:

```yaml
on: workflow_call
jobs:
  check:
    uses: ./.github/workflows/check.yml
```

`Taskfile.yml`:

```yaml
tasks:
  check: repolint run task lint
```

```console
$ repolint check --select ci-only-check,local-only-check --output-format concise
Taskfile.yml: local-only-check: No pull request runs `lint`
Found 1 error.
[1]
```

## A folder that has the name of a file, and a file that has the name of a folder

`Taskfile.yml/notes.txt`:

```text
repolint run task lint
```

`docs`:

```text
See adr/README.md.
```

```console
$ repolint check
All checks passed!
```
