"""Figures for part 6 of the agent-evals series (evals that matter: cost, holdouts, leaderboards).

All numbers come from "AI Agents That Matter" (Kapoor et al., 2024): Table A1 (accuracy and
cost), Table 1 (holdout levels) and Table A7 (reported against reproduced accuracy).
The frontier in the first figure is computed here, not copied from the paper.
"""
from __future__ import annotations

import math

from lib import Canvas, Plot

# -- Table A1: (name, mean accuracy %, mean total cost USD, kind) -----------------------
# kind: "base" = the paper's dull baselines, "zs" = zero-shot, "agent" = a published agent design
TABLE_A1 = [
    ("LATS (GPT-4)", 88.0, 134.50, "agent"),
    ("LATS (GPT-3.5)", 80.4, 9.49, "agent"),
    ("LDB (GPT-4, GPT-3.5)", 91.0, 2.19, "agent"),
    ("LDB (Reflexion, GPT-4)*", 92.9, 7.26, "agent"),
    ("LDB (Reflexion, GPT-3.5)", 88.9, 4.19, "agent"),
    ("LDB (GPT-4)*", 93.3, 6.36, "agent"),
    ("LDB (GPT-3.5)", 80.2, 0.63, "agent"),
    ("GPT-4 zero-shot", 89.6, 1.93, "zs"),
    ("GPT-3.5 zero-shot", 73.9, 0.05, "zs"),
    ("Reflexion (GPT-4)", 87.8, 3.90, "agent"),
    ("Warming (GPT-4)", 93.2, 2.45, "base"),
    ("Retry (GPT-4)", 92.0, 2.51, "base"),
    ("Escalation", 85.0, 0.27, "base"),
]


def convex_frontier(points):
    """Upper convex hull of (cost, accuracy), cut at the most accurate point.

    Mixing two agents at random (probability p for one, 1 - p for the other) gives any point on
    the straight line between them in (cost, accuracy) space, so a point below the upper convex
    hull is beaten by a mixture. Cost is linear here; the log axis only changes how it is drawn.
    """
    pts = sorted({(c, a) for _, a, c, _ in points})
    hull: list[tuple[float, float]] = []
    for p in pts:
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) >= 0:  # hull[-1] is on or below the chord
                hull.pop()
            else:
                break
        hull.append(p)
    top = max(range(len(hull)), key=lambda i: hull[i][1])
    return hull[: top + 1]


def fig_pareto_humaneval():
    c = Canvas("pareto-humaneval", 720, 452,
               "Scatter plot of mean accuracy against mean total cost on a log axis for 13 HumanEval agents. "
               "The convex frontier runs from GPT-3.5 zero-shot through Escalation and Warming to LDB with GPT-4. "
               "LATS with GPT-4 sits far to the right and below the frontier.")
    x0, y0, w, h = 70, 36, 620, 320
    P = Plot(c, x0, y0, w, h, (math.log10(0.025), math.log10(320)), (70, 96))
    X = lambda cost: P.X(math.log10(cost))
    Y = P.Y
    # frame
    for v in range(70, 96, 5):
        c.line(x0, Y(v), x0 + w, Y(v), "gr")
        c.text(x0 - 8, Y(v) + 4, f"{v}", "d sm", "e")
    for v, lab in ((0.1, "$0.10"), (1, "$1"), (10, "$10"), (100, "$100")):
        c.line(X(v), y0, X(v), y0 + h, "gr")
        c.line(X(v), y0 + h, X(v), y0 + h + 4, "ax")
        c.text(X(v), y0 + h + 18, lab, "d sm", "m")
    c.line(x0, y0 + h, x0 + w, y0 + h, "ax")
    c.line(x0, y0, x0, y0 + h, "ax")
    c.text(x0 + w / 2, y0 + h + 38, "Mean total cost over 164 problems, USD, log scale", "d", "m")
    c.add(f'<text transform="translate(24 {y0 + h / 2:.1f}) rotate(-90)" class="d m">Mean accuracy, %</text>')

    # frontier, drawn as the curve a straight mixing line makes on a log axis
    fr = convex_frontier(TABLE_A1)
    pts = []
    for (ca, aa), (cb, ab) in zip(fr, fr[1:]):
        for i in range(41):
            t = i / 40
            pts.append((math.log10(ca + t * (cb - ca)), aa + t * (ab - aa)))
    P.curve(pts, "ln")

    # points
    pos = {n: (X(cost), Y(acc)) for n, acc, cost, _ in TABLE_A1}
    for n, acc, cost, kind in TABLE_A1:
        px, py = pos[n]
        if kind == "base":
            c.circle(px, py, 6, "sig")
        elif kind == "zs":
            c.circle(px, py, 5, "bx")
            c.add(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" class="ln"/>')
        else:
            c.circle(px, py, 5, "ink")

    def at(n, dx, dy):
        return pos[n][0] + dx, pos[n][1] + dy

    # key labels, hand-placed
    x, y = at("Warming (GPT-4)", 8, -16)
    c.text(x, y, "Warming 93.2 at $2.45", "s", "e")
    x, y = at("LDB (GPT-4)*", -6, -15)
    c.text(x, y, "LDB (GPT-4)* 93.3 at $6.36", "w")
    x, y = at("Retry (GPT-4)", 10, 5)
    c.text(x, y, "Retry 92.0 at $2.51", "s sm")
    x, y = at("Escalation", -10, -10)
    c.text(x, y, "Escalation", "s", "e")
    c.text(x, y + 15, "85.0 at $0.27", "s", "e")
    x, y = at("LATS (GPT-4)", 16, 24)
    c.text(x, y, "LATS (GPT-4)", "w", "e")
    c.text(x, y + 15, "88.0 at $134.50", "w", "e")
    # other labels
    x, y = at("LDB (Reflexion, GPT-4)*", 10, 3)
    c.text(x, y, "LDB (Reflexion, GPT-4)*", "d sm")
    x, y = at("LDB (GPT-4, GPT-3.5)", 10, 7)
    c.text(x, y, "LDB (GPT-4, GPT-3.5)", "d sm")
    x, y = at("LDB (Reflexion, GPT-3.5)", 10, 4)
    c.text(x, y, "LDB (Reflexion, GPT-3.5)", "d sm")
    x, y = at("Reflexion (GPT-4)", 10, 4)
    c.text(x, y, "Reflexion (GPT-4)", "d sm")
    gx, gy = pos["GPT-4 zero-shot"]
    c.line(gx, gy + 7, gx, gy + 62, "lnd")
    c.text(gx + 5, gy + 76, "GPT-4 zero-shot", "d sm", "e")
    x, y = at("LDB (GPT-3.5)", 10, 4)
    c.text(x, y, "LDB (GPT-3.5)", "d sm")
    x, y = at("LATS (GPT-3.5)", 10, 4)
    c.text(x, y, "LATS (GPT-3.5)", "d sm")
    x, y = at("GPT-3.5 zero-shot", 10, 4)
    c.text(x, y, "GPT-3.5 zero-shot", "d sm")

    # legend
    ly = y0 + h + 66
    c.circle(x0 + 6, ly, 6, "sig")
    c.text(x0 + 18, ly + 4, "baselines", "d sm")
    c.circle(x0 + 120, ly, 5, "ink")
    c.text(x0 + 132, ly + 4, "published agents", "d sm")
    c.circle(x0 + 276, ly, 5, "bx")
    c.add(f'<circle cx="{x0 + 276}" cy="{ly}" r="5" class="ln"/>')
    c.text(x0 + 288, ly + 4, "zero-shot", "d sm")
    c.line(x0 + 372, ly, x0 + 400, ly, "ln")
    c.text(x0 + 408, ly + 4, "convex frontier", "d sm")

    c.save("<b>Figure 1.</b> Mean accuracy against mean total cost for the 13 HumanEval agents in Table A1 of &quot;AI Agents That Matter&quot; "
           "(reported; five runs each, April 2024 prices). The line is the upper convex frontier, computed here with mixing between agents allowed, "
           "so a point below it is beaten by a lottery over two agents on it; * marks a configuration the LDB paper did not evaluate.")


# -- Table 1: level, what to hold out, benchmarks with an appropriate holdout, benchmarks surveyed
LEVELS = [
    ("Distribution-specific", "unseen samples from the same distribution", 1, 1),
    ("Task-specific", "out-of-distribution samples of the task", 3, 6),
    ("Domain-general", "whole tasks", 1, 8),
    ("Fully general", "whole domains", 0, 2),
]


def fig_holdout_levels():
    rh, gap, top = 78, 12, 62
    h = top + len(LEVELS) * (rh + gap) + 34
    c = Canvas("holdout-levels", 720, h,
               "Four levels of claimed generality, from distribution-specific to fully general, each with what to hold out and "
               "how many of 17 surveyed agent benchmarks had an appropriate holdout: 1 of 1, 3 of 6, 1 of 8 and 0 of 2.")
    c.text(56, 30, "WHAT THE AGENT IS CLAIMED TO DO, AND WHAT TO HOLD OUT", "d sm")
    c.text(700, 30, "BENCHMARKS WITH AN APPROPRIATE HOLDOUT", "d sm", "e")
    # the ladder arrow on the left
    c.arrow(26, top, 26, top + len(LEVELS) * (rh + gap) - gap - 4, "ln")
    c.add(f'<text transform="translate(14 {top + (len(LEVELS) * (rh + gap)) / 2:.1f}) rotate(-90)" class="d sm m">held-out set differs more</text>')
    for i, (name, hold, ok, n) in enumerate(LEVELS):
        y = top + i * (rh + gap)
        x = 50 + 22 * i
        c.rect(x, y, 704 - x, rh, "bxs" if i == len(LEVELS) - 1 else "bx")
        c.text(x + 16, y + 26, name, "h")
        c.text(x + 16, y + 48, "hold out", "d sm")
        c.text(x + 16 + 76, y + 48, hold, "w sm")
        c.text(x + 16, y + 66, f"level {i + 1} of 4", "d sm")
        # one dot per benchmark at this level
        dx = 16
        end = 688
        for k in range(n):
            cx = end - (n - 1 - k) * dx - 5
            if k < ok:
                c.circle(cx, y + 30, 5.5, "sig")
            else:
                c.circle(cx, y + 30, 5.5, "bx")
                c.add(f'<circle cx="{cx:.1f}" cy="{y + 30}" r="5.5" class="ln"/>')
        c.text(end, y + 62, f"{ok} of {n}", "h", "e")
    ly = top + len(LEVELS) * (rh + gap) + 8
    c.circle(56, ly, 5.5, "sig")
    c.text(68, ly + 4, "appropriate holdout", "d sm")
    c.circle(214, ly, 5.5, "bx")
    c.add(f'<circle cx="214" cy="{ly}" r="5.5" class="ln"/>')
    c.text(226, ly + 4, "not appropriate", "d sm")
    c.text(700, ly + 4, "5 of 17 in all", "d sm", "e")
    c.save("<b>Figure 2.</b> The paper's four levels of generality, what to hold out at each, and how many of the 17 agent benchmarks it surveyed "
           "had an appropriate holdout at that level (reported). The authors assigned the levels by judgement where a benchmark's paper was unclear.")


# -- Table A7: reported against reproduced HumanEval accuracy ---------------------------
REPRO = [
    ("LATS (GPT-4)", 94.4, 88.0),
    ("LDB (Reflexion, GPT-3.5)", 95.1, 88.9),
    ("Reflexion (GPT-4)", 91.0, 87.8),
    ("LDB (GPT-3.5)", 82.9, 80.2),
    ("LDB (GPT-4, GPT-3.5)", 89.6, 91.0),
    ("GPT-4 baseline in LDB paper", 75.0, 89.6),
]


def fig_repro_gap():
    rows = sorted(REPRO, key=lambda r: -(r[1] - r[2]))
    rh, top = 44, 70
    h = top + rh * len(rows) + 84
    c = Canvas("repro-gap", 720, h,
               "Dumbbell chart of reported against reproduced HumanEval accuracy for six agents, ordered by the gap. "
               "Four agents were reported higher than reproduced, by 2.7 to 6.4 points; two were reported lower, by 1.4 and 14.6 points.")
    x0, w = 232, 400
    lo, hi = 70, 100
    X = lambda v: x0 + (v - lo) / (hi - lo) * w
    c.text(16, 36, "AGENT", "d sm")
    c.text(700, 36, "REPORTED MINUS", "d sm", "e")
    c.text(700, 50, "REPRODUCED", "d sm", "e")
    for v in range(lo, hi + 1, 5):
        c.line(X(v), top - 8, X(v), top + rh * len(rows), "gr")
        c.text(X(v), top + rh * len(rows) + 16, f"{v}", "d sm", "m")
    c.line(x0, top + rh * len(rows), x0 + w, top + rh * len(rows), "ax")
    c.text(x0 + w / 2, top + rh * len(rows) + 36, "HumanEval accuracy, %", "d", "m")
    for i, (name, rep, rer) in enumerate(rows):
        y = top + i * rh + rh / 2
        gap = rep - rer
        under = gap < 0
        c.text(16, y + 4, name, "w")
        a, b = sorted((X(rep), X(rer)))
        c.line(a, y, b, y, "lns" if under else "ln")
        # reported: hollow; reproduced: filled
        c.circle(X(rep), y, 6, "bx")
        c.add(f'<circle cx="{X(rep):.1f}" cy="{y:.1f}" r="6" class="{"lns" if under else "ln"}"/>')
        c.circle(X(rer), y, 6, "sig" if under else "ink")
        lx, rx_ = (X(min(rep, rer)), X(max(rep, rer)))
        c.text(lx - 11, y + 4, f"{min(rep, rer):.1f}", "d sm", "e")
        c.text(rx_ + 11, y + 4, f"{max(rep, rer):.1f}", "d sm")
        c.text(700, y + 4, f"{gap:+.1f}", "s" if under else "w", "e")
    ly = top + rh * len(rows) + 62
    c.circle(22, ly, 6, "bx")
    c.add(f'<circle cx="22" cy="{ly}" r="6" class="ln"/>')
    c.text(34, ly + 4, "reported", "d sm")
    c.circle(134, ly, 6, "ink")
    c.text(146, ly + 4, "reproduced, mean of five runs", "d sm")
    c.text(700, ly + 4, "orange: reported lower than reproduced", "s sm", "e")
    c.save("<b>Figure 3.</b> Reported and reproduced HumanEval accuracy for six agents, from Table A7 of the paper, ordered by reported minus reproduced. "
           "Reproduced values are means of five runs with April 2024 models; all numbers are reported by the paper, and the differences are simple subtraction.")


# -- the ten-step protocol, grouped; (group, [(number, title, detail, parts)]) ------------
PROTOCOL = [
    ("decide", [(1, "Start from a decision", "whose choice does this number inform?", "Part 6")]),
    ("test the deterministic parts", [(2, "Test them like software", "tools, parsers, schemas, invariants; every commit", "Part 5")]),
    ("read and grade", [
        (3, "Read the traces before you count", "20 to 50 real failures, grouped, before any metric", "Parts 2, 3"),
        (4, "Check the grader against people", "chance-corrected agreement on your own labels", "Part 3"),
    ]),
    ("run repeatedly", [(5, "Run each task several times", "about five; record successes per task", "Parts 4, 5")]),
    ("report", [(6, "Report a distribution", "pass@1 beside pass^k, an interval, cost per task", "Parts 5, 6")]),
    ("compare and hold out", [
        (7, "Compare against dull baselines", "retry, escalation, the previous build; paired interval", "Parts 5, 6"),
        (8, "Hold something out", "tasks not tuned on, at the level of generality claimed", "Part 6"),
    ]),
    ("reproduce", [(9, "Make it reproducible", "pin versions, state subsets, publish the harness", "Parts 4, 6")]),
    ("state it", [(10, "Say what the number is", "runs passed, tasks, interval, pass^k, dollars per task", "")]),
]


def fig_series_protocol():
    bh, g_in, g_out, pad = 42, 12, 14, 7
    top = 16
    # lay out
    y = top
    layout = []
    for gname, steps in PROTOCOL:
        gy = y
        y += pad
        boxes = []
        for j, st in enumerate(steps):
            boxes.append((y, st))
            y += bh + (g_in if j < len(steps) - 1 else 0)
        y += pad
        layout.append((gname, gy, y, boxes))
        y += g_out
    h = int(y - g_out + 16)
    c = Canvas("series-protocol", 720, h,
               "A one-page flow of the ten-step protocol that closes the series: decide, test the deterministic parts, read and grade, "
               "run repeatedly, report, compare and hold out, reproduce, and finally say what the number is. Each step names the parts of the series it comes from.")
    bx0, bw = 228, 470
    prev = None
    for gname, gy, gy2, boxes in layout:
        c.rect(10, gy, 700, gy2 - gy, "bxd")
        c.text(26, gy + (gy2 - gy) / 2 + 4, gname.upper(), "d sm")
        for by, (num, title, detail, parts) in boxes:
            last = num == 10
            c.rect(bx0, by, bw, bh, "bxs" if last else "bx")
            c.text(bx0 + 16, by + 27, f"{num}", "s lg")
            c.text(bx0 + 40, by + 19, title, "h")
            c.text(bx0 + 40, by + 35, detail, "d sm")
            if parts:
                c.text(bx0 + bw - 14, by + 19, parts, "d sm", "e")
            if prev is not None:
                c.arrow(bx0 + 20, prev, bx0 + 20, by - 1, "ln")
            prev = by + bh + 1
    c.save("<b>Figure 4.</b> The ten-step protocol that closes the post, grouped by purpose, with the parts of the series each step draws on. "
           "Illustrative: it summarises the series and is not a measurement.")


def build():
    fig_pareto_humaneval()
    fig_holdout_levels()
    fig_repro_gap()
    fig_series_protocol()


if __name__ == "__main__":
    build()
