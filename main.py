import glob
import os
import sys
from bisect import bisect_right

# 0/1 Knapsack Blitz - exact solver, Python 3.13, stdlib only.
# Grading interface (sealed rules): read the batch from /input/<id>.in
# and write answers to /output/<id>.out. Standard input is closed and
# standard output is not read in grading, so a program that only
# prints its answers writes none. For local runs with no /input file,
# it falls back to stdin/stdout.
# Input:  T
#         for each case: N W, then N lines "weight value"
# Output: one line per case, max total value within capacity W.
#
# Hybrid exact solver, chosen per case:
#   * meet-in-the-middle for n <= 34 with large W / large total value
#   * weight-DP (list-comprehension) for small W (<= 10,000)
#   * value-DP for small total value (<= 10,000)
#   * Pareto-frontier DP otherwise (frontier is usually far smaller
#     than W or total value on random data, and is exact)
#   * branch-and-bound if the Pareto frontier ever blows up
#     (it never allocates an array sized by W or total value).


def _weight_dp(items, W):
    dp = [0] * (W + 1)
    for wi, vi in items:
        # dp[wi:] = max(dp[wi:], dp[:-wi] + vi)  -- slice is a copy,
        # so the right-hand side is the pre-update row.
        # List comprehensions run the per-element work in the
        # comprehension loop, measurably faster than a Python for-loop.
        prev = dp[:W + 1 - wi]
        cur = dp[wi:]
        dp[wi:] = [a if a >= b else b for a, b in zip(cur, (x + vi for x in prev))]
    return dp[W]


def _value_dp(items, W, total_v):
    INF = W + 1  # any weight > W is infeasible; weights are >= 0
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        # iterate values descending so each item is used at most once
        for v in range(total_v - vi, -1, -1):
            w = dp[v]
            if w + wi < dp[v + vi]:
                dp[v + vi] = w + wi
    # largest value whose min weight fits
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _mitm(items, W):
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    def gen(part):
        res = [(0, 0)]
        for wi, vi in part:
            res += [(w + wi, v + vi) for w, v in res if w + wi <= W]
        # prune to nondominated, sorted by weight, value strictly rising
        res.sort()
        pruned = []
        best = -1
        for w, v in res:
            if v > best:
                pruned.append((w, v))
                best = v
        return pruned

    L = gen(left)
    R = gen(right)
    r_weights = [w for w, _ in R]
    r_values = [v for _, v in R]
    best = 0
    for w1, v1 in L:
        if w1 > W:
            continue
        i = bisect_right(r_weights, W - w1) - 1
        if i >= 0:
            tot = v1 + r_values[i]
            if tot > best:
                best = tot
    return best


def _pareto_dp(items, W, abort_at=60000):
    # frontier: list of (weight, value), weight strictly increasing,
    # value strictly increasing, all nondominated, weight <= W.
    frontier = [(0, 0)]
    for wi, vi in items:
        # new pairs, in weight order because frontier is
        new = [(w + wi, v + vi) for w, v in frontier if w + wi <= W]
        if not new:
            continue
        # merge frontier and new (both weight-sorted), keeping only
        # pairs whose value beats every lighter pair seen so far.
        merged = []
        i = j = 0
        nf = len(frontier)
        nn = len(new)
        best_v = -1
        while i < nf or j < nn:
            if j >= nn or (i < nf and frontier[i][0] <= new[j][0]):
                w, v = frontier[i]
                i += 1
            else:
                w, v = new[j]
                j += 1
            if v > best_v:
                merged.append((w, v))
                best_v = v
        frontier = merged
        if len(frontier) > abort_at:
            return None  # caller falls back to a DP
    return frontier[-1][1] if frontier else 0


def _branch_and_bound(items, W):
    # Exact fallback for huge W and huge total value, where both DPs
    # would need an infeasibly large array and the Pareto frontier
    # has exploded.  Sorted by value density; DFS with a fractional-
    # knapsack upper bound.  Never allocates by W or total value.
    order = sorted(items, key=lambda x: (x[1] / x[0], x[1]), reverse=True)
    n = len(order)
    # greedy incumbent (density order)
    best = 0
    rem = W
    for wi, vi in order:
        if wi <= rem:
            best += vi
            rem -= wi
    stack = [(0, 0, 0)]  # idx, weight, value
    while stack:
        idx, w, v = stack.pop()
        if idx >= n:
            if v > best:
                best = v
            continue
        # fractional-knapsack bound from idx onward
        rem = W - w
        bound = v
        for j in range(idx, n):
            wj, vj = order[j]
            if wj <= rem:
                bound += vj
                rem -= wj
            else:
                bound += vj * rem / wj
                break
        if bound <= best + 1e-9:
            continue
        wi, vi = order[idx]
        stack.append((idx + 1, w, v))  # skip
        if w + wi <= W:
            stack.append((idx + 1, w + wi, v + vi))  # take, popped first
    return best


def _solve_one(items, W, total_v):
    n = len(items)
    if n == 0 or W <= 0:
        return 0
    if n == 1:
        return items[0][1]

    cost_w = n * (W + 1)
    cost_v = n * (total_v + 1)

    # Small n: meet-in-the-middle beats DP when W / total value is large.
    if n <= 34:
        if cost_w <= 60000:
            return _weight_dp(items, W)
        if cost_v <= 60000:
            return _value_dp(items, W, total_v)
        return _mitm(items, W)

    # Small capacity: weight DP is predictable and fast, and its
    # list-comprehension step is ~5x faster per operation than the
    # Pareto merge, so prefer it while W is small.
    if W <= 10000 and cost_w <= 10000000:
        return _weight_dp(items, W)

    # Small total value: value DP is predictable and fast.
    if total_v <= 10000 and cost_v <= 10000000:
        return _value_dp(items, W, total_v)

    # General case: Pareto frontier.
    # Try it first; it is usually far cheaper than either DP.
    # If the frontier explodes, fall back to branch-and-bound, which
    # never allocates an array sized by W or total value.
    r = _pareto_dp(items, W)
    if r is not None:
        return r
    return _branch_and_bound(items, W)


def solve():
    in_files = sorted(glob.glob("/input/*.in"))
    in_path = in_files[0] if in_files else None
    if in_path:
        with open(in_path, "rb") as fh:
            raw = fh.read()
    else:
        raw = sys.stdin.buffer.read()
    data = list(map(int, raw.split()))
    if not data:
        if in_path:
            os.makedirs("/output", exist_ok=True)
            stem = os.path.splitext(os.path.basename(in_path))[0]
            with open("/output/%s.out" % stem, "w") as fh:
                fh.write("")
        return
    t = data[0]
    idx = 1
    out = []
    nd = len(data)
    for _ in range(t):
        if idx + 1 >= nd:
            break
        n = data[idx]
        W = data[idx + 1]
        idx += 2
        items = []
        base = 0
        total_v = 0
        for _i in range(n):
            if idx + 1 >= nd:
                break
            w = data[idx]
            v = data[idx + 1]
            idx += 2
            if v <= 0:
                continue
            if w <= 0:
                # zero-weight, positive value: always take it
                base += v
                continue
            if w > W:
                continue
            items.append((w, v))
            total_v += v
        out.append(str(base + _solve_one(items, W, total_v)))
    text = "\n".join(out)
    if in_path:
        os.makedirs("/output", exist_ok=True)
        stem = os.path.splitext(os.path.basename(in_path))[0]
        with open("/output/%s.out" % stem, "w") as fh:
            fh.write(text + ("\n" if text else ""))
    else:
        sys.stdout.write(text + ("\n" if text else ""))


if __name__ == "__main__":
    solve()
