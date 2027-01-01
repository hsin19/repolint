# The standard `hsin19`

What the repositories of [hsin19](https://github.com/hsin19) have in common. It is in `src/repolint/standards/hsin19`,
and nothing else in repolint knows about it.

`repolint.toml`:

```toml
extend = "hsin19"
```

## The rules it adds

`package.json`:

```json
{ "scripts": { "check": "pnpm run lint" } }
```

`web/README.md`:

```markdown
# Web
```

`web/src/cart.spec.ts`:

```ts
// 購物車
```

`web/vite.shared.ts`:

```ts
export const fmt = {};
```

`web/tsconfig.json`:

```json
{ "compilerOptions": { "strict": true, "verbatimModuleSyntax": true, "erasableSyntaxOnly": true } }
```

`tools/pyproject.toml`:

```toml
[tool.mypy]
strict = false
enable_error_code = ["exhaustive-match", "ignore-without-code", "unused-awaitable"]
```

`.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    groups:
      deploy-manual:
        patterns: ['actions/checkout']
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
permissions: {}
jobs:
  merge:
    uses: hsin19/actions/.github/workflows/dependabot-automerge.yml@v1
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - run: pnpm run test
```

`.github/workflows/deploy.yml`:

```yaml
on: push
permissions: {}
jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
```

```console
$ repolint check --output-format concise --ignore oxfmt,unpinned-action
.github/dependabot.yml:6:20: automerged-security-update: `deploy-manual` holds back version updates of `actions/checkout`, but not security updates
.github/workflows/check.yml:10:14: ci-only-check: `check` does not run `test`, and CI does
.github/workflows/deploy.yml:8:15: untested-automerge: No pull request runs `actions/checkout`, but its security updates are merged unseen
package.json: local-only-check: No pull request runs `lint`
package.json: missing-command: There is no `check:slim`
package.json: missing-command: There is no `fix`
tools/pyproject.toml: drifted-setting: `mypy.strict` has to be true
web/README.md: orphan-readme: No other document leads here
web/src/cart.spec.ts: misplaced-test: A test for Vitest should be named `*.test.ts`
web/src/cart.spec.ts:1:4: non-english-text: Not in English
web/tsconfig.json: drifted-setting: `noUncheckedIndexedAccess` has to be true
web/vite.shared.ts: drifted-file: [*] Not the same as the original
Found 12 errors.
[*] 1 fixable with `--fix`.
[1]
```

## A repository that is only for me

`repolint.toml`:

```toml
extend = "hsin19"
# Nobody else reads it.
ignore = ["non-english-text"]
```

`notes.md`:

```markdown
# 筆記
```

```console
$ repolint check --ignore oxfmt
All checks passed!
```

## Layout

`run.sh`:

```bash
#!/bin/bash
case $1 in
    a)
        true \
            && echo
        ;;
esac
```

`script.py`:

```python
import re

print("This line has more than 88 characters", "and less than 120, so that it is as it should be", re.X)
```

`compose.yaml`:

```yaml
services:
  web:
    image: 'nginx'
```

`settings.json`:

```json
{
  "a": 1
}
```

`settings.toml`:

```toml
a = [
    "a text that is so long that the list takes more than one line",
    "a text that is so long that the list takes more than one line",
]
```

```console
$ repolint check
All checks passed!
$ rm repolint.toml && repolint check --output-format concise
compose.yaml: oxfmt: [*] Not formatted
run.sh: shfmt: [*] Not formatted
script.py: ruff-format: [*] Not formatted
script.py:3:100: ruff: [*] FURB167 Use of regular expression alias `re.X`
settings.toml: oxfmt: [*] Not formatted
Found 5 errors.
[*] 5 fixable with `--fix`.
[1]
```

## The script that runs repolint

It has one place. A script of the same name somewhere else is not a copy of it.

`.github/repolint`:

```text
to be written
```

`scripts/repolint`:

```bash
#!/bin/bash
exec repolint check --ignore oxfmt
```

```console
$ repolint check --select drifted-file --fix
Found 1 error (1 fixed, 0 remaining).
$ test -x .github/repolint && head -n 1 .github/repolint
#!/bin/sh
$ tail -n 1 scripts/repolint
exec repolint check --ignore oxfmt
```

### It runs the version that the workflows name

`few/uvx`:

```bash
#!/bin/bash
echo "uvx $*"
```

`.github/workflows/check.yml`:

```yaml
on: pull_request
jobs:
  check:
    steps:
      - uses: someone/tool@3d3c42e5aac5ba805825da76410c181273ba90b1 # v1.0.0
      - uses: hsin19/repolint@ce17adb3c60f6720f6e72e218d4b0bd45e3d7ba6 # v0.1.0
```

```console
$ repolint check --select drifted-file --fix
Found 1 error (1 fixed, 0 remaining).
$ export PATH=$PWD/few:$PATH; cd scripts && ../.github/repolint check --select "broken-path"
uvx --quiet --from git+https://github.com/hsin19/repolint@ce17adb3c60f6720f6e72e218d4b0bd45e3d7ba6 repolint check --select broken-path
$ rm .github/workflows/check.yml
$ export PATH=$PWD/few:$PATH; .github/repolint check 2>&1 | sed 's/.*: //' || true
no workflow uses hsin19/repolint at a commit
```

### In CI it runs the one that the action installed

`installed/repolint`:

```bash
#!/bin/bash
echo "installed: repolint $*"
```

```console
$ repolint check --select drifted-file --fix
Found 1 error (1 fixed, 0 remaining).
$ export GITHUB_ACTIONS=true PATH=$PWD/installed:$PATH; .github/repolint check --select "broken-path"
installed: repolint check --select broken-path
```
