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

`data/a.json`:

```json
{"a":1}
```

`data/a.jsonc`:

```json
{"a":1} // one
```

`data/a.toml`:

```toml
a=1
```

`data/a.yml`:

```yaml
a:    1
```

```console
$ repolint check --select oxfmt --output-format concise
config.yaml: oxfmt: [*] Not formatted
data/a.json: oxfmt: [*] Not formatted
data/a.jsonc: oxfmt: [*] Not formatted
data/a.toml: oxfmt: [*] Not formatted
data/a.yml: oxfmt: [*] Not formatted
table.md: oxfmt: [*] Not formatted
Found 6 errors.
[*] 6 fixable with `--fix`.
[1]
$ rm -r data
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
$ repolint check --select oxfmt --fix --output-format concise
broken.yaml:2:1: oxfmt: Syntax error: expected a node
Found 2 errors (1 fixed, 1 remaining).
[1]
$ cat other.md
- one
```

## Files that are not for it

A project with `vite.shared.ts` formats its own, a lock file belongs to a program, and `.prettierignore` leaves out
what a person chose. Code is for the tools of its language.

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

`script.js`:

```js
const   a = 1
```

`page.html`:

```html
<p>Hello
</p>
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
