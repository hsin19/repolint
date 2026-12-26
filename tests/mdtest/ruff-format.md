# `ruff-format`

## Another layout

`script.py`:

```python
print( 'one' )
```

`good.py`:

```python
print("one")
```

```console
$ repolint check --select ruff-format
ruff-format: [*] Not formatted
 --> script.py

Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ repolint check --select ruff-format --fix
Found 1 error (1 fixed, 0 remaining).
$ cat script.py
print("one")
```

## A layout of one's own

`repolint.toml`:

```toml
[ruff-format]
config = "layout/ruff.toml"
```

`layout/ruff.toml`:

```toml
line-length = 120
format.quote-style = "single"
```

`script.py`:

```python
print("This line has more than 88 characters", "and less than 120, so that it is as it should be")
```

`good.py`:

```python
print('This line has more than 88 characters', 'and less than 120, so that it is as it should be')
```

```console
$ repolint check --select ruff-format --output-format concise
script.py: ruff-format: [*] Not formatted
Found 1 error.
[*] 1 fixable with `--fix`.
[1]
$ repolint check --select ruff-format --fix
Found 1 error (1 fixed, 0 remaining).
$ cat script.py
print('This line has more than 88 characters', 'and less than 120, so that it is as it should be')
```

## A script that cannot be read

The rule `ruff` says so.

`script.py`:

```python
def f(:
```

```console
$ repolint check --select ruff-format
All checks passed!
```
