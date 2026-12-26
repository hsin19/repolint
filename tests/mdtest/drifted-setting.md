# `drifted-setting`

`repolint.toml`:

```toml
[drifted-setting]
required = "shared"
```

`shared/pyproject.toml`:

```toml
[tool.ruff]
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "PT", "DTZ"]
ignore = ["RUF001"]

[tool.mypy]
strict = true
enable_error_code = ["exhaustive-match", "unused-awaitable"]
```

`shared/tsconfig.json`:

```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "verbatimModuleSyntax": true,
    "erasableSyntaxOnly": true
  }
}
```

`strict/pyproject.toml`:

```toml
[tool.ruff]
line-length = 120

[tool.ruff.lint]
select = ["E", "F", "PT", "DTZ", "ANN"]
ignore = ["RUF001", "E731"]

[tool.ruff.format]
quote-style = "single"
```

`loose/pyproject.toml`:

```toml
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F"]
ignore = ["RUF001"]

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
{
  /* Another { one,
  } */
  "$schema": "https://example.com/\"/* no comment",
  "extends": "@tsconfig/svelte/tsconfig.json",
  "compilerOptions": { "strict": true }
}
```

`web/tsconfig.all.json`:

```json
{ "files": [], "references": [{ "path": "./tsconfig.json" }] }
```

## Projects that lack a setting

`tsconfig.json`:

```json
{ "compilerOptions": { "strict": false, "noUncheckedIndexedAccess": true }, "extends": "./web/base.json" }
```

`pyproject.toml`:

```toml
[tool.mypy]
enable_error_code = ["exhaustive-match", "unused-awaitable"]
```

```console
$ repolint check --select drifted-setting
drifted-setting: `mypy.enable_error_code` lacks unused-awaitable
 --> loose/pyproject.toml
help: To change it for all of them, change shared/pyproject.toml.

drifted-setting: `ruff.line-length` has to be 120
 --> loose/pyproject.toml
help: To change it for all of them, change shared/pyproject.toml.

drifted-setting: `ruff.lint.select` lacks PT, DTZ
 --> loose/pyproject.toml
help: To change it for all of them, change shared/pyproject.toml.

drifted-setting: `mypy.strict` has to be true
 --> pyproject.toml
help: To change it for all of them, change shared/pyproject.toml.

drifted-setting: `strict` has to be true
 --> tsconfig.json
help: To change it for all of them, change shared/tsconfig.json.

drifted-setting: `erasableSyntaxOnly` has to be true
 --> web/tsconfig.worker.json
help: To change it for all of them, change shared/tsconfig.json.

drifted-setting: `noUncheckedIndexedAccess` has to be true
 --> web/tsconfig.worker.json
help: To change it for all of them, change shared/tsconfig.json.

drifted-setting: `verbatimModuleSyntax` has to be true
 --> web/tsconfig.worker.json
help: To change it for all of them, change shared/tsconfig.json.

Found 8 errors.
[1]
```

## A project that says something else in their place

`strict/pyproject.toml`:

```toml
[tool]
ruff = 3
```

`loose/pyproject.toml`:

```toml
[tool.ruff]
line-length = "120"
lint = { select = "ALL", ignore = [] }
```

`web/tsconfig.json`:

```json
{ "extends": { "a": "b" }, "compilerOptions": true }
```

`web/tsconfig.worker.json`:

```json
{ "extends": "./nothing.json", "compilerOptions": { "strict": "yes" } }
```

```console
$ repolint check --select drifted-setting --output-format concise
loose/pyproject.toml: drifted-setting: `ruff.line-length` has to be 120
loose/pyproject.toml: drifted-setting: `ruff.lint.ignore` lacks RUF001
loose/pyproject.toml: drifted-setting: `ruff.lint.select` lacks E, F, PT, DTZ
strict/pyproject.toml: drifted-setting: `ruff.line-length` has to be 120
strict/pyproject.toml: drifted-setting: `ruff.lint.ignore` lacks RUF001
strict/pyproject.toml: drifted-setting: `ruff.lint.select` lacks E, F, PT, DTZ
web/tsconfig.json: drifted-setting: `erasableSyntaxOnly` has to be true
web/tsconfig.json: drifted-setting: `noUncheckedIndexedAccess` has to be true
web/tsconfig.json: drifted-setting: `strict` has to be true
web/tsconfig.json: drifted-setting: `verbatimModuleSyntax` has to be true
web/tsconfig.worker.json: drifted-setting: `erasableSyntaxOnly` has to be true
web/tsconfig.worker.json: drifted-setting: `noUncheckedIndexedAccess` has to be true
web/tsconfig.worker.json: drifted-setting: `strict` has to be true
web/tsconfig.worker.json: drifted-setting: `verbatimModuleSyntax` has to be true
Found 14 errors.
[1]
```

## Some that extend each other

The compiler reports that. What they say still counts.

`web/tsconfig.json`:

```json
{ "extends": "./tsconfig.worker.json", "compilerOptions": { "strict": true } }
```

`web/tsconfig.worker.json`:

```json
{ "extends": "./tsconfig.json", "compilerOptions": { "erasableSyntaxOnly": true } }
```

`apps/one/tsconfig.json`:

```json
{ "extends": "../two/tsconfig.json", "compilerOptions": { "strict": true } }
```

`apps/two/tsconfig.json`:

```json
{ "extends": "../three/tsconfig.json", "compilerOptions": { "erasableSyntaxOnly": true } }
```

`apps/three/tsconfig.json`:

```json
{ "extends": "../one/tsconfig.json", "compilerOptions": { "verbatimModuleSyntax": true } }
```

```console
$ rm shared/pyproject.toml
$ repolint check --select drifted-setting --output-format concise
apps/one/tsconfig.json: drifted-setting: `noUncheckedIndexedAccess` has to be true
apps/three/tsconfig.json: drifted-setting: `noUncheckedIndexedAccess` has to be true
apps/two/tsconfig.json: drifted-setting: `noUncheckedIndexedAccess` has to be true
web/tsconfig.json: drifted-setting: `noUncheckedIndexedAccess` has to be true
web/tsconfig.json: drifted-setting: `verbatimModuleSyntax` has to be true
web/tsconfig.worker.json: drifted-setting: `noUncheckedIndexedAccess` has to be true
web/tsconfig.worker.json: drifted-setting: `verbatimModuleSyntax` has to be true
Found 7 errors.
[1]
```

## A folder that has settings for one tool only

```console
$ rm shared/pyproject.toml
$ repolint check --select drifted-setting --output-format concise
web/tsconfig.worker.json: drifted-setting: `erasableSyntaxOnly` has to be true
web/tsconfig.worker.json: drifted-setting: `noUncheckedIndexedAccess` has to be true
web/tsconfig.worker.json: drifted-setting: `verbatimModuleSyntax` has to be true
Found 3 errors.
[1]
$ rm -r shared && mkdir shared
$ repolint check --select drifted-setting
All checks passed!
```
