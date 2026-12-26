# `local-only-check`

## A check that no pull request runs

`deploy.yml` runs it, but only after the merge.

`Taskfile.yml`:

```yaml
tasks:
  check:
    - task: check:slim
    - task: e2e
  check:slim:
    - repolint run task lint test repo then size
  lint: ruff check
  test: pytest
  e2e: playwright test
  repo: .github/repolint check
```

`.github/workflows/check.yml`:

```yaml
on:
  pull_request:
jobs:
  check:
    steps:
      - uses: someone/repolint@v1
      - run: task lint
      - run: task size
```

`.github/workflows/deploy.yml`:

```yaml
on: push
jobs:
  deploy:
    steps:
      - run: task test
```

```console
$ repolint check --select local-only-check
local-only-check: No pull request runs `test`
 --> Taskfile.yml:8:3
  |
8 |   test: pytest
  |   ^^^^
  |
help: A change can break it and nobody notices. Add it as a step to the workflow that checks pull requests.

local-only-check: No pull request runs `e2e`
 --> Taskfile.yml:9:3
  |
9 |   e2e: playwright test
  |   ^^^
  |
help: A change can break it and nobody notices. Add it as a step to the workflow that checks pull requests.

Found 2 errors.
[1]
```

## A workflow without repolint

`Taskfile.yml`:

```yaml
tasks:
  check: repolint run task lint repo
  repo: .github/repolint check
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - uses: someone/not-repolint@v1
      - run: task lint
```

```console
$ repolint check --select local-only-check --output-format concise
Taskfile.yml:3:3: local-only-check: No pull request runs `repo`
Found 1 error.
[1]
```

## A workflow that only sets repolint up

`Taskfile.yml`:

```yaml
tasks:
  check: repolint run task lint repo
  repo: .github/repolint check
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - uses: someone/repolint@v1
        with:
          args: ''
      - run: task lint
```

```console
$ repolint check --select local-only-check --output-format concise
Taskfile.yml:3:3: local-only-check: No pull request runs `repo`
Found 1 error.
[1]
$ sed -i.bak 's/task lint/task check/' .github/workflows/check.yml
$ repolint check --select local-only-check
All checks passed!
$ sed -i.bak "s/task check/task lint/; s/args: ''/args: check --ignore oxfmt/" .github/workflows/check.yml
$ repolint check --select local-only-check
All checks passed!
```

## All of them at once

`package.json`:

```json
{
  "scripts": {
    "check:slim": "repolint run \"pnpm run\" lint test",
    "check": "pnpm run check:slim && pnpm run test:e2e"
  }
}
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  slim:
    steps:
      - run: pnpm run check:slim
```

```console
$ repolint check --select local-only-check,ci-only-check --output-format concise
package.json: local-only-check: No pull request runs `test:e2e`
Found 1 error.
[1]
$ sed -i.bak 's/check:slim/check/' .github/workflows/check.yml
$ repolint check --select local-only-check,ci-only-check
All checks passed!
```

## A check that calls another one and does more

`Taskfile.yml`:

```yaml
tasks:
  check: repolint run task test docs:lint
  test:
    deps: [build]
    cmds: [pytest]
  build: docker build .
```

`docs:lint` comes from another file.

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - run: task build
```

```console
$ repolint check --select local-only-check --output-format concise
Taskfile.yml: local-only-check: No pull request runs `docs:lint`
Taskfile.yml:3:3: local-only-check: No pull request runs `test`
Found 2 errors.
[1]
```

## Checks that call each other

`Taskfile.yml`:

```yaml
tasks:
  check: task lint
  lint: task check
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
```

```console
$ repolint check --select local-only-check
All checks passed!
```

## Another command for all checks

`Taskfile.yml`:

```yaml
tasks:
  verify: pytest
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
```

`repolint.toml`:

```toml
[local-only-check]
command = "verify"
```

```console
$ repolint check --select local-only-check --output-format concise
Taskfile.yml:2:3: local-only-check: No pull request runs `verify`
Found 1 error.
[1]
```
