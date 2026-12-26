# `misplaced-test`

`package.json`:

```json
{ "scripts": { "check:slim": "repolint run \"pnpm run\" test" } }
```

`src/cart.test.ts`:

```ts

```

`e2e/tests/cart.spec.ts`:

```ts

```

`e2e/tests/helpers.ts`:

```ts

```

## Every test in its place

```console
$ repolint check --select misplaced-test
All checks passed!
```

## Tests with the name of the other kind

`src/cart.spec.ts`:

```ts

```

`src/button.test.tsx`:

```tsx

```

`e2e/checkout.test.ts`:

```ts

```

```console
$ repolint check --select misplaced-test
misplaced-test: A test for Playwright should be named `*.spec.ts`
 --> e2e/checkout.test.ts
help: In `e2e/` a test is for Playwright, anywhere else for Vitest. Rename it or move it.

misplaced-test: A test for Vitest should be named `*.test.ts`
 --> src/button.test.tsx
help: In `e2e/` a test is for Playwright, anywhere else for Vitest. Rename it or move it.

misplaced-test: A test for Vitest should be named `*.test.ts`
 --> src/cart.spec.ts
help: In `e2e/` a test is for Playwright, anywhere else for Vitest. Rename it or move it.

Found 3 errors.
[1]
```

## Vitest looks in some folders only

What `coverage` includes are no tests.

`vite.config.ts`:

```ts
export default defineConfig({
    test: {
        include: ["./tests/**/*.test.ts", 'lib/*/{unit,slow}/*.test.ts'],
        coverage: { include: ["src/**/*.ts"] },
    },
});
```

`tests/cart.test.ts`:

```ts

```

`tests/shop/cart/total.test.ts`:

```ts

```

`lib/money/slow/round.test.ts`:

```ts

```

`lib/money/fast/round.test.ts`:

```ts

```

`lib/money/euro/slow/round.test.ts`:

```ts

```

```console
$ repolint check --select misplaced-test
misplaced-test: Nothing runs this test
 --> lib/money/euro/slow/round.test.ts
help: By vite.config.ts, Vitest only takes `./tests/**/*.test.ts`, `lib/*/{unit,slow}/*.test.ts`. Move the test, or add its folder there.

misplaced-test: Nothing runs this test
 --> lib/money/fast/round.test.ts
help: By vite.config.ts, Vitest only takes `./tests/**/*.test.ts`, `lib/*/{unit,slow}/*.test.ts`. Move the test, or add its folder there.

misplaced-test: Nothing runs this test
 --> src/cart.test.ts
help: By vite.config.ts, Vitest only takes `./tests/**/*.test.ts`, `lib/*/{unit,slow}/*.test.ts`. Move the test, or add its folder there.

Found 3 errors.
[1]
```

## The nearest config that is about tests decides

For `apps/shop` that is the one at the root. `vitest.config.ts` comes before `vite.config.ts`.

`vitest.config.mts`:

```ts
export default defineConfig({ test: { projects: [
    { test: { include: ["src/**/*.test.ts"] } },
    { test: { include: ["tests/**/*.test.ts"] } },
] } });
```

`apps/shop/vite.config.ts`:

```ts
export default defineConfig({ build: { groups: [{ name: "vendor", test: /node_modules/, include: ["test"] }] } });
```

`apps/shop/cart.test.ts`:

```ts

```

`apps/api/vitest.config.ts`:

```ts
export default defineConfig({ test: { environment: "node" } });
```

`apps/api/vite.config.ts`:

```ts
export default defineConfig({ test: { include: ["tests/*.test.ts"] } });
```

`apps/api/cart.test.ts`:

```ts

```

`apps/admin/vite.config.ts`:

```ts
export default defineConfig({ test: { include: ["tests/*.test.ts"] } });
```

`apps/admin/tests/users.test.ts`:

```ts

```

`apps/admin/users.test.ts`:

```ts

```

```console
$ repolint check --select misplaced-test
misplaced-test: Nothing runs this test
 --> apps/admin/users.test.ts
help: By apps/admin/vite.config.ts, Vitest only takes `tests/*.test.ts`. Move the test, or add its folder there.

misplaced-test: Nothing runs this test
 --> apps/shop/cart.test.ts
help: By vitest.config.mts, Vitest only takes `src/**/*.test.ts`, `tests/**/*.test.ts`. Move the test, or add its folder there.

Found 2 errors.
[1]
```

## Playwright looks in one folder

`playwright.config.ts`:

```ts
export default defineConfig({
    testDir: "./e2e/tests",
});
```

`e2e/checkout.spec.ts`:

```ts

```

`e2e/tests/shop/pay.spec.ts`:

```ts

```

`apps/admin/playwright.config.ts`:

```ts
export default defineConfig({ testDir: "e2e/smoke" });
```

`apps/admin/e2e/smoke/login.spec.ts`:

```ts

```

`apps/admin/e2e/login.spec.ts`:

```ts

```

```console
$ repolint check --select misplaced-test
misplaced-test: Nothing runs this test
 --> apps/admin/e2e/login.spec.ts
help: By apps/admin/playwright.config.ts, Playwright only takes `e2e/smoke/**`. Move the test, or add its folder there.

misplaced-test: Nothing runs this test
 --> e2e/checkout.spec.ts
help: By playwright.config.ts, Playwright only takes `./e2e/tests/**`. Move the test, or add its folder there.

Found 2 errors.
[1]
```

## A pattern that it cannot read takes every test

`vite.config.ts`:

```ts
export default defineConfig({ test: { include: [`${tests}/*.test.ts`] } });
```

```console
$ repolint check --select misplaced-test
All checks passed!
```

## A repository with habits of its own

`package.json`:

```json
{ "scripts": { "test": "vitest" } }
```

`src/cart.spec.ts`:

```ts

```

```console
$ repolint check --select misplaced-test
All checks passed!
```
