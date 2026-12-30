# `mismatched-vite-plus`

Here a script answers instead of npm. It knows two releases.

`few/npm`:

```bash
#!/bin/bash
case $* in
    "view vite-plus@1.12.0 dependencies --json")
        echo '{ "oxfmt": "=0.84.0", "vite": "npm:@voidzero-dev/vite-plus-core@8.4.5000", "vitest": "5.1.2" }'
        ;;
    "view vite-plus@0.1.10 dependencies --json")
        echo '{ "oxfmt": "=0.40.0", "@voidzero-dev/vite-plus-core": "0.1.10" }'
        ;;
    *)
        echo "npm error 404 No match found" >&2
        exit 1
        ;;
esac
```

## An update that moved only `vite-plus`

`pnpm-workspace.yaml`:

```yaml
catalog:
  vite: npm:@voidzero-dev/vite-plus-core@8.4.4001
  vitest: 5.1.2
  vite-plus: 1.12.0
overrides:
  vite@*: 'catalog:'
```

```console
$ export PATH=$PWD/few:$PATH; repolint check --select mismatched-vite-plus
mismatched-vite-plus: [*] `vite` is npm:@voidzero-dev/vite-plus-core@8.4.4001 here, and Vite+ 1.12.0 comes with npm:@voidzero-dev/vite-plus-core@8.4.5000
 --> pnpm-workspace.yaml:2:9
  |
2 |   vite: npm:@voidzero-dev/vite-plus-core@8.4.4001
  |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
help: Move them together, with `repolint check --fix` or by hand, and then run `pnpm install`.

Found 1 error.
[*] 1 fixable with `--fix`.
[1]
```

## `--fix` writes the versions that belong together

The lock file is for pnpm to write. What is left out stays, and so does everything else in the file.

`pnpm-workspace.yaml`:

```yaml
catalog:
  vite: "npm:@voidzero-dev/vite-plus-core@8.4.4001" # an alias
  vitest: 5.1.1
  '@vitest/ui': 5.1.0 # repolint: ignore[mismatched-vite-plus] the newest one is broken
  vite-plus: '1.12.0'
  svelte: 5.63.0
```

`apps/web/pnpm-workspace.yaml`:

```yaml
catalog: { vite-plus: 1.12.0, vitest: 5.1.10, '@vitest/coverage-v8': 5.1.1 }
```

```console
$ export PATH=$PWD/few:$PATH; repolint check --select mismatched-vite-plus --fix
repolint: apps/web/pnpm-workspace.yaml has other versions now: run `pnpm install` in that folder
repolint: pnpm-workspace.yaml has other versions now: run `pnpm install` in that folder
Found 4 errors (4 fixed, 0 remaining).
$ cat pnpm-workspace.yaml apps/web/pnpm-workspace.yaml
catalog:
  vite: npm:@voidzero-dev/vite-plus-core@8.4.5000 # an alias
  vitest: 5.1.2
  '@vitest/ui': 5.1.0 # repolint: ignore[mismatched-vite-plus] the newest one is broken
  vite-plus: '1.12.0'
  svelte: 5.63.0
catalog: { vite-plus: 1.12.0, vitest: 5.1.2, '@vitest/coverage-v8': 5.1.2 }
```

## Nothing to compare

Two packages of Vitest have versions of their own. A range does not say which release it is, the first releases had
other names for what they came with, and without `vite-plus` nobody is asked.

`pnpm-workspace.yaml`:

```yaml
catalog:
  vite: npm:@voidzero-dev/vite-plus-core@8.4.5000
  vitest: 5.1.2
  '@vitest/coverage-istanbul': 5.1.2
  '@vitest/eslint-plugin': 1.6.30
  '@vitest/coverage-c8': 0.33.0
  vite-plus: 1.12.0
```

`range/pnpm-workspace.yaml`:

```yaml
catalog:
  vite: npm:@voidzero-dev/vite-plus-core@8.4.4001
  vite-plus: ^1.12.0
```

`first/pnpm-workspace.yaml`:

```yaml
catalog:
  vite: npm:@voidzero-dev/vite-plus-core@0.1.10
  vite-plus: 0.1.10
```

`vite/pnpm-workspace.yaml`:

```yaml
catalog:
  vite: 8.4.4
  vitest: 5.1.1
```

`packages/pnpm-workspace.yaml`:

```yaml
packages: ['*']
```

```console
$ export PATH=$PWD/few:$PATH; repolint check --select mismatched-vite-plus
All checks passed!
```

## A release that npm does not know

`pnpm-workspace.yaml`:

```yaml
catalog:
  vite: npm:@voidzero-dev/vite-plus-core@8.4.5000
  vite-plus: 9.9.9
```

```console
$ export PATH=$PWD/few:$PATH; repolint check --select mismatched-vite-plus
repolint: npm failed: npm error 404 No match found
[2]
```
