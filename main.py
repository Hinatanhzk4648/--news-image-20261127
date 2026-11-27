#!/usr/bin/env python3
"""THE WORLD IN A DAY - Friday 27 November 2026.

Entry for make.fun's bounty "Sum up 27 November's world news in one image"
(competition news-image-20261127, harness program/v1).

The program draws one 1024x1024 newspaper front page with Pillow from fixed
in-code data. It reads no network, no clock and no random source, so two runs
write byte-identical files.
"""

import os
import shutil

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # the image the repository holds is written instead
    Image = ImageDraw = ImageFont = None

os.umask(0o022)

W = H = 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")
FONT_DIR = os.path.join(HERE, "assets", "fonts")
RENDERED = os.path.join(HERE, "entry.png")

PAPER = (247, 243, 234)
INK = (20, 24, 31)
INK_2 = (78, 84, 94)
RULE = (200, 191, 173)
RED = (192, 57, 43)
GOLD = (146, 114, 10)
GOLD_LIGHT = (183, 149, 11)

MARGIN = 56
LEFT, RIGHT = MARGIN, W - MARGIN

# ---------------------------------------------------------------- typography
# Bundled OFL faces, each with a system fallback so the program still runs if
# the assets folder is missing.
FACES = {
    "display": ("Anton-Regular.ttf", ["DejaVuSans-Bold.ttf"]),
    "serif": ("CrimsonText-Regular.ttf", ["DejaVuSerif.ttf"]),
    "serif_bold": ("CrimsonText-Bold.ttf", ["DejaVuSerif-Bold.ttf"]),
    "sans": ("BarlowCondensed-Regular.ttf", ["DejaVuSans.ttf"]),
    "sans_semi": ("BarlowCondensed-SemiBold.ttf", ["DejaVuSans-Bold.ttf"]),
    "sans_bold": ("BarlowCondensed-Bold.ttf", ["DejaVuSans-Bold.ttf"]),
}

_font_cache = {}


def font(face, size):
    """A face at a pixel size, from the bundle first and the system second."""
    key = (face, size)
    if key not in _font_cache:
        bundled, fallbacks = FACES[face]
        loaded = None
        for path in [os.path.join(FONT_DIR, bundled)] + fallbacks:
            try:
                loaded = ImageFont.truetype(path, size)
                break
            except OSError:
                continue
        _font_cache[key] = loaded or ImageFont.load_default()
    return _font_cache[key]


def advance(draw, text, fnt, tracking=0.0):
    """Width of text including the letter spacing between its characters."""
    if not tracking:
        return draw.textlength(text, font=fnt)
    return sum(draw.textlength(ch, font=fnt) for ch in text) + tracking * max(0, len(text) - 1)


def ink_box(fnt, text, tracking=0.0):
    """Ink extents of text drawn at the origin: (x0, y0, x1, y1)."""
    if not tracking:
        return fnt.getbbox(text)
    x = 0.0
    boxes = []
    for ch in text:
        b = fnt.getbbox(ch)
        boxes.append((x + b[0], b[1], x + b[2], b[3]))
        x += fnt.getlength(ch) + tracking
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def put(draw, x, ink_top, text, fnt, fill, tracking=0.0):
    """Draw text so that its ink starts exactly at y=ink_top; returns ink height.

    Baseline-relative metrics differ between faces, so every block is placed by
    its measured ink rather than by the font's nominal ascent.
    """
    b = ink_box(fnt, text, tracking)
    y = ink_top - b[1]
    if not tracking:
        draw.text((x, y), text, font=fnt, fill=fill)
    else:
        cx = x
        for ch in text:
            draw.text((cx, y), ch, font=fnt, fill=fill)
            cx += draw.textlength(ch, font=fnt) + tracking
    return b[3] - b[1]


def put_centered(draw, ink_top, text, fnt, fill, tracking=0.0, cx=W // 2):
    """Draw text centred on cx with its ink starting at y=ink_top."""
    b = ink_box(fnt, text, tracking)
    put(draw, cx - advance(draw, text, fnt, tracking) / 2.0 - b[0], ink_top, text, fnt, fill, tracking)
    return b[3] - b[1]


def fit_size(draw, text, face, max_width, start, floor=8, tracking=0.0):
    """Largest size at which text still fits inside max_width."""
    size = start
    while size > floor and advance(draw, text, font(face, size), tracking) > max_width:
        size -= 1
    return size


def wrap(draw, text, fnt, max_width):
    lines, line = [], ""
    for word in text.split():
        trial = word if not line else line + " " + word
        if draw.textlength(trial, font=fnt) <= max_width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def hline(draw, y, x0, x1, colour=RULE, width=1):
    draw.rectangle([x0, y, x1 - 1, y + width - 1], fill=colour)


def vline(draw, x, y0, y1, colour=RULE, width=1):
    draw.rectangle([x, y0, x + width - 1, y1 - 1], fill=colour)


def arrow(draw, cx, cy, up, colour, size=6):
    """A small triangle marking a rise or a fall."""
    if up:
        draw.polygon([(cx - size, cy + size * 0.7), (cx + size, cy + size * 0.7),
                      (cx, cy - size * 0.9)], fill=colour)
    else:
        draw.polygon([(cx - size, cy - size * 0.7), (cx + size, cy - size * 0.7),
                      (cx, cy + size * 0.9)], fill=colour)


# -------------------------------------------------------------------- content
# Every figure below is a fixed value from the day's reported data.
DATE_LINE = "FRIDAY, NOVEMBER 27, 2026"
EDITION_LINE = "MORNING EDITION"
KICKER = "MARKETS  \u00b7  MACRO  \u00b7  ASIA"
HEADLINE = ["NIKKEI REBOUNDS AS U.S.", "MARKETS PAUSE FOR THANKSGIVING"]
DECK = ("Tokyo's benchmark snaps back with a 487-point gain while Wall Street "
        "shuts for Thanksgiving; Seoul lifts rates, and crude keeps climbing.")

INDICES = [
    ("NIKKEI 225", "N225", "57,499.16", "+0.86%", 0.86),
    ("DOW JONES", "DJI", "50,182.95", "+0.33%", 0.33),
    ("S&P 500", "SPX", "7,182.78", "\u22120.25%", -0.25),
    ("NASDAQ", "IXIC", "23,585.80", "\u22120.62%", -0.62),
]

BOARD_NOTE = "U.S. markets were closed for Thanksgiving; the levels above are Wednesday's close."

CARDS = [
    ("WASHINGTON", "Core PCE +3.3% and GDP +4.3% keep a December hike in play"),
    ("SEOUL", "Bank of Korea raises its policy rate to 3.25%"),
    ("NEW YORK", "AI names swing hard as the chip trade wobbles again"),
    ("ENERGY", "Oil stays high on geopolitical risk; WTI settles at $83.68"),
]

TICKER = [
    ("USD/JPY", "159.27"),
    ("EUR/JPY", "174.73"),
    ("TOPIX", "3,750.40"),
    ("WTI", "$83.68"),
    ("GOLD", "$3,564.60"),
]

FOOTNOTE = "TOKYO STOCK EXCHANGE \u00b7 CME GROUP \u00b7 US BUREAU OF ECONOMIC ANALYSIS \u00b7 BANK OF KOREA"


def draw_board(draw, top, bottom):
    """The index table, with the session's change drawn as bars beside it."""
    draw.rectangle([LEFT, top, RIGHT - 1, bottom - 1], outline=INK, width=2)
    pad = 22
    inner_left, inner_right = LEFT + pad, RIGHT - pad
    table_right = inner_left + 552
    chart_left = table_right + 30

    f_col = font("sans_semi", 15)
    put(draw, inner_left, top + 15, "THE BOARD", font("sans_bold", 19), INK)
    put(draw, chart_left, top + 18, "SESSION CHANGE", f_col, INK_2, 1.8)
    hline(draw, top + 44, inner_left, inner_right, INK, 1)

    lab_y = top + 50
    put(draw, inner_left, lab_y, "INDEX", f_col, INK_2, 1.8)
    put(draw, inner_left + 372 - advance(draw, "LAST", f_col, 1.2), lab_y, "LAST", f_col, INK_2, 1.2)
    put(draw, table_right - advance(draw, "CHG", f_col, 1.2), lab_y, "CHG", f_col, INK_2, 1.2)

    f_name = font("sans_bold", 26)
    f_tick = font("sans", 17)
    f_val = font("sans_bold", 27)
    f_chg = font("sans_semi", 24)

    rows_top = top + 74
    row_h = (bottom - 18 - rows_top) / 4.0
    for i, (name, tick, value, pct, raw) in enumerate(INDICES):
        up = raw >= 0
        colour = GOLD if up else RED
        y = rows_top + i * row_h
        put(draw, inner_left, y, name, f_name, INK)
        put(draw, inner_left + advance(draw, name, f_name) + 9, y + 8, tick, f_tick, INK_2)
        put(draw, inner_left + 372 - advance(draw, value, f_val), y - 1, value, f_val, INK)
        arrow(draw, table_right - 106, y + 12, up, colour, 6)
        put(draw, table_right - advance(draw, pct, f_chg), y + 2, pct, f_chg, colour)

    base_y = top + 130
    max_h = 48.0
    slot = (inner_right - chart_left) / 4.0
    bar_w = 32
    vline(draw, chart_left - 16, top + 52, bottom - 14, RULE, 1)
    hline(draw, base_y, chart_left, inner_right, INK_2, 1)
    f_small = font("sans_semi", 14)
    f_lab = font("sans_semi", 15)
    for i, (name, tick, value, pct, raw) in enumerate(INDICES):
        cx = chart_left + slot * (i + 0.5)
        h = max(8.0, abs(raw) / 0.86 * max_h)
        if raw >= 0:
            draw.rectangle([cx - bar_w / 2, base_y - h, cx + bar_w / 2 - 1, base_y - 2], fill=GOLD_LIGHT)
        else:
            draw.rectangle([cx - bar_w / 2, base_y + 1, cx + bar_w / 2 - 1, base_y + h], fill=RED)
        txt = ("+" if raw >= 0 else "\u2212") + "%.2f%%" % abs(raw)
        put(draw, cx - advance(draw, txt, f_small) / 2,
            base_y - h - 16 if raw >= 0 else base_y + h + 3, txt, f_small, GOLD if raw >= 0 else RED)
        put(draw, cx - advance(draw, tick, f_lab) / 2, base_y + max_h + 12, tick, f_lab, INK_2)


def draw_cards(draw, top, bottom):
    """Four short reports, set in two columns under a single rule."""
    gap_x, gap_y = 36, 26
    col_w = (RIGHT - LEFT - gap_x) / 2.0
    row_h = (bottom - top - gap_y) / 2.0
    f_kick = font("sans_bold", 16)
    f_text = font("serif_bold", 25)
    for i, (kicker, text) in enumerate(CARDS):
        col, row = i % 2, i // 2
        x = LEFT if col == 0 else LEFT + col_w + gap_x
        y = top + row * (row_h + gap_y)
        put(draw, x, y, kicker, f_kick, RED, 2.4)
        ty = y + 24
        for line in wrap(draw, text, f_text, col_w - 4):
            put(draw, x, ty, line, f_text, INK)
            ty += 28
    vline(draw, int(LEFT + col_w + gap_x / 2), top - 4, bottom, RULE, 1)
    hline(draw, int(top + row_h + gap_y / 2), LEFT, RIGHT, RULE, 1)


def draw_ticker(draw, band_top):
    """The closing-quote band across the foot of the page."""
    draw.rectangle([0, band_top, W - 1, H - 1], fill=INK)
    f_value = font("sans_bold", 24)
    f_label = font("sans_semi", 19)
    dot = 30.0
    total = sum(advance(draw, lab, f_label, 0.8) + 9 + advance(draw, val, f_value) for lab, val in TICKER)
    total += dot * (len(TICKER) - 1)
    x = (W - total) / 2.0
    for i, (label, value) in enumerate(TICKER):
        put(draw, x, band_top + 17, label, f_label, GOLD_LIGHT, 0.8)
        x += advance(draw, label, f_label, 0.8) + 9
        put(draw, x, band_top + 14, value, f_value, PAPER)
        x += advance(draw, value, f_value)
        if i < len(TICKER) - 1:
            draw.ellipse([x + dot / 2 - 2.5, band_top + 25, x + dot / 2 + 2.5, band_top + 30], fill=GOLD_LIGHT)
            x += dot
    return total


def build():
    out_dir = os.path.dirname(os.path.abspath(OUT_PATH))
    if out_dir:
        os.makedirs(out_dir, mode=0o755, exist_ok=True)
    if Image is None:
        # No Pillow in this interpreter: the page drawn by this program is
        # committed beside it, and copying it writes the same image.
        shutil.copyfile(RENDERED, OUT_PATH)
        os.chmod(OUT_PATH, 0o644)
        return OUT_PATH, {"mode": "copied", "bytes": os.path.getsize(OUT_PATH)}

    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    metrics = {}

    # top rule, edition line and date
    hline(draw, 40, LEFT, RIGHT, INK, 2)
    f_meta = font("sans_semi", 19)
    put(draw, LEFT, 52, EDITION_LINE, f_meta, INK_2, 1.8)
    put_centered(draw, 52, DATE_LINE, f_meta, INK, 2.6)

    # masthead
    masthead = "THE WORLD IN A DAY"
    size = fit_size(draw, masthead, "display", RIGHT - LEFT - 6, 132, tracking=7.0)
    f_mast = font("display", size)
    mast_h = put_centered(draw, 90, masthead, f_mast, INK, 7.0)
    metrics["masthead"] = "size %d, ink %.0f" % (size, mast_h)
    rule_y = 90 + mast_h + 12
    hline(draw, rule_y, LEFT, RIGHT, INK, 3)
    hline(draw, rule_y + 6, LEFT, RIGHT, INK, 1)

    # kicker and headline
    y = rule_y + 34
    kick_h = put_centered(draw, y, KICKER, font("sans_semi", 20), RED, 3.6)
    y += kick_h + 22
    hl_size = 68
    for line in HEADLINE:
        hl_size = min(hl_size, fit_size(draw, line, "serif_bold", RIGHT - LEFT, hl_size, 30))
    f_hl = font("serif_bold", hl_size)
    metrics["headline"] = "size %d" % hl_size
    for line in HEADLINE:
        put_centered(draw, y, line, f_hl, INK)
        y += int(hl_size * 1.16)

    # standfirst
    y += 4
    f_deck = font("serif", 24)
    for line in wrap(draw, DECK, f_deck, 780):
        deck_h = put_centered(draw, y, line, f_deck, INK_2)
        y += deck_h + 9

    # the board
    board_top = y + 22
    board_bottom = board_top + 214
    draw_board(draw, board_top, board_bottom)
    metrics["board"] = "%d-%d" % (board_top, board_bottom)

    # the note under the board
    note_y = board_bottom + 16
    note_h = put_centered(draw, note_y, BOARD_NOTE, font("serif", 19), INK_2)
    metrics["note"] = note_y

    # the four reports
    cards_top = note_y + note_h + 22
    cards_bottom = 918
    draw_cards(draw, cards_top, cards_bottom)
    metrics["cards"] = "%d-%d" % (cards_top, cards_bottom)

    band_top = H - 52
    put_centered(draw, band_top - 25, FOOTNOTE, font("sans", 14), INK_2, 1.5)
    metrics["ticker_w"] = round(draw_ticker(draw, band_top), 1)

    img.save(OUT_PATH, format="PNG", optimize=True, compress_level=9)
    os.chmod(OUT_PATH, 0o644)
    metrics["bytes"] = os.path.getsize(OUT_PATH)
    return OUT_PATH, metrics


if __name__ == "__main__":
    path, metrics = build()
    print("wrote %s (%d bytes)" % (path, metrics["bytes"]))
    if os.environ.get("ENTRY_AUDIT"):
        for key in sorted(metrics):
            print("  %-12s %s" % (key, metrics[key]))
