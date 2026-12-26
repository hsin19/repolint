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
          pnpm run spelling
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
help: What passed on a laptop fails here. Add it to `check:slim` in package.json, or to `check` when it is an end-to-end test.

ci-only-check: `check` does not run `spelling`, and CI does
  --> .github/workflows/check.yml:12:11
   |
12 |           pnpm run spelling
   |           ^^^^^^^^^^^^^^^^^
   |
help: What passed on a laptop fails here. Add it to `check:slim` in package.json, or to `check` when it is an end-to-end test.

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
      - cmd: repolint run "task" "lint a && b" test:unit; echo done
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

## A check that is only another name

`lint` is what `check` runs, also when it calls something else. `quick` is not, which is said once.

`package.json`:

```json
{
  "scripts": {
    "check:slim": "repolint run \"pnpm run\" lint",
    "check": "pnpm run check:slim",
    "lint": "pnpm run lint:all --quiet",
    "quick": "pnpm run lint:all && pnpm run lint"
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

## A repository with habits of its own

`package.json`:

```json
{ "scripts": { "check": "pnpm run lint" } }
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
$ repolint check --select ci-only-check,local-only-check
All checks passed!
```
