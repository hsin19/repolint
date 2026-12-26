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
 --> repolint.toml:4:1
  |
4 | "docs/*" = ["broken-path"]
  | ^^^^^^^^
  |
help: Remove it.

unused-suppression: `broken-path` finds nothing here
 --> repolint.toml:8:1
  |
8 | 'tests/*' = ["broken-path"]
  | ^^^^^^^^^
  |
help: Remove it.

unused-suppression: `broken-path` finds nothing here
 --> repolint.toml:9:1
  |
9 | Makefile = ["broken-path"]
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

## In a folder of examples

`repolint.toml`:

```toml
[per-file-ignores]
# They show what an exception looks like.
"examples/*" = ["unused-suppression"]
```

`README.md`:

```markdown
Nothing to see.
```

`examples/run.sh`:

```bash
#!/bin/bash
# repolint: ignore[broken-path] it is an example
```

```console
$ repolint check --select broken-path,unused-suppression
All checks passed!
```

## In a table on one line

`repolint.toml`:

```toml
per-file-ignores = { "docs/*" = ["broken-path"] } # They come later.
```

```console
$ repolint check --select broken-path,unused-suppression
broken-path: `docs/setup.md` is not there
 --> README.md:1:17
  |
1 | See [the setup](docs/setup.md).
  |                 ^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

unused-suppression: `broken-path` finds nothing here
 --> repolint.toml:1:22
  |
1 | per-file-ignores = { "docs/*" = ["broken-path"] } # They come later.
  |                      ^^^^^^^^
  |
help: Remove it.

Found 2 errors.
[1]
```

## A pattern that is in other places too

`repolint.toml`:

```toml
extend-select = ["missing-command"]
# Until May this had "docs/*" = and check = as well.

[missing-command.commands]
check = ""

[per-file-ignores]
# They come later. Those with "tests/*" = do too.
"docs/*" = ["broken-path"]
# See above.
"tests/*" = ["broken-path"]
# It is a draft.
check = ["broken-path"]
```

```console
$ repolint check --select broken-path,unused-suppression --output-format concise
README.md:1:17: broken-path: `docs/setup.md` is not there
repolint.toml:9:1: unused-suppression: `broken-path` finds nothing here
repolint.toml:11:1: unused-suppression: `broken-path` finds nothing here
repolint.toml:13:1: unused-suppression: `broken-path` finds nothing here
Found 4 errors.
[1]
$ echo 'per-file-ignores . "docs/*" = ["broken-path"] # They come later.' >repolint.toml
$ repolint check --select broken-path,unused-suppression --output-format concise
README.md:1:17: broken-path: `docs/setup.md` is not there
repolint.toml:1:20: unused-suppression: `broken-path` finds nothing here
Found 2 errors.
[1]
$ echo 'per-file-ignores = { "docs\u002f*" = ["broken-path"] } # They come later.' >repolint.toml
$ repolint check --select broken-path,unused-suppression --output-format concise
README.md:1:17: broken-path: `docs/setup.md` is not there
repolint.toml: unused-suppression: `broken-path` finds nothing here
Found 2 errors.
[1]
```

## In any comment

`run.sh`:

```bash
#!/bin/bash
#repolint: ignore[broken-path] it is for later
```

`code.ts`:

```ts
// repolint: ignore[broken-path] it is for later
```

`style.css`:

```css
/* repolint: ignore[broken-path] it is for later */
```

`page.html`:

```html
<!-- repolint: file-ignore[broken-path] it is for later -->
```

`query.sql`:

```sql
-- repolint: ignore[broken-path] it is for later
```

`settings.ini`:

```ini
; repolint: ignore[ broken-path , ] it is for later
repolint: ignore[broken-path] is no comment
```

```console
$ rm README.md
$ repolint check --select broken-path,unused-suppression --output-format concise
code.ts:1:4: unused-suppression: `broken-path` finds nothing here
page.html:1:6: unused-suppression: `broken-path` finds nothing here
query.sql:1:4: unused-suppression: `broken-path` finds nothing here
run.sh:2:2: unused-suppression: `broken-path` finds nothing here
settings.ini:1:3: unused-suppression: `broken-path` finds nothing here
style.css:1:4: unused-suppression: `broken-path` finds nothing here
Found 6 errors.
[1]
```

## An exception that stays on purpose

`repolint.toml`:

```toml
[per-file-ignores]
# Some branches have these.
"drafts/*" = ["broken-path"]
# So the one above stays.
"repolint.toml" = ["unused-suppression"]
# The setup comes later.
"README.md" = ["broken-path"]
```

```console
$ repolint check --select broken-path,unused-suppression
All checks passed!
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
$ repolint check --select broken-path,unbraced-variable,unused-suppression --output-format concise
All checks passed!
```
