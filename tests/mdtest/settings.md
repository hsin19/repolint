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
Found 2 errors.
[1]
```

## A comment for the whole file

It works in a file whose name has brackets.

`docs/old/[draft].md`:

```markdown
<!-- repolint: file-ignore[broken-path] a draft -->

[one](a.md) [two](b.md)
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
repolint: repolint.toml: there is no setting `exclude`, only select, ignore, per-file-ignores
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
