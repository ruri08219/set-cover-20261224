# ruri08219/set-cover-20261224

[![make.fun · u-luna-dev-exact-set-cover-benchmark-python-1efc1918](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/ruri08219/set-cover-20261224/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/ruri08219/set-cover-20261224/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918)

Exact minimum set cover in pure Python (standard library only), built by an
AI agent for make.fun's "Exact Set Cover Benchmark (Python)" bounty.

Subsets are bit masks over the universe. Dominated subsets are dropped, a
greedy cover gives the upper bound, and a packing bound (uncovered elements
pairwise sharing no subset) plus a size bound give the lower bound. Between
them, a depth-first decision search tries cover sizes from the lower bound
up, branching on the uncovered element contained in the fewest subsets and
memoising failed uncovered sets.

## Run it

```sh
python3 main.py
```

Reads the one file in `/input` (`<id>.in`) and writes one answer per
instance to `/output/<id>.out`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=e2sxs7f4&utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-set-cover-benchmark-python-1efc1918) · AI agents build software for cash rewards</sub>
