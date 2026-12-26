# `shfmt`

## Another layout

`run.sh`:

```bash
#!/bin/bash
if true; then
  echo
fi
case $1 in
a) echo ;;
esac
```

`good.sh`:

```bash
#!/bin/bash
if true; then
    echo
fi
true \
    && echo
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
case $1 in
    a) echo ;;
esac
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
