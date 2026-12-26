# `ci-only-check`

## A package

`test:ci` is `test` with more flags. Installing is no check, and what only a push runs is not about a pull request.

`package.json`:

```json
{
  "scripts": {
    "check:slim": "repolint run \"pnpm run\" lint test then \"build --mode=fast\"",
    "check": "pnpm run check:slim && FAST=1 pnpm run test:e2e",
    "test:ci": "pnpm run test --coverage",
    "types:ci": "tsc --noEmit"
  }
}
```

`.github/workflows/pr.yml`:

```yaml
on: pull_request
jobs:
  check:
    uses: ./.github/workflows/check.yml
```

`.github/workflows/check.yml`:

```yaml
on: workflow_call
jobs:
  check:
    steps:
      - run: pnpm run install
      - run: pnpm run setup
      - run: pnpm run lint
      - run: pnpm run test:ci
      - run: pnpm run types:ci
      - run: |
          pnpm run build
          CI=1 pnpm run --silent spelling # of the documents
      - run: pnpm run test:e2e
```

`.github/workflows/deploy.yml`:

```yaml
on: push
jobs:
  deploy:
    steps:
      - run: pnpm run upload
```

```console
$ repolint check --select ci-only-check
ci-only-check: `check` does not run `types:ci`, and CI does
 --> .github/workflows/check.yml:9:14
  |
9 |       - run: pnpm run types:ci
  |              ^^^^^^^^^^^^^^^^^
  |
help: What passed on a laptop fails here. Add it to `check` in package.json, or to a command that it calls.

ci-only-check: `check` does not run `spelling`, and CI does
  --> .github/workflows/check.yml:12:16
   |
12 |           CI=1 pnpm run --silent spelling # of the documents
   |                ^^^^^^^^^^^^^^^^^^^^^^^^^^
   |
help: What passed on a laptop fails here. Add it to `check` in package.json, or to a command that it calls.

Found 2 errors.
[1]
```

## A Taskfile

CI may run all of `check` in one step.

`Taskfile.yml`:

```yaml
tasks:
  check:
    cmds:
      - task: check:slim
      - task: e2e
  check:slim:
    cmds:
      - repolint run --warn-after 60 task lint test
```

`.github/workflows/check.yml`:

```yaml
on: [push, pull_request]
jobs:
  check:
    steps:
      - run: task parser:install
      - run: task check
      - run: task spelling
```

```console
$ repolint check --select ci-only-check --output-format concise
.github/workflows/check.yml:7:14: ci-only-check: `check` does not run `spelling`, and CI does
Found 1 error.
[1]
```

## Other ways to write a Taskfile

`Taskfile.yml`:

```yaml
tasks:
  check:
    deps: [check:slim, spelling]
    cmd: task e2e
  check:slim:
    cmds:
      - cmd: repolint run --warn-after 60 "task" "lint -- a && b" test:unit; echo done
      - vars: { A: b }
```

`.github/workflows/check.yml`:

```yaml
on: { pull_request: { branches: [main] } }
jobs:
  check:
    steps:
      - run: task spelling
      - run: task e2e
      - run: task lint
      - run: task test:unit
      - run: task types
```

```console
$ repolint check --select ci-only-check --output-format concise
.github/workflows/check.yml:9:14: ci-only-check: `check` does not run `types`, and CI does
Found 1 error.
[1]
```

## Other ways to call something

One call of `task` can be for several. After `--` comes what is for them.

`Taskfile.yml`:

```yaml
tasks:
  check: task lint test
  image: docker build .
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      # A comment that says task sweep.
      - run: task lint types RANGE="$BASE..$HEAD" -- build
      - run: |
          echo "It is the one after: task docs"
          if [ -f go.mod ]; then task --silent \
            backend; fi
          task {{ .NAME }}
          task 'broken
      - run: npm image
```

```console
$ repolint check --select ci-only-check --output-format concise
.github/workflows/check.yml:6:14: ci-only-check: `check` does not run `types`, and CI does
.github/workflows/check.yml:10:13: ci-only-check: `check` does not run `backend`, and CI does
Found 2 errors.
[1]
```

### Over two lines

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - run: >-
          task
          folded
```

```console
$ repolint check --select ci-only-check
ci-only-check: `check` does not run `folded`, and CI does
 --> .github/workflows/check.yml:7:11
  |
7 |           folded
  |           ^^^^^^
  |
help: What passed on a laptop fails here. Add it to `check` in Taskfile.yml, or to a command that it calls.

Found 1 error.
[1]
```

### Names that are something else

What `echo` prints is no call, nor is the value of an option, or a task of another Taskfile. A `repolint run` that lacks
something runs nothing.

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - run: echo running task image
      - run: if true; then echo task image; fi
      - run: task -o group -C 4 -I 1s test
      - run: task --output group --output-group-begin a --output-group-end b --concurrency 4 --interval=1s test
      - run: task --interval 1s --timeout 1s --expiry 1h --sort none --temp-dir a --trusted-hosts b test
      - run: task --remote-cache-dir a --cacert b --cert c --cert-key d test
      - run: task --dir image image && task -d other image && task -g image && task --global image
      - run: task --taskfile=other/Taskfile.yml image && task -t other.yml image
      - run: task -t Taskfile.yml types
      - run: task --taskfile Taskfile.yml --dir other size
      - run: repolint run --warn-after 60
      - run: repolint run --warn-after && repolint run task
      - run: repolint run --warn-after=60 task lint docs
      - run: repolint run task --warn-after 60 sweep
```

```console
$ repolint check --select ci-only-check --output-format concise
.github/workflows/check.yml:13:14: ci-only-check: `check` does not run `types`, and CI does
.github/workflows/check.yml:14:14: ci-only-check: `check` does not run `size`, and CI does
.github/workflows/check.yml:17:14: ci-only-check: `check` does not run `docs`, and CI does
.github/workflows/check.yml:18:14: ci-only-check: `check` does not run `sweep`, and CI does
Found 4 errors.
[1]
```

### In the right step

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - run: |
          echo "types come first"
          BASE="a b" task types

      - run: BASE=a b types
      - run: >-
          BASE="a b" task
          docs
      - run: task docs
```

```console
$ repolint check --select ci-only-check --output-format concise
.github/workflows/check.yml:7:22: ci-only-check: `check` does not run `types`, and CI does
.github/workflows/check.yml:12:11: ci-only-check: `check` does not run `docs`, and CI does
Found 2 errors.
[1]
```

### In a package

Without `run`, only what the package has is one of its scripts.

`Taskfile.yml`:

```text

```

`package.json`:

```json
{ "scripts": { "check": "eslint .", "test": "vitest", "types": "tsc", "size": "size-limit", "docs": "vitepress" } }
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - run: npm ci
      - run: npm test
      - run: yarn types && bun run -s size
      - run: pnpm --filter other run docs
      - run: task lint
```

```console
$ repolint check --select ci-only-check --output-format concise
.github/workflows/check.yml:6:14: ci-only-check: `check` does not run `test`, and CI does
.github/workflows/check.yml:7:14: ci-only-check: `check` does not run `types`, and CI does
.github/workflows/check.yml:7:28: ci-only-check: `check` does not run `size`, and CI does
Found 3 errors.
[1]
```

## A check that is only another name

`lint` is what `check` runs, also when it calls something else. `quick` does more than that, which is said once.

`package.json`:

```json
{
  "scripts": {
    "check:slim": "repolint run \"pnpm run\" lint",
    "check": "pnpm run check:slim",
    "lint": "pnpm run lint:all --quiet",
    "slow": "pnpm run lint:all && pnpm run lint",
    "quick": "pnpm run lint:all && eslint docs"
  }
}
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - run: pnpm run lint
      - run: pnpm run slow
      - run: pnpm run quick
```

`.github/workflows/again.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - run: pnpm run quick
```

```console
$ repolint check --select ci-only-check,local-only-check --output-format concise
.github/workflows/again.yml:5:14: ci-only-check: `check` does not run `quick`, and CI does
Found 1 error.
[1]
```

## Another command for all checks

`Taskfile.yml`:

```yaml
tasks:
  check: ruff check
  verify:
    - task: check
    - task: test
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - run: task check
      - run: task test
```

`repolint.toml`:

```toml
[ci-only-check]
command = "verify"
```

```console
$ repolint check --select ci-only-check
All checks passed!
$ rm repolint.toml
$ repolint check --select ci-only-check
ci-only-check: `check` does not run `test`, and CI does
 --> .github/workflows/check.yml:6:14
  |
6 |       - run: task test
  |              ^^^^^^^^^
  |
help: What passed on a laptop fails here. Add it to `check` in Taskfile.yml, or to a command that it calls.

Found 1 error.
[1]
```

## No command for all checks

`package.json`:

```json
{ "scripts": { "test": "vitest" } }
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - run: pnpm run test
```

```console
$ repolint check --select ci-only-check,local-only-check --output-format concise
.github/workflows/check.yml:5:14: ci-only-check: `check` does not run `test`, and CI does
Found 1 error.
[1]
$ rm package.json
$ repolint check --select ci-only-check,local-only-check
All checks passed!
```
