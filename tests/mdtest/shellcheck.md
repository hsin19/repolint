# `shellcheck`

## A missing quote

`run.sh`:

```bash
#!/bin/bash
echo $1
```

```console
$ repolint check --select shellcheck
shellcheck: SC2086 Double quote to prevent globbing and word splitting.
 --> run.sh:2:6
  |
2 | echo $1
  |      ^^
  |
help: https://www.shellcheck.net/wiki/SC2086

Found 1 error.
[1]
```

## A pipe that fails now and then

`grep` leaves as soon as it has found something. Whether `find` still writes then is a matter of luck.

`run.sh`:

```bash
#!/bin/bash
set -o pipefail
find . | grep -q x
```

```console
$ repolint check --select shellcheck --output-format concise
run.sh:3:10: shellcheck: SC2337 In pipefail mode, the exit code of grep -q/-m/-L is subject to a race. Use a non-pipe input like '< <(cmd)' or '<<<' instead.
Found 1 error.
[1]
```

## A script without an extension, or with another one

The first line says what it is.

`tools/run`:

```bash
#!/usr/bin/env bash
echo $1
```

`tools/posix`:

```sh
#!/bin/sh -e
echo $1
```

`tools/completion.bash`:

```bash
echo $1
```

`tools/other`:

```python
#!/usr/bin/env python3
print("$1")
```

`tools/notes.txt`:

```text
It starts with #!/bin/bash
echo $1
```

```console
$ repolint check --select shellcheck --output-format concise
tools/completion.bash:1:6: shellcheck: SC2086 Double quote to prevent globbing and word splitting.
tools/posix:2:6: shellcheck: SC2086 Double quote to prevent globbing and word splitting.
tools/run:2:6: shellcheck: SC2086 Double quote to prevent globbing and word splitting.
Found 3 errors.
[1]
```

## A script that includes another one

It looks for that one from the script's own folder.

`tools/lib.sh`:

```bash
#!/bin/bash
export greeting=hello
```

`tools/run.sh`:

```bash
#!/bin/bash
source ./lib.sh
echo "$greeting"
```

```console
$ repolint check --select shellcheck
All checks passed!
```

## An exception where ShellCheck looks for it

`run.sh`:

```bash
#!/bin/bash
# The arguments are words.
# shellcheck disable=SC2086
echo $1
```

```console
$ repolint check --select shellcheck
All checks passed!
```

## A finding of more than one line

`run.sh`:

```bash
#!/bin/bash
echo $(
    ls
)
```

```console
$ repolint check --select shellcheck
shellcheck: SC2005 Useless echo? Instead of 'echo $(cmd)', just use 'cmd'.
 --> run.sh:2:6
  |
2 | echo $(
  |      ^
  |
help: https://www.shellcheck.net/wiki/SC2005

shellcheck: SC2046 Quote this to prevent word splitting.
 --> run.sh:2:6
  |
2 | echo $(
  |      ^
  |
help: https://www.shellcheck.net/wiki/SC2046

Found 2 errors.
[1]
```
