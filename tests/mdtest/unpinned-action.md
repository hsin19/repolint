# `unpinned-action`

## An action that goes by a tag

`.github/workflows/check.yml`:

```yaml
jobs:
  build:
    steps:
      - uses: someone/tool@v2
      - name: Not at the start of the step
        uses: someone/tool/sub@main # the newest
```

```console
$ repolint check --select unpinned-action
unpinned-action: [*] `someone/tool@v2` is not pinned to a commit
 --> .github/workflows/check.yml:4:15
  |
4 |       - uses: someone/tool@v2
  |               ^^^^^^^^^^^^^^^
  |
help: A tag can be moved to other code, which then runs with this repository's secrets. Write `<action>@<commit> # v<version>`; Dependabot updates both.

unpinned-action: [*] `someone/tool/sub@main` is not pinned to a commit
 --> .github/workflows/check.yml:6:15
  |
6 |         uses: someone/tool/sub@main # the newest
  |               ^^^^^^^^^^^^^^^^^^^^^
  |
help: A tag can be moved to other code, which then runs with this repository's secrets. Write `<action>@<commit> # v<version>`; Dependabot updates both.

Found 2 errors.
[*] 2 fixable with `--fix`.
[1]
```

## An action that goes by a commit

`.github/workflows/check.yml`:

```yaml
jobs:
  build:
    steps:
      - uses: someone/tool@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: someone/tool@3d3c42e5aac5ba805825da76410c181273ba90b1
      - uses: someone/tool@3d3c42e # v7.0.1
```

```console
$ repolint check --select unpinned-action
unpinned-action: [*] This commit does not say which version it is
 --> .github/workflows/check.yml:5:15
  |
5 |       - uses: someone/tool@3d3c42e5aac5ba805825da76410c181273ba90b1
  |               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
help: Add `# v<version>`, which is what people read. Dependabot updates it with the commit.

unpinned-action: [*] `someone/tool@3d3c42e` is not pinned to a commit
 --> .github/workflows/check.yml:6:15
  |
6 |       - uses: someone/tool@3d3c42e # v7.0.1
  |               ^^^^^^^^^^^^^^^^^^^^
  |
help: A tag can be moved to other code, which then runs with this repository's secrets. Write `<action>@<commit> # v<version>`; Dependabot updates both.

Found 2 errors.
[*] 2 fixable with `--fix`.
[1]
```

## Other ways to write it

A script that prints a workflow has no actions.

`.github/workflows/check.yml`:

```yaml
jobs:
  build:
    steps:
      - uses: './.github/actions/build'
      -   uses:   "someone/tool@v2"
      - { uses: someone/tool@v2, with: { a: b } }
      - uses: 'someone/tool@3d3c42e5aac5ba805825da76410c181273ba90b1' # v7.0.1
      - uses: someone/tool@3d3c42e5aac5ba805825da76410c181273ba90b1 # 7.0.1
      - uses: docker://alpine:3.22
      - run: |
          cat <<EOF
          - uses: someone/tool@v2
          EOF
```

```console
$ repolint check --select unpinned-action --output-format concise
.github/workflows/check.yml:5:19: unpinned-action: [*] `someone/tool@v2` is not pinned to a commit
.github/workflows/check.yml:6:17: unpinned-action: [*] `someone/tool@v2` is not pinned to a commit
Found 2 errors.
[*] 2 fixable with `--fix`.
[1]
```

## An action that calls another one

`action.yml`:

```yaml
runs:
  using: composite
  steps:
    - uses: someone/tool@v2
```

`.github/actions/build/action.yaml`:

```yaml
runs:
  using: composite
  steps:
    - uses: someone/tool@v3
```

`tools/build/action.yml`:

```yaml
runs:
  using: composite
  steps:
    - uses: someone/tool@v4
```

`docs/example.yml`:

```yaml
runs:
  steps:
    - uses: someone/tool@v2
```

```console
$ repolint check --select unpinned-action --output-format concise
.github/actions/build/action.yaml:4:13: unpinned-action: [*] `someone/tool@v3` is not pinned to a commit
action.yml:4:13: unpinned-action: [*] `someone/tool@v2` is not pinned to a commit
tools/build/action.yml:4:13: unpinned-action: [*] `someone/tool@v4` is not pinned to a commit
Found 3 errors.
[*] 3 fixable with `--fix`.
[1]
```

## An action of one's own

Who can move its tags can also push here.

`.github/workflows/check.yml`:

```yaml
jobs:
  build:
    uses: me/shared/.github/workflows/check.yml@v1
  local:
    uses: ./.github/workflows/other.yml
```

```console
$ git remote add origin https://github.com/me/project.git
$ repolint check --select unpinned-action
All checks passed!
$ git remote set-url origin git@github.com:other/project.git
$ repolint check --select unpinned-action --output-format concise
.github/workflows/check.yml:3:11: unpinned-action: [*] `me/shared/.github/workflows/check.yml@v1` is not pinned to a commit
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
```

## `--fix` looks the commit up

It takes the newest release that the tag stands for, and keeps the rest of the workflow as it is. What it finds
nothing for stays. Here git asks a folder instead of GitHub.

`.github/workflows/check.yml`:

```yaml
jobs:
  build:
    steps:
      - uses: someone/tool@v2 # two
      - uses: someone/tool/sub@v2.9
        with:
          a: b
      - uses: someone/tool@v4
      - uses: "someone/tool@v3"
      - { uses: someone/tool@v2, with: { a: b } }
      - uses: someone/tool@ce17adb3c60f6720f6e72e218d4b0bd45e3d7ba6
      - uses: someone/nothing@v1
      - uses: someone/plain@1
```

```console
$ git init --quiet ../github/someone/tool
$ for version in v2.9.0 v2.10.0 v3.0.0; do git -C ../github/someone/tool commit --quiet --allow-empty -m $version; git -C ../github/someone/tool tag -a $version -m $version; done
$ git -C ../github/someone/tool tag nightly
$ git init --quiet ../github/someone/plain && git -C ../github/someone/plain commit --quiet --allow-empty -m 1.2.0 && git -C ../github/someone/plain tag 1.2.0
$ git config url.file://$(realpath ../github)/.insteadOf https://github.com/
$ repolint check --select unpinned-action --fix --output-format concise
.github/workflows/check.yml:8:15: unpinned-action: `someone/tool@v4` is not pinned to a commit
.github/workflows/check.yml:10:17: unpinned-action: `someone/tool@v2` is not pinned to a commit
.github/workflows/check.yml:12:15: unpinned-action: `someone/nothing@v1` is not pinned to a commit
Found 8 errors (5 fixed, 3 remaining).
[1]
$ cat .github/workflows/check.yml
jobs:
  build:
    steps:
      - uses: someone/tool@ce17adb3c60f6720f6e72e218d4b0bd45e3d7ba6 # v2.10.0
      - uses: someone/tool/sub@4ab58e87f5b5b7f01f4d2cb064563e3a9ccd017e # v2.9.0
        with:
          a: b
      - uses: someone/tool@v4
      - uses: someone/tool@9161f0f0ed69167f883e4c7b7b9c1a862f8ea388 # v3.0.0
      - { uses: someone/tool@v2, with: { a: b } }
      - uses: someone/tool@ce17adb3c60f6720f6e72e218d4b0bd45e3d7ba6 # v2.10.0
      - uses: someone/nothing@v1
      - uses: someone/plain@bf635856bdf0916a16a8dcb97e6a95fe242e4b3c # 1.2.0
$ git -C ../github/someone/tool rev-parse v2.10.0^{commit} v2.9.0^{commit}
ce17adb3c60f6720f6e72e218d4b0bd45e3d7ba6
4ab58e87f5b5b7f01f4d2cb064563e3a9ccd017e
```
