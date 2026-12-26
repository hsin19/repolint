# `automerged-security-update`

`repolint.toml`:

```toml
extend-select = ["automerged-security-update"]

[automerged-security-update]
workflow = "*/dependabot-automerge.yml"
manual = "*-manual"
```

`.github/workflows/pr.yml`:

```yaml
on: pull_request
jobs:
  auto-merge:
    uses: me/actions/.github/workflows/dependabot-automerge.yml@v1
```

## A group that holds back version updates only

There are no security updates for images.

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: npm
    groups:
      database-manual:
        patterns:
          - 'postgres'
          - 'postgres-*'
      database-security-manual:
        applies-to: security-updates
        patterns:
          - 'postgres'
      tools:
        patterns:
          - 'eslint*'
      security:
        applies-to: security-updates
        patterns:
          - '*'
  - package-ecosystem: docker-compose
    groups:
      database-manual:
        patterns:
          - 'postgres'
```

```console
$ repolint check --select automerged-security-update
automerged-security-update: `database-manual` holds back version updates of `postgres-*`, but not security updates
 --> .github/dependabot.yml:7:13
  |
7 |           - 'postgres-*'
  |             ^^^^^^^^^^
  |
help: A group is about version updates unless it says otherwise, so these are merged unseen. Add one with `applies-to: security-updates` and the same patterns, whose name fits `*-manual` too.

Found 1 error.
[1]
```

## A group that says no names

It takes every update of its kind.

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: npm
    groups:
      major-manual:
        update-types: ['major']
  - package-ecosystem: uv
    groups:
      major-manual:
        update-types: ['major']
      security-manual:
        applies-to: security-updates
```

```console
$ repolint check --select automerged-security-update
automerged-security-update: `major-manual` holds back version updates, but not security updates
 --> .github/dependabot.yml:4:7
  |
4 |       major-manual:
  |       ^^^^^^^^^^^^
  |
help: A group is about version updates unless it says otherwise, so these are merged unseen. Add one with `applies-to: security-updates` and the same patterns, whose name fits `*-manual` too.

Found 1 error.
[1]
```

## A repository that merges its updates by hand

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: npm
    groups:
      database-manual:
        patterns: ['postgres']
```

```console
$ rm .github/workflows/pr.yml
$ repolint check --select automerged-security-update
All checks passed!
```
