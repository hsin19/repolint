# `missing-command`

`repolint.toml`:

```toml
[missing-command.commands]
check = "It is for before a pull request."
fix = "It repairs what can be repaired."
```

## A Taskfile that lacks one

`Taskfile.yml`:

```yaml
version: '3'

tasks:
  check:
    - ruff check
```

```console
$ repolint check --select missing-command
missing-command: There is no `fix`
 --> Taskfile.yml
help: It repairs what can be repaired.

Found 1 error.
[1]
```

## A package that lacks both

`package.json`:

```json
{ "name": "shop" }
```

```console
$ repolint check --select missing-command
missing-command: There is no `check`
 --> package.json
help: It is for before a pull request.

missing-command: There is no `fix`
 --> package.json
help: It repairs what can be repaired.

Found 2 errors.
[1]
```

## A package that has them

`package.json`:

```json
{ "scripts": { "check": "eslint .", "fix": "eslint . --fix" } }
```

```console
$ repolint check --select missing-command
All checks passed!
```

## A Taskfile next to a package

The commands are in the one that has more of them.

`Taskfile.yml`:

```yaml
tasks:
  deploy: docker compose up
```

`package.json`:

```json
{ "scripts": { "check": "eslint ." } }
```

```console
$ repolint check --select missing-command --output-format concise
package.json: missing-command: There is no `fix`
Found 1 error.
[1]
```

## No such file, or a broken one

```console
$ repolint check --select missing-command
All checks passed!
$ echo 'tasks: [' > Taskfile.yml
$ repolint check --select missing-command
All checks passed!
```
