# `missing-command`

## A Taskfile that lacks one

`Taskfile.yml`:

```yaml
version: '3'

tasks:
  check:
    - task: check:slim
  check:slim:
    - repolint run task lint test
```

```console
$ repolint check --select missing-command
missing-command: There is no `fix`
 --> Taskfile.yml
help: It repairs what can be repaired.

Found 1 error.
[1]
```

## A package that lacks two

`package.json`:

```json
{ "scripts": { "check": "repolint run \"pnpm run\" lint" } }
```

```console
$ repolint check --select missing-command
missing-command: There is no `check:slim`
 --> package.json
help: It is for after every change: all of `check` but the end-to-end tests.

missing-command: There is no `fix`
 --> package.json
help: It repairs what can be repaired.

Found 2 errors.
[1]
```

## A package that lacks the middle one

`package.json`:

```json
{ "scripts": { "check:slim": "repolint run \"pnpm run\" lint", "fix": "pnpm run lint --fix" } }
```

```console
$ repolint check --select missing-command
missing-command: There is no `check`
 --> package.json
help: It is for before a pull request: all that CI runs.

Found 1 error.
[1]
```

## A package that has them

`package.json`:

```json
{
  "scripts": {
    "check:slim": "repolint run \"pnpm run\" lint",
    "check": "pnpm run check:slim && pnpm run test:e2e",
    "fix": "pnpm run lint --fix"
  }
}
```

```console
$ repolint check --select missing-command
All checks passed!
```

## A repository with habits of its own

`package.json`:

```json
{ "scripts": { "test": "vitest" } }
```

```console
$ repolint check --select missing-command
All checks passed!
```
