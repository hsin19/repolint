# Settings that several repositories share

`extend` names a file to start from, or the folder with a `repolint.toml`.

`standard/repolint.toml`:

```toml
extend-select = ["orphan-readme", "drifted-file"]
ignore = ["mismatched-version", "oxfmt"]

[per-file-ignores]
"old/*" = ["broken-path"]

[drifted-file]
originals = "copied"

[shfmt]
args = ["--indent=2"]
```

`standard/copied/shared.js`:

```js
export default 1;
```

`shared.js`:

```js
export default 2;
```

`docs/README.md`:

```markdown
[gone](gone.md)
```

`old/notes.md`:

```markdown
[gone](gone.md)
```

`run.sh`:

```bash
#!/bin/bash
if true; then
	echo
fi
```

## A folder

What it says for a path is as seen from there.

`repolint.toml`:

```toml
extend = "./standard"
```

```console
$ repolint check --output-format concise
docs/README.md: orphan-readme: No other document leads here
docs/README.md:1:8: broken-path: `gone.md` is not there
run.sh: shfmt: [*] Not formatted
shared.js: drifted-file: [*] Not the same as the original
Found 4 errors.
[*] 2 fixable with `--fix`.
[1]
$ repolint check --select drifted-file
drifted-file: [*] Not the same as the original
 --> shared.js
help: Change standard/copied/shared.js, for all that have a copy. What only this repository needs goes in a file of its own, on top of it.

Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ sed -i.bak 's|./standard|./standard/repolint.toml|' repolint.toml
$ repolint check --output-format concise | tail -2
Found 4 errors.
[*] 2 fixable with `--fix`.
[1]
```

### Somewhere else on this computer

```console
$ mkdir home && mv standard home
$ echo 'extend = "~/standard"' >repolint.toml && HOME=$PWD/home repolint check --select drifted-file --output-format concise
shared.js: drifted-file: [*] Not the same as the original
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ printf '[drifted-file]\noriginals = "~/standard/copied"\n' >repolint.toml && HOME=$PWD/home repolint check --select drifted-file --output-format concise
shared.js: drifted-file: [*] Not the same as the original
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ echo "extend = \"$PWD/home/standard\"" >repolint.toml && repolint check --select drifted-file --output-format concise
shared.js: drifted-file: [*] Not the same as the original
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
```

### An exception that this repository does not need

One of its own would be reported.

```console
$ rm -r old
$ repolint check --output-format concise | tail -2
Found 4 errors.
[*] 2 fixable with `--fix`.
[1]
```

## What the repository says on top of it

`repolint.toml`:

```toml
extend = "standard/"
extend-select = ["oxfmt"]
# It has its own.
ignore = ["drifted-file"]

[per-file-ignores]
# They come later.
"docs/*" = ["broken-path"]

[shfmt]
args = ["--indent=0"]
```

```console
$ repolint check --output-format concise
docs/README.md: orphan-readme: No other document leads here
Found 1 error.
[1]
```

## A selection of its own

It takes the place of all that the other says about rules. The options stay.

`repolint.toml`:

```toml
extend = "standard/"
select = ["shfmt", "broken-path", "unused-suppression"]
```

```console
$ repolint check --output-format concise
docs/README.md:1:8: broken-path: `gone.md` is not there
run.sh: shfmt: [*] Not formatted
Found 2 errors.
[*] 1 fixable with `--fix`.
[1]
```

## One that extends another

`team/repolint.toml`:

```toml
extend = "../standard"
extend-select = ["mismatched-version"]
```

`team/compose.yaml`:

```yaml
image: postgres:18.7
```

`compose.yaml`:

```yaml
image: postgres:18.6
```

`.github/repolint.toml`:

```toml
extend = "../team"
```

```console
$ repolint check --output-format concise
compose.yaml:1:17: mismatched-version: `postgres` is 18.6 here and 18.7 in team/compose.yaml:1
docs/README.md: orphan-readme: No other document leads here
docs/README.md:1:8: broken-path: `gone.md` is not there
run.sh: shfmt: [*] Not formatted
shared.js: drifted-file: [*] Not the same as the original
Found 5 errors.
[*] 2 fixable with `--fix`.
[1]
$ echo 'extend = "../.github"' > team/repolint.toml
$ repolint check
repolint: .github/repolint.toml extends itself
[2]
```

## What makes no sense

`repolint.toml`:

```toml
extend = "standard"
```

```console
$ repolint check
repolint: repolint.toml: extend: repolint brings no `standard`, only hsin19. A path has a slash: ./standard
[2]
$ echo 'extend = "./docs"' > repolint.toml
$ repolint check
repolint: repolint.toml: extend: there is no docs/repolint.toml
[2]
$ echo 'extend = ["./standard"]' > repolint.toml
$ repolint check
repolint: repolint.toml: extend has to be a string
[2]
$ echo 'extend = "./standard"' > repolint.toml && echo 'select = ["all"]' > standard/repolint.toml
$ repolint check
repolint: standard/repolint.toml: select: there is no rule `all`; `repolint rule` lists them all
[2]
$ printf '[drifted-file]\noriginals = "nothing"' > standard/repolint.toml
$ repolint check
repolint: standard/repolint.toml: [drifted-file] originals: there is no folder standard/nothing
[2]
```
