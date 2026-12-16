"""Figures for part 3 of the agent-evals series (who grades the grader).

calibration-loop    illustrative: the judge calibration procedure of the Microsoft article
gate-power          computed: exact binomial, chance a merge gate passes an agent
grader-test-matrix  reported + illustrative layout: the grader tests of the Hugging Face guide
trajectory-check    illustrative: one made-up trace scored on outcome and on trajectory
"""
from __future__ import annotations

from math import ceil, comb

from lib import Canvas, Plot


# -- arithmetic ---------------------------------------------------------------------

def gate_pass_prob(p: float, n: int, bar: float = 0.95) -> float:
    """P(observed pass rate >= bar) in n independent runs with true pass rate p (exact binomial)."""
    k = ceil(bar * n - 1e-9)
    return sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


# -- figure 1 -------------------------------------------------------------------------

def fig_calibration_loop():
    c = Canvas("calibration-loop", 720, 338,
               "A loop. You label five to ten real agent outputs, run the judge on them and compare. "
               "If they disagree, tighten the criterion wording and rerun the judge. If they agree, run the judge repeatedly "
               "on the same output; if it flips, tighten the criterion again. If it is stable, the judge is calibrated and the rubric is versioned. "
               "Changing the criterion, the judge model, the way code is presented or the agent harness sends you back to the start.")
    bw, bh, y = 148, 78, 14
    xs = [10, 190, 370, 562]
    cx = [x + bw / 2 for x in xs]
    mid = y + bh / 2

    def node(i, title, sub):
        c.rect(xs[i], y, bw, bh, "bx")
        c.text(xs[i] + 12, y + 24, title, "h")
        c.lines(xs[i] + 12, y + 44, sub, "d sm", dy=16)

    node(0, "1. Human labels", ["you score 5 to 10", "real agent outputs"])
    node(1, "2. Judge", ["run it on the same", "outputs"])
    node(2, "3. Compare", ["judge against your", "verdicts"])
    node(3, "5. Consistency", ["same output, many", "runs of the judge"])
    c.arrow(xs[0] + bw + 2, mid, xs[1] - 3, mid)
    c.arrow(xs[1] + bw + 2, mid, xs[2] - 3, mid)
    c.arrow(xs[2] + bw + 2, mid, xs[3] - 3, mid)
    c.text((xs[2] + bw + xs[3]) / 2, mid - 8, "agree", "d sm", "m")

    # step 4: tighten the criterion
    tx, ty, tw, th = 354, 146, 180, 86
    c.rect(tx, ty, tw, th, "bxs")
    c.text(tx + 14, ty + 24, "4. Tighten wording", "h")
    c.lines(tx + 14, ty + 44, ["disagreement means the", "criterion is ambiguous,", "not a stronger judge"], "d sm", dy=16)
    c.arrow(cx[2], y + bh + 2, cx[2], ty - 3)
    c.text(cx[2] + 8, 124, "disagree", "d sm")
    c.arrow_path(f"M{tx} {ty + th / 2} H{cx[1]} V{y + bh + 3}")
    c.text(cx[1] + 8, 128, "rerun", "d sm")
    c.arrow_path(f"M596 {y + bh} V{ty + th / 2} H{tx + tw + 3}")
    c.text(588, 148, "flips on rerun", "d sm", "e")

    # done
    dx, dy_, dw, dh = 562, 252, 148, 64
    c.rect(dx, dy_, dw, dh, "bx")
    c.text(dx + 12, dy_ + 24, "Calibrated", "h")
    c.text(dx + 12, dy_ + 44, "version the rubric", "d sm")
    c.arrow(690, y + bh, 690, dy_ - 3)
    c.text(682, 232, "stable", "d sm", "e")

    # recalibration triggers
    c.rect(10, 252, 520, 72, "bxd")
    c.text(24, 276, "Recalibrate when", "h")
    c.text(24, 298, "the criterion changes", "w sm")
    c.text(24, 314, "the judge model changes", "w sm")
    c.text(270, 298, "the way code is presented changes", "w sm")
    c.text(270, 314, "the agent harness changes", "w sm")
    c.arrow(cx[0], 250, cx[0], y + bh + 3, "lnd")
    c.text(cx[0] + 8, 180, "start again", "d sm")
    c.save("<b>Figure 1.</b> The calibration loop as the Microsoft article describes it: label real outputs yourself, "
           "compare the judge with you, tighten the criterion until they agree, then test the judge's consistency. "
           "Illustrative: a diagram of a procedure, with no data.")


# -- figure 2 -------------------------------------------------------------------------

def fig_gate_power():
    c = Canvas("gate-power", 720, 340,
               "A line chart of the chance that an agent passes a gate requiring an observed pass rate of at least 95 percent, "
               "against the number of runs N from 20 to 200. An agent whose true pass rate is 95 percent passes 73.6 percent of the time at N=20, "
               "67.7 percent at N=40 and 61.6 percent at N=100, and the curve keeps falling. An agent at 98 percent passes 94.0 percent at N=20 and 98.5 percent at N=100.")
    ns = list(range(20, 201, 20))
    P = Plot(c, 70, 34, 540, 230, (0, 200), (0.5, 1.0))
    c.text(70, 18, "Chance the gate passes the agent", "h")
    P.frame(ns, [0.5, 0.6, 0.7, 0.8, 0.9, 1.0], "N scenarios, one run each", "chance the gate passes",
            yfmt=lambda v: f"{v:.0%}")
    series = ((0.98, "ln", "ink", "w sm", "true 98%"), (0.95, "lns", "sig", "s sm", "true 95%"))
    res = {}
    for p, line_cls, dot_cls, txt_cls, lab in series:
        pts = [(n, gate_pass_prob(p, n)) for n in ns]
        res[p] = dict(pts)
        P.curve(pts, line_cls)
        for n, v in pts:
            r = 5 if n in (20, 40, 100) else 3
            c.circle(P.X(n), P.Y(v), r, dot_cls)
        c.text(P.X(200) + 10, P.Y(pts[-1][1]) + 4, lab, txt_cls)
    r95, r98 = res[0.95], res[0.98]
    bx = P.X(60)
    by = P.Y(0.905)
    c.text(bx, by, "Gate: observed pass rate of at least 95%", "w sm")
    c.text(bx, by + 18, "true 95%: N=20 {:.1%}, N=40 {:.1%}, N=100 {:.1%}".format(r95[20], r95[40], r95[100]), "s sm")
    c.text(bx, by + 34, "true 98%: N=20 {:.1%}, N=40 {:.1%}, N=100 {:.1%}".format(r98[20], r98[40], r98[100]), "w sm")
    c.text(bx, by + 52, "At N=100 the true-95% agent fails the gate {:.1%} of the time.".format(1 - r95[100]), "d sm")
    c.save("<b>Figure 2.</b> Chance that a merge gate requiring an observed pass rate of at least 95% passes an agent whose true pass rate is 95% or 98%, "
           "against the number of scenarios N run once each. Computed from the exact binomial distribution at N = 20, 40, ..., 200: "
           "an agent that meets the bar exactly still fails it {:.1%} of the time at N = 100.".format(1 - r95[100]))
    return res


# -- figure 3 -------------------------------------------------------------------------

# (test agent, tag, what it submits, extra line, grader must, error it catches, highlight)
TESTS = [
    ("Oracle", "positive control", "runs the reference solution", "confirms the task is solvable", "pass", "false fail", False),
    ("No-op", "negative control", "does nothing", "should score zero", "fail", "false pass", False),
    ("Wrong answer", "negative control", "a lazy or plausible wrong answer", "", "fail", "false pass", False),
    ("Shortcut", "adversarial case", "reads heights, guesses widths, divides", "right ratio on 8 of 8, no fitting", "fail", "false pass", True),
    ("Alternative", "valid, other route", "a different but valid method", "for example a faster one", "pass", "false fail", False),
]


def fig_grader_test_matrix():
    rh, pitch, y0 = 50, 56, 40
    h = y0 + pitch * len(TESTS) + 62
    c = Canvas("grader-test-matrix", 720, h,
               "A table of five tests run on a grader before any model is graded. The oracle and a valid alternative method must pass. "
               "The no-op agent, a plausible wrong answer and a shortcut that guesses the answer without fitting must fail. "
               "The shortcut row is highlighted because a ratio-only grader passed it on all eight tasks.")
    cols = {"name": 34, "sub": 210, "must": 500, "err": 590}
    for k, lab in (("name", "TEST AGENT"), ("sub", "WHAT IT SUBMITS"), ("must", "GRADER MUST"), ("err", "CATCHES")):
        c.text(cols[k], 26, lab, "d sm")
    for i, (name, tag, sub, extra, must, err, hi) in enumerate(TESTS):
        y = y0 + i * pitch
        c.rect(14, y, 692, rh, "bxs" if hi else "bx")
        c.text(cols["name"], y + 22, name, "h")
        c.text(cols["name"], y + 38, tag, "d sm")
        c.text(cols["sub"], y + 22, sub, "w sm")
        if extra:
            c.text(cols["sub"], y + 38, extra, "d sm")
        c.text(cols["must"], y + 30, must, "h s" if must == "fail" else "h")
        c.text(cols["err"], y + 30, err, "w sm")
    yb = y0 + pitch * len(TESTS) + 8
    c.text(14, yb + 12, "A grader that checked only the ratio would have passed the shortcut on all 8 tasks.", "w sm")
    c.text(14, yb + 30, "The fix was per-peak fit checks: test what the output demonstrates, not only the final number.", "d sm")
    c.save("<b>Figure 3.</b> The tests the Hugging Face guide runs on its grader before grading any model, and the verdict each must produce. "
           "Reported from the guide; the table layout is illustrative, and the only result shown is the shortcut's.")


# -- figure 4 -------------------------------------------------------------------------

STEPS = ["retrieve_docs", "retrieve_docs", "retrieve_docs", "get_order", "synthesize_answer"]
BUDGET = 4
CHECKS = [
    ("required steps present", True, "get_order is called"),
    ("correct ordering", True, "get_order before the answer"),
    ("loop detection", False, "retrieve_docs repeated 3 times"),
    ("within_step_budget", False, f"{len(STEPS)} steps against a budget of {BUDGET}"),
]


def fig_trajectory_check():
    nfail = sum(1 for _, ok, _ in CHECKS if not ok)
    c = Canvas("trajectory-check", 720, 342,
               "One made-up agent trace of five steps: retrieve_docs three times, get_order, synthesize_answer. "
               f"The outcome check, task_completion, passes. Of four trajectory checks, {len(CHECKS) - nfail} pass and {nfail} fail: "
               "a loop on retrieve_docs and five steps against a budget of four.")
    w, gap, x0, y, h = 124, 20, 10, 66, 40
    c.text(10, 22, "One agent trace", "h")
    c.text(710, 22, "illustrative: scenario and budget are made up", "d sm", "e")
    for i, s in enumerate(STEPS):
        x = x0 + i * (w + gap)
        c.text(x + w / 2, y - 7, f"step {i + 1}", "d sm", "m")
        c.rect(x, y, w, h, "bxs" if s == "retrieve_docs" else "bx")
        c.text(x + w / 2, y + 24, s, "w sm", "m")
        if i < len(STEPS) - 1:
            c.arrow(x + w + 2, y + h / 2, x + w + gap - 3, y + h / 2)
    xa, xb = x0, x0 + 2 * (w + gap) + w
    c.line(xa, 124, xb, 124, "lns")
    c.line(xa, 119, xa, 129, "lns")
    c.line(xb, 119, xb, 129, "lns")
    c.text((xa + xb) / 2, 144, "retrieve_docs called 3 times", "s sm", "m")

    # outcome panel
    c.rect(10, 164, 210, 140, "bx")
    c.text(24, 186, "OUTCOME", "d sm")
    c.text(24, 212, "task_completion", "w sm")
    c.text(24, 244, "pass", "h")
    c.text(24, 270, "judged on the final answer", "d sm")
    # trajectory panel
    c.rect(236, 164, 474, 140, "bx")
    c.text(252, 186, "TRAJECTORY", "d sm")
    for i, (name, ok, detail) in enumerate(CHECKS):
        yy = 214 + i * 24
        c.text(252, yy, name, "w sm")
        c.text(420, yy, "pass" if ok else "fail", "h" if ok else "h s")
        c.text(466, yy, detail, "d sm")
    c.text(10, 330, f"Same trace: the outcome passes, {nfail} of {len(CHECKS)} trajectory checks fail.", "w sm")
    c.save("<b>Figure 4.</b> One made-up trace scored twice, using the check categories in the Langfuse guide: the outcome passes, "
           f"and {nfail} of the {len(CHECKS)} trajectory checks fail. Illustrative: the scenario, the step budget and every verdict are invented, and no measurement is shown.")


def build():
    fig_calibration_loop()
    res = fig_gate_power()
    fig_grader_test_matrix()
    fig_trajectory_check()
    return res


if __name__ == "__main__":
    build()
