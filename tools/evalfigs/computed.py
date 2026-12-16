"""Numbers and figures that come from arithmetic or a short simulation, not from a paper.

Run `python3 tools/evalfigs/make.py` to rewrite every figure. Each function here
returns the numbers a post quotes, so the text and the figure cannot disagree.
"""
from __future__ import annotations

import math
from math import comb, sqrt

import numpy as np

from lib import Canvas, Plot

Z95 = 1.959963984540054


# -- statistics used in the text ------------------------------------------------

def passk_hom(p: float, k: int) -> tuple[float, float]:
    """(pass@k, pass^k) when every trial succeeds independently with probability p."""
    return 1 - (1 - p) ** k, p ** k


def passk_est(n: int, c: int, k: int) -> tuple[float, float]:
    """Unbiased estimates of (pass@k, pass^k) for one task with c successes in n trials."""
    at_least_one = 1.0 if n - c < k else 1 - comb(n - c, k) / comb(n, k)
    all_k = comb(c, k) / comb(n, k) if c >= k else 0.0
    return at_least_one, all_k


def wilson(x: int, n: int, z: float = Z95) -> tuple[float, float]:
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def benchmark_se(n_tasks: int, k_runs: int, mean: float = 0.7, a: float = 2.1, b: float = 0.9) -> float:
    """Standard error of a benchmark score: n tasks, each run k times.

    Task difficulty p_i ~ Beta(a, b) (mean 0.7 here). Var = Var(p)/n + E[p(1-p)]/(n k):
    repeating runs removes only the second term.
    """
    var_p = a * b / ((a + b) ** 2 * (a + b + 1))
    e_pq = mean - (var_p + mean ** 2)
    return sqrt(var_p / n_tasks + e_pq / (n_tasks * k_runs))


def hetero_example():
    """A task population in which pass@1 hides what pass^8 shows."""
    pop = [(0.50, 0.95), (0.30, 0.60), (0.20, 0.10)]  # (share of tasks, per-run success)
    out = {}
    for k in (1, 2, 4, 8):
        out[k] = (sum(w * (1 - (1 - p) ** k) for w, p in pop), sum(w * p ** k for w, p in pop))
    return pop, out


def kappa(tp: int, fp: int, fn: int, tn: int) -> tuple[float, float, float]:
    n = tp + fp + fn + tn
    po = (tp + tn) / n
    pe = ((tp + fp) * (tp + fn) + (fn + tn) * (fp + tn)) / (n * n)
    return po, pe, (po - pe) / (1 - pe)


# -- the floating-point demo -------------------------------------------------------

def float_orders(n=4096, trials=300, seed=0):
    rng = np.random.default_rng(seed)
    x = (rng.standard_normal(n) * np.exp(rng.standard_normal(n) * 2)).astype(np.float32)
    exact = float(np.sum(x.astype(np.float64)))
    sums = []
    for _ in range(trials):
        s = np.float32(0)
        for t in x[rng.permutation(n)]:
            s = np.float32(s + t)
        sums.append(float(s))
    return exact, np.array(sums)


# -- figures --------------------------------------------------------------------------

def fig_pass_curves():
    c = Canvas("pass-curves", 720, 336, "Two panels. Left: for a single task with success probability 0.9, 0.7 or 0.5 per run, pass-at-k rises towards 1 with k while pass-hat-k falls towards 0. Right: the same for a mixed set of tasks.")
    ks = list(range(1, 17))
    # left panel
    L = Plot(c, 56, 40, 270, 210, (1, 16), (0, 1))
    c.text(56, 22, "One task, p = 0.9, 0.7, 0.5", "h")
    L.frame([1, 4, 8, 12, 16], [0, .25, .5, .75, 1], "k runs", "", yfmt=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for p, lab in ((0.9, "0.9"), (0.7, "0.7"), (0.5, "0.5")):
        L.curve([(k, passk_hom(p, k)[0]) for k in ks], "ln")
        L.curve([(k, passk_hom(p, k)[1]) for k in ks], "lns")
    c.text(L.X(16) - 4, L.Y(1) + 14, "pass@k", "w sm", "e")
    c.text(L.X(16) - 4, L.Y(0) - 8, "pass^k", "s sm", "e")
    c.text(L.X(8) + 4, L.Y(0.9 ** 8) - 6, "0.9", "s sm")
    c.text(L.X(8) + 4, L.Y(0.7 ** 8) - 6, "0.7", "s sm")
    c.text(L.X(6), L.Y(0.5 ** 6) - 6, "0.5", "s sm")
    # right panel: heterogeneous tasks
    pop, res = hetero_example()
    R = Plot(c, 392, 40, 280, 210, (1, 16), (0, 1))
    c.text(392, 22, "A task set with mixed difficulty", "h")
    R.frame([1, 4, 8, 12, 16], [0, .25, .5, .75, 1], "k runs", yfmt=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    R.curve([(k, sum(w * (1 - (1 - p) ** k) for w, p in pop)) for k in ks], "ln")
    R.curve([(k, sum(w * p ** k for w, p in pop)) for k in ks], "lns")
    c.text(R.X(16) - 4, R.Y(0.96) + 16, "pass@k", "w sm", "e")
    c.text(R.X(16) - 4, R.Y(0.34) + 20, "pass^k", "s sm", "e")
    c.circle(R.X(1), R.Y(res[1][0]), 4, "ink")
    c.text(R.X(1) + 14, R.Y(res[1][0]) + 4, f"k=1: {res[1][0]:.3f}", "w sm")
    c.circle(R.X(8), R.Y(res[8][1]), 4, "sig")
    c.text(R.X(8) + 8, R.Y(res[8][1]) - 8, f"pass^8: {res[8][1]:.2f}", "s sm")
    c.text(56, 304, "Tasks in the right panel: 50% at p=0.95, 30% at p=0.60, 20% at p=0.10.", "d sm")
    c.text(56, 320, "Both panels are arithmetic, not measurements.", "d sm")
    c.save("<b>Figure 2.</b> The two ways of counting a repeated run. <b>pass@k</b> (black) asks for at least one success in k runs and climbs; <b>pass^k</b> (orange) asks for all k to succeed and falls. On the right, a mix of easy and hard tasks has the same pass@1 as many other mixes, and a pass^8 of about one in three.")


def fig_float_orders():
    exact, sums = float_orders()
    vals, counts = np.unique(sums, return_counts=True)
    c = Canvas("float-orders", 720, 290, "A bar chart: the same 4096 float32 numbers, added in 300 random orders, give 56 different totals spread over about six millionths of the true value.")
    lo, hi = vals.min(), vals.max()
    pad = (hi - lo) * 0.08
    P = Plot(c, 56, 36, 630, 170, (lo - pad, hi + pad), (0, counts.max() * 1.15))
    c.text(56, 20, "Same 4,096 numbers, 300 random orders of addition (float32)", "h")
    xt = [vals[0], vals[len(vals) // 2], vals[-1]]
    P.frame([], [], xlabel="the computed total", ylabel="orders")
    bw = max(3.0, P.w / (len(vals) * 1.6))
    for v, n in zip(vals, counts):
        x, y = P.X(v), P.Y(n)
        c.rect(x - bw / 2, y, bw, P.Y(0) - y, "ink", rx=1)
    ex = P.X(exact)
    c.line(ex, P.y0, ex, P.y0 + P.h, "lns")
    c.text(ex + 6, P.y0 + 12, "exact total (float64)", "s sm")
    c.text(P.X(lo), P.y0 + P.h + 18, f"{lo:.5f}", "d sm", "m")
    c.text(P.X(hi), P.y0 + P.h + 18, f"{hi:.5f}", "d sm", "m")
    c.text(56, 278, f"{len(vals)} distinct totals; largest minus smallest = {(hi - lo) / abs(exact):.1e} of the total. The data are random; only the order changes.", "d sm")
    c.save("<b>Figure 2.</b> Addition on a computer is not associative. Nothing here is noisy: the numbers are fixed, and only the order in which they are added changes. A GPU kernel that splits a sum differently for a different batch size does the same thing at scale.")
    return exact, vals, counts


def fig_compounding():
    c = Canvas("compounding", 720, 300, "Probability that two runs of an agent stay identical for T steps, when each step independently diverges with probability epsilon of 0.1, 1 or 5 percent. It falls to 90, 37 and 0.6 percent at 100 steps.")
    P = Plot(c, 64, 36, 600, 200, (0, 100), (0, 1))
    c.text(64, 20, "Chance that two runs are still identical after T steps", "h")
    P.frame([0, 20, 40, 60, 80, 100], [0, .25, .5, .75, 1], "steps in the run, T", yfmt=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for eps, lab, cls in ((0.001, "0.1% per step", "ln"), (0.01, "1% per step", "ln"), (0.05, "5% per step", "lns")):
        P.curve([(t, (1 - eps) ** t) for t in range(0, 101)], cls)
        c.text(P.X(100) - 4, P.Y((1 - eps) ** 100) - 7, f"{lab}: {(1 - eps) ** 100:.1%}", "w sm" if cls == "ln" else "s sm", "e")
    c.text(64, 286, "(1 - ε)^T. A model of the compounding, not a measurement of any agent.", "d sm")
    c.save("<b>Figure 6.</b> Small per-step differences compound. If each step of a run has an independent chance ε of differing from a repeat of the same run, the chance that two runs agree all the way through is (1 − ε)<sup>T</sup>, and a long agent loop has many steps.")


def fig_se_vs_k():
    c = Canvas("se-vs-k", 720, 310, "Standard error of a benchmark score against the number of runs per task, for sets of 25, 50, 100 and 200 tasks. Extra runs help only until the task-sampling floor.")
    P = Plot(c, 64, 36, 560, 200, (1, 20), (0, 0.11))
    c.text(64, 20, "Standard error of the score, by runs per task", "h")
    P.frame([1, 5, 10, 15, 20], [0, .025, .05, .075, .1], "runs per task, k", yfmt=lambda v: f"{v * 100:.1f}".rstrip("0").rstrip(".") + " pts")
    for n in (25, 50, 100, 200):
        P.curve([(k, benchmark_se(n, k)) for k in range(1, 21)], "lns" if n == 50 else "ln")
        c.text(P.X(20) + 6, P.Y(benchmark_se(n, 20)) + 4, f"{n} tasks", "s sm" if n == 50 else "w sm")
    c.text(64, 296, "Tasks have a difficulty p ~ Beta(2.1, 0.9), mean 0.70. SE² = Var(p)/n + E[p(1-p)]/(n·k). A model, not a measurement.", "d sm")
    c.save("<b>Figure 3.</b> Re-running each task helps, then stops helping. The first term of the variance comes from <em>which tasks you picked</em>, and no number of repeat runs on the same tasks shrinks it.")


if __name__ == "__main__":
    pass
