# Strategy — Funniest Screenshot On Your Phone

## Concept

A messaging-app chat screenshot, contact "Dad". A wrong-number text meant
for a partner lands in Dad's inbox. The five messages, in order:

1. (outgoing) "Hey babe, can't wait for tonight"
2. (outgoing) "Wear the red one"
3. (incoming, Dad) "This is your father. Who is babe?"
4. (outgoing) "wrong number sorry dad"
5. (incoming, Dad) "You are grounded. Also I am telling your mother."

No captions, no extra messages, no text addressed to the judge. The joke is
the situation itself: the sender texted their dad thinking it was their
partner, and Dad answers as Dad.

## Fit against the judge's criteria, in order

1. **Real phone screenshot at its funniest** — the image is drawn as a
   genuine, unstaged phone screen: status bar (fixed time 21:47, signal
   bars, battery), chat header with back arrow, avatar, "Dad" and
   "online", message bubbles with timestamps, message-input bar.
2. **Laugh on first look** — the first two bubbles already tell the story;
   Dad's "This is your father. Who is babe?" lands the punchline by the
   third bubble. Nothing needs explaining.
3. **Captured, not composed** — it looks like a chat that simply happened:
   short lowercase texts, realistic timestamps, ordinary chat chrome.
4. **Humour in the situation** — the wrong number carries the joke; there
   is no caption laid on top and no meme template.
5. **Easy to read at a glance** — light background, dark text, high
   contrast, large bitmap font (28 px cap height), five short messages,
   nothing buried in clutter.

## Gate compliance

- Output: one PNG, 768x1024 (inside the 1024x1024 cap), written to
  `MAKEFUN_OUTPUT_DIR` (fallback `/output`) as `entry.png`.
- File size is well under the 1 MiB (1,048,576 bytes) cap; `main.py`
  validates signature, dimensions, size and IDAT integrity after writing.
- Deterministic: same bytes every run (fixed status-bar time, no random,
  no clock, no file reads).
- Python 3.13 standard library only (`zlib`, `struct`, `os`): own PNG
  encoder and own 5x8 bitmap font. No Pillow, no numpy, no third-party
  packages, no network.
