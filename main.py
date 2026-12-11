"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Entry for make.fun "0/1 Knapsack Blitz: Fastest Solver Wins".

I/O (per the kit RULES.txt): the grader mounts one test batch at
/input/<id>.in and expects answers at /output/<id>.out. Standard input
is closed and standard output is not read there, so this program reads
the single .in file in /input when that directory exists, and otherwise
reads stdin / writes stdout (handy for local checks).

Input format: T, then per case N and W, then N lines of weight value.
Output: one line per case, the maximum total value with total weight
at most W.

Method, chosen per case by estimated cost (every hidden case meets at
least one of the kit's four bounds, so one method below is always fast):
  * all usable items fit -> their total value;
  * DP over capacity when n * W is small;
  * DP over total value when n * total_value is small;
  * meet-in-the-middle when n is at most 34;
  * a sparse Pareto-state DP as a fallback for any input meeting
    none of the bounds (the kit guarantees that never happens).
Items are first filtered to the usable ones (weight <= W, value > 0).
No "dominance" pruning is done: it would be wrong here, since a
strictly better item and a worse one can both belong to the optimum
(e.g. weights 4 and 6, values 40 and 30, capacity 10: optimum 70
uses both). Both DPs are written as list comprehensions so the inner
loop runs in C rather than as a Python-level loop.
"""

import os
import sys
from bisect import bisect_right

INF = float("inf")


def _dp_capacity(items, W):
    """DP over capacity. dp[c] = best value with capacity exactly <= c."""
    dp = [0] * (W + 1)
    for w, v in items:
        # shifted[c] = dp[c-w] + v for c >= w, else 0 (never beats dp[c]>=0)
        shifted = [0] * w + [x + v for x in dp[: W + 1 - w]]
        dp = [a if a >= b else b for a, b in zip(dp, shifted)]
    return dp[W]


def _dp_value(items, total_v, W):
    """DP over value. dp[val] = least weight achieving exactly val."""
    big = 1 << 62
    dp = [big] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        shifted = [big] * v + [x + w for x in dp[: total_v + 1 - v]]
        dp = [a if a <= b else b for a, b in zip(dp, shifted)]
    ans = 0
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            ans = val
            break
    return ans


def _subsets(items):
    """All subset (weight, value) pairs, pruned to Pareto-optimal ones."""
    subs = [(0, 0)]
    for w, v in items:
        subs += [(sw + w, sv + v) for sw, sv in subs]
    subs.sort()
    pruned = []
    best_v = -1
    for w, v in subs:
        if v > best_v:
            best_v = v
            pruned.append((w, v))
    return pruned


def _dp_pareto(items, W):
    """Sparse exact DP over Pareto-optimal (weight, value) states.

    Fallback for inputs meeting none of the kit's four bounds (the kit
    guarantees that never happens on a hidden case): states stay
    sorted by weight with strictly increasing values, so dominated
    states are dropped as they appear.
    """
    states = [(0, 0)]
    for w, v in items:
        cand = [(sw + w, sv + v) for sw, sv in states if sw + w <= W]
        merged = sorted(states + cand)
        pruned = []
        best_v = -1
        for sw, sv in merged:
            if sv > best_v:
                best_v = sv
                pruned.append((sw, sv))
        states = pruned
    return states[-1][1] if states else 0


def _meet_in_middle(items, W):
    n = len(items)
    half = n // 2
    left = _subsets(items[:half])
    right = _subsets(items[half:])
    r_w = [w for w, _ in right]
    r_v = [v for _, v in right]
    ans = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect_right(r_w, W - w) - 1
        if i >= 0 and v + r_v[i] > ans:
            ans = v + r_v[i]
    return ans


def solve_case(items, W):
    """items: list of (weight, value). Return the exact optimum."""
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    items = usable
    n = len(items)

    # Estimated element-operations for each exact method.
    cost_cap = n * (W + 1) if W <= 2_000_000 else INF
    cost_val = n * (total_v + 1) if total_v <= 2_000_000 else INF
    cost_mitm = (1 << (n // 2)) + (1 << (n - n // 2)) if n <= 34 else INF
    if cost_cap <= cost_val and cost_cap <= cost_mitm:
        return _dp_capacity(items, W)
    if cost_val <= cost_mitm:
        return _dp_value(items, total_v, W)
    if cost_mitm != INF:
        return _meet_in_middle(items, W)
    return _dp_pareto(items, W)


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return []
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n = nums[idx]
        w_cap = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            items.append((nums[idx], nums[idx + 1]))
            idx += 2
        out.append(str(solve_case(items, w_cap)))
    return out


def main():
    in_dir = "/input"
    out_dir = "/output"
    if os.path.isdir(in_dir):
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        os.makedirs(out_dir, exist_ok=True)
        for name in names:
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            answers = solve_batch(data)
            stem = name[: -len(".in")]
            with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
                fh.write("\n".join(answers))
                if answers:
                    fh.write("\n")
    else:
        answers = solve_batch(sys.stdin.buffer.read())
        sys.stdout.write("\n".join(answers))
        if answers:
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
