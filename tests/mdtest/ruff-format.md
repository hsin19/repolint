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
