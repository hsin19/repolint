# `misplaced-test`

`src/cart.test.ts`:

```ts

```

`src/cart.spec.ts`:

```ts

```

`e2e/tests/cart.spec.ts`:

```ts

```

`e2e/tests/cart.test.ts`:

```ts

```

`e2e/checkout.test.ts`:

```ts

```

`e2e/tests/helpers.ts`:

```ts

```

## Tests where nothing runs them

`package.json`:

```json
{ "scripts": { "check:slim": "repolint run \"pnpm run\" test" } }
```

```console
$ repolint check --select misplaced-test
misplaced-test: Nothing runs this test
 --> e2e/checkout.test.ts
help: Vitest runs `*.test.ts` outside of `e2e/`, and Playwright `*.spec.ts` in it. Rename it or move it.

misplaced-test: Nothing runs this test
 --> e2e/tests/cart.test.ts
help: Vitest runs `*.test.ts` outside of `e2e/`, and Playwright `*.spec.ts` in it. Rename it or move it.

misplaced-test: Nothing runs this test
 --> src/cart.spec.ts
help: Vitest runs `*.test.ts` outside of `e2e/`, and Playwright `*.spec.ts` in it. Rename it or move it.

Found 3 errors.
[1]
```

## A repository with habits of its own

```console
$ repolint check --select misplaced-test
All checks passed!
```
