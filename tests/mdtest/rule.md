# `repolint rule`

## One rule

````console
$ repolint rule unbraced-variable
# unbraced-variable

## What it does
Checks for a variable directly before a character that is not ASCII, such as Chinese.

## Why is this bad?
The bash that macOS brings, 3.2, takes that character for a part of the name. It stops with "unbound variable",
or prints nothing, and only when it gets to that line.

## Example
```bash
echo "$name，完成"
```

Use instead:
```bash
echo "${name}，完成"
```
$ repolint rule missing-timeout | head -3
# missing-timeout

## What it does
$ repolint rule oxfmt | head -5
# oxfmt

Fix is available.

## What it does
$ repolint rule no-such-rule
repolint: there is no rule `no-such-rule`; `repolint rule` lists them all
[2]
````

## All of them

```console
$ repolint rule
actionlint                  Runs [actionlint](https://github.com/rhysd/actionlint) on the workflows, and ShellCheck on the scripts in them
automerged-security-update  Checks that what a `-manual` group holds back is held back for security updates too
broken-path                 Checks that the files and folders a Markdown document names are there
ci-only-check               Checks that a pull request runs no check that `check` leaves out
drifted-file                Checks that the files repolint brings are the same in every repository that has them
drifted-setting             Checks that ruff, mypy and the TypeScript compiler have the settings the repositories agreed on
local-only-check            Checks that a pull request runs every check that `check` does
mismatched-version          Checks that a version is the same everywhere it stands
misnamed-adr                Checks the names of the decision records in `docs/adr/`
misplaced-test              Checks that every test is where something runs it
missing-command             Checks that the repository has the commands `check:slim`, `check` and `fix`, in `Taskfile.yml` or `package.json`
missing-timeout             Checks that every job of a workflow says how long it may take
orphan-readme               Checks that some other document leads to the `README.md` of every folder
outdated-adr-list           Checks that a list of the decision records has all of them, and none that is gone
outdated-workflow-list      Checks that the README of `.github/workflows`, where there is one, names every workflow, and lists none that is gone
oxfmt                       Checks the layout of Markdown, JSON, YAML and TOML files with [oxfmt](https://oxc.rs/docs/guide/usage/formatter)
ruff                        Runs [ruff](https://docs.astral.sh/ruff/) on Python scripts that belong to no project
ruff-format                 Checks the layout of Python scripts that belong to no project
shellcheck                  Runs [ShellCheck](https://www.shellcheck.net) on every shell script
shfmt                       Checks the layout of shell scripts with [shfmt](https://github.com/mvdan/sh)
unbraced-variable           Checks for a variable directly before a character that is not ASCII, such as Chinese
unexplained-suppression     Checks that a comment that switches a check off says why
unpinned-action             Checks that a workflow names an action by a commit, with its version in a comment
untested-automerge          Checks that an update of an action that no pull request runs is not merged unseen
unused-suppression          Checks that what `repolint.toml` and `repolint: ignore[...]` comments leave out is still found
```
