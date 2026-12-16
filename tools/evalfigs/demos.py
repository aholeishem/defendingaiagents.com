"""Small runnable demonstrations quoted in the series (part 4). Run: python3 tools/evalfigs/demos.py"""
from __future__ import annotations

import random
from collections import Counter

import numpy as np


# 1. Addition is not associative (the example the Thinking Machines post uses) --------

def assoc_demo():
    return (0.1 + 1e20) - 1e20, 0.1 + (1e20 - 1e20)


def shuffle_demo(trials=10_000, seed=42):
    """Sum eight fixed numbers in random orders; count the distinct totals.

    A plain loop is used on purpose: since Python 3.12 the built-in sum() of floats
    is compensated and hides the effect.
    """
    base = [1e-10, 1e-5, 1e-2, 1, -1e-10, -1e-5, -1e-2, -1]
    rng = random.Random(seed)
    seen = Counter()
    for _ in range(trials):
        v = base[:]
        rng.shuffle(v)
        s = 0.0
        for x in v:
            s += x
        seen[s] += 1
    return len(seen), seen


# 2. A kernel that picks its reduction strategy from the batch size ---------------------

def row_sum(row, n_splits):
    total = np.float32(0)
    for part in np.array_split(row, n_splits):
        s = np.float32(0)
        for v in part:
            s = np.float32(s + v)
        total = np.float32(total + s)
    return total


def kernel(batch, invariant=False):
    # few rows -> split each row to keep the cores busy; many rows -> one pass per row
    n_splits = 4 if invariant else (1 if len(batch) >= 8 else 4)
    return [row_sum(r, n_splits) for r in batch]


def batch_demo(seed=0):
    X = np.random.default_rng(seed).standard_normal((16, 4096)).astype(np.float32)
    alone = kernel(X[1:2])[0]          # row 1 served on its own: batch of 1
    crowded = kernel(X)[1]              # the same row served in a batch of 16
    ref = float(np.sum(X[1].astype(np.float64)))
    differ = sum(kernel(X[i:i + 1])[0] != kernel(X)[i] for i in range(16))
    inv = sum(kernel(X[i:i + 1], True)[0] != kernel(X, True)[i] for i in range(16))
    return alone, crowded, ref, differ, inv


# 3. Agreement between repeated runs, at three levels ------------------------------------

def agreement(runs):
    """runs: list of dicts {"text": str, "tools": [tool names], "outcome": any}, one per run of the same task.

    Returns the share of run pairs that agree on the raw text, on the sequence of tool
    calls, and on the outcome. Pairs, not "all identical", so that one odd run does not
    zero the number.
    """
    n = len(runs)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]

    def share(key):
        return sum(runs[i][key] == runs[j][key] for i, j in pairs) / len(pairs)

    return {"text": share("text"), "tool sequence": share("tools"), "outcome": share("outcome")}


# 4. pass@k and pass^k from n trials per task (part 5) -----------------------------------

from math import comb


def pass_at_k(n: int, c: int, k: int) -> float:
    """P(at least one success in k trials), estimated from c successes in n trials of one task."""
    return 1.0 if n - c < k else 1 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n: int, c: int, k: int) -> float:
    """P(all k trials succeed), estimated from c successes in n trials of one task."""
    return comb(c, k) / comb(n, k) if c >= k else 0.0


def suite_scores(counts, n, k):
    """counts: successes per task (each task run n times). Average the per-task estimates over tasks."""
    m = len(counts)
    return (sum(pass_at_k(n, c, k) for c in counts) / m, sum(pass_hat_k(n, c, k) for c in counts) / m)


# 5. Did the pass rate move? Paired over tasks, bootstrapped over tasks -------------------

def paired_bootstrap(before, after, runs, draws=10_000, seed=0):
    """before, after: successes per task (out of `runs`) on the same tasks.
    Returns the mean change in pass rate and a 95% bootstrap interval, resampling TASKS (runs of one
    task share its difficulty, so tasks, not runs, are the unit)."""
    rng = random.Random(seed)
    d = [(a - b) / runs for b, a in zip(before, after)]
    m = len(d)
    means = sorted(sum(rng.choice(d) for _ in range(m)) / m for _ in range(draws))
    return sum(d) / m, means[int(0.025 * draws)], means[int(0.975 * draws)]


if __name__ == "__main__":
    print("assoc:", assoc_demo())
    k, seen = shuffle_demo()
    print("distinct totals over 10,000 shuffles:", k)
    print("batch demo:", batch_demo())
    runs = [
        {"text": "Refund issued for order 17.", "tools": ["get_order", "refund"], "outcome": "refunded"},
        {"text": "I have refunded order 17.", "tools": ["get_order", "refund"], "outcome": "refunded"},
        {"text": "Refund issued for order 17.", "tools": ["get_order", "search", "get_order", "refund"], "outcome": "refunded"},
        {"text": "Sorry, I could not find order 17.", "tools": ["get_order"], "outcome": "none"},
    ]
    print(agreement(runs))
    print("n=4,c=3:", [(k, pass_at_k(4, 3, k), pass_hat_k(4, 3, k)) for k in (1, 2, 3, 4)])
    # 30 tasks, 5 runs each; the second set is a build that lost 4 points of pass rate on average
    rng = random.Random(1)
    before = [sum(rng.random() < p for _ in range(5)) for p in [rng.betavariate(2.1, 0.9) for _ in range(30)]]
    after = [min(5, max(0, c + rng.choice([-1, -1, 0, 0, 0, 1]))) for c in before]
    print("before", sum(before) / 150, "after", sum(after) / 150, paired_bootstrap(before, after, 5))
    print(suite_scores(before, 5, 1), suite_scores(before, 5, 5))
