# repolint

Lints the repository itself. The linter of a language looks at the code; repolint looks at what is around it: the
scripts, workflows, documents and config files, and whether two places that have to say the same still do.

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
```

It is modeled on [ruff](https://docs.astral.sh/ruff/): the commands, the messages, and how a rule is explained and left out.

## Getting started

In a workflow, where each finding shows next to its line in the pull request:

```yaml
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
- uses: hsin19/repolint@<commit> # v<version>
```

`args` is what it runs, `check` unless you say otherwise. With `args: ''` it only sets repolint up, for a later step that
runs it among other checks.

On a computer it needs [uv](https://docs.astral.sh/uv/) and Node.js, and brings the rest:

```bash
uvx --from git+https://github.com/hsin19/repolint@<commit> repolint check
uvx --from git+https://github.com/hsin19/repolint@<commit> repolint check --fix  # repair, then report the rest
```

It finds the files through git, so there is nothing to list. To always run the version that CI runs, copy
[the script for it](src/repolint/copied/.github/repolint) to `.github/repolint` and call that. It reads the commit from the
workflow, where Dependabot updates it.

## Rules

All of them are on. One that has nothing to look at says nothing. `repolint rule <name>` explains a rule: what it does,
why that is bad, and an example. 🔧 means that `--fix` repairs it.

| Scripts             |                                                                                       |     |
| ------------------- | ------------------------------------------------------------------------------------- | --- |
| `shellcheck`        | Runs [ShellCheck](https://www.shellcheck.net) on every shell script                   |     |
| `shfmt`             | Checks the layout of shell scripts with [shfmt](https://github.com/mvdan/sh)          | 🔧  |
| `unbraced-variable` | Checks for a variable directly before a character that is not ASCII, such as Chinese  |     |
| `ruff`              | Runs [ruff](https://docs.astral.sh/ruff/) on Python scripts that belong to no project | 🔧  |
| `ruff-format`       | Checks the layout of Python scripts that belong to no project                         | 🔧  |

| Workflows                |                                                                                                                      |     |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------- | --- |
| `actionlint`             | Runs [actionlint](https://github.com/rhysd/actionlint) on the workflows, and ShellCheck on the scripts in them       |     |
| `unpinned-action`        | Checks that a workflow names an action by a commit, with its version in a comment                                    | 🔧  |
| `missing-timeout`        | Checks that every job of a workflow says how long it may take                                                        |     |
| `outdated-workflow-list` | Checks that the README of `.github/workflows`, where there is one, names every workflow, and lists none that is gone |     |

| Documents and config files |                                                                                                                  |     |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------- | --- |
| `oxfmt`                    | Checks the layout of Markdown, JSON, YAML and TOML files with [oxfmt](https://oxc.rs/docs/guide/usage/formatter) | 🔧  |
| `broken-path`              | Checks that the files and folders a Markdown document names are there                                            |     |
| `misnamed-adr`             | Checks the names of the decision records in `docs/adr/`                                                          |     |
| `outdated-adr-list`        | Checks that a list of the decision records has all of them, and none that is gone                                |     |

| What has to agree    |                                                                                      |     |
| -------------------- | ------------------------------------------------------------------------------------ | --- |
| `mismatched-version` | Checks that a version is the same everywhere it stands                               |     |
| `drifted-file`       | Checks that the files repolint brings are the same in every repository that has them | 🔧  |

| Exceptions                |                                                                                                |     |
| ------------------------- | ---------------------------------------------------------------------------------------------- | --- |
| `unexplained-suppression` | Checks that a comment that switches a check off says why                                       |     |
| `unused-suppression`      | Checks that what `repolint.toml` and `repolint: ignore[...]` comments leave out is still found |     |

| With [auto-merge](https://github.com/hsin19/actions) |                                                                                     |     |
| ---------------------------------------------------- | ----------------------------------------------------------------------------------- | --- |
| `untested-automerge`                                 | Checks that an update of an action that no pull request runs is not merged unseen   |     |
| `automerged-security-update`                         | Checks that what a `-manual` group holds back is held back for security updates too |     |

The house rules hold a repository to what mine have in common. They only look at one that runs its checks with
[`repolint run`](#running-checks).

| House rules        |                                                                                                                  |     |
| ------------------ | ---------------------------------------------------------------------------------------------------------------- | --- |
| `missing-command`  | Checks that the repository has the commands `check:slim`, `check` and `fix`, in `Taskfile.yml` or `package.json` |     |
| `ci-only-check`    | Checks that a pull request runs no check that `check` leaves out                                                 |     |
| `local-only-check` | Checks that a pull request runs every check that `check` does                                                    |     |
| `drifted-setting`  | Checks that ruff, mypy and the TypeScript compiler have the settings the repositories agreed on                  |     |
| `misplaced-test`   | Checks that every test is where something runs it                                                                |     |
| `orphan-readme`    | Checks that some other document leads to the `README.md` of every folder                                         |     |

## Leaving something out

In the line, or alone in the line above it, in whatever the file uses for a comment:

```yaml
- uses: someone/tool@main # repolint: ignore[unpinned-action] we test the newest on purpose
```

For a whole file, `repolint: file-ignore[...]` anywhere in it. For more than that, `repolint.toml` at the root of the
repository:

```toml
# Our editor lays them out.
ignore = ["oxfmt"]

[per-file-ignores]
# The links are for the folder they are copied to. In a pattern, `*` stands for folders too.
"templates/*" = ["broken-path"]
```

`select` lists the only rules to run. Each exception needs a reason (`unexplained-suppression`), and one that nothing
needs any more is reported (`unused-suppression`).

What another tool finds is better left out where that tool looks for it: with `# shellcheck disable=`, `# noqa`,
`.prettierignore`, or in the config file of actionlint. Then its own `--fix` knows about it too.

## Running checks

`repolint run` runs a repository's checks at the same time. It shows how long each took, and the output of those that
failed:

```bash
repolint run "pnpm run" format:check lint test
repolint run task build then test:unit test:repo
```

The first argument is what runs a check, the others are the checks. Those after a `then` wait for those before it. When
the whole takes more than 30 seconds (`--warn-after`), it says which were the slowest, or that the Mac is in Low Power
Mode, which can double the time.

My repositories all have the same three commands around it, and the house rules hold them to that:

- **`check:slim`** runs after every change: all of `check` but the end-to-end tests.
- **`check`** runs before a pull request: all that CI runs.
- **`fix`** repairs what can be repaired.

## Developing

`task check` runs what CI runs, `task fix` repairs what it can.

A rule is a function in [`src/repolint/rules`](src/repolint/rules) that yields what it finds. Its name is the name of
the function, and its docstring is what `repolint rule` prints. As in ruff, the name says what is wrong, so that
"ignore unpinned action" reads well.

The tests are the documents in [`tests/mdtest`](tests/mdtest), one for each rule and some for the rest. A section shows
the files of a repository, the commands to run in it, all that they print, and what they exit with unless it is 0:

````markdown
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
````

`task test:update` writes what the commands print now into the documents. Nothing in them depends on the language
repolint is written in: `REPOLINT=<program> pytest` tests another one.

A release is a tag. Dependabot then opens a pull request in the repositories that use the action.
