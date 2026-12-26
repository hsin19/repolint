# `untested-automerge`

`repolint.toml`:

```toml
extend-select = ["untested-automerge"]

[untested-automerge]
workflow = "*/dependabot-automerge.yml"
manual = "*-manual"
```

`.github/workflows/pr.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - uses: someone/checkout@v1
      - uses: ./.github/actions/tools
      - uses: $/.github/actions/more
  auto-merge:
    uses: me/actions/.github/workflows/dependabot-automerge.yml@v1
```

`.github/actions/tools/action.yml`:

```yaml
runs:
  steps:
    - uses: someone/tools@v1
```

`.github/actions/more/action.yaml`:

```yaml
runs:
  steps:
    - uses: someone/more@v1
```

`.github/workflows/deploy.yml`:

```yaml
on: push
jobs:
  deploy:
    steps:
      - uses: someone/more@v1
      - uses: someone/checkout@v1
      - uses: someone/tools@v1
      - uses: someone/deploy@v1
      - uses: someone/upload/part@v1
      - uses: ./.github/actions/release
      - uses: docker://alpine:3.22
  again:
    uses: ./.github/workflows/again.yml
```

`.github/workflows/again.yml`:

```yaml
on: { workflow_call: null }
jobs:
  deploy:
    steps:
      - uses: someone/deploy@v1
```

`.github/actions/release/action.yml`:

```yaml
runs:
  steps:
    - uses: someone/release@v1
```

## Actions that only the deployment runs

Dependabot looks into an action of this repository only when it is told to, and it does not update images.

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: github-actions
    groups:
      deploy-manual:
        patterns: ['someone/upload*']
      actions:
        patterns: ['*']
```

```console
$ repolint check --select untested-automerge
untested-automerge: No pull request runs `someone/deploy`, but its version updates and security updates are merged unseen
 --> .github/workflows/again.yml:5:15
  |
5 |       - uses: someone/deploy@v1
  |               ^^^^^^^^^^^^^^
  |
help: A green pull request says nothing about it. Put `someone/deploy` in a group of .github/dependabot.yml whose name fits `*-manual`, one for each kind (`applies-to: security-updates`).

untested-automerge: No pull request runs `someone/upload/part`, but its security updates are merged unseen
 --> .github/workflows/deploy.yml:9:15
  |
9 |       - uses: someone/upload/part@v1
  |               ^^^^^^^^^^^^^^^^^^^
  |
help: A green pull request says nothing about it. Put `someone/upload` in a group of .github/dependabot.yml whose name fits `*-manual`, one for each kind (`applies-to: security-updates`).

Found 2 errors.
[1]
```

## Groups for all of them

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: github-actions
    groups:
      actions:
        patterns: ['*']
        exclude-patterns: ['someone/deploy', 'someone/upload']
      deploy-manual:
        patterns: ['*']
      deploy-security-manual:
        applies-to: security-updates
        patterns: ['someone/deploy', 'someone/upload']
```

```console
$ repolint check --select untested-automerge
All checks passed!
```

## What Dependabot calls a part of an action

By a tag it is the same as the whole, and by a commit it is not. A workflow always has its whole name.

`.github/workflows/again.yml`:

```yaml
on: { workflow_call: null }
jobs:
  deploy:
    steps:
      - uses: someone/deploy/part@3d3c42e5aac5ba805825da76410c181273ba90b1 # v1.0.0
  next:
    uses: someone/workflows/.github/workflows/deploy.yml@v1
```

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: github-actions
    groups:
      deploy-manual:
        patterns: ['someone/upload', 'someone/deploy', 'someone/workflows']
      deploy-security-manual:
        applies-to: security-updates
        patterns:
          - 'someone/upload/part'
          - 'someone/deploy/part'
          - 'someone/workflows/.github/workflows/deploy.yml'
```

```console
$ sed -i.bak '/someone.deploy@/d' .github/workflows/deploy.yml
$ repolint check --select untested-automerge
untested-automerge: No pull request runs `someone/deploy/part`, but its version updates are merged unseen
 --> .github/workflows/again.yml:5:15
  |
5 |       - uses: someone/deploy/part@3d3c42e5aac5ba805825da76410c181273ba90b1 # v1.0.0
  |               ^^^^^^^^^^^^^^^^^^^
  |
help: A green pull request says nothing about it. Put `someone/deploy/part` in a group of .github/dependabot.yml whose name fits `*-manual`, one for each kind (`applies-to: security-updates`).

untested-automerge: No pull request runs `someone/workflows/.github/workflows/deploy.yml`, but its version updates are merged unseen
 --> .github/workflows/again.yml:7:11
  |
7 |     uses: someone/workflows/.github/workflows/deploy.yml@v1
  |           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
help: A green pull request says nothing about it. Put `someone/workflows/.github/workflows/deploy.yml` in a group of .github/dependabot.yml whose name fits `*-manual`, one for each kind (`applies-to: security-updates`).

untested-automerge: No pull request runs `someone/upload/part`, but its security updates are merged unseen
 --> .github/workflows/deploy.yml:8:15
  |
8 |       - uses: someone/upload/part@v1
  |               ^^^^^^^^^^^^^^^^^^^
  |
help: A green pull request says nothing about it. Put `someone/upload` in a group of .github/dependabot.yml whose name fits `*-manual`, one for each kind (`applies-to: security-updates`).

Found 3 errors.
[1]
```

## In the actions of this repository

Each folder can have groups of its own.

`.github/actions/release/part/action.yml`:

```yaml
runs:
  steps:
    - uses: someone/part@v1
```

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: github-actions
    directory: /
    groups:
      everything-manual:
        patterns: ['*']
      everything-security-manual:
        applies-to: security-updates
        patterns: ['*']
  - package-ecosystem: github-actions
    directories: ['/.github/actions/*', '/nothing']
```

```console
$ repolint check --select untested-automerge --output-format concise
.github/actions/release/action.yml:3:13: untested-automerge: No pull request runs `someone/release`, but its version updates and security updates are merged unseen
Found 1 error.
[1]
```

## An action at the top

`action.yml`:

```yaml
runs:
  steps:
    - uses: someone/top@v1
```

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: github-actions
    directory: /
    groups:
      deploy-manual:
        patterns: ['someone/deploy', 'someone/upload']
      deploy-security-manual:
        applies-to: security-updates
        patterns: ['someone/deploy', 'someone/upload']
```

```console
$ repolint check --select untested-automerge --output-format concise
action.yml:3:13: untested-automerge: No pull request runs `someone/top`, but its version updates and security updates are merged unseen
Found 1 error.
[1]
```

## A repository that merges its updates by hand

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: github-actions
```

```console
$ sed -i.bak '/auto-merge/,$d' .github/workflows/pr.yml
$ repolint check --select untested-automerge
All checks passed!
```

## A repository whose Dependabot leaves the actions alone

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: npm
```

```console
$ repolint check --select untested-automerge
All checks passed!
```

## Actions that are tested by way of a workflow that two others call

`.github/workflows/nightly.yml`:

```yaml
on: [pull_request_target]
jobs:
  deploy:
    uses: ./.github/workflows/deploy.yml
  again:
    uses: ./.github/workflows/again.yml
```

`.github/dependabot.yml`:

```yaml
updates:
  - package-ecosystem: github-actions
```

```console
$ repolint check --select untested-automerge
All checks passed!
```
