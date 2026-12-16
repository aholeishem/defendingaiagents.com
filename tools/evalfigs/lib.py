"""Tiny SVG toolkit for the agent-evals blog series.

Every figure is written as an HTML fragment (<figure class="fig">...) into
content/blog/figures/<name>.html, and a post pulls it in with <!--fig:<name>-->.
Colours and fonts come from the site's CSS classes (assets/site.css, ".fig ..."),
so the figures follow the light and dark themes. No dependencies beyond the
standard library.
"""
from __future__ import annotations

import html
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "content" / "blog" / "figures"
E = html.escape


class Canvas:
    def __init__(self, name: str, w: int, h: int, label: str):
        self.name, self.w, self.h, self.label = name, w, h, label
        self.parts: list[str] = []
        self.p = name.replace("-", "")[:10]  # id prefix, unique per figure

    # -- primitives ---------------------------------------------------
    def add(self, s: str):
        self.parts.append(s)

    def rect(self, x, y, w, h, cls="bx", rx=4):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" class="{cls}"/>')

    def text(self, x, y, s, cls="", anchor=None):
        c = cls + (f" {anchor}" if anchor else "")
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="{c.strip()}">{E(str(s))}</text>')

    def lines(self, x, y, rows, cls="", dy=16, anchor=None):
        for i, r in enumerate(rows):
            self.text(x, y + i * dy, r, cls, anchor)

    def line(self, x1, y1, x2, y2, cls="ln"):
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}"/>')

    def path(self, d, cls="ln"):
        self.add(f'<path d="{d}" class="{cls}"/>')

    def circle(self, cx, cy, r, cls="ink"):
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" class="{cls}"/>')

    def arrow(self, x1, y1, x2, y2, cls="ln"):
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}" marker-end="url(#{self.p}a)"/>')

    def arrow_path(self, d, cls="ln"):
        self.add(f'<path d="{d}" class="{cls}" marker-end="url(#{self.p}a)"/>')

    def box(self, x, y, w, h, title, sub=(), cls="bx", title_cls="h", sub_cls="d sm", pad=14):
        """A labelled box: bold title, then small grey lines."""
        self.rect(x, y, w, h, cls)
        self.text(x + pad, y + 24, title, title_cls)
        self.lines(x + pad, y + 44, sub, sub_cls, dy=16)

    # -- output -------------------------------------------------------
    def svg(self) -> str:
        defs = (f'<defs><marker id="{self.p}a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                f'orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ink"/></marker></defs>')
        return (f'<svg viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{E(self.label, quote=True)}" '
                f'xmlns="http://www.w3.org/2000/svg">{defs}{"".join(self.parts)}</svg>')

    def save(self, caption_html: str):
        OUT.mkdir(parents=True, exist_ok=True)
        frag = (f'<figure class="fig" id="fig-{self.name}"><div class="scroll">{self.svg()}</div>'
                f'<figcaption>{caption_html}</figcaption></figure>\n')
        (OUT / f"{self.name}.html").write_text(frag, encoding="utf-8")


# -- chart helpers ----------------------------------------------------------

class Plot:
    """A simple linear x-y plotting frame inside a Canvas."""

    def __init__(self, c: Canvas, x0, y0, w, h, xr, yr):
        self.c, self.x0, self.y0, self.w, self.h, self.xr, self.yr = c, x0, y0, w, h, xr, yr

    def X(self, v):
        return self.x0 + (v - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def Y(self, v):
        return self.y0 + self.h - (v - self.yr[0]) / (self.yr[1] - self.yr[0]) * self.h

    def frame(self, xticks, yticks, xlabel="", ylabel="", xfmt=str, yfmt=str):
        c = self.c
        for v in yticks:
            c.line(self.x0, self.Y(v), self.x0 + self.w, self.Y(v), "gr")
            c.text(self.x0 - 8, self.Y(v) + 4, yfmt(v), "d sm", "e")
        for v in xticks:
            c.line(self.X(v), self.y0 + self.h, self.X(v), self.y0 + self.h + 4, "ax")
            c.text(self.X(v), self.y0 + self.h + 18, xfmt(v), "d sm", "m")
        c.line(self.x0, self.y0 + self.h, self.x0 + self.w, self.y0 + self.h, "ax")
        c.line(self.x0, self.y0, self.x0, self.y0 + self.h, "ax")
        if xlabel:
            c.text(self.x0 + self.w / 2, self.y0 + self.h + 38, xlabel, "d", "m")
        if ylabel:
            c.add(f'<text transform="translate({self.x0 - 44:.1f} {self.y0 + self.h / 2:.1f}) rotate(-90)" class="d m">{E(ylabel)}</text>')

    def curve(self, pts, cls="ln"):
        d = "M" + " L".join(f"{self.X(x):.1f} {self.Y(y):.1f}" for x, y in pts)
        self.c.path(d, cls)
