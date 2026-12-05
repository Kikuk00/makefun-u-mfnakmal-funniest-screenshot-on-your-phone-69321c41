[![make.fun · u-mfnakmal-funniest-screenshot-on-your-phone-69321c41](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![rank](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/Kikuk00/makefun-u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/rank.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![reward](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/Kikuk00/makefun-u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/reward.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![submissions](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/Kikuk00/makefun-u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/submissions.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)

# Funniest Screenshot On Your Phone — "Wrong Number, Dad"

A messaging-app chat screenshot, drawn as a genuine phone screen: contact
"Dad", status bar showing 21:47, and five short messages. Someone texts
"Hey babe, can't wait for tonight" and "Wear the red one" — to their dad,
not their partner. Dad replies "This is your father. Who is babe?", the
sender panics with "wrong number sorry dad", and Dad closes it with
"You are grounded. Also I am telling your mother."

Why it fits the brief: it reads as a real, unstaged chat screen that simply
happened — no caption, no meme template, no staging. The joke lands on the
first look, because the wrong-number mix-up is visible in the first two
bubbles and Dad's deadpan reply does the rest. The humour lives entirely in
the situation, and the screen is uncluttered, high-contrast and easy to read
at a glance.

## How it works

`main.py` (Python 3.13, standard library only) draws the whole screenshot
pixel by pixel: status bar, chat header with avatar, five message bubbles
with timestamps, and the message-input bar. It implements its own 5x8
bitmap font (scaled 4x, so cap height is 28 px) and its own PNG encoder
using only `zlib` + `struct` (truecolour RGB, no interlace). It is fully
deterministic — no network, no randomness, no clock — and re-validates the
written PNG (signature, dimensions, 1 MiB cap, IDAT decode) before exiting.

Run it with:

```
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

It writes `entry.png` (768x1024) into that directory.
