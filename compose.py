#!/usr/bin/env python3
"""Compose the 5 Dec 2026 front page (1024x1024) from the hero illustration
plus typeset headlines. All facts were verified against news reports of
5 December 2026 before this script was written."""
from PIL import Image, ImageDraw, ImageFont
import textwrap, os

W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))
HERO = os.path.join(BASE, "media-generation-hero-illustration-0-12e5e11b-f108-4daf-8901-8bc40893e17f.png")
OUT = os.path.join(BASE, "entry.png")

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

NAVY = (11, 30, 58)
NAVY2 = (16, 44, 82)
GOLD = (232, 178, 74)
RED = (178, 34, 34)
PAPER = (250, 246, 238)
INK = (18, 18, 18)
GREY = (90, 90, 90)
TEAL = (14, 110, 110)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def block(x, y, w, kicker, kcolor, headline, body, hsize=22, bsize=16):
    d.text((x, y), kicker, font=font(SANS_B, 16), fill=kcolor)
    y += 24
    for ln in wrap(d, headline, font(SERIF, hsize), w):
        d.text((x, y), ln, font=font(SERIF, hsize), fill=INK)
        y += hsize + 5
    y += 2
    for ln in wrap(d, body, font(SANS, bsize), w):
        d.text((x, y), ln, font=font(SANS, bsize), fill=(45, 45, 45))
        y += bsize + 5
    return y

# --- Masthead ---
d.rectangle([0, 0, W, 80], fill=NAVY)
d.text((24, 8), "THE WORLD TODAY", font=font(SERIF, 46), fill=(255, 255, 255))
d.text((24, 56), "SATURDAY  5  DECEMBER  2026", font=font(SANS_B, 19), fill=GOLD)
d.text((W - 24, 58), "ONE DAY  •  ONE PAGE", font=font(SANS_B, 15), fill=(180, 200, 220), anchor="ra")
d.rectangle([0, 80, W, 86], fill=RED)

# --- Hero illustration ---
hero = Image.open(HERO).convert("RGB")
# crop to 1024x330 band, keeping map + skyline + tanker
hw, hh = hero.size
hero = hero.crop((0, int(hh * 0.02), hw, int(hh * 0.62)))
hero = hero.resize((W, 230))
img.paste(hero, (0, 86))
d.rectangle([0, 86, W, 90], fill=GOLD)

# --- Lead story ---
y = 326
d.text((24, y), "LEAD  •  UKRAINE", font=font(SANS_B, 16), fill=RED)
y += 22
for ln in wrap(d, "Kyiv struck for a fifth day as Russian missiles kill 12 across Ukraine",
               font(SERIF, 29), W - 48):
    d.text((24, y), ln, font=font(SERIF, 29), fill=INK)
    y += 35
for ln in wrap(d, "Ballistic missiles hit the capital overnight and a key dam on the Dnipro at Kaniv was targeted, in the fifth straight day of attacks on Kyiv.",
               font(SANS, 19), W - 48):
    d.text((24, y), ln, font=font(SANS, 19), fill=(45, 45, 45))
    y += 24
d.line([24, y + 8, W - 24, y + 8], fill=(200, 190, 175), width=2)
y += 22

# --- Two-column stories ---
col_w = (W - 48 - 24) // 2
left_x, right_x = 24, 24 + col_w + 24
top = y
block(left_x, top, col_w, "JUSTICE  •  TEXAS, USA", RED,
      "Fort Hood shooter executed by firing squad",
      "Nidal Hasan, who killed 13 at the base in 2009, was put to death at 1:17 p.m. — the US military's first execution since 1961, its first by firing squad since 1945.")
block(right_x, top, col_w, "PAKISTAN  •  BALOCHISTAN", RED,
      "Eight hostages killed in siege at Reko Diq mine",
      "Militants seized the Barrick copper-gold camp; eight hostages died — one Australian, two South Africans, five Pakistanis — before troops killed all seven gunmen.")
y2 = top + 150
block(left_x, y2, col_w, "ENERGY  •  STRAIT OF HORMUZ", TEAL,
      "Tankers hit as Hormuz mine scare grows",
      "Iran says tankers were hit by explosions near the strait. A US F-16 went down nearby; its pilot was rescued by a drone boat.")
block(right_x, y2, col_w, "MARKETS  •  CRYPTO", TEAL,
      "Bitcoin sinks below $42,000",
      "The coin fell to its lowest since August 2024, a day after breaking below $50,000, as a US warning on AI and encryption rattled crypto markets.")
y3 = y2 + 150
block(left_x, y3, col_w, "RUSSIA  •  SAROV", RED,
      "Blast at nuclear centre kills five",
      "A fire and explosion at the Sarov nuclear weapons research centre killed five staff. Officials said no fissile material was present and radiation stayed normal.")
block(right_x, y3, col_w, "ALSO ON 5 DECEMBER", NAVY2,
      "Gambia votes; Saudis strike Houthis",
      "Gambians voted for president as Adama Barrow seeks a third term; a Saudi-led coalition launched a \"decisive\" operation against Yemen's Houthis.")

# --- Bottom strip ---
strip_y = 940
d.rectangle([0, strip_y, W, H], fill=NAVY)
d.text((24, strip_y + 12), "ALSO:  Truck fire in a Fujian tunnel kills 26  •  Seoul court cuts ex-president Yoon's sentence to 23 years  •  India raises rates",
       font=font(SANS, 15), fill=(220, 228, 238))
d.text((24, strip_y + 34), "Reported 5 December 2026 — Reuters  •  AP  •  BBC  •  Dawn  •  Kyiv Post",
       font=font(SANS, 13), fill=(150, 170, 190))

img.save(OUT, "PNG", optimize=True)
print("saved", OUT, img.size, os.path.getsize(OUT), "bytes")
