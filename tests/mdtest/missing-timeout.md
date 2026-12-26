# `missing-timeout`

## A job without a limit

`.github/workflows/check.yml`:

```yaml
on: push
jobs:
  quick:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps: []
  slow:
    runs-on: ubuntu-latest
    steps: []
```

```console
$ repolint check --select missing-timeout
missing-timeout: Job `slow` has no `timeout-minutes`
 --> .github/workflows/check.yml:7:3
  |
7 |   slow:
  |   ^^^^
  |
help: One that hangs is only stopped after six hours. Give it a few times what it takes now.

Found 1 error.
[1]
```

## A job that calls another workflow

It cannot have a limit of its own; the jobs of that workflow have them.

`.github/workflows/pr.yml`:

```yaml
on: pull_request
jobs:
  check:
    uses: ./.github/workflows/check.yml
```

```console
$ repolint check --select missing-timeout
All checks passed!
```
