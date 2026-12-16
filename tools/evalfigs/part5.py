"""Figures for part 5 of the agent-evals series (what survives of software testing).

Figure numbers in the captions are the order of appearance in the post, counting
the two figures that already exist (pass-curves = 2, se-vs-k = 3):
  1 test-translation, 4 tau2-dual-control, 5 tau-passk, 6 tau2-ablation.
"""
from __future__ import annotations

from lib import Canvas, Plot, E

# Rough text widths in px per character, by size class (the site's mono face is ~0.55 em).
_W = {"mono12": 6.6, "mono11": 6.05, "mono13": 7.15, "sans14": 7.5}


def _est(s: str, cls: str) -> float:
    c = cls.split()
    if "h" in c:
        return len(s) * _W["sans14"]
    if "sm" in c:
        return len(s) * _W["mono11"]
    if "lg" in c:
        return len(s) * _W["mono13"]
    return len(s) * _W["mono12"]


def T(c: Canvas, x, y, s, cls="", anchor=None, maxw=None):
    """Write text, failing loudly when the width estimate exceeds the room given."""
    w = _est(s, cls)
    if maxw is not None and w > maxw:
        raise ValueError(f"{c.name}: '{s}' ~{w:.0f}px > {maxw}px")
    if anchor == "m":
        lo, hi = x - w / 2, x + w / 2
    elif anchor == "e":
        lo, hi = x - w, x
    else:
        lo, hi = x, x + w
    if lo < 0 or hi > c.w:
        raise ValueError(f"{c.name}: '{s}' leaves the canvas ({lo:.0f}..{hi:.0f})")
    c.text(x, y, s, cls, anchor)


# ---------------------------------------------------------------------------
# Figure 1: the translation table

TRANSLATION = [
    # (tag, subtitle, box class, tag class, rows, footer, footer class)
    ("Survives", "still a function", "bx", "h",
     [("Unit tests", ["tools, parsers, validators,", "permission checks, budgets"]),
      ("Invariants", ["property checks over many runs:", "a refund never exceeds the limit"]),
      ("Violation bound", ["n clean runs bound the rate", "at about 3/n, 95% confidence"])],
     ["Keep as is.", "Must pass on every commit."], "w sm"),
    ("Bends", "still works, reads differently", "bxd", "h",
     [("Record and replay", ["integration test of the code", "you wrote, not of the model"]),
      ("Schema assertions", ["valid output, allowed tool,", "right types; not exact words"]),
      ("Regression canary", ["re-run each task k > 1 times;", "a drop is a hypothesis test"])],
     ["Keep, but score as", "an estimate, not pass or fail."], "w sm"),
    ("Collapses", "becomes something else", "bxs", "h s",
     [("assertEqual on text", ["same meaning, different", "words: fails by construction"]),
      ("Snapshot tests", ["raw-string agreement can be", "0% at 100% answer agreement"]),
      ("Single-run verdict", ["a fact about one trajectory,", "not about the agent"])],
     ["Replace with distributions:", "pass@1 and pass^k."], "s sm"),
]


def fig_test_translation():
    col_w, gap, x_first = 224, 14, 10
    top, head, row_h, foot = 10, 58, 66, 52
    col_h = head + 3 * row_h + foot
    c = Canvas("test-translation", 720, top + col_h + 10,
               "A three-column table sorting software-testing terms by what happens to them for AI agents. "
               "Survives: unit tests of tools and parsers, invariants and property checks. "
               "Bends: integration tests with record and replay, schema assertions, regression suites as a canary run k times. "
               "Collapses: assertEqual on text, snapshot tests, the single-run verdict.")
    inner = col_w - 28
    for j, (tag, sub, bcls, tcls, rows, footer, fcls) in enumerate(TRANSLATION):
        x = x_first + j * (col_w + gap)
        c.rect(x, top, col_w, col_h, bcls)
        T(c, x + 14, top + 26, tag, tcls, maxw=inner)
        T(c, x + 14, top + 44, sub, "d sm", maxw=inner)
        c.line(x, top + head, x + col_w, top + head, "gr")
        for i, (name, desc) in enumerate(rows):
            ry = top + head + i * row_h
            if i:
                c.line(x, ry, x + col_w, ry, "gr")
            T(c, x + 14, ry + 24, name, "h", maxw=inner)
            for k, d in enumerate(desc):
                T(c, x + 14, ry + 42 + k * 14, d, "d sm", maxw=inner)
        fy = top + head + 3 * row_h
        c.line(x, fy, x + col_w, fy, "gr")
        for k, f in enumerate(footer):
            T(c, x + 14, fy + 22 + k * 15, f, fcls, maxw=inner)
    c.save("<b>Figure 1.</b> The vocabulary of software testing, sorted by what happens to each term when the program under test is an agent. "
           "Illustrative: this is the post's classification, not a measurement.")


# ---------------------------------------------------------------------------
# Figure 4: dual control

def fig_tau2_dual_control():
    c = Canvas("tau2-dual-control", 720, 420,
               "Diagram of dual control in tau-squared-bench. An agent and a simulated user exchange messages, one actor per turn. "
               "Each has its own tools acting on its own database. The two databases together are the shared world. "
               "The reward is a check of the final state of that world.")
    ax, ux, bw = 14, 506, 200          # left and right column
    mid = 360

    # actors
    for x, title, lines in ((ax, "Agent", ["follows a policy document"]), (ux, "User simulator", ["LLM, one action a turn"])):
        c.rect(x, 14, bw, 84, "bx")
        T(c, x + 14, 40, title, "h", maxw=bw - 28)
        for k, l in enumerate(lines):
            T(c, x + 14, 60 + k * 14, l, "d sm", maxw=bw - 28)
    # messages between them
    T(c, mid, 28, "messages", "d sm", "m")
    c.arrow(ax + bw + 4, 38, ux - 4, 38)
    T(c, mid, 60, "one actor per turn", "s sm", "m")
    c.arrow(ux - 4, 80, ax + bw + 4, 80)

    # tools
    for x, title, lines in ((ax, "Agent tools", ["act on the agent's", "own database"]),
                            (ux, "User tools", ["toggle airplane mode,", "restart, re-seat the SIM"])):
        c.rect(x, 130, bw, 70, "bx")
        T(c, x + 14, 154, title, "h", maxw=bw - 28)
        for k, l in enumerate(lines):
            T(c, x + 14, 172 + k * 14, l, "d sm", maxw=bw - 28)
        c.arrow(x + bw / 2, 98, x + bw / 2, 130)

    # the world: two databases inside a dashed enclosure
    c.rect(4, 226, 712, 94, "bxd")
    T(c, 16, 246, "the world", "s sm")
    for x, title, sub in ((ax, "Agent database", "records the agent can read"),
                          (ux, "User database", "the user's phone")):
        c.rect(x, 254, bw, 56, "bx")
        T(c, x + 14, 278, title, "h", maxw=bw - 28)
        T(c, x + 14, 296, sub, "d sm", maxw=bw - 28)
        c.arrow(x + bw / 2, 200, x + bw / 2, 254)
    T(c, mid, 278, "the two databases", "w sm", "m")
    T(c, mid, 294, "together are the world", "w sm", "m")

    # final-state check
    c.arrow(mid, 320, mid, 352)
    c.rect(mid - 170, 352, 340, 56, "bxs")
    T(c, mid - 156, 376, "Reward: the final state", "h", maxw=312)
    T(c, mid - 156, 394, "checked against the user's phone", "d sm", maxw=312)

    c.save("<b>Figure 4.</b> Dual control in the τ²-bench telecom domain. Agent and user each act through their own tools on their own database, the two databases together are the world, only one of them acts per turn, and the reward is a check of the final state. "
           "Illustrative: a diagram of the design the paper describes, not data.")


# ---------------------------------------------------------------------------
# Figure 5: pass^k, four models, three domains

# pass^k for k = 1..4, read off the bar labels of the tau^2-bench paper's Figure 3
TAU = {
    "retail": {"gpt-4.1": [.74, .64, .58, .53], "o4-mini": [.71, .59, .52, .46],
               "gpt-4.1-mini": [.66, .53, .44, .39], "claude-3.7": [.79, .69, .63, .60]},
    "airline": {"gpt-4.1": [.56, .46, .42, .40], "o4-mini": [.59, .48, .42, .38],
                "gpt-4.1-mini": [.51, .39, .32, .26], "claude-3.7": [.50, .41, .38, .36]},
    "telecom": {"gpt-4.1": [.34, .26, .22, .19], "o4-mini": [.42, .33, .29, .26],
                "gpt-4.1-mini": [.44, .30, .22, .18], "claude-3.7": [.49, .37, .31, .25]},
}
TASKS = {"retail": 115, "airline": 50, "telecom": 114}
# style per model: line class, extra dash attribute, marker kind, label class
STYLE = {
    "gpt-4.1": ("ln", "", "dot", "w sm"),
    "o4-mini": ("lns", "", "sdot", "s sm"),
    "gpt-4.1-mini": ("lnd", "", "ring", "d sm"),
    "claude-3.7": ("ln", "2 3", "sq", "w sm"),
}


def _marker(c: Canvas, x, y, kind):
    if kind == "dot":
        c.circle(x, y, 3.2, "ink")
    elif kind == "sdot":
        c.circle(x, y, 3.2, "sig")
    elif kind == "ring":
        c.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" class="bx"/>')
        c.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" class="ln"/>')
    elif kind == "sq":
        c.add(f'<rect x="{x - 3:.1f}" y="{y - 3:.1f}" width="6" height="6" class="ink"/>')


def _dodge(ys, gap=13.0, lo=0.0, hi=1e9):
    """Spread label y positions so they are at least `gap` apart, keeping their centre of mass."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    out = [ys[i] for i in order]
    for _ in range(50):
        moved = False
        for a in range(1, len(out)):
            if out[a] - out[a - 1] < gap - 1e-9:
                d = (gap - (out[a] - out[a - 1])) / 2
                out[a - 1] -= d
                out[a] += d
                moved = True
        if not moved:
            break
    res = [0.0] * len(ys)
    for pos, i in enumerate(order):
        res[i] = min(max(out[pos], lo), hi)
    return res


def fig_tau_passk():
    c = Canvas("tau-passk", 720, 318,
               "Three panels, retail, airline and telecom, each with four lines: pass-hat-k for k from 1 to 4 for gpt-4.1, o4-mini, gpt-4.1-mini and claude-3.7-sonnet. "
               "Every line falls as k grows. Telecom values are lowest, from 0.49 at k equals 1 to between 0.18 and 0.26 at k equals 4.")
    pw, pitch, left = 224, 236, 8
    y0, ph = 52, 170
    for j, dom in enumerate(("retail", "airline", "telecom")):
        px = left + j * pitch
        x0 = px + 28
        P = Plot(c, x0, y0, 108, ph, (0.75, 4.25), (0, 0.85))
        T(c, px + 2, 26, dom.capitalize(), "h")
        T(c, px + 2 + len(dom) * 7.5 + 10, 26, f"{TASKS[dom]} tasks", "d sm")
        P.frame([1, 2, 3, 4], [0, .2, .4, .6, .8], "k trials" if j == 1 else "",
                yfmt=lambda v: "0" if v == 0 else f"{v:.1f}")
        # lines
        for model, vals in TAU[dom].items():
            lcls, dash, mk, _ = STYLE[model]
            d = "M" + " L".join(f"{P.X(k):.1f} {P.Y(v):.1f}" for k, v in zip((1, 2, 3, 4), vals))
            extra = f' stroke-dasharray="{dash}"' if dash else ""
            c.add(f'<path d="{d}" class="{lcls}"{extra}/>')
            for k, v in zip((1, 2, 3, 4), vals):
                _marker(c, P.X(k), P.Y(v), mk)
        # direct labels at the right end, nudged apart, with short leaders
        models = list(TAU[dom])
        ends = [P.Y(TAU[dom][m][3]) for m in models]
        ly = _dodge([e + 4 for e in ends], 13, lo=y0 + 8, hi=y0 + ph - 2)
        lx = P.X(4) + 16
        for m, e, y in zip(models, ends, ly):
            c.line(P.X(4) + 5, e, lx - 3, y - 4, "ax")
            T(c, lx, y, m, STYLE[m][3], maxw=pw - (lx - px) + 4)
    T(c, 10, 288, "Vertical axis: share of tasks passed in all k trials. claude-3.7 is claude-3.7-sonnet.", "d sm")
    T(c, 10, 304, "Solid black: gpt-4.1. Solid orange: o4-mini. Dashed grey: gpt-4.1-mini. Dotted black: claude-3.7.", "d sm")
    c.save("<b>Figure 5.</b> pass^k for k = 1 to 4: the share of tasks passed in all k trials, for four models in three domains. "
           "Reported: values read off the bar labels of the τ²-bench paper's Figure 3, not recomputed.")


# ---------------------------------------------------------------------------
# Figure 6: ablation

ABL = [("default", "dual control", .34, .42),
       ("no-user", "agent holds every tool", .52, .67),
       ("oracle plan", "exact calls handed over", .73, .96)]


def fig_tau2_ablation():
    c = Canvas("tau2-ablation", 720, 340,
               "Grouped bars of telecom pass-hat-1 in three modes. Default: gpt-4.1 34 percent, o4-mini 42. No-user: 52 and 67. Oracle plan: 73 and 96.")
    x0, y0, w, h = 72, 44, 624, 216
    P = Plot(c, x0, y0, w, h, (0, 3), (0, 1))
    T(c, x0, 22, "Telecom, one trial", "h")
    # legend, right-aligned
    c.add(f'<rect x="520" y="12" width="10" height="10" class="ink"/>')
    T(c, 536, 22, "gpt-4.1", "w sm")
    c.add(f'<rect x="610" y="12" width="10" height="10" class="sig"/>')
    T(c, 626, 22, "o4-mini", "s sm")
    P.frame([], [0, .25, .5, .75, 1], "", "tasks passed", yfmt=lambda v: f"{round(v * 100)}%")
    bw, inner_gap = 56, 8
    for i, (name, sub, g, o) in enumerate(ABL):
        cx = P.X(i + 0.5)
        for dx, v, cls, lcls in ((-bw - inner_gap / 2, g, "ink", "w"), (inner_gap / 2, o, "sig", "s")):
            bx = cx + dx
            c.add(f'<rect x="{bx:.1f}" y="{P.Y(v):.1f}" width="{bw}" height="{P.Y(0) - P.Y(v):.1f}" rx="2" class="{cls}"/>')
            T(c, bx + bw / 2, P.Y(v) - 6, f"{round(v * 100)}%", f"{lcls} lg", "m")
        T(c, cx, y0 + h + 20, name, "h", "m")
        T(c, cx, y0 + h + 36, sub, "d sm", "m", maxw=w / 3 - 10)
    T(c, 10, 312, "114 telecom tasks. No-user: the agent gets a ticket summarising the problem and every tool.", "d sm")
    T(c, 10, 328, "Oracle plan: the agent is handed the exact sequence of calls.", "d sm")
    c.save("<b>Figure 6.</b> Telecom pass^1 in the three modes of the τ²-bench ablation. Removing the user lifts both models, and handing over the oracle plan lifts o4-mini to 96% but gpt-4.1 only to 73%. "
           "Reported: values from the paper's ablation table.")


def build():
    fig_test_translation()
    fig_tau2_dual_control()
    fig_tau_passk()
    fig_tau2_ablation()


if __name__ == "__main__":
    build()
