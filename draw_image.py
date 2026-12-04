#!/usr/bin/env python3
"""Draw the news image for make.fun bounty news-image-20261204.

A 1024x1024 newspaper front page summarising Friday 4 December 2026:
six verified stories of the day plus a footer strip. All text is drawn
programmatically with PIL (no AI-generated text, so nothing is garbled),
and the result is checked against the gate limits (PNG, <= 1 MiB,
<= 1024x1024) before it is shipped as entry.png.
"""

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 231)
NAVY = (20, 33, 61)
RED = (193, 18, 31)
INK = (26, 26, 26)
BODY = (51, 51, 51)
CARD = (255, 253, 246)
BORDER = (216, 208, 189)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")
REG = str(FONT_DIR / "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Wrap text to lines that fit max_width pixels."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_burst(d, cx, cy, r, color):
    """Explosion burst: an 8-point star."""
    import math

    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=color)
    d.ellipse([cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28], fill=(255, 255, 255))


def draw_drone(d, cx, cy, color):
    """Quadcopter drone: body + four rotors."""
    d.rounded_rectangle([cx - 26, cy - 12, cx + 26, cy + 12], radius=8, fill=color)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        rx, ry = cx + sx * 38, cy + sy * 26
        d.line([cx + sx * 18, cy + sy * 8, rx, ry], fill=color, width=4)
        d.ellipse([rx - 14, ry - 5, rx + 14, ry + 5], outline=color, width=4)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(255, 255, 255))


def draw_globe(d, cx, cy, r, color):
    """Globe: circle with latitude lines and a meridian."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=5)
    d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r], outline=color, width=3)
    d.line([cx - r, cy, cx + r, cy], fill=color, width=3)
    d.arc([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55], 0, 360, fill=color, width=3)


def draw_chip(d, cx, cy, color):
    """Microchip with pins and 'AI' in the middle."""
    s = 34
    d.rounded_rectangle([cx - s, cy - s, cx + s, cy + s], radius=8, fill=color)
    for i in range(3):
        off = -20 + i * 20
        d.line([cx + off, cy - s - 14, cx + off, cy - s], fill=color, width=5)
        d.line([cx + off, cy + s, cx + off, cy + s + 14], fill=color, width=5)
        d.line([cx - s - 14, cy + off, cx - s, cy + off], fill=color, width=5)
        d.line([cx + s, cy + off, cx + s + 14, cy + off], fill=color, width=5)
    f = font(BOLD, 30)
    d.text((cx, cy), "AI", font=f, fill=(255, 255, 255), anchor="mm")


def draw_chart_down(d, cx, cy, color):
    """Falling chart line with arrowhead."""
    pts = [(cx - 44, cy - 28), (cx - 18, cy - 8), (cx + 2, cy - 18), (cx + 26, cy + 12), (cx + 46, cy + 30)]
    d.line(pts, fill=color, width=6, joint="curve")
    d.polygon([(cx + 46, cy + 30), (cx + 30, cy + 26), (cx + 42, cy + 14)], fill=color)
    d.line([cx - 46, cy + 34, cx + 46, cy + 34], fill=color, width=3)


def draw_bitcoin(d, cx, cy, color):
    """Bitcoin-style B in a circle."""
    r = 38
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    f = font(BOLD, 52)
    d.text((cx, cy + 2), "B", font=f, fill=(255, 255, 255), anchor="mm")
    d.line([cx - 12, cy - r - 6, cx - 12, cy + r + 6], fill=(255, 255, 255), width=4)
    d.line([cx + 12, cy - r - 6, cx + 12, cy + r + 6], fill=(255, 255, 255), width=4)


ICONS = {
    "burst": draw_burst,
    "drone": draw_drone,
    "globe": draw_globe,
    "chip": draw_chip,
    "chart": draw_chart_down,
    "bitcoin": draw_bitcoin,
}

# (tag, colour, icon, headline, body) — all six stories happened or were
# first reported on Friday 4 December 2026.
STORIES = [
    ("UKRAINE WAR", (185, 28, 28), "burst",
     "Kyiv hit for a third day",
     "Russian strikes hit the Oasis mall in Obolon: 4\u20135 killed, 26 hurt."),
    ("UKRAINE WAR", (29, 78, 216), "drone",
     "Ukraine's drones hit back",
     "Ukraine fired hundreds of drones; Moscow says 918 shot down. Oil depot hit."),
    ("UNITED NATIONS", (15, 118, 110), "globe",
     "Bring the children home",
     "91 countries back a UN call for Russia to return Ukrainian children."),
    ("TECH \u00b7 USA", (109, 40, 217), "chip",
     "Senate grills Nvidia chief",
     "Jensen Huang questioned over chips smuggled to China."),
    ("MARKETS \u00b7 AI", (180, 83, 9), "chart",
     "OpenAI misses its target",
     "Revenue ~$50bn annualised, ~20% below its Q4 goal. Nasdaq futures fell ~2%."),
    ("CRYPTO", (234, 88, 12), "bitcoin",
     "Bitcoin slides below $52,000",
     "Lowest in about two years, down 9% overnight. Market cap under $2tn."),
]

FOOTER = ("ALSO:  Dollar strongest since March 2025  \u00b7  More IRIS-T interceptors for Kyiv  "
        "\u00b7  EU agrees \u20ac90bn Ukraine funding")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 148], fill=NAVY)
    kicker = font(BOLD, 26)
    d.text((W // 2, 30), "T H E   W O R L D   I N   O N E   D A Y", font=kicker,
           fill=(255, 255, 255), anchor="mm")
    title = font(BOLD, 62)
    d.text((W // 2, 92), "FRIDAY 4 DECEMBER 2026", font=title,
           fill=(255, 255, 255), anchor="mm")
    d.rectangle([0, 148, W, 156], fill=RED)

    # ---- Subhead (auto-fit so it never clips) ----
    sub_size = 26
    sub_text = "Six stories that defined the day \u2014 Kyiv, Washington, Beijing and the markets."
    while True:
        sub = font(REG, sub_size)
        if d.textlength(sub_text, font=sub) <= 990 or sub_size <= 18:
            break
        sub_size -= 1
    d.text((W // 2, 178), sub_text, font=sub, fill=INK, anchor="mm")

    # ---- Story grid: 2 columns x 3 rows ----
    margin, gap = 16, 12
    pw = (W - 2 * margin - gap) // 2
    ph = 236
    top = 200
    for i, (tag, color, icon, headline, body) in enumerate(STORIES):
        x0 = margin + (i % 2) * (pw + gap)
        y0 = top + (i // 2) * (ph + gap)
        d.rectangle([x0, y0, x0 + pw, y0 + ph], fill=CARD, outline=BORDER, width=2)
        d.rectangle([x0, y0, x0 + 10, y0 + ph], fill=color)
        # Icon column (tinted) on the left.
        d.rectangle([x0 + 10, y0, x0 + 118, y0 + ph], fill=_tint(color))
        icx, icy = x0 + 64, y0 + 120
        fn = ICONS[icon]
        if icon == "burst":
            fn(d, icx, icy, 34, color)
        elif icon == "globe":
            fn(d, icx, icy, 34, color)
        else:
            fn(d, icx, icy, color)
        # Text column.
        tx = x0 + 134
        tw = pw - 134 - 16
        tag_f = font(BOLD, 20)
        d.text((tx, y0 + 18), tag, font=tag_f, fill=color)
        head_f = font(BOLD, 31)
        lines = wrap(d, headline, head_f, tw)[:3]
        y = y0 + 48
        for line in lines:
            d.text((tx, y), line, font=head_f, fill=INK)
            y += 37
        body_f = font(REG, 23)
        max_body = max(0, (y0 + ph - 10 - y) // 28)
        for line in wrap(d, body, body_f, tw)[:max_body]:
            d.text((tx, y), line, font=body_f, fill=BODY)
            y += 28

    # ---- Footer strip ----
    fy = top + 3 * ph + 2 * gap + 8
    d.rectangle([margin, fy, W - margin, fy + 52], fill=NAVY)
    foot_size = 21
    while True:
        foot_f = font(BOLD, foot_size)
        if d.textlength(FOOTER, font=foot_f) <= 992 or foot_size <= 15:
            break
        foot_size -= 1
    d.text((W // 2, fy + 26), FOOTER, font=foot_f, fill=(255, 255, 255), anchor="mm")
    small = font(REG, 18)
    d.text((W // 2, fy + 68), "Compiled from wire reports  \u00b7  Friday 4 December 2026",
           font=small, fill=BODY, anchor="mm")

    out = Path(__file__).with_name("entry.png")
    img.save(out, "PNG", optimize=True)
    data = out.read_bytes()
    print(f"wrote {out}  {len(data)} bytes  {W}x{H}")
    print("sha256:", hashlib.sha256(data).hexdigest())
    assert len(data) <= 1048576, "over the 1 MiB gate cap"
    print("gate limits OK: PNG, <= 1 MiB, <= 1024x1024")


def _tint(color):
    r, g, b = color
    return (min(255, r + 205), min(255, g + 205), min(255, b + 205))


if __name__ == "__main__":
    main()
