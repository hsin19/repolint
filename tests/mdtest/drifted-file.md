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

## The script that runs repolint outside of CI

It has one place. A script of the same name somewhere else is not a copy of it.

`.github/repolint`:

```text
to be written
```

`scripts/repolint`:

```bash
#!/bin/bash
exec repolint check --ignore oxfmt
```

```console
$ repolint check --select drifted-file --fix
Found 1 error (1 fixed, 0 remaining).
$ test -x .github/repolint && head -n 1 .github/repolint
#!/bin/sh
$ tail -n 1 scripts/repolint
exec repolint check --ignore oxfmt
```

### It runs the version that the workflows name

`few/uvx`:

```bash
#!/bin/bash
echo "uvx $*"
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - uses: someone/tool@3d3c42e5aac5ba805825da76410c181273ba90b1 # v1.0.0
      - uses: hsin19/repolint@ce17adb3c60f6720f6e72e218d4b0bd45e3d7ba6 # v0.1.0
```

```console
$ repolint check --select drifted-file --fix
Found 1 error (1 fixed, 0 remaining).
$ export PATH=$PWD/few:$PATH; cd scripts && ../.github/repolint check --select "broken-path"
uvx --quiet --from git+https://github.com/hsin19/repolint@ce17adb3c60f6720f6e72e218d4b0bd45e3d7ba6 repolint check --select broken-path
$ rm .github/workflows/check.yml
$ export PATH=$PWD/few:$PATH; .github/repolint check 2>&1 | sed 's/.*: //' || true
no workflow uses hsin19/repolint at a commit
```
