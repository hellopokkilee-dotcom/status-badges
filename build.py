"""Build the status badges.

Reads statuses.json and writes one SVG per stage into badges/ (stage + line)
and badges/plain/ (stage only). Text is converted to outlines, so the badges
look the same on every device and need no fonts installed.

    pip install -r requirements.txt
    python build.py
"""
import json
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = Path(__file__).parent

# ---------- settings (px) ----------
HEIGHT = 28
PAD = 12                 # left / right padding
BASELINE = 18            # shared by the caps and the line
DOT_Y = 14.5             # centre of the caps band (11-18)
DOT_PITCH = 7            # distance between dot centres
DOT_R = 1.5              # stages already passed
DOT_R_NOW = 2.5          # current stage: bigger, so it does not rely on colour
DOT_R_RING = 1.0         # stages not reached: hollow ring, 1px stroke
GAP_DOTS = 10            # dots -> stage name
GAP_RULE = 11            # space on each side of the hairline
RULE_TOP, RULE_BOTTOM = 10, 19
CAPS_SIZE, CAPS_TRACKING = 10, 1.0
LINE_SIZE = 13.6
MAX_WIDTH = 340          # wider badges get scaled down on phones (warning only)

# Light colours first, dark colours inside the media query.
STYLE = (
    ".p{fill:#f6f3ec;stroke:#dcd6c9}.i{fill:#22201c}.m{fill:#5f594f}"
    ".on{fill:#22201c}.off{fill:none;stroke:#8d8678}.now{fill:#b8452c}.r{stroke:#c4bdae;fill:none}"
    "@media (prefers-color-scheme:dark){.p{fill:#16171a;stroke:#34363b}.i{fill:#ece7dc}"
    ".m{fill:#a69f91}.on{fill:#ece7dc}.off{stroke:#7d776c}.now{fill:#d9654a}.r{stroke:#4a463f}}"
)


def num(v):
    return ("%.2f" % v).rstrip("0").rstrip(".") or "0"


# ---------- text to outlines ----------
class Face:
    """One font at fixed axis values. Shapes text (with kerning) into SVG.

    Each different glyph is written once in <defs> and placed with <use>,
    which roughly halves the file size.
    """

    def __init__(self, key, filename, **axes):
        tt = TTFont(HERE / "fonts" / filename)
        loc = {a.axisTag: axes.get(a.axisTag, a.defaultValue) for a in tt["fvar"].axes}
        tt = instancer.instantiateVariableFont(tt, loc)
        data = BytesIO()
        tt.save(data)
        self.key = key
        self.hb = hb.Font(hb.Face(data.getvalue()))
        self.glyphs = tt.getGlyphSet()
        self.order = tt.getGlyphOrder()
        self.upm = tt["head"].unitsPerEm

    def text(self, text, size, x0, cls, defs, tracking=0.0):
        """Return (svg, width in px). New glyph outlines are added to defs."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        if any(info.codepoint == 0 for info in buf.glyph_infos):
            raise ValueError(f"the font has no glyph for part of: {text!r}")
        s = size / self.upm
        track = tracking / s                     # tracking in font units
        x, uses = 0.0, ""
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            gid = f"{self.key}{info.codepoint}"
            if gid not in defs:
                pen = SVGPathPen(self.glyphs, ntos=lambda v: str(round(v)))
                self.glyphs[self.order[info.codepoint]].draw(pen)
                defs[gid] = pen.getCommands()
            if defs[gid]:                        # a space has no outline
                uses += f'<use href="#{gid}" x="{round(x + pos.x_offset)}"'
                uses += f' y="{round(pos.y_offset)}"/>' if pos.y_offset else "/>"
            x += pos.x_advance + track
        # Font units have y pointing up, so flip and scale once for the run.
        svg = (
            f'<g class="{cls}" transform="translate({num(x0)} {BASELINE}) '
            f'scale({s:.5f} -{s:.5f})">{uses}</g>'
        )
        return svg, (x - track) * s


CAPS = Face("c", "DMSans[opsz,wght].ttf", wght=600, opsz=9)
LINE = Face("l", "Gelasio-Italic[wght].ttf", wght=420)


# ---------- drawing ----------
def badge(index, total, stage, line=None):
    """index starts at 0. line=None gives the plain badge (dots and stage only)."""
    defs, body = {}, ""

    x = PAD + DOT_R_NOW - 0.5                    # centre of the first dot, on a half pixel
    for k in range(total):
        if k == index:
            body += f'<circle class="now" cx="{num(x)}" cy="{num(DOT_Y)}" r="{num(DOT_R_NOW)}"/>'
        elif k < index:
            body += f'<circle class="on" cx="{num(x)}" cy="{num(DOT_Y)}" r="{num(DOT_R)}"/>'
        else:
            body += f'<circle class="off" cx="{num(x)}" cy="{num(DOT_Y)}" r="{num(DOT_R_RING)}"/>'
        x += DOT_PITCH
    x += GAP_DOTS - DOT_PITCH + DOT_R_NOW

    svg, w = CAPS.text(stage.upper(), CAPS_SIZE, x, "m", defs, CAPS_TRACKING)
    body += svg
    x += w
    label = f"Status: {stage}, stage {index + 1} of {total}"

    if line is not None:
        if not line.strip():
            raise ValueError(f"empty line for stage {stage!r}")
        x = round(x + GAP_RULE) + 0.5            # hairline on the pixel grid
        body += f'<path class="r" d="M{num(x)} {RULE_TOP}V{RULE_BOTTOM}"/>'
        x += GAP_RULE - 0.5
        svg, w = LINE.text(line, LINE_SIZE, x, "i", defs)
        body += svg
        x += w
        label += f". {line}"

    width = round(x + PAD)
    label = escape(label, {'"': "&quot;"})
    glyph_defs = "".join(f'<path id="{g}" d="{d}"/>' for g, d in defs.items() if d)
    return width, (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{HEIGHT}" '
        f'viewBox="0 0 {width} {HEIGHT}" role="img" aria-label="{label}"><title>{label}</title>'
        f"<style>{STYLE}</style><defs>{glyph_defs}</defs>"
        f'<rect class="p" x=".5" y=".5" width="{width - 1}" height="{HEIGHT - 1}" rx="5"/>'
        f"{body}</svg>\n"
    )


def write(path, index, total, stage, line=None):
    width, svg = badge(index, total, stage, line)
    path.write_text(svg, encoding="utf-8", newline="\n")
    note = f"  (wider than {MAX_WIDTH}px: shrinks on phones)" if width > MAX_WIDTH else ""
    print(f"{path.relative_to(HERE)}  {width}px{note}")


if __name__ == "__main__":
    states = json.loads((HERE / "statuses.json").read_text(encoding="utf-8"))["states"]
    (HERE / "badges" / "plain").mkdir(parents=True, exist_ok=True)
    for i, s in enumerate(states):
        write(HERE / "badges" / f"{s['slug']}.svg", i, len(states), s["stage"], s["line"])
        write(HERE / "badges" / "plain" / f"{s['slug']}.svg", i, len(states), s["stage"])
