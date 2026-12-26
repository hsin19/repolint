# `orphan-readme`

`services/web/README.md`:

```markdown
# Web
```

`services/api/README.md`:

```markdown
# API, see [`services/api/`](.)
```

`tools/README.md`:

```markdown
# Tools
```

`.github/README.md`:

```markdown
# Front page
```

`README.md`:

```markdown
[web](services/web/README.md) and `tools/`, but not the folder of the `api`
```

## A README that nothing leads to

`Taskfile.yml`:

```yaml
tasks:
  check:slim: repolint run task lint
```

```console
$ repolint check --select orphan-readme
orphan-readme: No other document leads here
 --> services/api/README.md
help: Link to it from the README of a folder above.

Found 1 error.
[1]
```

## A repository with habits of its own

```console
$ repolint check --select orphan-readme
All checks passed!
```
