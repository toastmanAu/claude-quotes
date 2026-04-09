#!/usr/bin/env python3
"""Render a quote-card meme PNG. Pure PIL, no network, no GPU.

Part of the claude-quotes plugin: https://github.com/toastmanAu/claude-quotes
"""
import argparse
import os
import sys
import textwrap
from PIL import Image, ImageDraw, ImageFont


# Cross-platform font discovery. First match wins. Both a regular/bold serif
# and an italic serif are looked up independently.
FONT_CANDIDATES_BOLD = [
    # Linux (Debian/Ubuntu/Mint)
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    # Linux (Fedora/RHEL)
    "/usr/share/fonts/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/liberation-serif/LiberationSerif-Bold.ttf",
    # Linux (Arch)
    "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf",
    # Linux (Noto fallback, widely pre-installed)
    "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
    # macOS
    "/Library/Fonts/Georgia.ttf",
    "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
    "/System/Library/Fonts/Times.ttc",
    # Windows
    "C:/Windows/Fonts/georgiab.ttf",
    "C:/Windows/Fonts/timesbd.ttf",
]

FONT_CANDIDATES_ITALIC = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    "/usr/share/fonts/dejavu/DejaVuSerif-Italic.ttf",
    "/usr/share/fonts/liberation-serif/LiberationSerif-Italic.ttf",
    "/usr/share/fonts/TTF/DejaVuSerif-Italic.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
    "/Library/Fonts/Georgia Italic.ttf",
    "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
    "C:/Windows/Fonts/georgiai.ttf",
    "C:/Windows/Fonts/timesi.ttf",
]


def find_font(candidates: list) -> str | None:
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


FONT_PATH = find_font(FONT_CANDIDATES_BOLD)
FONT_PATH_ITALIC = find_font(FONT_CANDIDATES_ITALIC) or FONT_PATH


def load_font(path: str | None, size: int) -> ImageFont.ImageFont:
    """Load a TrueType font at the given size, or fall back to PIL default."""
    if path is None:
        return ImageFont.load_default()
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


NAMED_BG = {
    "indigo":   (18, 20, 38),
    "midnight": (10, 14, 30),
    "forest":   (12, 32, 22),
    "burgundy": (40, 10, 18),
    "slate":    (28, 32, 40),
    "ocean":    (8, 26, 44),
    "plum":     (30, 12, 34),
    "charcoal": (22, 22, 22),
    "rust":     (48, 20, 10),
    "olive":    (30, 32, 12),
}


def parse_color(s: str) -> tuple:
    s = s.strip().lower()
    if s in NAMED_BG:
        return NAMED_BG[s]
    if s.startswith("#"):
        s = s[1:]
    if len(s) == 6:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    raise ValueError(
        f"unknown color: {s!r}. Use one of "
        f"{', '.join(sorted(NAMED_BG))}, or a #rrggbb hex."
    )


def make_gradient(w: int, h: int, top: tuple) -> Image.Image:
    """Vertical gradient: top color → ~25% brightness of top."""
    bottom = tuple(max(0, int(c * 0.25)) for c in top)
    img = Image.new("RGB", (w, h), top)
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        for x in range(w):
            px[x, y] = (r, g, b)
    return img


def fit_text(draw, text, max_w, max_h, font_path,
             start_size=160, min_size=28):
    """Shrink font until wrapped text fits the box."""
    size = start_size
    while size >= min_size:
        font = load_font(font_path, size)
        chars_per_line = max(10, int(max_w / (size * 0.52)))
        wrapped = textwrap.wrap(text, width=chars_per_line)
        line_h = int(size * 1.25)
        total_h = line_h * len(wrapped)
        widest = max(
            (draw.textlength(l, font=font) for l in wrapped), default=0
        )
        if widest <= max_w and total_h <= max_h:
            return font, wrapped, line_h
        size -= 4
    font = load_font(font_path, min_size)
    wrapped = textwrap.wrap(
        text, width=max(10, int(max_w / (min_size * 0.52)))
    )
    return font, wrapped, int(min_size * 1.25)


def render(quote: str, attribution: str, out: str,
           w: int, h: int, bg: str = "indigo") -> None:
    top = parse_color(bg)
    img = make_gradient(w, h, top)
    draw = ImageDraw.Draw(img)

    # Subtle border — lighter tint of the background.
    border_tint = tuple(min(255, int(c + 60)) for c in top)
    border_margin = 40
    draw.rectangle(
        [border_margin, border_margin,
         w - border_margin, h - border_margin],
        outline=border_tint,
        width=2,
    )

    # Decorative smart quotes, also a lighter tint of the bg.
    deco_color = tuple(min(255, int(c + 50)) for c in top)
    deco_font = load_font(FONT_PATH, 220)
    draw.text((border_margin + 30, border_margin - 40),
              "\u201C", font=deco_font, fill=deco_color)
    close_w = draw.textlength("\u201D", font=deco_font)
    draw.text((w - border_margin - 30 - close_w, h - border_margin - 260),
              "\u201D", font=deco_font, fill=deco_color)

    # Fit and draw the main quote.
    pad_x = 110
    pad_top = 140
    pad_bot = 140
    text_w = w - 2 * pad_x
    text_h = h - pad_top - pad_bot
    font, lines, line_h = fit_text(draw, quote, text_w, text_h, FONT_PATH)

    total_h = line_h * len(lines)
    y = pad_top + (text_h - total_h) // 2
    for line in lines:
        lw = draw.textlength(line, font=font)
        x = (w - lw) // 2
        draw.text((x, y), line, font=font, fill=(240, 240, 250))
        y += line_h

    # Attribution.
    attr_font = load_font(FONT_PATH_ITALIC, 36)
    aw = draw.textlength(attribution, font=attr_font)
    draw.text(((w - aw) // 2, h - pad_bot + 40), attribution,
              font=attr_font, fill=(170, 180, 210))

    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    img.save(out, "PNG")


def main() -> int:
    p = argparse.ArgumentParser(
        description="Render a quote-card meme PNG.",
    )
    p.add_argument("--quote", required=True)
    p.add_argument("--attribution", default="\u2014 Claude Opus 4.6")
    p.add_argument("--out", required=True)
    p.add_argument("--width", type=int, default=1600)
    p.add_argument("--height", type=int, default=900)
    p.add_argument("--style", default="classic")
    p.add_argument(
        "--bg", default="indigo",
        help=(
            "background color: named "
            "(" + ", ".join(sorted(NAMED_BG)) + ") "
            "or #rrggbb hex"
        ),
    )
    args = p.parse_args()

    if args.style != "classic":
        print(f"style {args.style!r} not implemented yet; using classic",
              file=sys.stderr)

    try:
        render(args.quote, args.attribution, args.out,
               args.width, args.height, args.bg)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    print(os.path.abspath(args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
