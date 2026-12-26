# `unused-suppression`

`README.md`:

```markdown
See [the setup](docs/setup.md).
```

## Exceptions that nothing needs any more

`repolint.toml`:

```toml
[per-file-ignores]
# They came from elsewhere.
"docs/*" = ["broken-path"]
# It is a draft.
"README.md" = ["broken-path", "oxfmt"]
# There are none yet.
'tests/*' = ["broken-path"]
Makefile = ["broken-path"]
```

`run.sh`:

```bash
#!/bin/bash
# repolint: ignore[unbraced-variable] it is for bash 5
echo "$HOME"
echo "$HOME中文" # repolint: ignore[unbraced-variable, no-such-rule] it is for bash 5
```

```console
$ repolint check --select broken-path,unbraced-variable,unused-suppression
unused-suppression: `broken-path` finds nothing here
 --> repolint.toml:3:1
  |
3 | "docs/*" = ["broken-path"]
  | ^^^^^^^^
  |
help: Remove it.

unused-suppression: `broken-path` finds nothing here
 --> repolint.toml:7:1
  |
7 | 'tests/*' = ["broken-path"]
  | ^^^^^^^^^
  |
help: Remove it.

unused-suppression: `broken-path` finds nothing here
 --> repolint.toml:8:1
  |
8 | Makefile = ["broken-path"]
  | ^^^^^^^^
  |
help: Remove it.

unused-suppression: `unbraced-variable` finds nothing here
 --> run.sh:2:3
  |
2 | # repolint: ignore[unbraced-variable] it is for bash 5
  |   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
help: Remove it.

unused-suppression: There is no rule `no-such-rule`
 --> run.sh:4:18
  |
4 | echo "$HOME中文" # repolint: ignore[unbraced-variable, no-such-rule] it is for bash 5
  |                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
help: Remove it.

Found 5 errors.
[1]
```

## Exceptions of rules that do not run

`run.sh`:

```bash
#!/bin/bash
# repolint: file-ignore[unbraced-variable] it is for bash 5
```

```console
$ repolint check --select unused-suppression
All checks passed!
```

## A document that shows how to write one

`docs/setup.md`:

````markdown
Write `<!-- repolint: ignore[broken-path] -->`, or in a script:

```bash
# repolint: ignore[unbraced-variable]
```
````

```console
$ repolint check --select unbraced-variable,unused-suppression
All checks passed!
```
