# `drifted-file`

`repolint.toml`:

```toml
[drifted-file]
originals = "shared"
```

`shared/eslint.shared.js`:

```js
export default ["the rules that all have"];
```

`shared/scripts/check`:

```bash
#!/bin/sh
echo "What all of them run"
```

## Copies that were changed

One at the top of the folder is for every file of that name. One in a folder of its own is for that place.

`web/eslint.shared.js`:

```js
export default [];
```

`web/eslint.config.js`:

```js
export default [];
```

`admin/eslint.shared.js`:

```js
export default ["the rules that all have"];
```

`scripts/check`:

```text
to be written
```

`web/scripts/check`:

```text
another one
```

`check`:

```text
another one
```

```console
$ repolint check --select drifted-file
drifted-file: [*] Not the same as the original
 --> scripts/check
help: Change shared/scripts/check, for all that have a copy. What only this repository needs goes in a file of its own, on top of it.

drifted-file: [*] Not the same as the original
 --> web/eslint.shared.js
help: Change shared/eslint.shared.js, for all that have a copy. What only this repository needs goes in a file of its own, on top of it.

Found 2 errors.
[*] 2 fixable with `--fix`.
[1]
$ repolint check --select drifted-file --fix
Found 2 errors (2 fixed, 0 remaining).
$ cat web/eslint.shared.js && scripts/check
export default ["the rules that all have"];
What all of them run
$ cat web/eslint.config.js web/scripts/check check
export default [];
another one
another one
```

## A repository without any

```console
$ repolint check --select drifted-file
All checks passed!
```

## Without originals

```console
$ rm repolint.toml
$ repolint check --select drifted-file
repolint: drifted-file needs `originals`, under [drifted-file] in repolint.toml
[2]
```
