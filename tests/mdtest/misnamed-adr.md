# `misnamed-adr`

## Records with the same number, a gap, and another name

`docs/adr/0001-start.md`:

```markdown
# Start
```

`docs/adr/0002-database.md`:

```markdown
# Database
```

`docs/adr/0002-language.md`:

```markdown
# Language
```

`docs/adr/0003-queue.md`:

```markdown
# Queue
```

`docs/adr/0005-cache.md`:

```markdown
# Cache
```

`docs/adr/0006-Deploy.md`:

```markdown
# Deploy
```

```console
$ repolint check --select misnamed-adr
misnamed-adr: Numbered 0002, expected 0003
 --> docs/adr/0002-language.md
help: Give it the next free number.

misnamed-adr: Numbered 0005, expected 0004
 --> docs/adr/0005-cache.md
help: Give it the next free number.

misnamed-adr: Not called `NNNN-<slug>.md`
 --> docs/adr/0006-Deploy.md
help: With a slug in lower case and hyphens.

Found 3 errors.
[1]
```

## Records in order

A list of them and a template are no records.

`docs/adr/README.md`:

```markdown
# Decisions
```

`docs/adr/template.md`:

```markdown
# Title
```

`docs/adr/0001-start.md`:

```markdown
# Start
```

`docs/adr/0002-data-base2.md`:

```markdown
# Database
```

```console
$ repolint check --select misnamed-adr
All checks passed!
```
