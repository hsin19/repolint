# What a repository leaves out

`README.md`:

```markdown
See [the setup](docs/setup.md).
```

`docs/index.md`:

```markdown
See [the rest](rest.md).
```

`docs/old/[draft].md`:

```markdown
See [the rest](rest.md).
```

## Rules

`repolint.toml`:

```toml
select = ["broken-path", "oxfmt", "shellcheck"]
ignore = ["oxfmt"]
```

`run.sh`:

```bash
echo $1
```

```console
$ repolint check --output-format concise
README.md:1:17: broken-path: `docs/setup.md` is not there
docs/index.md:1:16: broken-path: `rest.md` is not there
docs/old/[draft].md:1:16: broken-path: `rest.md` is not there
run.sh:1:1: shellcheck: SC2148 Tips depend on target shell and yours is unknown. Add a shebang or a 'shell' directive.
run.sh:1:6: shellcheck: SC2086 Double quote to prevent globbing and word splitting.
Found 5 errors.
[1]
$ repolint check --output-format concise --ignore shellcheck
README.md:1:17: broken-path: `docs/setup.md` is not there
docs/index.md:1:16: broken-path: `rest.md` is not there
docs/old/[draft].md:1:16: broken-path: `rest.md` is not there
Found 3 errors.
[1]
$ repolint check --output-format concise --select oxfmt
All checks passed!
```

## Rules on top of those that are on by default

`docs/guide/README.md`:

```markdown
# A guide
```

`repolint.toml`:

```toml
extend-select = ["orphan-readme"]
ignore = ["oxfmt"]
```

```console
$ repolint check --output-format concise --ignore broken-path
docs/guide/README.md: orphan-readme: No other document leads here
repolint.toml:2:1: unexplained-suppression: An exception without a reason
Found 2 errors.
[1]
$ echo 'select = ["orphan-readme"]' > repolint.toml
$ repolint check --output-format concise
docs/guide/README.md: orphan-readme: No other document leads here
Found 1 error.
[1]
```

## The file in `.github`

It is for a repository that has its root to itself. A pattern is as seen from there all the same.

`.github/repolint.toml`:

```toml
select = ["broken-path", "unused-suppression", "missing-timeout"]
per-file-ignores = { "docs/*" = ["broken-path"], "README.md" = ["oxfmt"], "s/*" = ["missing-timeout", "broken-path"] }
```

```console
$ repolint check --output-format concise
.github/repolint.toml:2:75: unused-suppression: `broken-path` finds nothing here
.github/repolint.toml:2:75: unused-suppression: `missing-timeout` finds nothing here
README.md:1:17: broken-path: `docs/setup.md` is not there
Found 3 errors.
[1]
$ cp .github/repolint.toml .
$ repolint check
repolint: there are two, repolint.toml and .github/repolint.toml: keep one
[2]
```

## Files

In a pattern, `*` stands for folders too.

`repolint.toml`:

```toml
[per-file-ignores]
"docs/*" = ["broken-path"]
```

```console
$ repolint check --output-format concise --select broken-path,unused-suppression
README.md:1:17: broken-path: `docs/setup.md` is not there
Found 1 error.
[1]
```

## A comment in the line, and one above it

`docs/setup.md`:

```markdown
[one](a.md) <!-- repolint: ignore[broken-path] it comes later -->

<!-- repolint: ignore[broken-path] it comes later -->
[two](a.md)
[three](a.md)

- A list:
  <!-- repolint: ignore[broken-path] it comes later -->
  [four](a.md)
  [five](a.md)

<!-- repolint: ignore[broken-path] it comes later -->

[six](a.md)

[seven](a.md)
```

`README.md`:

```markdown
# Nothing
```

```console
$ rm -r docs/index.md docs/old
$ repolint check --output-format concise --select broken-path,unused-suppression
docs/setup.md:5:9: broken-path: `a.md` is not there
docs/setup.md:10:10: broken-path: `a.md` is not there
docs/setup.md:16:9: broken-path: `a.md` is not there
Found 3 errors.
[1]
```

## A comment for the whole file

It works in a file whose name has brackets.

`docs/old/[draft].md`:

```markdown
<!-- repolint: file-ignore[broken-path] a draft -->

[one](a.md) [two](b.md)

[three](c.md)
```

```console
$ rm README.md docs/index.md
$ repolint check --output-format concise --select broken-path,unused-suppression
All checks passed!
```

## What makes no sense

`repolint.toml`:

```toml
ignore = ["no-such-rule"]
```

```console
$ repolint check
repolint: repolint.toml: ignore: there is no rule `no-such-rule`; `repolint rule` lists them all
[2]
$ echo 'exclude = ["docs"]' > repolint.toml
$ repolint check
repolint: repolint.toml: there is no setting `exclude`, only extend, select, extend-select, ignore, per-file-ignores and what a rule has for options
[2]
$ echo 'ignore = "oxfmt"' > repolint.toml
$ repolint check
repolint: repolint.toml: ignore has to be a list of rules
[2]
$ echo 'per-file-ignores = ["docs/*"]' > repolint.toml
$ repolint check
repolint: repolint.toml: per-file-ignores has to be a table, with a list of rules for each pattern
[2]
$ echo 'per-file-ignores = { "docs/*" = "oxfmt" }' > repolint.toml
$ repolint check
repolint: repolint.toml: `docs/*` has to be a list of rules
[2]
$ echo 'ignore = [["oxfmt"]]' > repolint.toml
$ repolint check
repolint: repolint.toml: ignore: there is no rule `['oxfmt']`; `repolint rule` lists them all
[2]
$ echo 'ignore = [' > repolint.toml
$ repolint check 2>&1 | cut -d: -f1-2
repolint: repolint.toml is not valid
[2]
```

### In the options of a rule

```console
$ echo 'broken-path = { config = "x" }' > repolint.toml
$ repolint check
repolint: repolint.toml: there is no setting `broken-path`, only extend, select, extend-select, ignore, per-file-ignores and what a rule has for options
[2]
$ echo 'oxfmt = "x"' > repolint.toml
$ repolint check
repolint: repolint.toml: `oxfmt` has to be a table, with config
[2]
$ echo 'oxfmt = { configs = "x" }' > repolint.toml
$ repolint check
repolint: repolint.toml: [oxfmt] has no option `configs`, only config
[2]
$ echo 'oxfmt = { config = 3 }' > repolint.toml
$ repolint check
repolint: repolint.toml: [oxfmt] config has to be a path
[2]
$ echo 'oxfmt = { config = "nothing.json" }' > repolint.toml
$ repolint check
repolint: repolint.toml: [oxfmt] config: there is no file nothing.json
[2]
$ echo 'oxfmt = { config = "docs" }' > repolint.toml
$ repolint check
repolint: repolint.toml: [oxfmt] config: there is no file docs
[2]
$ echo 'drifted-file = { originals = "README.md" }' > repolint.toml
$ repolint check
repolint: repolint.toml: [drifted-file] originals: there is no folder README.md
[2]
$ echo 'shfmt = { args = "--indent=4" }' > repolint.toml
$ repolint check
repolint: repolint.toml: [shfmt] args has to be a list of strings
[2]
$ echo 'shfmt = { args = [4] }' > repolint.toml
$ repolint check
repolint: repolint.toml: [shfmt] args has to be a list of strings
[2]
$ echo 'missing-command = { commands = ["check"] }' > repolint.toml
$ repolint check
repolint: repolint.toml: [missing-command] commands has to be a table of strings
[2]
$ echo 'missing-command = { commands = { check = true } }' > repolint.toml
$ repolint check
repolint: repolint.toml: [missing-command] commands has to be a table of strings
[2]
$ echo 'ci-only-check = { command = ["check"] }' > repolint.toml
$ repolint check
repolint: repolint.toml: [ci-only-check] command has to be a string
[2]
$ echo 'extend-select = ["missing-command", "drifted-file"]' > repolint.toml
$ repolint check
repolint: drifted-file needs `originals`, under [drifted-file] in repolint.toml
[2]
$ mkdir .github && mv repolint.toml .github
$ repolint check
repolint: drifted-file needs `originals`, under [drifted-file] in .github/repolint.toml
[2]
$ rm .github/repolint.toml
$ repolint check --select drifted-file
repolint: drifted-file needs `originals`, under [drifted-file] in repolint.toml
[2]
```
