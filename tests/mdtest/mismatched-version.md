# `mismatched-version`

## An image that is newer in one place

`compose.yaml`:

```yaml
services:
  database:
    image: postgres:18.7
    ports:
      - "5432:5432"
```

`tests/database.go`:

```go
const image = "postgres:18.6"
const address = "postgres:5432"
```

`README.md`:

```markdown
It started with postgres:16.
```

```console
$ repolint check --select mismatched-version
mismatched-version: `postgres` is 18.6 here and 18.7 in compose.yaml:3
 --> tests/database.go:1:25
  |
1 | const image = "postgres:18.6"
  |                         ^^^^
  |
help: What is tested is not what runs. Move them together.

Found 1 error.
[1]
```

## The same version, said less precisely

`.node-version`:

```text
26.6.1
```

`Dockerfile`:

```dockerfile
FROM node:26-alpine AS build
FROM python:3.14.2-slim@sha256:0000
```

`package.json`:

```json
{ "engines": { "node": ">=26" }, "devDependencies": { "@types/node": "^26.9.9" } }
```

`.python-version`:

```text
3.14
```

```console
$ repolint check --select mismatched-version
All checks passed!
```

## A language that is newer in one place

`.node-version`:

```text
26.6.1
```

`package.json`:

```json
{
  "engines": {
    "node": ">=24"
  },
  "devDependencies": {
    "@types/node": "^25.0.0"
  }
}
```

`Dockerfile`:

```dockerfile
FROM docker.io/library/node:26.5
FROM golang:1.26
FROM mcr.microsoft.com/dotnet/aspnet:10.0
```

`go.mod`:

```text
module example.com/x

go 1.27.1
```

`global.json`:

```json
{
  "sdk": {
    "version": "11.0.100"
  }
}
```

```console
$ repolint check --select mismatched-version --output-format concise
Dockerfile:1:29: mismatched-version: Node.js is 26.5 here and 26.6.1 in .node-version:1
Dockerfile:2:13: mismatched-version: Go is 1.26 here and 1.27.1 in go.mod:3
Dockerfile:3:38: mismatched-version: .NET is 10.0 here and 11.0.100 in global.json:3
package.json:3:16: mismatched-version: Node.js is 24 here and 26.6.1 in .node-version:1
package.json:6:22: mismatched-version: Node.js is 25 here and 26.6.1 in .node-version:1
Found 5 errors.
[1]
```
