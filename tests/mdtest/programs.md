# When a program is missing or fails

A check that did not run must not look like one that passed.

`README.md`:

```markdown
Hello
```

`run.sh`:

```bash
#!/bin/bash
```

## One that is not installed

```console
$ PATH=$(dirname "$(command -v repolint)") repolint check
repolint: git is not installed
[2]
$ mkdir ../few && ln -s "$(command -v git)" "$(command -v repolint)" ../few
$ PATH=$(realpath ../few) repolint check --select oxfmt
repolint: oxfmt needs npx: install Node.js
[2]
```

## One that fails

npx ends like oxfmt does when it finds something.

`few/npx`:

```bash
#!/bin/bash
echo "npm error code ENOTFOUND" >&2
exit 1
```

```console
$ export PATH=$PWD/few:$PATH; repolint check --select oxfmt
repolint: oxfmt failed: npm error code ENOTFOUND
[2]
$ echo broken > .git/index
$ repolint check 2>&1 | head -n 1 | cut -d: -f1,2
repolint: git failed
[2]
```

## One that fails otherwise than it says it can

`few/npx`:

```bash
#!/bin/bash
echo "it crashed"
[ -z "$WHY" ] || echo "$WHY" >&2
exit 134
```

```console
$ export PATH=$PWD/few:$PATH; repolint check --select oxfmt
repolint: npx failed: it crashed
[2]
$ export PATH=$PWD/few:$PATH; WHY="out of memory" repolint check --select oxfmt
repolint: npx failed: out of memory
[2]
```
