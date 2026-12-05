#!/usr/bin/env python3
"""Funniest Screenshot On Your Phone — make.fun entry.

Draws a 768x1024 phone screenshot of a messaging-app chat: a wrong-number
text meant for a partner that lands in "Dad"'s inbox instead.

Everything is drawn from scratch with the Python 3.13 standard library
only (zlib + struct for the PNG encoder, os for the output directory).
The bitmap font below is hand-defined data, scaled 4x so the cap height
is 28 px and every word is crisp and legible. No network, no randomness,
no file reads, no clock: the status-bar time "21:47" is a fixed string.
The same bytes are produced on every run.
"""

import os
import struct
import zlib

# ---------------------------------------------------------------------------
# Canvas and layout
# ---------------------------------------------------------------------------

WIDTH = 768
HEIGHT = 1024

STATUS_H = 48          # status bar height
HEADER_H = 80          # chat header height (below the status bar)
CHAT_TOP = STATUS_H + HEADER_H
INPUT_TOP = 936        # message-input bar starts here

# Colours (R, G, B)
WHITE = (255, 255, 255)
CHAT_BG = (236, 229, 221)      # warm light chat background
HEADER_BG = (255, 255, 255)
TEXT = (18, 18, 18)
MUTED = (120, 120, 120)
GREEN_ACCENT = (18, 140, 126)  # header avatar / send button teal
ONLINE_GREEN = (37, 211, 102)
IN_BUBBLE = (255, 255, 255)    # incoming (left) bubble
OUT_BUBBLE = (220, 248, 198)   # outgoing (right) bubble, WhatsApp green
INPUT_BG = (240, 240, 240)
BORDER = (210, 210, 210)

# ---------------------------------------------------------------------------
# Bitmap font: 5 wide x 8 tall, one row per string, '#' = ink.
# Capitals sit on rows 0-6, lowercase x-height on rows 2-6, descenders
# on rows 6-7. Every glyph used by the chat text is defined here.
# ---------------------------------------------------------------------------

FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "....."),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####.", "....."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####", "....."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####.", "....."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####", "....."),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#....", "....."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###.", "....."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#", "....."),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###.", "....."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##..", "....."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#", "....."),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####", "....."),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#", "....."),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#", "....."),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#....", "....."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#", "....."),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#", "....."),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####.", "....."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "....."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###.", "....."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#..", "....."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#", "....."),
    "X": ("#...#", ".#.#.", "..#..", "..#..", ".#.#.", "#...#", "#...#", "....."),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#..", "....."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####", "....."),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####", "....."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####.", "....."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####", "....."),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####", "....."),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###.", "....."),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#...", "....."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#", "....."),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###.", "....."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "....."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###.", "....."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#", "....."),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#", "....."),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###.", "....."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#....", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#....", "....."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####.", "....."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##.", "....."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#", "....."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#..", "....."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "##.##", "#...#", "....."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "....."),
    "y": (".....", ".....", "#...#", "#...#", ".####", "....#", ".###.", "....."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####", "....."),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###.", "....."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###.", "....."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####", "....."),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####.", "....."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#.", "....."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###.", "....."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###.", "....."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#..", "....."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###.", "....."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###.", "....."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#...", "#...."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", ".....", "....."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#..", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".....", "....."),
}

FONT_W = 5
FONT_H = 8
SCALE = 4            # chat text scale: cap height 7*4 = 28 px
SMALL_SCALE = 3      # timestamps / "online" / date pill: 21 px cap height
ADVANCE = 6          # glyph advance in font units (5 + 1 spacing)


def text_width(text, scale):
    """Pixel width of text at the given scale (no trailing spacing)."""
    if not text:
        return 0
    return len(text) * ADVANCE * scale - scale


def draw_text(pixels, x, y, text, scale, color):
    """Draw text with the bitmap font. Raises if a glyph is missing."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch)
        if glyph is None:
            raise ValueError("no glyph defined for character %r" % ch)
        for row in range(FONT_H):
            bits = glyph[row]
            for col in range(FONT_W):
                if bits[col] == "#":
                    for dy in range(scale):
                        for dx in range(scale):
                            px = cx + col * scale + dx
                            py = y + row * scale + dy
                            if 0 <= px < WIDTH and 0 <= py < HEIGHT:
                                pixels[py][px] = color
        cx += ADVANCE * scale
    return cx


# ---------------------------------------------------------------------------
# Pixel buffer and shape helpers
# ---------------------------------------------------------------------------

def new_canvas():
    return [[CHAT_BG for _ in range(WIDTH)] for _ in range(HEIGHT)]


def fill_rect(pixels, x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(WIDTH, x1)
    y1 = min(HEIGHT, y1)
    for y in range(y0, y1):
        row = pixels[y]
        for x in range(x0, x1):
            row[x] = color


def fill_circle(pixels, cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill_rect(pixels, cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)


def rounded_rect(pixels, x, y, w, h, r, color):
    fill_rect(pixels, x + r, y, x + w - r, y + h, color)
    fill_rect(pixels, x, y + r, x + w, y + h - r, color)
    fill_circle(pixels, x + r, y + r, r, color)
    fill_circle(pixels, x + w - r - 1, y + r, r, color)
    fill_circle(pixels, x + r, y + h - r - 1, r, color)
    fill_circle(pixels, x + w - r - 1, y + h - r - 1, r, color)


def draw_line(pixels, x0, y0, x1, y1, thickness, color):
    """Bresenham line with a round brush of the given thickness."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    r = thickness // 2
    while True:
        fill_circle(pixels, x0, y0, r, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_triangle(pixels, p0, p1, p2, color):
    """Scanline-filled triangle."""
    xs = sorted((p0[0], p1[0], p2[0]))
    ys = sorted((p0[1], p1[1], p2[1]))
    for y in range(ys[0], ys[2] + 1):
        xs_at_y = []
        for (ax, ay), (bx, by) in ((p0, p1), (p1, p2), (p2, p0)):
            if ay == by:
                continue
            if min(ay, by) <= y <= max(ay, by):
                t = (y - ay) / (by - ay)
                xs_at_y.append(ax + t * (bx - ax))
        if len(xs_at_y) >= 2:
            x0 = int(min(xs_at_y))
            x1 = int(max(xs_at_y)) + 1
            fill_rect(pixels, x0, y, x1, y + 1, color)


# ---------------------------------------------------------------------------
# Text wrapping
# ---------------------------------------------------------------------------

MAX_TEXT_PX = 520  # widest text block inside a bubble
MAX_CHARS = MAX_TEXT_PX // (ADVANCE * SCALE)


def wrap_text(text):
    """Greedy word wrap to MAX_CHARS per line; never clips a word."""
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if len(trial) <= MAX_CHARS:
                line = trial
            else:
                lines.append(line)
                line = word
        lines.append(line)
    return lines


# ---------------------------------------------------------------------------
# The chat — the five messages, in order
# ---------------------------------------------------------------------------

# (direction, text, timestamp) — "in" = from Dad (left, grey),
# "out" = from the sender (right, green).
MESSAGES = [
    ("out", "Hey babe, can't wait for tonight", "21:41"),
    ("out", "Wear the red one", "21:41"),
    ("in", "This is your father. Who is babe?", "21:42"),
    ("out", "wrong number sorry dad", "21:44"),
    ("in", "You are grounded. Also I am telling your mother.", "21:45"),
]

STATUS_TIME = "21:47"  # fixed string, not the real clock
CONTACT_NAME = "Dad"

BUBBLE_PAD_X = 20
BUBBLE_PAD_TOP = 16
LINE_H = 36            # 8*4 glyph height + 4 px leading
TS_ROW_H = 30          # timestamp row inside the bubble
BUBBLE_GAP = 30  # wider gaps so the five bubbles fill the chat area evenly
                 # instead of bunching up with a large empty band at the bottom
BUBBLE_RADIUS = 18


def draw_bubble(pixels, x, y, lines, timestamp, incoming):
    """Draw one message bubble; returns its height."""
    text_w = max(text_width(line, SCALE) for line in lines)
    w = text_w + 2 * BUBBLE_PAD_X
    h = BUBBLE_PAD_TOP + len(lines) * LINE_H + TS_ROW_H
    color = IN_BUBBLE if incoming else OUT_BUBBLE
    rounded_rect(pixels, x, y, w, h, BUBBLE_RADIUS, color)
    ty = y + BUBBLE_PAD_TOP
    for line in lines:
        draw_text(pixels, x + BUBBLE_PAD_X, ty, line, SCALE, TEXT)
        ty += LINE_H
    ts_w = text_width(timestamp, SMALL_SCALE)
    draw_text(pixels, x + w - BUBBLE_PAD_X - ts_w,
              y + h - TS_ROW_H + 4, timestamp, SMALL_SCALE, MUTED)
    return w, h


def draw_status_bar(pixels):
    fill_rect(pixels, 0, 0, WIDTH, STATUS_H, HEADER_BG)
    draw_text(pixels, 24, 8, STATUS_TIME, SCALE, TEXT)
    # Signal bars (right side), ascending.
    base_y = 34
    for i, h in enumerate((8, 12, 16, 20)):
        fill_rect(pixels, 596 + i * 10, base_y - h, 604 + i * 10, base_y, TEXT)
    # Battery outline + 80% fill + nub.
    fill_rect(pixels, 648, 14, 700, 34, TEXT)
    fill_rect(pixels, 650, 16, 698, 32, WHITE)
    fill_rect(pixels, 652, 18, 692, 30, TEXT)
    fill_rect(pixels, 702, 20, 706, 28, TEXT)


def draw_header(pixels):
    fill_rect(pixels, 0, STATUS_H, WIDTH, CHAT_TOP, HEADER_BG)
    fill_rect(pixels, 0, CHAT_TOP - 2, WIDTH, CHAT_TOP, BORDER)
    # Back chevron.
    draw_line(pixels, 36, 70, 20, 88, 4, TEXT)
    draw_line(pixels, 20, 88, 36, 106, 4, TEXT)
    # Circular avatar with the letter D.
    fill_circle(pixels, 92, 88, 28, GREEN_ACCENT)
    draw_text(pixels, 80, 68, "D", 5, WHITE)
    # Name + "online".
    draw_text(pixels, 140, 58, CONTACT_NAME, SCALE, TEXT)
    draw_text(pixels, 140, 94, "online", SMALL_SCALE, ONLINE_GREEN)
    # Video-camera icon (right side).
    fill_rect(pixels, 664, 76, 694, 100, TEXT)
    fill_rect(pixels, 666, 78, 692, 98, WHITE)
    fill_triangle(pixels, (694, 80), (694, 96), (708, 88), TEXT)


def draw_input_bar(pixels):
    fill_rect(pixels, 0, INPUT_TOP, WIDTH, HEIGHT, HEADER_BG)
    fill_rect(pixels, 0, INPUT_TOP, WIDTH, INPUT_TOP + 2, BORDER)
    rounded_rect(pixels, 16, 950, 640, 52, 26, INPUT_BG)
    draw_text(pixels, 40, 962, "Message...", SCALE, MUTED)
    # Send button: green circle + white paper-plane arrow.
    fill_circle(pixels, 712, 976, 26, GREEN_ACCENT)
    fill_triangle(pixels, (700, 964), (700, 988), (726, 976), WHITE)


def draw_date_pill(pixels, y):
    label = "Today"
    w = text_width(label, SMALL_SCALE) + 32
    x = (WIDTH - w) // 2
    rounded_rect(pixels, x, y, w, 30, 15, (217, 210, 199))
    draw_text(pixels, x + 16, y + 4, label, SMALL_SCALE, (90, 85, 75))


def render():
    pixels = new_canvas()
    draw_status_bar(pixels)
    draw_header(pixels)
    fill_rect(pixels, 0, CHAT_TOP, WIDTH, INPUT_TOP, CHAT_BG)
    draw_date_pill(pixels, CHAT_TOP + 12)
    y = CHAT_TOP + 54
    for direction, text, timestamp in MESSAGES:
        lines = wrap_text(text)
        incoming = direction == "in"
        text_w = max(text_width(line, SCALE) for line in lines)
        w = text_w + 2 * BUBBLE_PAD_X
        x = 24 if incoming else WIDTH - 24 - w
        _, h = draw_bubble(pixels, x, y, lines, timestamp, incoming)
        y += h + BUBBLE_GAP
    draw_input_bar(pixels)
    return pixels


# ---------------------------------------------------------------------------
# PNG encoder (zlib + struct only): truecolour RGB, no interlace.
# ---------------------------------------------------------------------------

def png_chunk(kind, data):
    chunk = struct.pack(">I", len(data)) + kind + data
    chunk += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return chunk


def encode_png(pixels):
    raw = bytearray()
    for row in pixels:
        raw.append(0)  # filter type 0 (None) on every scanline
        for (r, g, b) in row:
            raw.extend((r, g, b))
    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", ihdr)
    png += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += png_chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------------------
# Validation: re-read the file and confirm it is a whole, in-gate PNG.
# ---------------------------------------------------------------------------

def validate_png(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) > 1048576:
        raise ValueError("entry.png exceeds 1 MiB: %d bytes" % len(data))
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("bad PNG signature")
    if len(data) < 33:
        raise ValueError("file too short for IHDR")
    width, height = struct.unpack(">II", data[16:24])
    if width > 1024 or height > 1024:
        raise ValueError("dimensions exceed 1024x1024: %dx%d" % (width, height))
    # Walk the chunks and re-decode the IDAT payload.
    pos = 8
    idat = bytearray()
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        if kind == b"IDAT":
            idat.extend(payload)
        pos += 12 + length
    raw = zlib.decompress(bytes(idat))
    expected = height * (1 + 3 * width)
    if len(raw) != expected:
        raise ValueError("IDAT decodes to %d bytes, expected %d"
                         % (len(raw), expected))
    return width, height, len(data)


def main():
    # Every character in the chat must have a glyph, or the render fails
    # loudly here instead of silently dropping letters.
    used = set(STATUS_TIME + CONTACT_NAME + "online" + "Message..." + "Today")
    for _, text, ts in MESSAGES:
        used.update(text)
        used.update(ts)
    missing = sorted(ch for ch in used if ch not in FONT)
    if missing:
        raise ValueError("missing glyphs for characters: %r" % missing)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")

    png = encode_png(render())
    with open(path, "wb") as fh:
        fh.write(png)

    width, height, size = validate_png(path)
    print("wrote %s (%dx%d, %d bytes)" % (path, width, height, size))


if __name__ == "__main__":
    main()
