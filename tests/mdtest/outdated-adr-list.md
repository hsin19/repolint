# `outdated-adr-list`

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
$ repolint check --select outdated-adr-list
outdated-adr-list: ADR 0002 is not in the list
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
$ repolint check --select outdated-adr-list
outdated-adr-list: ADR 0001 is not in the list
 --> docs/adr/README.md
help: Add its number and title.

Found 1 error.
[1]
```

## A list with one that is gone

A year is no record, and neither is a number that stands elsewhere.

`README.md`:

```markdown
Decisions since 2026 are in [`docs/adr/`](docs/adr/): 0001 start, 0002 database, 0003 cache.

The key has mode 0600, as ADR 0002 says.
```

```console
$ repolint check --select outdated-adr-list
outdated-adr-list: ADR 0003 is in the list, but not there
 --> README.md:1:82
  |
1 | Decisions since 2026 are in [`docs/adr/`](docs/adr/): 0001 start, 0002 database, 0003 cache.
  |                                                                                  ^^^^
  |
help: Take it out.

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
$ repolint check --select outdated-adr-list
All checks passed!
```
