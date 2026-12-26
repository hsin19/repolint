# What `repolint check` prints

`docs/long.md`:

```markdown
這一行很長，長到終端機放不下，所以只印出要看的那一段：前面先寫一大段不相關的說明，讓它超過一百一十個字，才看得出來左邊有沒有切掉。接著是[連結](nothing.md)，後面再補上一大段不相關的說明，讓右邊也超出畫面，才看得出來右邊有沒有切掉，也看得出來標記有沒有對準。
	Tabs	before [a link](other.md), 100%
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
help: Name the file that took its place, or take it out.

broken-path: `other.md` is not there
 --> docs/long.md:2:23
  |
2 |  Tabs before [a link](other.md), 100%
  |                       ^^^^^^^^
  |
help: Name the file that took its place, or take it out.

Found 2 errors.
[1]
$ repolint check --select broken-path --output-format concise
docs/long.md:1:74: broken-path: `nothing.md` is not there
docs/long.md:2:23: broken-path: `other.md` is not there
Found 2 errors.
[1]
$ repolint check --select broken-path --output-format github
::error title=repolint (broken-path),file=docs/long.md,line=1,col=74,endLine=1,endColumn=83::docs/long.md:1:74: broken-path: `nothing.md` is not there%0A  help: Name the file that took its place, or take it out.
::error title=repolint (broken-path),file=docs/long.md,line=2,col=23,endLine=2,endColumn=30::docs/long.md:2:23: broken-path: `other.md` is not there%0A  help: Name the file that took its place, or take it out.
Found 2 errors.
[1]
$ REPOLINT_OUTPUT_FORMAT=concise repolint check --select broken-path
docs/long.md:1:74: broken-path: `nothing.md` is not there
docs/long.md:2:23: broken-path: `other.md` is not there
Found 2 errors.
[1]
$ repolint check --select broken-path --output-format json
repolint: there is no output format `json`, only full, concise, github
[2]
```

## From a folder further down

```console
$ cd docs && repolint check --select broken-path --output-format concise
docs/long.md:1:74: broken-path: `nothing.md` is not there
docs/long.md:2:23: broken-path: `other.md` is not there
Found 2 errors.
[1]
```

## Outside of a repository

```console
$ cd .. && repolint check
repolint: this is not a git repository
[2]
```

## A program that is missing

```console
$ mkdir ../few && ln -s "$(command -v git)" "$(command -v repolint)" ../few
$ PATH=$(realpath ../few) repolint check --select oxfmt
repolint: oxfmt needs npx: install Node.js
[2]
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
