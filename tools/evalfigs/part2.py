"""Figures for part 2 of the agent-evals series (from outcomes to traces).

Four figures, named after the placeholders in
content/blog/agent-evals-from-outcomes-to-traces.html:
eval-anatomy, aws-framework, langchain-metrics, openai-macro.
Facts come only from that post and from the reading notes on the four guides.
"""
from __future__ import annotations

from lib import Canvas

# -- text-width guard ---------------------------------------------------------
# Rough per-character widths for the site's figure fonts (see .fig in site.css):
# 12px mono ~6.6, 11px mono (class sm) ~6.1, 13px (lg) ~7.2, 14px sans bold (h) ~8.
CHAR = {"h": 8.0, "lg": 7.2, "sm": 6.1, "": 6.6}


def est(s: str, cls: str) -> float:
    k = "h" if cls.split()[0:1] == ["h"] else "sm" if "sm" in cls.split() else "lg" if "lg" in cls.split() else ""
    return len(s) * CHAR[k]


def T(c: Canvas, x, y, s, cls="", anchor=None, maxw=None):
    """Write a label and refuse to build if it overflows its container or the canvas."""
    w = est(s, cls)
    if maxw is not None and w > maxw:
        raise ValueError(f"{c.name}: label {s!r} ~{w:.0f}px exceeds container {maxw}px")
    left = x - (w if anchor == "e" else w / 2 if anchor == "m" else 0)
    if left < 0 or left + w > c.w:
        raise ValueError(f"{c.name}: label {s!r} runs off the canvas")
    c.text(x, y, s, cls, anchor)


def L(c: Canvas, x, y, rows, cls="d sm", dy=16, anchor=None, maxw=None):
    for i, r in enumerate(rows):
        T(c, x, y + i * dy, r, cls, anchor, maxw)


def titled(c: Canvas, x, y, w, h, title, rows, cls="bx", pad=12, dy=16):
    c.rect(x, y, w, h, cls)
    T(c, x + pad, y + 24, title, "h", maxw=w - 2 * pad)
    L(c, x + pad, y + 44, rows, "d sm", dy, maxw=w - 2 * pad)


# =============================================================================
def fig_eval_anatomy():
    W, H = 720, 346
    c = Canvas("eval-anatomy", W, H,
               "One evaluation run drawn with the seven terms from Anthropic's guide. A suite holds tasks. "
               "Each task is run as several trials by the agent harness and model. Each trial leaves a "
               "transcript and an outcome. Graders score them. The whole thing sits inside the evaluation harness.")
    c.rect(8, 8, 704, H - 16, "bxd")
    T(c, 22, 30, "EVALUATION HARNESS: runs the tasks, records the trials, applies the graders", "d sm")

    # suite and tasks
    c.rect(20, 56, 150, 184, "bx")
    T(c, 32, 80, "suite", "h")
    L(c, 32, 96, ["a set of tasks", "with a shared goal"], maxw=126)
    c.rect(32, 126, 126, 40, "bxs")
    T(c, 40, 143, "refunds (a task)", "w sm", maxw=110)
    T(c, 40, 158, "inputs + criteria", "d sm", maxw=110)
    c.rect(32, 174, 126, 28, "bx")
    T(c, 40, 192, "cancellations", "w sm", maxw=110)
    c.rect(32, 208, 126, 28, "bx")
    T(c, 40, 226, "escalations", "w sm", maxw=110)

    # trials inside the agent harness
    c.rect(186, 56, 144, 184, "bxd")
    T(c, 194, 74, "agent harness + model", "d sm", maxw=134)
    mids = []
    for i in range(3):
        y = 90 + i * 48
        c.rect(198, y, 120, 40, "bx")
        T(c, 210, y + 17, f"trial {i + 1}", "h", maxw=96)
        T(c, 210, y + 32, "one attempt", "d sm", maxw=96)
        mids.append(y + 20)
    L(c, 258, 258, ["several per task,", "because outputs vary"], anchor="m", maxw=140)

    # suite -> trials
    c.line(158, 146, 178, 146, "ln")
    c.line(178, mids[0], 178, mids[-1], "ln")
    for m in mids:
        c.arrow(178, m, 198, m, "ln")

    # trials -> transcript, outcome
    for m in mids:
        c.line(318, m, 342, m, "ln")
    c.line(342, 106, 342, 216, "ln")
    c.arrow(342, 106, 366, 106, "ln")
    c.arrow(342, 216, 366, 216, "ln")

    c.rect(366, 56, 170, 100, "bx")
    T(c, 380, 80, "transcript", "h", maxw=142)
    L(c, 380, 100, ["outputs, tool calls,", "reasoning; also called", "trace or trajectory"], maxw=142)
    c.rect(366, 166, 170, 100, "bxs")
    T(c, 380, 190, "outcome", "h", maxw=142)
    L(c, 380, 210, ["final state of the", "environment, such as", "whether a reservation", "exists in the database"], maxw=142)

    # graders
    c.rect(566, 118, 134, 128, "bx")
    T(c, 578, 142, "graders", "h", maxw=112)
    L(c, 578, 162, ["logic that scores", "some aspect: code,", "model or human"], maxw=112)
    c.arrow_path("M536 106 L551 106 L551 156 L566 156", "ln")
    c.arrow_path("M536 216 L551 216 L551 206 L566 206", "lns")
    L(c, 633, 264, ["a task can have", "several graders"], anchor="m", maxw=130)

    # the point
    c.line(24, 290, 696, 290, "gr")
    T(c, 360, 312, "A transcript can say \"your refund is processed\" while the database says otherwise.", "d sm", "m")
    T(c, 360, 328, "The guide's advice: grade the outcome wherever you can.", "s sm", "m")

    c.save("<b>Figure 1.</b> The seven terms Anthropic's guide defines, arranged as one evaluation run. "
           "The terms and their meanings are reported from the guide; the arrangement is my own drawing, "
           "and the three task names (its example of a support-agent suite) are illustrative.")


# =============================================================================
def fig_aws_framework():
    W, H = 720, 468
    c = Canvas("aws-framework", W, H,
               "The AWS evaluation framework. A four-step workflow: traces in, library computes metrics, results to a bucket "
               "or dashboard, then monitoring and audit. The library has three layers: foundation-model benchmarks at the bottom, "
               "component evaluation in the middle, whole-system evaluation at the top.")
    T(c, 12, 22, "WORKFLOW", "d sm")
    steps = [
        ("1 Traces in", ["traces from agent", "runs, offline or", "online"]),
        ("2 Library", ["default and user-", "defined metrics", "from the library"]),
        ("3 Results out", ["to a storage bucket", "or a dashboard"]),
        ("4 Monitor, audit", ["rules notify on", "degradation; humans", "audit trace subsets"]),
    ]
    for i, (t, rows) in enumerate(steps):
        x = 12 + i * 180
        titled(c, x, 34, 156, 96, t, rows, "bxs" if i == 1 else "bx")
        if i:
            c.arrow(x - 24, 82, x - 2, 82, "ln")

    # link from step 2 to the three layers
    c.line(270, 130, 270, 184, "lnd")
    T(c, 262, 166, "the library has three layers", "d sm", "e")
    T(c, 404, 176, "example metrics named in the post", "d sm")

    layers = [
        ("Evaluate the whole",
         ["final response, task completion, safety,", "cost, customer-experience impact"],
         ["correctness, helpfulness, goal success,", "hallucination, toxicity"]),
        ("Evaluate components",
         ["intent detection, multi-turn conversation,", "memory, reasoning and planning, tool use"],
         ["tool selection accuracy,", "tool parameter accuracy,", "context retrieval, grounding accuracy"]),
        ("Benchmark foundation models",
         ["pick the model that powers the agent;", "see how it affects quality and latency"],
         None),
    ]
    for i, (t, left, right) in enumerate(layers):
        y = 184 + i * 84
        c.rect(12, y, 696, 76, "bx")
        T(c, 26, y + 26, t, "h", maxw=340)
        L(c, 26, y + 46, left, maxw=350)
        c.line(388, y + 10, 388, y + 66, "gr")
        if right:
            L(c, 404, y + 30, right, "w sm", dy=16, maxw=290)
        else:
            T(c, 404, y + 30, "no metrics named in the post", "d sm", maxw=290)
    T(c, 360, 450, "Metrics: Amazon Bedrock AgentCore built-in evaluators plus Amazon-specific additions.", "d sm", "m")

    c.save("<b>Figure 2.</b> The evaluation framework in the AWS post: a four-step workflow, and inside step 2 a library of three layers. "
           "The steps, layers and metric names are reported from the post, which gives no results; the layout is my own drawing.")


# =============================================================================
def fig_langchain_metrics():
    W, H = 720, 366
    c = Canvas("langchain-metrics", W, H,
               "LangChain's worked example for the question about the current time and weather. The ideal run takes four steps, "
               "four tool calls and eight seconds. The inefficient run takes six steps, five tool calls and fourteen seconds. "
               "Observed over ideal gives a step ratio of 1.5, a tool call ratio of 1.25 and a latency ratio of 1.75.")
    T(c, 12, 24, "request:", "d sm")
    T(c, 76, 24, "\"What is the current time and weather where I live?\"", "w sm")

    T(c, 12, 56, "THE TWO RUNS (both correct)", "d sm")
    px = 18  # pixels per second
    T(c, 12, 84, "ideal trajectory", "h")
    c.rect(12, 94, 8 * px, 16, "ink", 0)
    T(c, 12 + 8 * px + 8, 107, "8 s", "w sm")
    T(c, 12, 128, "4 steps, 4 tool calls, about 8 seconds", "d sm", maxw=330)
    T(c, 12, 164, "inefficient trajectory", "h")
    c.rect(12, 174, 8 * px, 16, "ink", 0)
    c.rect(12 + 8 * px, 174, 6 * px, 16, "sig", 0)
    T(c, 12 + 14 * px + 8, 187, "14 s", "w sm")
    T(c, 12, 208, "6 steps, 5 tool calls, about 14 seconds", "d sm", maxw=330)
    T(c, 12, 224, "one unnecessary call, no parallelism", "s sm", maxw=330)

    # ratio bars
    T(c, 372, 56, "OBSERVED OVER IDEAL (lower is better)", "d sm")
    x0, unit = 486, 90
    c.line(x0, 70, x0, 244, "ax")
    c.line(x0 + unit, 70, x0 + unit, 244, "lnd")
    T(c, x0 + unit, 258, "ideal = 1", "d sm", "m")
    rows = [("step ratio", "6 / 4", 1.5, 106), ("tool call ratio", "5 / 4", 1.25, 158), ("latency ratio", "14 s / 8 s", 1.75, 210)]
    for name, frm, v, ym in rows:
        T(c, x0 - 10, ym - 3, name, "w sm", "e", maxw=106)
        T(c, x0 - 10, ym + 12, f"{frm} = {v:g}", "d sm", "e", maxw=106)
        c.rect(x0, ym - 11, v * unit, 22, "ink", 0)
        T(c, x0 + v * unit + 8, ym + 4, f"{v:g}", "w sm")

    # notes
    c.rect(12, 270, 340, 84, "bx")
    L(c, 26, 292, ["ideal trajectory: the steps that give a correct",
                   "outcome with no unnecessary actions. For open-ended",
                   "tasks it is approximated by the best-performing",
                   "model so far."], maxw=316)
    c.rect(372, 270, 336, 84, "bx")
    T(c, 386, 292, "correctness: 1, since both runs succeed", "w sm", maxw=310)
    T(c, 386, 312, "solve rate: 4 / 14 = 0.29 steps per second", "w sm", maxw=310)
    L(c, 386, 328, ["expected steps / observed latency; 0 if", "unsolved; higher is better"], maxw=310)

    c.save("<b>Figure 3.</b> The five metrics LangChain tracks for every eval, applied to its own worked example. "
           "The numbers are reported from the guide, whose authors call the example illustrative; the drawing is mine. "
           "A ratio of 1 would match the ideal run.")


# =============================================================================
def fig_openai_macro():
    W, H = 720, 450
    c = Canvas("openai-macro", W, H,
               "The macro-eval flow in the OpenAI notebook. Traced runs feed lower-level evals, which produce findings. "
               "Compact trace documents are embedded and clustered into behaviour patterns, ranked by impact and cut by slice with lift. "
               "One pattern is then traced backwards to score suspects. The four labels are case_type, run_outcome, eval_finding and behavior_pattern.")
    T(c, 12, 22, "SIMULATED EV ORDERS, PRECOMPUTED TRACES", "d sm")
    stages = [
        ("1 Traced runs", ["1,000 requested;", "992 trace bundles", "14 case types"]),
        ("2 Lower level", ["5 rubrics grade each", "run; a failed rubric", "gives an eval_finding", "from one trace"]),
        ("3 Macro evals", ["runs become compact", "documents, embedded,", "UMAP, HDBSCAN: the", "clusters are the", "behavior_patterns"]),
        ("4 Diagnosis", ["event graph for one", "pattern; walk back", "from an anchor, score", "upstream suspects"]),
    ]
    for i, (t, rows) in enumerate(stages):
        x = 12 + i * 180
        titled(c, x, 34, 156, 118, t, rows, "bxs" if i == 2 else "bx")
        if i:
            c.arrow(x - 24, 93, x - 2, 93, "ln")

    # four labels
    T(c, 12, 186, "THE FOUR LABELS, IN ORDER", "d sm")
    chips = [("case_type", ["the business setup"]),
             ("run_outcome", ["completed, awaiting", "review, blocked, failed"]),
             ("eval_finding", ["local symptom from", "a lower-level eval"]),
             ("behavior_pattern", ["recurring pattern", "across many traces"])]
    cw, gap, cx0 = 140, 40, 20
    for i, (name, sub) in enumerate(chips):
        x = cx0 + i * (cw + gap)
        c.rect(x, 196, cw, 36, "bxs" if i == 3 else "bx")
        T(c, x + cw / 2, 219, name, "w", "m", maxw=cw - 12)
        L(c, x + cw / 2, 252, sub, anchor="m", maxw=cw + 30)
        if i:
            c.arrow(x - gap + 2, 214, x - 2, 214, "ln")
    xa, xb = cx0, cx0 + 2 * (cw + gap) + cw  # right end of chip 3
    c.line(xa, 284, xb, 284, "ax")
    c.line(xa, 278, xa, 284, "ax")
    c.line(xb, 278, xb, 284, "ax")
    T(c, (xa + xb) / 2, 300, "known before clustering", "d sm", "m")
    x4 = cx0 + 3 * (cw + gap)
    c.line(x4, 284, x4 + cw, 284, "lns")
    T(c, x4 + cw / 2, 300, "found after clustering", "s sm", "m")

    # formulas
    forms = [
        ("3 Rank by impact", ["impact = prevalence share", "x severity-weighted prevalence",
                               "severity weight 1.0 to 3.0", "common and severe ranks first"]),
        ("3 Slice with lift", ["lift = slice share of pattern", "/ overall share of pattern",
                                "1.0: same as overall;", "above 1.0: concentrated in slice"]),
        ("4 Score suspects", ["suspect = 0.4 proximity", "+ 0.3 frequency + 0.2 bridge", "+ 0.1 role",
                               "not proof of causality"]),
    ]
    for i, (t, rows) in enumerate(forms):
        x = 12 + i * 236
        c.rect(x, 330, 224, 104, "bx")
        T(c, x + 14, 354, t, "h", maxw=196)
        L(c, x + 14, 374, rows, "d sm", maxw=196)

    c.save("<b>Figure 4.</b> The macro-eval flow in OpenAI's Cookbook notebook, from traced runs to patterns to suspects. "
           "The labels, formulas and weights are reported from the notebook, which runs on synthetic, precomputed traces; "
           "how I have arranged them is my own framing, and nothing here is a result.")


def build():
    fig_eval_anatomy()
    fig_aws_framework()
    fig_langchain_metrics()
    fig_openai_macro()


if __name__ == "__main__":
    build()
