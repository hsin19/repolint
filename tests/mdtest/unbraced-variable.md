# `unbraced-variable`

## Chinese after a variable

`run.sh`:

```bash
#!/bin/bash
echo "$HOME中文"
echo "完成：$name，共 $count 個"
$HOME中文
```

```console
$ repolint check --select unbraced-variable
unbraced-variable: `$HOME` is followed by a character that is not ASCII
 --> run.sh:2:7
  |
2 | echo "$HOME中文"
  |       ^^^^^
  |
help: macOS's bash 3.2 takes it for a part of the name. Write `${HOME}`.

unbraced-variable: `$name` is followed by a character that is not ASCII
 --> run.sh:3:10
  |
3 | echo "完成：$name，共 $count 個"
  |             ^^^^^
  |
help: macOS's bash 3.2 takes it for a part of the name. Write `${name}`.

unbraced-variable: `$HOME` is followed by a character that is not ASCII
 --> run.sh:4:1
  |
4 | $HOME中文
  | ^^^^^
  |
help: macOS's bash 3.2 takes it for a part of the name. Write `${HOME}`.

Found 3 errors.
[1]
```

## What the shell reads well

`run.sh`:

```bash
#!/bin/bash
# $HOME中文
    # $HOME中文
echo "${HOME}中文" "\$HOME中文" "$HOME 中文"
```

```console
$ repolint check --select unbraced-variable
All checks passed!
```
