"""Figures for part 4 of the agent-evals series (same input, different outcomes).

Run: cd tools/evalfigs && python3 -c "import part4; part4.build()"
Numbers that are computed (the toy kernel) come from demos.py; the rest are quoted
from the post and the reading notes behind it.
"""
from __future__ import annotations

import numpy as np

import demos
from lib import Canvas


# -- Figure 1 -----------------------------------------------------------------------

LEVELS = [  # top of the stack first
    dict(
        title="4  The loop", sub="model, tools, environment",
        num="74% in 1 trial, 53% in all 4", src="τ²-bench, gpt-4.1, retail",
        breaks=["A different token that picks a tool", "is a different future. Two runs agree", "for T steps with chance (1-ε)^T."],
        fixes=["None at this level. Repeat runs,", "compare actions, and test plain", "code as code."],
    ),
    dict(
        title="3  Service, settings", sub="hosted API, temperature",
        num="up to 15 points, run to run", src="Atil et al., 5 models",
        breaks=["Temperature 0 and a seed do not give", "the same output twice, and the service", "itself changes under you."],
        fixes=["No setting does. Pin provider and", "environment, log every run, repeat,", "report the maximum and minimum."],
    ),
    dict(
        title="2  Kernels, batching", sub="the serving software",
        num="80 unique of 1,000", src="Thinking Machines, 1 prompt",
        breaks=["One request's result depends on the", "batch size, which depends on other", "users' load. Same prompt, new text."],
        fixes=["Batch-invariant kernels: a fixed", "reduction order. Self-hosted only.", "Cost: 1.6 to 2.1 times the time."],
    ),
    dict(
        title="1  Arithmetic", sub="floating-point addition",
        num="56 totals from 300 orders", src="computed, 4,096 numbers",
        breaks=["Rounding after every addition makes", "a sum depend on the order of its", "terms: (a+b)+c is not a+(b+c)."],
        fixes=["A fixed order of addition. On its", "own it is not what users see: the", "kernels repeat exactly."],
    ),
]


def fig_four_levels():
    rh, gap, top = 92, 20, 38
    h = top + 4 * rh + 3 * gap + 12
    c = Canvas("four-levels", 720, h, "Four stacked levels of non-determinism, from arithmetic at the bottom to the agent loop at the top. For each level the figure gives what it breaks, what addresses it, and one number from the post.")
    c.text(24, 24, "LEVEL, AND ONE NUMBER", "d sm")
    c.text(220, 24, "WHAT IT BREAKS", "d sm")
    c.text(484, 24, "WHAT ADDRESSES IT", "d sm")
    for i, L in enumerate(LEVELS):
        y = top + i * (rh + gap)
        c.rect(10, y, 700, rh, "bx")
        c.line(206, y, 206, y + rh, "gr")
        c.line(470, y, 470, y + rh, "gr")
        c.text(24, y + 26, L["title"], "h")
        c.text(24, y + 44, L["sub"], "d sm")
        c.text(24, y + 64, L["num"], "s sm")
        c.text(24, y + 80, L["src"], "d sm")
        c.lines(220, y + 28, L["breaks"], "w sm", dy=16)
        c.lines(484, y + 28, L["fixes"], "w sm", dy=16)
        if i < 3:
            c.arrow(108, y + rh + gap, 108, y + rh, "ln")
    c.save("<b>Figure 1.</b> The four levels, with what each breaks and what addresses it, as the sections below set them out. The structure is a summary of the argument and the numbers are those quoted in the post: reported for levels 2 to 4, computed for level 1. Arrows show differences passing upwards.")


# -- Figure 3 -----------------------------------------------------------------------

def _f(v, nd=8):
    return f"{float(v):.{nd}f}"


def fig_batch_invariance():
    alone, crowded, ref, differ, inv = demos.batch_demo()
    X = np.random.default_rng(0).standard_normal((16, 4096)).astype(np.float32)
    full, full_inv = demos.kernel(X), demos.kernel(X, True)
    mask = [demos.kernel(X[i:i + 1])[0] != full[i] for i in range(16)]
    mask_inv = [demos.kernel(X[i:i + 1], True)[0] != full_inv[i] for i in range(16)]
    assert sum(mask) == differ == 15 and sum(mask_inv) == inv == 0
    assert str(alone) == "81.0403" and str(crowded) == "81.04029"
    assert demos.kernel(X[1:2], True)[0] == full_inv[1]
    delta = abs(float(alone) - float(crowded))

    c = Canvas("batch-invariance", 720, 392, "The same row of numbers summed alone and in a batch of 16 gives 81.0403 and 81.04029. Of 16 rows, 15 differ between the two with the default toy kernel and none differ when the kernel is made batch-invariant.")
    c.text(20, 24, "Row 1 of a 16 by 4,096 float32 array, summed by a toy kernel", "h")

    def lane(y, label, sub, segs, shown, exact, cls_total="w"):
        c.text(20, y + 16, label, "h")
        c.text(20, y + 34, sub, "d sm")
        x, tw = 190, 342
        sw = (tw - 4 * (segs - 1)) / segs
        for k in range(segs):
            c.rect(x + k * (sw + 4), y + 2, sw, 34, "bx")
            c.text(x + k * (sw + 4) + sw / 2, y + 24, "1,024 values" if segs == 4 else "4,096 values, one pass", "d sm", "m")
        c.arrow(x + tw + 8, y + 19, x + tw + 36, y + 19)
        c.text(x + tw + 46, y + 18, shown, "h")
        c.text(x + tw + 46, y + 34, "= " + exact, "d sm")

    lane(50, "Alone", "batch of 1, 4 splits", 4, str(alone), _f(alone))
    lane(110, "In a batch", "batch of 16, 1 pass", 1, str(crowded), _f(crowded))
    c.line(190, 166, 710, 166, "gr")
    c.text(20, 188, f"The two totals differ by {delta:.1e}. The float64 sum is {ref:.8f}. Each call repeats exactly.", "d sm")
    c.text(20, 206, "Only the batch size changed the answer.", "w sm")

    c.text(20, 246, "Rows 0 to 15: batch of 1 against batch of 16", "h")
    x0, cw, cell = 190, 28, 22
    for r in range(16):
        c.text(x0 + r * cw + cell / 2, 268, str(r), "w sm" if r == 1 else "d sm", "m")
    for y, name, msk, n in ((276, "default kernel", mask, differ), (314, "invariant=True", mask_inv, inv)):
        c.text(20, y + 17, name, "w")
        for r in range(16):
            c.rect(x0 + r * cw, y, cell, cell, "sig" if msk[r] else "bx", rx=3)
        c.text(x0 + 16 * cw + 4, y + 16, f"{n} of 16", "s sm" if n else "d sm")
    c.text(20, 372, "Orange: the row's total differs between the two batch sizes.", "d sm")
    c.save(f"<b>Figure 3.</b> Computed here with the toy kernel from the text, which is our construction and not the Thinking Machines experiment. The same row sums to {str(alone)} alone and {str(crowded)} in a batch of 16; {differ} of 16 rows differ with the default kernel and {inv} with <code>invariant=True</code>. The difference ({delta:.1e}) is computed from the printed totals.")


# -- Figure 4 -----------------------------------------------------------------------

def fig_feynman_branch():
    c = Canvas("feynman-branch", 720, 412, "A tree of completions of one prompt. All 1,000 are identical for 102 tokens. At token 103, 992 continue 'Queens, New York' and 8 continue 'New York City'. In all there are 80 unique completions. With batch-invariant kernels all 1,000 are identical.")
    c.text(20, 24, "Default set-up", "h")
    c.text(20, 42, "Prompt: Tell me about Richard Feynman. 1,000 completions, temperature 0.", "d sm")
    y0 = 134
    sx, nx = 40, 330
    c.circle(sx, y0, 6, "ink")
    c.text(sx, y0 + 26, "prompt", "d sm", "m")
    c.line(sx, y0, nx, y0, "ln")
    c.text(176, y0 - 14, "tokens 1 to 102: all 1,000 identical", "d sm", "m")
    c.text(sx + 12, y0 + 44, "Feynman was born on May 11, 1918, in", "w sm")
    c.text(nx, y0 - 22, "token 103", "s sm", "m")
    up, dn = (470, 86), (470, 188)
    c.path(f"M{nx} {y0} C400 {y0} 400 {up[1]} {up[0]} {up[1]}", "ln")
    c.path(f"M{nx} {y0} C400 {y0} 400 {dn[1]} {dn[0]} {dn[1]}", "lns")
    c.line(up[0], up[1], 600, up[1], "ln")
    c.line(dn[0], dn[1], 600, dn[1], "lns")
    c.line(600, up[1], 692, up[1], "lnd")
    c.line(600, dn[1], 692, dn[1], "lnd")
    c.circle(nx, y0, 7, "sig")
    c.text(up[0] + 10, up[1] - 10, "Queens, New York", "w")
    c.text(up[0] + 10, up[1] + 18, "992 completions", "d sm")
    c.text(dn[0] + 10, dn[1] - 10, "New York City", "w")
    c.text(dn[0] + 10, dn[1] + 18, "8 completions", "s sm")
    c.text(700, up[1] + 18, "to token 1,000", "d sm", "e")
    c.text(700, dn[1] + 18, "to token 1,000", "d sm", "e")
    c.text(20, 246, "In all there are 80 unique completions; the most common appears 78 times.", "w sm")
    bx, bw = 20, 680
    wq = bw * 992 / 1000
    c.rect(bx, 258, wq, 14, "ink", rx=2)
    c.rect(bx + wq, 258, bw - wq, 14, "sig", rx=2)
    c.text(bx, 292, "992 of 1,000", "d sm")
    c.text(700, 292, "8 of 1,000", "s sm", "e")

    c.line(20, 312, 700, 312, "gr")
    c.text(20, 336, "With batch-invariant kernels", "h")
    c.circle(40, 370, 6, "ink")
    c.line(40, 370, 680, 370, "ln")
    c.circle(680, 370, 6, "ink")
    c.text(360, 358, "all 1,000 completions identical", "w sm", "m")
    c.text(20, 400, "In an agent, a token that selects a tool at a split like this starts a different future.", "d sm")
    c.save("<b>Figure 4.</b> Reported by Thinking Machines for one open 235-billion-parameter model and one prompt. The tree is a schematic of the reported counts, and the post does not say how the 80 unique completions divide between the two branches. The bar's proportions are computed from 992 and 8.")


# -- Figure 5 -----------------------------------------------------------------------

# few-shot college maths, ten runs: (model, WorstAcc, median, BestAcc), in %
ATIL = [
    ("Mixtral-8x7B", 3.0, 31.5, 75.0),
    ("Llama-3-70B", 22.0, 54.5, 85.0),
    ("Llama-3-8B", 4.0, 22.5, 50.0),
    ("GPT-4o", 44.0, 69.0, 88.0),
    ("GPT-3.5", 34.0, 38.0, 39.0),
]


def fig_atil_dumbbell():
    c = Canvas("atil-dumbbell", 720, 404, "Dumbbell chart of worst and best accuracy over ten runs on few-shot college maths for five models, with the median. Mixtral spans 3.0 to 75.0, Llama-3-70B 22.0 to 85.0, Llama-3-8B 4.0 to 50.0, GPT-4o 44.0 to 88.0 and GPT-3.5 34.0 to 39.0.")
    c.text(20, 24, "College maths, few-shot, ten runs", "h")
    for x, kind, lab in ((350, "worst", "WorstAcc"), (446, "best", "BestAcc"), (534, "med", "median")):
        if kind == "worst":
            c.circle(x, 20, 6, "bx"); c.add(f'<circle cx="{x}" cy="20" r="6" class="ln"/>')
        elif kind == "best":
            c.circle(x, 20, 6, "ink")
        else:
            c.circle(x, 20, 5, "sig")
        c.text(x + 12, 24, lab, "d sm")
    x0, w = 170, 440
    X = lambda v: x0 + v / 100 * w
    top, step = 66, 52
    ybot = top + step * len(ATIL) - 14
    for v in range(0, 101, 20):
        c.line(X(v), top - 22, X(v), ybot, "gr")
        c.line(X(v), ybot, X(v), ybot + 4, "ax")
        c.text(X(v), ybot + 18, str(v), "d sm", "m")
    c.line(x0, ybot, x0 + w, ybot, "ax")
    c.text(x0 + w / 2, ybot + 38, "accuracy, %", "d", "m")
    c.text(710, top - 28, "best minus worst", "d sm", "e")
    for i, (name, lo, med, hi) in enumerate(ATIL):
        y = top + i * step
        c.text(20, y + 5, name, "h")
        c.line(X(lo), y, X(hi), y, "ln")
        c.circle(X(lo), y, 6, "bx"); c.add(f'<circle cx="{X(lo):.1f}" cy="{y}" r="6" class="ln"/>')
        c.circle(X(hi), y, 6, "ink")
        c.circle(X(med), y, 5, "sig")
        c.text(X(lo) - 11, y + 4, f"{lo:.1f}", "w sm", "e")
        c.text(X(hi) + 11, y + 4, f"{hi:.1f}", "w sm")
        c.text(X(med), y - 12, f"{med:.1f}", "s sm", "m")
        c.text(710, y + 4, f"{hi - lo:.1f} pts", "w sm", "e")
    c.text(20, ybot + 66, "Best and worst score each question over all ten runs, so the gap exceeds any two real runs' difference.", "d sm")
    c.save("<b>Figure 5.</b> Reported by Atil et al. (few-shot, college maths, ten runs per model): worst, median and best accuracy, with the best-minus-worst gap computed here. The five college-maths rows are in the table below. GPT-3.5's three markers overlap because they lie within five points.")


def build():
    fig_four_levels()
    fig_batch_invariance()
    fig_feynman_branch()
    fig_atil_dumbbell()


if __name__ == "__main__":
    build()
