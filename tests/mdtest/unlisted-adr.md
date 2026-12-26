# `unlisted-adr`

`docs/adr/0001-start.md`:

```markdown
# Start
```

`docs/adr/0002-database.md`:

```markdown
# Database
```

## A list that lacks one

`README.md`:

```markdown
Decisions are in [`docs/adr/`](docs/adr/): 0001 start.
```

```console
$ repolint check --select unlisted-adr
unlisted-adr: ADR 0002 is not in the list
 --> README.md
help: Add its number and title.

Found 1 error.
[1]
```

## A list next to them that lacks one

`docs/adr/README.md`:

```markdown
- [0002](0002-database.md) database
```

```console
$ repolint check --select unlisted-adr
unlisted-adr: ADR 0001 is not in the list
 --> docs/adr/README.md
help: Add its number and title.

Found 1 error.
[1]
```

## A complete list, and a document that lists none

`README.md`:

```markdown
Copyright 2026
```

`docs/adr/README.md`:

```markdown
- [0001](0001-start.md) start
- [0002](0002-database.md) database
```

```console
$ repolint check --select unlisted-adr
All checks passed!
```
