# hsin19

What my repositories have in common. Each of them says `extend = "hsin19"` in its `.github/repolint.toml`.

- [`repolint.toml`](repolint.toml) turns on the rules that are off by default, and says what they and the others go by.
- [`copied/`](copied) has files that are the same in every repository that has them. Where one is out of date,
  `repolint check --fix` brings the new one. `.github/repolint` runs repolint at the commit that the workflow names, and
  in CI the one that the action installed. The other two are the lint rules and the layout of TypeScript.
- [`required/`](required) has the settings that every project with ruff, mypy or TypeScript needs. It may have more.
- [`oxfmtrc.json`](oxfmtrc.json) is the layout of what belongs to no such project.

Where the updates of Dependabot merge themselves, that is the workflow of
[hsin19/actions](https://github.com/hsin19/actions). It leaves a group alone whose name ends in `-manual`.

Documents and comments are in English. A repository that only I read says `ignore = ["non-english-text"]`, and why.

They all have the same three commands:

- **`check:slim`** runs after every change: all of `check` but the end-to-end tests.
- **`check`** runs before a pull request: all that CI runs.
- **`fix`** repairs what can be repaired.
