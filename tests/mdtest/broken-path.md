# `broken-path`

`docs/setup.md`:

```markdown
# Setup
```

`scripts/run.sh`:

```bash
#!/bin/bash
```

`services/web/scripts/build.sh`:

```bash
#!/bin/bash
```

## A path that is not there

`README.md`:

```markdown
Read [the setup](docs/install.md#first), and run `scripts/start.sh` or `services/api/`.

[setup]: docs/other.md
<img src="docs/picture.png" />
<a href="docs/more.md">more</a>
```

`docs/deploy.md`:

```markdown
See [setup](docs/setup.md), and [the rest](../services/web/deploy.md).
```

`docs/build.md`:

```markdown
`scripts/Dockerfile` and `services/web/Makefile` build it.
```

```console
$ repolint check --select broken-path
broken-path: `docs/install.md#first` is not there
 --> README.md:1:18
  |
1 | Read [the setup](docs/install.md#first), and run `scripts/start.sh` or `services/api/`.
  |                  ^^^^^^^^^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `scripts/start.sh` is not there
 --> README.md:1:51
  |
1 | Read [the setup](docs/install.md#first), and run `scripts/start.sh` or `services/api/`.
  |                                                   ^^^^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `services/api/` is not there
 --> README.md:1:73
  |
1 | Read [the setup](docs/install.md#first), and run `scripts/start.sh` or `services/api/`.
  |                                                                         ^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `docs/other.md` is not there
 --> README.md:3:10
  |
3 | [setup]: docs/other.md
  |          ^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `docs/picture.png` is not there
 --> README.md:4:11
  |
4 | <img src="docs/picture.png" />
  |           ^^^^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `docs/more.md` is not there
 --> README.md:5:10
  |
5 | <a href="docs/more.md">more</a>
  |          ^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `scripts/Dockerfile` is not there
 --> docs/build.md:1:2
  |
1 | `scripts/Dockerfile` and `services/web/Makefile` build it.
  |  ^^^^^^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `services/web/Makefile` is not there
 --> docs/build.md:1:27
  |
1 | `scripts/Dockerfile` and `services/web/Makefile` build it.
  |                           ^^^^^^^^^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `docs/setup.md` is not there
 --> docs/deploy.md:1:13
  |
1 | See [setup](docs/setup.md), and [the rest](../services/web/deploy.md).
  |             ^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

broken-path: `../services/web/deploy.md` is not there
 --> docs/deploy.md:1:44
  |
1 | See [setup](docs/setup.md), and [the rest](../services/web/deploy.md).
  |                                            ^^^^^^^^^^^^^^^^^^^^^^^^^
  |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

Found 10 errors.
[1]
```

## A path that is there

Links start from the document. In backticks a path can start from the root, from the document, or from a folder that
the text is about.

`README.md`:

```markdown
Read [the setup](docs/setup.md#first), run `scripts/run.sh` and `./scripts/run.sh:12`, or see `services/web/`.
The web service has a `scripts/build.sh` of its own.
[Issues](../../issues), [a page](https://example.com/docs/x.md), [below](#below), [absolute](/docs/nothing.md),
[mail](mailto:someone@example.com), [without its ending](docs/setup), [the other one](docs/guide).
```

`docs/guide.mdx`:

```text
# Guide
```

`services/web/README.md`:

```markdown
`scripts/build.sh` builds it, `../../docs/setup.md` sets it up. [Up](../../README.md)
```

```console
$ repolint check --select broken-path
All checks passed!
```

## What only looks like a path

A placeholder, a name with a slash or without, a command, and everything in a code block or in another file.

`scripts/help.sh`:

```bash
#!/bin/bash
echo "[x](docs/nothing.md)"
```

`README.md`:

````markdown
`scripts/<name>.sh`, `scripts/*.sh`, `scripts/...`, `docs/setup`, `scripts/run.sh --all`, `owner/repository`,
`application/json`, `images/postgres:18`, `scripts`, `setup.md`, `elsewhere/setup.md`, `./elsewhere/setup.md`,
`scripts/.../run.sh`, [placeholder](address)

```bash
cat docs/nothing.md
echo "[x](docs/nothing.md)"
```

1. In a list:

   ```markdown
   [x](docs/nothing.md)
   ```

2. ```markdown
   [x](docs/nothing.md)
   ```

- ```markdown
  [x](docs/nothing.md)
  ```

> ```markdown
> [x](docs/nothing.md)
> ```

~~~
[x](docs/nothing.md)
~~~

~~~~markdown
```bash
~~~
[x](docs/nothing.md)
~~~~ not the end
[x](docs/nothing.md)
~~~~~
````

```console
$ repolint check --select broken-path
All checks passed!
```

## A path after a code block

Its last line may end with spaces.

`README.md`:

````markdown
```bash
echo
echo
```  

[x](docs/nothing.md)
````

```console
$ repolint check --select broken-path --output-format concise
README.md:6:5: broken-path: `docs/nothing.md` is not there
Found 1 error.
[1]
```

## A file that git ignores

It is there on the computer that uses it.

`.gitignore`:

```text
.env
/data/
```

`README.md`:

```markdown
Put the token in `scripts/.env`. The database is in [data](data/main.db), next to `docs/data.md`.
All of it is in [this folder](data).
```

```console
$ repolint check --select broken-path --output-format concise
README.md:1:84: broken-path: `docs/data.md` is not there
Found 1 error.
[1]
```

## What was there at the time

In a decision record and a changelog only the links have to work.

`docs/adr/0001-start.md`:

```markdown
It was `scripts/old.sh`, now in [the old one](../../scripts/old.sh).
```

`CHANGELOG.md`:

```markdown
- Removed `scripts/old.sh`
```

`services/web/CHANGELOG`:

```text
- Removed `scripts/old.sh`
```

`services/web/CHANGELOG-2025.md`:

```markdown
- Removed `scripts/old.sh`
```

`adr/1.md`:

```markdown
It was `scripts/old.sh`.
```

`docs/adrs/1.md`:

```markdown
It was `scripts/old.sh`.
```

`decisions/1.md`:

```markdown
It was `scripts/old.sh`.
```

```console
$ repolint check --select broken-path --output-format concise
docs/adr/0001-start.md:1:47: broken-path: `../../scripts/old.sh` is not there
Found 1 error.
[1]
```
