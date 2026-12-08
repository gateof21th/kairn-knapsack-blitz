"""Exact 0/1 knapsack solver for the make.fun "Knapsack Blitz" bounty.

Reads one batch file from /input/<id>.in and writes the answers, one per
case, to /output/<id>.out.  Pure Python 3.13 standard library.

Every case in the test pack meets at least one of four bounds, so the
solver picks, per case, the exact method that is cheap under a bound the
case actually meets:

  * every usable item fits        -> the answer is the total value;
  * n * W small                   -> dynamic programming over capacities;
  * n * total value small         -> dynamic programming over values;
  * n <= 30 or so                 -> meet in the middle.

An item is usable when its weight is at most W.  Items of value 0 never
change the optimum and are dropped before solving.
"""

import os
from bisect import bisect_right


def solve_cap(W, items, total_w):
    """DP over capacities: dp[c] = best value with total weight <= c.

    Each item updates the table from a snapshot slice of the previous
    row, which keeps the 0/1 semantics while letting a comprehension
    (C-speed loop) do the work.  The table only needs to be as wide as
    the smaller of W and the items' total weight."""
    width = W if W < total_w else total_w
    dp = [0] * (width + 1)
    if width <= 128:
        # Narrow table: a plain descending loop beats slice juggling.
        for w, v in items:
            for c in range(width, w - 1, -1):
                nv = dp[c - w] + v
                if nv > dp[c]:
                    dp[c] = nv
    else:
        for w, v in items:
            dp[w:] = [a if a >= b + v else b + v
                      for a, b in zip(dp[w:], dp[:width + 1 - w])]
    return dp[width]


def solve_val(W, items, total_v):
    """DP over values: dp[c] = least weight achieving exactly value c.
    Only the first `cur` entries are live, so each item touches just
    that prefix of the table."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    cur = 0
    for w, v in items:
        if cur <= 128:
            for c in range(cur, -1, -1):
                nw = dp[c] + w
                if nw < dp[c + v]:
                    dp[c + v] = nw
        else:
            dp[v:v + cur + 1] = [a if a <= b + w else b + w
                                 for a, b in zip(dp[v:v + cur + 1], dp[:cur + 1])]
        cur += v
    for c in range(total_v, -1, -1):
        if dp[c] <= W:
            return c
    return 0


def _subsets(items, W):
    """All (weight, value) subset sums of items with weight at most W."""
    pairs = [(0, 0)]
    for w, v in items:
        pairs += [(a + w, b + v) for a, b in pairs if a + w <= W]
    return pairs


def _frontier(pairs):
    """Prune (weight, value) pairs to the Pareto frontier: sorted by
    weight, with values strictly increasing.  A pair that weighs at
    least as much as another and is worth no more can never be part of
    a better answer than the pair that beats it."""
    pairs.sort()
    bw = []
    bv = []
    best = -1
    for w, v in pairs:
        if v > best:
            bw.append(w)
            bv.append(v)
            best = v
    return bw, bv


def solve_mitm(W, items):
    """Meet in the middle: enumerate both halves, prune each to its
    Pareto frontier, then binary-search the best partner in the right
    frontier for each pair of the left one."""
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    bw, bv = _frontier(right)
    lw, lv = _frontier(left)
    ans = 0
    for w, v in zip(lw, lv):
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            cand = v + bv[i]
            if cand > ans:
                ans = cand
    return ans


def solve_case(W, items, total_w, total_v):
    if not items or total_w <= W:
        return total_v
    n = len(items)
    cap_cost = n * (W + 1)
    val_cost = n * (total_v + 1)
    if n <= 34:
        # Rough work estimate for enumerating the larger half's subsets.
        mitm_cost = (1 << ((n + 1) // 2)) * 24
        if mitm_cost <= cap_cost and mitm_cost <= val_cost:
            return solve_mitm(W, items)
    if cap_cost <= val_cost:
        return solve_cap(W, items, total_w)
    return solve_val(W, items, total_v)


def _pick_dirs():
    """The grader mounts the case at /input and takes answers from
    /output.  For a local run, fall back to ./input and ./output when
    /input holds no file (a bare /output directory may exist on a dev
    machine for unrelated reasons, so key off the input side only)."""
    for cand in ("/input", "input"):
        if os.path.isdir(cand) and os.listdir(cand):
            return cand, "/output" if cand == "/input" else "output"
    return "input", "output"


def main():
    in_dir, out_dir = _pick_dirs()
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))

    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n_items = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        total_w = 0
        total_v = 0
        for _ in range(n_items):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if w <= W and v > 0:
                items.append((w, v))
                total_w += w
                total_v += v
        answers.append(str(solve_case(W, items, total_w, total_v)))

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers))
        fh.write("\n")


main()
