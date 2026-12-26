# `drifted-file`

## A copy that was changed

`web/eslint.shared.js`:

```js
export default [];
```

`web/eslint.config.js`:

```js
export default [];
```

```console
$ repolint check --select drifted-file
drifted-file: [*] Not the copy that repolint brings
 --> web/eslint.shared.js
help: Change it in hsin19/repolint, for all of them. What only this repository needs goes in a file of its own, on top of it.

Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ repolint check --select drifted-file --fix
Found 1 error (1 fixed, 0 remaining).
$ grep -c hsin19/repolint web/eslint.shared.js
1
```
