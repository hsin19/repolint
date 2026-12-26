# `untested-automerge`

`.github/workflows/pr.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - uses: someone/checkout@v1
      - uses: ./.github/actions/tools
      - uses: ./.github/actions/more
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

## Actions that only the deployment runs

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
help: A green pull request says nothing about it. Put it in a group of .github/dependabot.yml whose name ends in `-manual`, one for each kind (`applies-to: security-updates`).

untested-automerge: No pull request runs `someone/upload/part`, but its security updates are merged unseen
 --> .github/workflows/deploy.yml:9:15
  |
9 |       - uses: someone/upload/part@v1
  |               ^^^^^^^^^^^^^^^^^^^
  |
help: A green pull request says nothing about it. Put it in a group of .github/dependabot.yml whose name ends in `-manual`, one for each kind (`applies-to: security-updates`).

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
        exclude-patterns: ['someone/deploy', 'someone/upload/*']
      deploy-manual:
        patterns: ['*']
      deploy-security-manual:
        applies-to: security-updates
        patterns: ['someone/deploy', 'someone/upload/*']
```

```console
$ repolint check --select untested-automerge
All checks passed!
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
