# `oxfmt`

## Another layout

`table.md`:

```markdown
|a|b|
|-|-|
|long|1|
```

`config.yaml`:

```yaml
a:    "1"
```

`good.json`:

```json
{ "a": 1 }
```

```console
$ repolint check --select oxfmt
oxfmt: [*] Not formatted
 --> config.yaml

oxfmt: [*] Not formatted
 --> table.md

Found 2 errors.
[*] 2 fixable with `--fix`.
[1]
$ repolint check --select oxfmt --fix
Found 2 errors (2 fixed, 0 remaining).
$ cat table.md config.yaml
| a    | b   |
| ---- | --- |
| long | 1   |
a: '1'
```

## A file that cannot be read

`broken.yaml`:

```yaml
a: [1,
```

`other.md`:

```markdown
*  one
```

```console
$ repolint check --select oxfmt
oxfmt: Syntax error: expected a node
 --> broken.yaml:2:1
  |
2 |
  | ^
  |

oxfmt: [*] Not formatted
 --> other.md

Found 2 errors.
[*] 1 fixable with `--fix`.
[1]
```

## Files that are not for it

A project with `vite.shared.ts` formats its own, a lock file belongs to a program, and `.prettierignore` leaves out
what a person chose.

`web/vite.shared.ts`:

```ts
export const fmt = {};
```

`web/package.json`:

```json
{"a":    1}
```

`pnpm-lock.yaml`:

```yaml
lockfileVersion:    "9.0"
```

`.prettierignore`:

```text
drawn.md
```

`drawn.md`:

```markdown
|a|b|
|-|-|
```

```console
$ repolint check --select oxfmt
All checks passed!
```
