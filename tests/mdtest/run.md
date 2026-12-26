# `repolint run`

The times differ from run to run, so `sed` takes them out here.

`good.sh`:

```bash
#!/bin/bash
echo "nobody needs to see this"
```

`bad.sh`:

```bash
#!/bin/bash
sleep 0.2
echo "it broke${1:+, because of $1}"
echo "in two places" >&2
exit 3
```

## Only the output of what failed is shown

```console
$ repolint run bash good.sh "bad.sh water" | sed -E 's/ +[0-9.]+s$/ Ns/'
✓ good.sh Ns
✗ bad.sh water Ns
it broke, because of water
in two places

✗ Failed: bad.sh water
[1]
$ repolint run bash good.sh | sed -E 's/ +[0-9.]+s$/ Ns/'
✓ good.sh Ns
✓ Passed in Ns
```

## Checks run at the same time

`meet.sh`:

```bash
#!/bin/bash
# Passes only while the other one is running too.
touch "$1"
for _ in $(seq 100); do
    [ -e "$2" ] && exit
    sleep 0.05
done
exit 1
```

```console
$ repolint run bash "meet.sh a b" "meet.sh b a" | sed -E 's/ +[0-9.]+s$/ Ns/' | LC_ALL=C sort
✓ Passed in Ns
✓ meet.sh a b Ns
✓ meet.sh b a Ns
```

## What follows a `then` waits

`first.sh`:

```bash
#!/bin/bash
sleep 0.2
touch done
```

`second.sh`:

```bash
#!/bin/bash
[ -e done ] && echo "second ran" >>log
```

```console
$ repolint run bash first.sh then second.sh | sed -E 's/ +[0-9.]+s$/ Ns/'
✓ first.sh Ns
✓ second.sh Ns
✓ Passed in Ns
$ repolint run bash good.sh bad.sh then second.sh | sed -E 's/ +[0-9.]+s$/ Ns/'
✓ good.sh Ns
✗ bad.sh Ns
it broke
in two places

✗ Failed: bad.sh
[1]
$ cat log
second ran
```

## Checks that take too long

`slow.sh`:

```bash
#!/bin/bash
sleep "$1"
```

`few/pmset`:

```bash
#!/bin/bash
[ "$*" = -g ] || exit 1
echo " sleep 1"
echo " lowpowermode ${LOW:-0}"
```

```console
$ export PATH=$PWD/few:$PATH; repolint run --warn-after 0 bash good.sh "slow.sh 0.4" "slow.sh 1.2" "slow.sh 0.8" | tail -1 | sed -E 's/[0-9]+s/Ns/g'
⚠ That is over Ns, too long to run after every change. The slowest: slow.sh 1.2 Ns, slow.sh 0.8 Ns, slow.sh 0.4 Ns. Make them faster, or leave one to check.
$ export PATH=$PWD/few:$PATH; LOW=1 repolint run --warn-after 0 bash "slow.sh 0.6" | tail -1 | sed -E 's/[0-9]+s/Ns/g'
⚠ That is over Ns, but this Mac is in Low Power Mode, which can double the time. Measure again without it before changing anything.
$ export PATH=$PWD/few:$PATH; CI=true repolint run --warn-after 0 bash "slow.sh 0.6" | tail -1 | sed -E 's/[0-9]+s/Ns/g'
✓ Passed in Ns
```

### How long that is

```console
$ repolint run --help | grep -o "30 by default"
30 by default
```

## The repository's own tools come first

`uvx` puts those that repolint brings in front of them.

`few/ruff`:

```bash
#!/bin/bash
echo "the repository's own ruff"
exit 1
```

`lint.sh`:

```bash
#!/bin/bash
ruff check
```

```console
$ export PATH=$(dirname "$(readlink "$(command -v repolint)")"):$PWD/few:$PATH; repolint run bash lint.sh | sed -E 's/ +[0-9.]+s$/ Ns/'
✗ lint.sh Ns
the repository's own ruff

✗ Failed: lint.sh
[1]
```

## A check that is not there

```console
$ repolint run no-such-program lint | sed -E 's/ +[0-9.]+s$/ Ns/'
✗ lint Ns
no-such-program is not installed

✗ Failed: lint
[1]
```
