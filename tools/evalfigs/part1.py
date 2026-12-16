"""Figures for part 1 of the agent-evals series (the map)."""
from __future__ import annotations

from lib import Canvas

# (date label, organisation, title as published, tags, discusses repeated runs?, source URL)
GUIDES = [
    ("9 JAN", "Anthropic", "Demystifying evals for AI agents", "eval structure · why build evals · zero-to-one roadmap", True,
     "https://www.anthropic.com/research/demystifying-evals-for-ai-agents"),
    ("18 FEB", "AWS", "Evaluating AI agents: real-world lessons from building agentic systems at Amazon", "tool selection · reasoning · memory retrieval", False,
     "https://aws.amazon.com/blogs/machine-learning/evaluating-ai-agents-real-world-lessons-from-building-agentic-systems-at-amazon/"),
    ("26 MAR", "LangChain", "How we build evals for Deep Agents", "data curation · reading traces · targeted evals", False,
     "https://www.langchain.com/blog/how-we-build-evals-for-deep-agents"),
    ("19 MAY", "OpenAI", "Macro evals for agentic systems", "traced runs · lower-level evals · behaviour patterns", False,
     "https://developers.openai.com/cookbook/examples/partners/macro_evals_for_agentic_systems/macro_evals_for_agentic_systems"),
    ("15 JUL", "Microsoft", "Building AX evals that actually work", "LLM judges · judge calibration · repeat runs", True,
     "https://developer.microsoft.com/blog/building-ax-evals-that-actually-work/"),
    ("15 JUL", "Langfuse", "AI agent evaluation: trajectory, tool calls, and task completion", "four dimensions · offline and online · CI gate · updated 9 Dec", False,
     "https://langfuse.com/resources/engineering/ai-agent-evaluation"),
    ("15 OCT", "Google", "Evaluating AI agents: moving past the vibe check", "trace inspection · boolean rubrics · merge gates", False,
     "https://developers.googleblog.com/en/evaluating-ai-agents-moving-past-the-vibe-check/"),
    ("23 NOV", "Hugging Face", "How to build and maintain an agentic evaluation", "domain tasks · reliable scoring · open methods", True,
     "https://huggingface.co/blog/agentic-evals"),
]


def fig_timeline():
    row = 58
    h = 70 + row * len(GUIDES)
    c = Canvas("evals-timeline", 720, h, "A timeline of eight guides to evaluating AI agents published in 2026, each title linking to its source. Three of them (Anthropic, Microsoft, Hugging Face) discuss repeated runs of the same task; five do not.")
    rx = 104
    c.line(rx, 38, rx, 38 + row * (len(GUIDES) - 1) + 4, "ax")
    c.text(20, 22, "2026", "h")
    for i, (d, org, title, tags, rep, url) in enumerate(GUIDES):
        y = 46 + i * row
        c.text(rx - 18, y + 4, d, "d sm", "e")
        if rep:
            c.circle(rx, y, 7, "sig")
        else:
            c.circle(rx, y, 6, "ink")
        c.add(f'<a href="{url}">')
        c.text(rx + 24, y - 2, org, "h")
        c.text(rx + 24, y + 15, title, "lk sm")
        c.add('</a>')
        c.text(rx + 24, y + 30, tags, "d sm")
    ly = 46 + len(GUIDES) * row - 8
    c.circle(rx, ly, 7, "sig")
    c.text(rx + 24, ly + 4, "discusses running the same task more than once", "s sm")
    c.circle(rx + 470, ly, 6, "ink")
    c.text(rx + 488, ly + 4, "does not", "d sm")
    c.save("<b>Figure 1.</b> The eight guides in the order they appeared. Each title links to its source. Dates are those printed on the pages, except two. OpenAI's comes from the Cookbook's own index of its examples. Langfuse's is the date the article was <a href='https://github.com/langfuse/langfuse-docs/commit/7f4e2116d8ce1685ab0bf899d0556a5554565d20'>first added</a> to the company's public docs repository; its <a href='https://langfuse.com/resources/engineering'>index page</a> lists it as last updated on 9 December. The orange dots mark the three guides that say anything about repeated runs.")


# marks: 2 = covered at length, 1 = mentioned, 0 = not covered
COLS = ["real use or\nfailures", "reads\ntraces", "LLM\njudges", "judge checked\nagainst humans", "repeat runs,\nvariance", "regression\ngate in CI"]
MATRIX = {
    "Anthropic":    [2, 2, 2, 1, 2, 1],
    "AWS":          [1, 2, 1, 1, 0, 1],
    "LangChain":    [2, 2, 1, 0, 0, 2],
    "OpenAI":       [0, 2, 1, 1, 0, 1],
    "Microsoft":    [1, 0, 2, 2, 2, 1],
    "Google":       [2, 2, 2, 1, 0, 2],
    "Hugging Face": [1, 2, 0, 0, 2, 1],
    "Langfuse":     [2, 2, 2, 1, 0, 2],
}


def fig_coverage():
    rows = list(MATRIX)
    x0, y0, cw, rh = 150, 62, 90, 34
    h = y0 + rh * len(rows) + 56
    c = Canvas("evals-coverage", 720, h, "A grid of eight guides against six topics showing which topics each covers at length, briefly or not at all. The column for repeated runs and variance is filled for only Anthropic, Microsoft and Hugging Face.")
    for j, col in enumerate(COLS):
        cx = x0 + j * cw + cw / 2
        for k, line in enumerate(col.split("\n")):
            c.text(cx, y0 - 30 + k * 14, line, "d sm" if j != 4 else "s sm", "m")
    for i, r in enumerate(rows):
        y = y0 + i * rh + rh / 2
        c.line(20, y - rh / 2, 700, y - rh / 2, "gr")
        c.text(20, y + 4, r, "h")
        for j, m in enumerate(MATRIX[r]):
            cx = x0 + j * cw + cw / 2
            cls = "sig" if j == 4 else "ink"
            if m == 2:
                c.circle(cx, y, 8, cls)
            elif m == 1:
                c.add(f'<circle cx="{cx}" cy="{y}" r="7" class="{"lns" if j == 4 else "ln"}"/>')
    yb = y0 + len(rows) * rh
    c.line(20, yb, 700, yb, "gr")
    c.circle(150, yb + 30, 8, "ink")
    c.text(166, yb + 34, "covered at length", "d sm")
    c.add(f'<circle cx="320" cy="{yb + 30}" r="7" class="ln"/>')
    c.text(336, yb + 34, "mentioned", "d sm")
    c.text(440, yb + 34, "blank: not covered", "d sm")
    c.save("<b>Figure 2.</b> What the eight guides cover. These are my judgements from reading each page, and a different reader would move some marks by one step. The pattern is not subtle: the fifth column is nearly empty.")


def fig_dividing_line():
    c = Canvas("dividing-line", 720, 330, "Left: a deterministic program takes the same path on every run and passes five times in five. Right: an agent takes different trajectories from the same input, and three of five runs pass.")
    # left panel
    c.rect(10, 10, 336, 310, "bx")
    c.text(26, 36, "TRADITIONAL SOFTWARE", "d sm")
    c.text(330, 36, "deterministic", "d sm", "e")
    y = 160
    c.line(46, y, 300, y, "ln")
    for x in (46, 132, 216):
        c.circle(x, y, 5, "bx")
        c.add(f'<circle cx="{x}" cy="{y}" r="5" class="ln"/>')
    c.circle(46, y, 6, "ink")
    c.circle(300, y, 6, "ink")
    c.text(310, y + 4, "pass", "w sm")
    c.text(46, y + 24, "input", "d sm", "m")
    c.text(173, y - 16, "same path, every run", "d sm", "m")
    c.line(26, 262, 330, 262, "gr")
    c.text(26, 290, "Same input, same output.", "h")
    c.text(330, 290, "5 of 5 runs pass", "d sm", "e")
    # right panel
    c.rect(374, 10, 336, 310, "bx")
    c.text(390, 36, "AI AGENTS", "d sm")
    c.text(694, 36, "non-deterministic", "s sm", "e")
    sx, sy = 404, 160
    c.circle(sx, sy, 6, "ink")
    c.text(sx, sy + 24, "input", "d sm", "m")
    # branch nodes and leaves
    n1u, n1d = (470, 112), (470, 208)
    n2 = [(550, 76), (550, 140), (550, 190), (550, 236)]
    leaves = [(632, 62, "pass", "ink"), (632, 92, "pass", "ink"), (632, 140, "fail", "sig"), (632, 192, "pass", "ink"), (632, 236, "fail", "sig")]

    def curve(a, b, cls="ln"):
        mx = (a[0] + b[0]) / 2
        c.path(f"M{a[0]} {a[1]} C{mx} {a[1]} {mx} {b[1]} {b[0]} {b[1]}", cls)

    curve((sx, sy), n1u)
    curve((sx, sy), n1d)
    curve(n1u, (550, 76)); curve(n1u, (550, 140))
    curve(n1d, (550, 190)); curve(n1d, (550, 236))
    curve((550, 76), leaves[0][:2]); curve((550, 76), leaves[1][:2])
    curve((550, 140), leaves[2][:2], "lns")
    curve((550, 190), leaves[3][:2]); curve((550, 190), leaves[4][:2], "lns")
    # an extra short branch so the right side has five leaves from four internal nodes
    for p in (n1u, n1d, (550, 76), (550, 140), (550, 190)):
        c.circle(p[0], p[1], 4, "bx")
        c.add(f'<circle cx="{p[0]}" cy="{p[1]}" r="4" class="ln"/>')
    for x, yy, lab, cls in leaves:
        c.circle(x, yy, 6, cls)
        c.text(x + 12, yy + 4, lab, "s sm" if cls == "sig" else "w sm")
    c.line(390, 262, 694, 262, "gr")
    c.text(390, 290, "Same input, many paths.", "h")
    c.text(694, 290, "3 of 5 runs pass", "d sm", "e")
    c.save("<b>Figure 3.</b> The dividing line. Every test you have written assumes the left panel. An agent is the right panel: one input, a tree of possible trajectories, and a pass rate where you expected a verdict. The five runs shown are an illustration, not data.")
