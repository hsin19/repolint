# The examples in the README

`tests/test_readme.py` compares them with these.

## Two places that do not agree

All rules are on, and nothing else is wrong.

`README.md`:

````markdown
# Shop

Sells things.

## Getting started

You need Docker.

```bash
docker compose up
```

Read [the setup](docs/install.md) first.
````

`compose.yaml`:

```yaml
services:
  database:
    image: postgres:18.7
```

`tests/database.go`:

```go
const image = "postgres:18.6"
```

```console
$ repolint check
broken-path: `docs/install.md` is not there
  --> README.md:13:18
   |
13 | Read [the setup](docs/install.md) first.
   |                  ^^^^^^^^^^^^^^^
   |
help: Name the file that took its place, or take it out. One in another repository begins with the name of that one.

mismatched-version: `postgres` is 18.6 here and 18.7 in compose.yaml:3
 --> tests/database.go:1:25
  |
1 | const image = "postgres:18.6"
  |                         ^^^^
  |
help: Only one of them can be what runs. Move them together.

Found 2 errors.
[1]
```

## A variable without braces

`run.sh`:

```bash
#!/bin/bash
echo "$HOME中文"
```

```console
$ repolint check --select unbraced-variable --output-format concise
run.sh:2:7: unbraced-variable: `$HOME` is followed by a character that is not ASCII
Found 1 error.
[1]
```
