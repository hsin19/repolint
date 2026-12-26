# `outdated-workflow-list`

`.github/workflows/check.yml`:

```yaml
on: push
```

`.github/workflows/deploy.yml`:

```yaml
on: push
```

## A list that lacks one

`.github/workflows/README.md`:

```markdown
- `check.yml` runs the checks.
```

```console
$ repolint check --select outdated-workflow-list
outdated-workflow-list: `deploy.yml` is not in the list
 --> .github/workflows/README.md
help: Add what `.github/workflows/deploy.yml` is for.

Found 1 error.
[1]
```

## A list with some that are gone

One of another repository is a link, and what is no workflow is somewhere else in this one.

`.github/dependabot.yml`:

```yaml
version: 2
```

`.github/workflows/README.md`:

````markdown
```
check.yml    push → every check
release.yml  tag → build
```

- `deploy.yml` runs what `build.yml` did before.
- **`nightly.yml`** releases.
- [`merge.yml`](https://github.com/someone/actions) merges.
- `dependabot.yml` asks for updates.

| Workflow       |         |
| -------------- | ------- |
| [`canary.yml`] | is gone |
````

```console
$ repolint check --select outdated-workflow-list
outdated-workflow-list: `release.yml` is in the list, but not there
 --> .github/workflows/README.md:3:1
  |
3 | release.yml  tag → build
  | ^^^^^^^^^^^
  |
help: Take it out.

outdated-workflow-list: `nightly.yml` is in the list, but not there
 --> .github/workflows/README.md:7:6
  |
7 | - **`nightly.yml`** releases.
  |      ^^^^^^^^^^^
  |
help: Take it out.

outdated-workflow-list: `canary.yml` is in the list, but not there
  --> .github/workflows/README.md:13:5
   |
13 | | [`canary.yml`] | is gone |
   |     ^^^^^^^^^^
   |
help: Take it out.

Found 3 errors.
[1]
```

## A list with one that ends like another

`.github/workflows/README.md`:

```markdown
- `check.yml` runs the checks.
- `redeploy.yml` is gone.
```

```console
$ repolint check --select outdated-workflow-list
outdated-workflow-list: `deploy.yml` is not in the list
 --> .github/workflows/README.md
help: Add what `.github/workflows/deploy.yml` is for.

outdated-workflow-list: `redeploy.yml` is in the list, but not there
 --> .github/workflows/README.md:2:4
  |
2 | - `redeploy.yml` is gone.
  |    ^^^^^^^^^^^^
  |
help: Take it out.

Found 2 errors.
[1]
```

## A repository without a list

```console
$ repolint check --select outdated-workflow-list
All checks passed!
```
