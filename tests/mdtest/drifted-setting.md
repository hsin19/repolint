# `drifted-setting`

`strict/pyproject.toml`:

```toml
[tool.ruff]
line-length = 120

[tool.ruff.lint]
select = ["E", "W", "F", "UP", "B", "SIM", "I", "N", "RUF", "PT", "DTZ", "ANN"]
ignore = ["RUF001", "RUF002", "RUF003", "E731"]

[tool.ruff.format]
quote-style = "single"
```

`loose/pyproject.toml`:

```toml
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "W", "F", "UP", "B", "SIM", "I", "N", "RUF"]
ignore = ["RUF001", "RUF002", "RUF003"]

[tool.mypy]
strict = true
enable_error_code = ["exhaustive-match"]
```

`web/tsconfig.json`:

```json
{
  // "A comment"
  "extends": ["./base", "@tsconfig/svelte/tsconfig.json"],
  "compilerOptions": { "strict": true, "noUncheckedIndexedAccess": true, "types": [] },
}
```

`web/base.json`:

```json
{ "compilerOptions": { "verbatimModuleSyntax": true, "erasableSyntaxOnly": true } }
```

`web/tsconfig.worker.json`:

```json
{ "extends": "@tsconfig/svelte/tsconfig.json", "compilerOptions": { "strict": true } }
```

`web/tsconfig.all.json`:

```json
{ "files": [], "references": [{ "path": "./tsconfig.json" }] }
```

## Projects that lack a setting

`Taskfile.yml`:

```yaml
tasks:
  check:slim: repolint run task lint
```

```console
$ repolint check --select drifted-setting
drifted-setting: `mypy.enable_error_code` lacks ignore-without-code, unused-awaitable
 --> loose/pyproject.toml
help: The repositories agreed on it. Change it in hsin19/repolint, for all of them.

drifted-setting: `ruff.line-length` has to be 120
 --> loose/pyproject.toml
help: The repositories agreed on it. Change it in hsin19/repolint, for all of them.

drifted-setting: `ruff.lint.select` lacks PT, DTZ
 --> loose/pyproject.toml
help: The repositories agreed on it. Change it in hsin19/repolint, for all of them.

drifted-setting: `erasableSyntaxOnly` has to be true
 --> web/tsconfig.worker.json
help: The repositories agreed on it. Change it in hsin19/repolint, for all of them.

drifted-setting: `noUncheckedIndexedAccess` has to be true
 --> web/tsconfig.worker.json
help: The repositories agreed on it. Change it in hsin19/repolint, for all of them.

drifted-setting: `verbatimModuleSyntax` has to be true
 --> web/tsconfig.worker.json
help: The repositories agreed on it. Change it in hsin19/repolint, for all of them.

Found 6 errors.
[1]
```

## A repository with habits of its own

```console
$ repolint check --select drifted-setting
All checks passed!
```
