# `unexplained-suppression`

## Exceptions without a reason

`script.py`:

```python
import plugins  # noqa: F401
x: int = "a"  # type: ignore[assignment]
```

`run.sh`:

```bash
#!/bin/bash

# shellcheck disable=SC2086,SC2046
echo $1
```

`app.ts`:

```ts
// eslint-disable-next-line no-restricted-imports, @typescript-eslint/no-explicit-any
const a = 1; // @ts-expect-error
/* oxlint-disable no-console */
```

`main.go`:

```go
var x = 1 //nolint:gosec
```

`Program.cs`:

```csharp
#pragma warning disable CS0618
```

```console
$ repolint check --select unexplained-suppression --output-format concise
Program.cs:1:1: unexplained-suppression: An exception without a reason
app.ts:1:1: unexplained-suppression: An exception without a reason
app.ts:2:14: unexplained-suppression: An exception without a reason
app.ts:3:1: unexplained-suppression: An exception without a reason
main.go:1:11: unexplained-suppression: An exception without a reason
run.sh:3:1: unexplained-suppression: An exception without a reason
script.py:1:17: unexplained-suppression: An exception without a reason
script.py:2:15: unexplained-suppression: An exception without a reason
Found 8 errors.
[1]
$ repolint check --select unexplained-suppression | head -7
unexplained-suppression: An exception without a reason
 --> Program.cs:1:1
  |
1 | #pragma warning disable CS0618
  | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
help: Say after it, or on the line above, why the check is wrong here. Without a reason nobody dares to remove it.
[1]
```

## Every way to write one

`script.py`:

```python
import a  #noqa
import b  # noqa: F401,E402
import b  #noqa:F401, E402
import c  #ruff: ignore[F401]
#
# ruff: file-ignore[F401]
d = 1  #type: ignore
e = 1  #pyright: ignore
f = 1  # pyright: ignore[reportMissingImports]
```

`app.ts`:

```ts
//eslint-disable-line
/* eslint-disable no-console */
/* eslint-disable no-alert,no-console */
// @ts-ignore
// @ts-nocheck
//oxlint-disable
//@ts-expect-error
```

`page.svelte`:

```html
<!-- eslint-disable-next-line svelte/no-at-html-tags -->
<!-- repolint: file-ignore[broken-path] -->
```

`main.go`:

```go
// nolint
```

`Program.cs`:

```csharp
#pragma warning disable
```

`run.sh`:

```bash
#!/bin/bash
#shellcheck disable=SC2086
echo #repolint: ignore[shellcheck]
```

`query.sql`:

```sql
-- repolint: ignore[broken-path]
```

`settings.ini`:

```ini
; repolint: ignore[broken-path]
```

`style.css`:

```css
/* repolint: ignore[broken-path] */
```

`code.ts`:

```ts
// repolint: ignore[broken-path]
```

```console
$ repolint check --select unexplained-suppression --output-format concise
Program.cs:1:1: unexplained-suppression: An exception without a reason
app.ts:1:1: unexplained-suppression: An exception without a reason
app.ts:2:1: unexplained-suppression: An exception without a reason
app.ts:3:1: unexplained-suppression: An exception without a reason
app.ts:4:1: unexplained-suppression: An exception without a reason
app.ts:5:1: unexplained-suppression: An exception without a reason
app.ts:6:1: unexplained-suppression: An exception without a reason
app.ts:7:1: unexplained-suppression: An exception without a reason
code.ts:1:1: unexplained-suppression: An exception without a reason
main.go:1:1: unexplained-suppression: An exception without a reason
page.svelte:1:1: unexplained-suppression: An exception without a reason
page.svelte:2:1: unexplained-suppression: An exception without a reason
query.sql:1:1: unexplained-suppression: An exception without a reason
run.sh:2:1: unexplained-suppression: An exception without a reason
run.sh:3:6: unexplained-suppression: An exception without a reason
script.py:1:11: unexplained-suppression: An exception without a reason
script.py:2:11: unexplained-suppression: An exception without a reason
script.py:3:11: unexplained-suppression: An exception without a reason
script.py:4:11: unexplained-suppression: An exception without a reason
script.py:6:1: unexplained-suppression: An exception without a reason
script.py:7:8: unexplained-suppression: An exception without a reason
script.py:8:8: unexplained-suppression: An exception without a reason
script.py:9:8: unexplained-suppression: An exception without a reason
settings.ini:1:1: unexplained-suppression: An exception without a reason
style.css:1:1: unexplained-suppression: An exception without a reason
Found 25 errors.
[1]
```

### And every comment that can say why

`script.py`:

```python
# It registers them.
import a  # noqa
```

`app.ts`:

```ts
// It is a command line program.
/* eslint-disable no-console */
/* The types lack it. */
// @ts-ignore
/*
 * They are wrong.
 */
// @ts-expect-error
/*
 * They are wrong.
 // @ts-expect-error
 */
```

`page.svelte`:

```html
<!-- The text is ours. -->
<!-- eslint-disable-next-line svelte/no-at-html-tags -->
<!--
  The text is ours.
-->
<!-- eslint-disable-next-line svelte/no-at-html-tags -->
```

`main.go`:

```go
// The number is no secret.
// nolint
```

`Program.cs`:

```csharp
// The new one comes later.
#pragma warning disable
```

`run.sh`:

```bash
#!/bin/bash
    # The arguments are words.
    #shellcheck disable=SC2086
```

`query.sql`:

```sql
-- It is for another folder.
-- repolint: ignore[broken-path]
```

`settings.ini`:

```ini
; It is for another folder.
; repolint: ignore[broken-path]
```

`style.css`:

```css
/* repolint: ignore[broken-path] it is for another folder */
```

`code.ts`:

```ts
const a = 1; // repolint: ignore[broken-path] it is for another folder
```

```console
$ repolint check --select unexplained-suppression
All checks passed!
```

## Exceptions that say why

`script.py`:

```python
import plugins  # noqa: F401 -- importing it registers them
# The stub is wrong: https://example.com
x: int = "a"  # type: ignore[assignment]
```

`run.sh`:

```bash
#!/bin/bash
# The arguments are words.
# shellcheck disable=SC2086
echo $1
```

`app.ts`:

```ts
/* eslint-disable no-console -- a command line program */
// @ts-expect-error the types lack it
const a = 1;
```

```console
$ repolint check --select unexplained-suppression
All checks passed!
```

## In a document

A comment there is one of HTML: `#` begins a heading, and `*` an item of a list. What it says to its readers is no
reason either.

`README.md`:

```markdown
# noqa

[one](a.md) <!-- repolint: ignore[broken-path] -->

[two](a.md) <!-- repolint: ignore[broken-path] --> comes later.

## The third comes later

<!-- repolint: ignore[broken-path] -->

[three](a.md)

* The fourth comes later:
<!-- repolint: ignore[broken-path] -->

[four](a.md) <!-- repolint: ignore[broken-path] it comes later -->

<!-- It comes later. -->
<!-- repolint: ignore[broken-path] -->

[five](a.md)

- A list:
  <!--
  It comes later.
  -->
  <!-- repolint: ignore[broken-path] -->
  [six](a.md)

`<!-- repolint: ignore[broken-path] -->` is how to write it.
```

`app.ts`:

```ts
/* eslint-disable no-alert */ alert("It comes later.");
```

```console
$ repolint check --select unexplained-suppression --output-format concise
README.md:3:13: unexplained-suppression: An exception without a reason
README.md:5:13: unexplained-suppression: An exception without a reason
README.md:9:1: unexplained-suppression: An exception without a reason
README.md:14:1: unexplained-suppression: An exception without a reason
app.ts:1:1: unexplained-suppression: An exception without a reason
Found 5 errors.
[1]
```

## Files that nobody wrote

`client.ts`:

```ts
// Code generated by a program. DO NOT EDIT.
/* eslint-disable */
```

```console
$ repolint check --select unexplained-suppression
All checks passed!
```

### Every way to say so

`types.ts`:

```ts
/** @generated by a program */

/* eslint-disable */
```

`Client.cs`:

```csharp
// <auto-generated/>

#pragma warning disable
```

`client.go`:

```go
// Code generated by a program. DO NOT EDIT.

//nolint
```

`lower.go`:

```go
// It is code generated by a program. DO NOT EDIT.

//nolint
```

`pnpm-lock.yaml`:

```yaml
# noqa
```

`web/pnpm-lock.yaml`:

```yaml
# noqa
```

`package-lock.json`:

```json
{ "a": "# noqa" }
```

`go.sum`:

```text
# noqa
```

`uv.lock`:

```text
# noqa
```

```console
$ repolint check --select unexplained-suppression
All checks passed!
```

### Only the first five lines can say that nobody wrote it

`client.ts`:

```ts
/* eslint-disable */
//
//
//
//
// Code generated by a program. DO NOT EDIT.
```

`other.ts`:

```ts
/* eslint-disable */
//
//
//
// Code generated by a program. DO NOT EDIT.
```

```console
$ repolint check --select unexplained-suppression --output-format concise
client.ts:1:1: unexplained-suppression: An exception without a reason
Found 1 error.
[1]
```

## An exception in the first line, and one without quotes

`repolint.toml`:

```toml
ignore = [
  "oxfmt"
]
[per-file-ignores]
Makefile = ["broken-path"]
'docs/*' = ["broken-path"]
```

```console
$ repolint check --select unexplained-suppression --output-format concise
repolint.toml:1:1: unexplained-suppression: An exception without a reason
repolint.toml:5:1: unexplained-suppression: An exception without a reason
repolint.toml:6:1: unexplained-suppression: An exception without a reason
Found 3 errors.
[1]
```

## A table on one line

`repolint.toml`:

```toml
per-file-ignores = { "docs/*" = ["broken-path"] }
```

```console
$ repolint check --select unexplained-suppression --output-format concise
repolint.toml:1:1: unexplained-suppression: An exception without a reason
Found 1 error.
[1]
$ echo 'per-file-ignores . "docs/*" = ["broken-path"]' >repolint.toml
$ repolint check --select unexplained-suppression --output-format concise
repolint.toml:1:1: unexplained-suppression: An exception without a reason
Found 1 error.
[1]
```

## A `#` that says nothing

`repolint.toml`:

```toml
ignore = ["oxfmt"] #

[per-file-ignores]
"docs/#1 is old/*" = ["broken-path"]
"docs/[a]/*" = [
    "broken-path",
    # "shellcheck",
]
'docs/[b] # c/*' = [
    "broken-path", # they come later
]
"docs/\"d\" # e/*" = ["broken-path"]
```

```console
$ repolint check --select unexplained-suppression --output-format concise
repolint.toml:1:1: unexplained-suppression: An exception without a reason
repolint.toml:4:1: unexplained-suppression: An exception without a reason
repolint.toml:5:1: unexplained-suppression: An exception without a reason
repolint.toml:12:1: unexplained-suppression: An exception without a reason
Found 4 errors.
[1]
```

## Exceptions in `repolint.toml`

`repolint.toml`:

```toml
extend = "./standard"
select = ["unexplained-suppression"]
extend-select = ["orphan-readme"]
ignore = ["oxfmt"]

[ per-file-ignores ]
# These show how it was.
"docs/old/*" = ["broken-path"]
"templates/*" = [
  "broken-path", # they are for another folder
]
"drafts/*" = ["broken-path"]
# This is about the next one.
"notes/*" = ["broken-path"]

[shfmt]
args = ["--indent=4"]
```

`standard/repolint.toml`:

```toml
ignore = ["shellcheck"]
```

```console
$ repolint check
unexplained-suppression: An exception without a reason
 --> repolint.toml:4:1
  |
4 | ignore = ["oxfmt"]
  | ^^^^^^^^^^^^^^^^^^
  |
help: Say after it, or on the line above, why the check is wrong here. Without a reason nobody dares to remove it.

unexplained-suppression: An exception without a reason
  --> repolint.toml:12:1
   |
12 | "drafts/*" = ["broken-path"]
   | ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
   |
help: Say after it, or on the line above, why the check is wrong here. Without a reason nobody dares to remove it.

Found 2 errors.
[1]
```
