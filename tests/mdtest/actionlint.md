# `actionlint`

`.github/workflows/check.yml`:

```yaml
on: push
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - run: echo $HOME ${{ nonsense.x }}
```

## A mistake in a workflow, and one in its script

```console
$ repolint check --select actionlint
actionlint: shellcheck reported issue in this script: SC2086:info:1:6: Double quote to prevent globbing and word splitting [shellcheck]
 --> .github/workflows/check.yml:6:9
  |
6 |       - run: echo $HOME ${{ nonsense.x }}
  |         ^^^^
  |

actionlint: undefined variable "nonsense". available variables are "env", "github", "inputs", "job", "matrix", "needs", "runner", "secrets", "steps", "strategy", "vars" [expression]
 --> .github/workflows/check.yml:6:29
  |
6 |       - run: echo $HOME ${{ nonsense.x }}
  |                             ^^^^^^^^^^
  |

Found 2 errors.
[1]
```

## A mistake that is excused in actionlint's own config

`.github/actionlint.yaml`:

```yaml
paths:
  .github/workflows/check.yml:
    ignore:
      - 'undefined variable "nonsense"'
```

```console
$ repolint check --select actionlint --output-format concise
.github/workflows/check.yml:6:9: actionlint: shellcheck reported issue in this script: SC2086:info:1:6: Double quote to prevent globbing and word splitting [shellcheck]
Found 1 error.
[1]
```

## A repository without workflows

`README.md`:

```markdown
# Nothing to see
```

```console
$ rm .github/workflows/check.yml
$ repolint check --select actionlint
All checks passed!
```
