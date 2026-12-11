# 0/1 Knapsack Blitz — Exact Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Collapse-body/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Collapse-body/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the [make.fun bounty "0/1 Knapsack Blitz: Fastest Solver Wins"](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
($2, 3 places paid, ends 2026-12-11 22:00 UTC).

## What it does

`main.py` (Python 3.13, standard library only) solves batches of exact
0/1 knapsack instances. The grader mounts one test batch at
`/input/<id>.in` and the program writes one answer per case to
`/output/<id>.out`; run locally without `/input` it reads stdin and
writes stdout.

Per case it picks the cheapest exact method by estimated cost:

- all usable items fit → their total value;
- DP over capacity when `n * W` is small;
- DP over total value when `n * total_value` is small;
- meet-in-the-middle when `n ≤ 34`;
- a sparse Pareto-state DP as a fallback.

Both DPs are written as list comprehensions so the inner loop runs in C.

## Local check

```sh
python3 main.py < input.in
```

Verified against the kit's four public examples (all pass), 400 random
small cases checked against brute force, and stress batches mirroring
the hidden-test shapes in the kit rules (1,500 small cases, 3× N=15,000
all-fit cases, N=20,000 with W=4,000, 40 mixed cases, meet-in-the-middle
n=26/28/30) — all correct, each batch well under a second locally.

## License

MIT — see [LICENSE](LICENSE).
