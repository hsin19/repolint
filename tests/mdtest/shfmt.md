# `shfmt`

## Another layout

`run.sh`:

```bash
#!/bin/bash
if true; then
  echo
fi
```

`good.sh`:

```bash
#!/bin/bash
if true; then
	echo
fi
```

```console
$ repolint check --select shfmt
shfmt: [*] Not formatted
 --> run.sh

Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ repolint check --select shfmt --fix
Found 1 error (1 fixed, 0 remaining).
$ cat run.sh
#!/bin/bash
if true; then
	echo
fi
```

## A layout of one's own

`good.sh`:

```bash
#!/bin/bash
case $1 in
  a)
    true \
      && echo
    ;;
esac
```

`run.sh`:

```bash
#!/bin/bash
case $1 in
a)
    true &&
        echo
    ;;
esac
```

`repolint.toml`:

```toml
[shfmt]
args = ["--indent=2", "--case-indent", "--binary-next-line"]
```

```console
$ repolint check --select shfmt --output-format concise
run.sh: shfmt: [*] Not formatted
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ repolint check --select shfmt --fix
Found 1 error (1 fixed, 0 remaining).
$ diff good.sh run.sh
```

### In an `.editorconfig`

`repolint.toml`:

```toml

```

`.editorconfig`:

```text
[*]
indent_style = space
indent_size = 2
switch_case_indent = true
binary_next_line = true
```

```console
$ repolint check --select shfmt --output-format concise
run.sh: shfmt: [*] Not formatted
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
```

## A script that cannot be read

`run.sh`:

```bash
#!/bin/bash
if true; then
```

```console
$ repolint check --select shfmt
shfmt: `then` must be followed by a statement list
 --> run.sh:2:10
  |
2 | if true; then
  |          ^
  |

Found 1 error.
[1]
```
