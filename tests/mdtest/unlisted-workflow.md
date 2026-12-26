# `unlisted-workflow`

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
$ repolint check --select unlisted-workflow
unlisted-workflow: `deploy.yml` is not in the list
 --> .github/workflows/README.md
help: Add what `.github/workflows/deploy.yml` is for.

Found 1 error.
[1]
```

## A repository without a list

```console
$ repolint check --select unlisted-workflow
All checks passed!
```
