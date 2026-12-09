"""Generate the original stroke comparison figure with the Python standard library."""

from html import escape
from math import ceil, hypot, pi, sin
from pathlib import Path
from random import Random

KNOTS = ((0, 103), (65, 63), (141, 63), (215, 19), (311, 49))
FIGURE_WIDTH, FIGURE_HEIGHT = 1200, 514
PANEL_WIDTH, PANEL_HEIGHT = 360, 330
WOBBLE_LIMIT = 3.0
STROKE = "#0d5963"
INK = "#19323d"
MUTED = "#4f666f"


def jittered_points(points):
    """Use seeded offsets along each segment's normal, with fixed endpoints."""
    rng = Random(42)
    result = [points[0]]
    for start, end in zip(points, points[1:]):
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = hypot(dx, dy)
        intervals = max(3, ceil(length / 7))
        normal_x, normal_y = -dy / length, dx / length
        for step in range(1, intervals):
            t = step / intervals
            offset = rng.uniform(-WOBBLE_LIMIT, WOBBLE_LIMIT) * sin(pi * t)
            result.append(
                (start[0] + t * dx + normal_x * offset, start[1] + t * dy + normal_y * offset)
            )
        result.append(end)
    return result


def path_data(points):
    parts = [f"M {points[0][0]:.3f} {points[0][1]:.3f}"]
    parts.extend(f"L {x:.3f} {y:.3f}" for x, y in points[1:])
    return " ".join(parts)


def panel(x, variant, title, description, footnote):
    clip_id = f"detail-{variant}"
    grid = "".join(
        f'<path d="M 0 {y} H 311" stroke="#e3ebed" stroke-width="1"/>'
        for y in (27, 63, 103)
    )
    return f'''
  <g transform="translate({x} 130)">
    <rect width="{PANEL_WIDTH}" height="{PANEL_HEIGHT}" rx="17" fill="#fff" stroke="#d3e0e3"/>
    <text x="24" y="36" font-size="23" font-weight="700" fill="{INK}">{escape(title)}</text>
    <text x="24" y="60" font-size="15" fill="{MUTED}">{escape(description)}</text>

    <g transform="translate(24 77)">
      {grid}
      <use href="#{variant}"/>
      <use href="#knots"/>
    </g>

    <text x="24" y="199" font-size="12" font-weight="700" letter-spacing="1.15" fill="{MUTED}">DETAIL · 2.8×</text>
    <rect x="24" y="209" width="312" height="79" rx="8" fill="#edf5f6"/>
    <clipPath id="{clip_id}">
      <rect x="24" y="209" width="312" height="79" rx="8"/>
    </clipPath>
    <g clip-path="url(#{clip_id})">
      <g transform="translate(24 209) scale(2.8) translate(-48 -49)">
        <path d="M 48 63 H 160" stroke="#d2e4e6" stroke-width="0.5" stroke-dasharray="2 2"/>
        <use href="#{variant}"/>
        <use href="#knots"/>
      </g>
    </g>

    <text x="24" y="312" font-size="14" fill="{MUTED}">{escape(footnote)}</text>
  </g>'''


def build_figure():
    base_path = path_data(KNOTS)
    jitter_path = path_data(jittered_points(KNOTS))
    knots = "\n".join(
        f'      <circle cx="{x}" cy="{y}" r="3.4" fill="#fff" stroke="#824b15" stroke-width="1.5"/>'
        for x, y in KNOTS
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FIGURE_WIDTH} {FIGURE_HEIGHT}" width="{FIGURE_WIDTH}" height="{FIGURE_HEIGHT}" role="img" aria-labelledby="title description">
  <title id="title">Three ways to render the same stroke</title>
  <desc id="description">Three panels compare the original polyline, SVG filter displacement, and seeded normal offsets. All panels share five reference knots and a magnified view of the same segment.</desc>

  <defs>
    <filter id="displace" filterUnits="userSpaceOnUse" x="-18" y="-18" width="347" height="150">
      <feTurbulence type="fractalNoise" baseFrequency="0.05" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="5" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <path id="base" d="{base_path}" fill="none" stroke="{STROKE}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    <g id="filtered"><use href="#base" filter="url(#displace)"/></g>
    <path id="jittered" d="{jitter_path}" fill="none" stroke="{STROKE}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    <g id="knots">
{knots}
    </g>
  </defs>

  <rect width="{FIGURE_WIDTH}" height="{FIGURE_HEIGHT}" fill="#f5f9f9"/>
  <g font-family="Helvetica Neue, Arial, sans-serif">
    <text x="36" y="55" font-size="37" font-weight="700" fill="{INK}">Three ways to render the same stroke</text>
    <text x="37" y="86" font-size="18" fill="{MUTED}">One synthetic path, five reference knots, three rendering methods.</text>
{panel(36, "base", "Reference path", "Original geometry with round joins", "Geometry and painted stroke coincide.")}
{panel(420, "filtered", "SVG filter displacement", "Noise remaps the painted pixels", "Base frequency 0.05 · displacement scale 5")}
{panel(804, "jittered", "Seeded path jitter", "Intermediate points move along normals", "Up to 3 SVG units · fixed segment endpoints")}
    <circle cx="42" cy="488" r="4" fill="#fff" stroke="#824b15" stroke-width="1.5"/>
    <text x="55" y="493" font-size="14" fill="{MUTED}">Original data knots · every detail window shows the same region</text>
  </g>
</svg>
'''


if __name__ == "__main__":
    destination = Path(__file__).with_name("stroke-study.svg")
    destination.write_text(build_figure(), encoding="utf-8")
