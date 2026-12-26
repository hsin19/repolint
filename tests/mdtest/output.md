# What `repolint check` prints

`docs/long.md`:

```markdown
這一行很長，長到終端機放不下，所以只印出要看的那一段：前面先寫一大段不相關的說明，讓它超過一百一十個字，才看得出來左邊有沒有切掉。接著是[連結](nothing.md)，後面再補上一大段不相關的說明，讓右邊也超出畫面，才看得出來右邊有沒有切掉，也看得出來標記有沒有對準。
	Tabs	before [a link](other.md), 100%
[A link](first.md) at the start of a line that is much longer than a screen is wide, so that only its end is cut, and nothing before the link
A line that is much longer than a screen is wide, with a link at the very end, so that only its start is cut: [a link](last.md)
This line is exactly as wide as there is room for, so nothing is cut. x It has a link at the end: [a](wide.md)
```

## The formats

```console
$ repolint check --select broken-path
broken-path: `nothing.md` is not there
 --> docs/long.md:1:74
  |
1 | …看得出來左邊有沒有切掉。接著是[連結](nothing.md)，後面再補上一大段不相關的說明，讓右邊也超出畫面，才看得出來右…
  |                                       ^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `other.md` is not there
 --> docs/long.md:2:23
  |
2 |  Tabs before [a link](other.md), 100%
  |                       ^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `first.md` is not there
 --> docs/long.md:3:10
  |
3 | [A link](first.md) at the start of a line that is much longer than a screen is wide, so that only its end is c…
  |          ^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `last.md` is not there
 --> docs/long.md:4:120
  |
4 | …hat only its start is cut: [a link](last.md)
  |                                      ^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `wide.md` is not there
 --> docs/long.md:5:103
  |
5 | This line is exactly as wide as there is room for, so nothing is cut. x It has a link at the end: [a](wide.md)
  |                                                                                                       ^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

Found 5 errors.
[1]
$ repolint check --select broken-path --output-format concise
docs/long.md:1:74: broken-path: `nothing.md` is not there
docs/long.md:2:23: broken-path: `other.md` is not there
docs/long.md:3:10: broken-path: `first.md` is not there
docs/long.md:4:120: broken-path: `last.md` is not there
docs/long.md:5:103: broken-path: `wide.md` is not there
Found 5 errors.
[1]
$ repolint check --select broken-path --output-format github
::error title=repolint (broken-path),file=docs/long.md,line=1,col=74,endLine=1,endColumn=83::docs/long.md:1:74: broken-path: `nothing.md` is not there%0A  help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.
::error title=repolint (broken-path),file=docs/long.md,line=2,col=23,endLine=2,endColumn=30::docs/long.md:2:23: broken-path: `other.md` is not there%0A  help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.
::error title=repolint (broken-path),file=docs/long.md,line=3,col=10,endLine=3,endColumn=17::docs/long.md:3:10: broken-path: `first.md` is not there%0A  help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.
::error title=repolint (broken-path),file=docs/long.md,line=4,col=120,endLine=4,endColumn=126::docs/long.md:4:120: broken-path: `last.md` is not there%0A  help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.
::error title=repolint (broken-path),file=docs/long.md,line=5,col=103,endLine=5,endColumn=109::docs/long.md:5:103: broken-path: `wide.md` is not there%0A  help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.
Found 5 errors.
[1]
$ REPOLINT_OUTPUT_FORMAT=concise repolint check --select broken-path
docs/long.md:1:74: broken-path: `nothing.md` is not there
docs/long.md:2:23: broken-path: `other.md` is not there
docs/long.md:3:10: broken-path: `first.md` is not there
docs/long.md:4:120: broken-path: `last.md` is not there
docs/long.md:5:103: broken-path: `wide.md` is not there
Found 5 errors.
[1]
$ repolint check --select broken-path --output-format json
repolint: there is no output format `json`, only full, concise, github
[2]
```

## A finding about a whole file

`few/npx`:

```bash
#!/bin/bash
echo README.md
exit 1
```

`README.md`:

```markdown
Hello
```

```console
$ export PATH=$PWD/few:$PATH; repolint check --select oxfmt
oxfmt: [*] Not formatted
 --> README.md

Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ export PATH=$PWD/few:$PATH; repolint check --select oxfmt --output-format concise
README.md: oxfmt: [*] Not formatted
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ export PATH=$PWD/few:$PATH; repolint check --select oxfmt --output-format github
::error title=repolint (oxfmt),file=README.md::README.md: oxfmt: Not formatted
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
```

## From a folder further down

```console
$ cd docs && repolint check --select broken-path --output-format concise
docs/long.md:1:74: broken-path: `nothing.md` is not there
docs/long.md:2:23: broken-path: `other.md` is not there
docs/long.md:3:10: broken-path: `first.md` is not there
docs/long.md:4:120: broken-path: `last.md` is not there
docs/long.md:5:103: broken-path: `wide.md` is not there
Found 5 errors.
[1]
```

## Outside of a repository

```console
$ cd .. && repolint check
repolint: this is not a git repository
[2]
```

## Without a command

```console
$ repolint 2>/dev/null
[2]
```

## A list that ends with a comma

```console
$ repolint check --select broken-path, --ignore ,broken-path
All checks passed!
```

## Rules that do not exist

```console
$ repolint check --select broken-path,no-such-rule
repolint: --select: there is no rule `no-such-rule`; `repolint rule` lists them all
[2]
$ repolint check --ignore no-such-rule
repolint: --ignore: there is no rule `no-such-rule`; `repolint rule` lists them all
[2]
```
