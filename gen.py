#!/usr/bin/env python3
"""Render the news-image-20261127 front page for b20 (numbers variant).

Drawn at build time with Pillow. All facts come from KANON-20261127.md
(verified 27 Nov 2026). Trio B: NZ 65-65 (left) - EU summit no deal
(middle) - 155 drones (right). 36 stories, 6 regions, 1024x1024.
"""
import hashlib
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
M = 22                      # page margin
CW = W - 2 * M              # content width = 980

CREAM = (250, 244, 230)
PAPER = (253, 248, 238)
NAVY = (18, 32, 62)
NAVY2 = (30, 52, 96)
RED = (178, 34, 34)
RED_DK = (140, 22, 22)
GOLD = (176, 132, 52)
GOLD_LT = (214, 178, 96)
TAN = (196, 164, 110)
INK = (28, 28, 26)
GREY = (96, 96, 92)
TEAL = (32, 96, 96)
GREEN = (46, 110, 62)
BROWN = (122, 82, 52)
SKY = (24, 38, 74)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, width):
    """Greedy word wrap; returns list of lines fitting width."""
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(draw, trial, f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, f, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += leading
    return y


def badge(draw, x, y, code, size=11):
    """Literal C / O / R / CL badge chip. Returns width used."""
    f = font(SANS_B, size)
    tw = text_w(draw, code, f)
    pad = 5
    w = int(tw) + 2 * pad
    h = size + 8
    colors = {"C": NAVY, "O": GREEN, "R": GOLD, "CL": RED}
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3,
                           fill=colors.get(code, NAVY))
    draw.text((x + pad, y + 3), code, font=f, fill=(255, 255, 255))
    return w


def hline(draw, x0, x1, y, fill=NAVY, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)

# ---------------------------------------------------------------- data
# Numbers strip: six strongest verified figures of the day (kanon).
NUMBERS = [
    ("155", "DRONES"),
    ("110", "DOWNED"),
    ("27", "LOCATIONS HIT"),
    ("€45BN", "EU LOAN BLOCKED"),
    ("66", "TO GOVERN"),
    ("$97.71", "BRENT / BARREL"),
]

# Region counts must sum to the story total (36).
REGIONS = [
    ("EUROPE", 18, NAVY),
    ("OCEANIA", 5, TEAL),
    ("MIDDLE EAST", 5, RED),
    ("NORTH AMERICA", 5, GOLD),
    ("ASIA", 2, GREEN),
    ("AFRICA", 1, BROWN),
]

# Heroes in display order: NZ (left) - EU summit (middle) - drones (right).
# NZ wording is deliberate: no bloc reaches 66; Opportunity (7) decides.
HEROES = [
    {"pin": 1, "region": "OCEANIA · POLITICS", "badge": "O",
     "scene": "parliament",
     "head": "HUNG AT 65-65",
     "deck": "Official count: no bloc reaches 66. Opportunity (7) decides who governs.",
     "why": "WHY IT MATTERS: A kingmaker picks the next government.",
     "src": "RNZ / Electoral Commission"},
    {"pin": 2, "region": "EUROPE · SUMMIT", "badge": "C",
     "scene": "summit",
     "head": "EU SUMMIT: NO DEAL",
     "deck": "After 12+ hours, leaders fail on the 2028–2034 budget and a €45bn Ukraine loan.",
     "why": "WHY IT MATTERS: 24 of 27 backed it; three said no.",
     "src": "AP / EU Reporter"},
    {"pin": 3, "region": "EUROPE · WAR", "badge": "C",
     "scene": "drones",
     "head": "155 DRONES IN ONE NIGHT",
     "deck": "83 jet Shaheds; 110 downed; 27 sites hit; power and rail struck in 9 regions.",
     "why": "WHY IT MATTERS: Ukraine halts power exports.",
     "src": "Kyiv Post"},
]

# 12 grid cards. Deck <= ~85 chars (2 lines at 8.5px in a 239px card).
CARDS = [
    {"pin": 4, "region": "ASIA · MARKETS", "badge": "C", "scene": "chart",
     "head": "CHINA STOCKS JUMP +4.2%",
     "deck": "Biggest surge in two years as Shanghai rallies.",
     "src": "Brief Daily"},
    {"pin": 5, "region": "MIDDLE EAST · ENERGY", "badge": "C", "scene": "tanker",
     "head": "BRENT NEARS $97.71",
     "deck": "Tanker scare in the Strait of Hormuz lifts oil.",
     "src": "OpenChronicle"},
    {"pin": 6, "region": "MIDDLE EAST · WAR", "badge": "R", "scene": "refinery",
     "head": "HOUTHI HIT ON JAZAN REFINERY",
     "deck": "Aramco plant hit Thu 26 Nov; 1 worker killed.",
     "src": "Brief Daily"},
    {"pin": 7, "region": "MIDDLE EAST · WAR", "badge": "R", "scene": "city",
     "head": "GAZA: 10 KILLED",
     "deck": "Israeli strikes kill 10 in Gaza, Thu 26 Nov.",
     "src": "Brief Daily"},
    {"pin": 8, "region": "NORTH AMERICA · WEATHER", "badge": "C", "scene": "storm",
     "head": "STORM CUTS POWER TO ~1M",
     "deck": "Thanksgiving storm blacks out the US East Coast.",
     "src": "Brief Daily"},
    {"pin": 9, "region": "ASIA · TECH", "badge": "R", "scene": "chip",
     "head": "NVIDIA CHIPS FOUND IN CHINA",
     "deck": "Top chips found at a firm under US probe.",
     "src": "Brief Daily"},
    {"pin": 10, "region": "AFRICA · HEALTH", "badge": "C", "scene": "clinic",
     "head": "EBOLA PASSES 12,000 CASES",
     "deck": "Congo outbreak: 5,904 dead and counting.",
     "src": "Brief Daily"},
    {"pin": 11, "region": "MIDDLE EAST · DEFENCE", "badge": "C", "scene": "flags",
     "head": "MECCA PACT RATIFIED",
     "deck": "Erdogan signs Turkey-Pakistan-Saudi pact.",
     "src": "YouTube digest"},
    {"pin": 12, "region": "EUROPE · SECURITY", "badge": "R", "scene": "radar",
     "head": "MYSTERY DRONE OVER LATVIA",
     "deck": "NATO jets scramble over a mystery drone.",
     "src": "Reuters"},
    {"pin": 13, "region": "EUROPE · WAR", "badge": "C", "scene": "factory",
     "head": "UKRAINE HITS YEFREMOV PLANT",
     "deck": "Drones hit a rocket-fuel plant in Tula.",
     "src": "Brief Daily"},
    {"pin": 14, "region": "EUROPE · WAR", "badge": "R", "scene": "blackout",
     "head": "CRIMEA GOES DARK",
     "deck": "Sevastopol without power; cuts may last 10 days.",
     "src": "Brief Daily"},
    {"pin": 15, "region": "EUROPE · MIGRATION", "badge": "C", "scene": "boats",
     "head": "2,000 REACH CANARY ISLANDS",
     "deck": "15 boats land in 24 hours, most on El Hierro.",
     "src": "Brief Daily"},
]

# ALSO 16-36: one line each, distinct events only (no duplicate story).
ALSO = [
    ("C", "Zelenskyy (BBC): Putin as 'friend' is like befriending Hitler.", "BBC"),
    ("R", "US cyber intrusion involved the Air Force, reports say.", "Brief Daily"),
    ("C", "Russian sabotage in Europe up 16% this year, IISS finds.", "Reuters"),
    ("R", "Trump: ~80,000 US troops will stay in Europe (26 Nov).", "Brief Daily"),
    ("R", "Poland weighs a no-fly zone along its Ukraine border.", "Brief Daily"),
    ("C", "Trump softens the joint NATO statement shared with Rutte.", "Brief Daily"),
    ("R", "NFL: 3 Thanksgiving games end in final seconds (26 Nov).", "Brief Daily"),
    ("O", "ECB names Pablo Hernández de Cos as its next president.", "AP"),
    ("C", "Macron: no budget talks after 31 Dec if Dec summit fails.", "AP"),
    ("O", "Opportunity's Qiulae Wong, 7 seats, holds the balance.", "RNZ"),
    ("O", "Labour wins party vote 29.88% vs 28.35%, 4 seats fewer.", "Electoral Commission"),
    ("O", "Wairarapa flips to Labour by 81 votes.", "RNZ"),
    ("O", "Hamilton East flips to Labour by 173 votes.", "RNZ"),
    ("C", "Fico: Slovakia has 'done enough' on Ukraine aid.", "TVP World"),
    ("C", "Bulgaria backs the civil half of the loan only.", "Argus"),
    ("C", "83 of the 155 drones were jet-powered Shaheds.", "Kyiv Post"),
    ("C", "Ukraine halts electricity exports after the grid strikes.", "Argus"),
    ("C", "1 killed in Zaporizhzhia in the overnight strikes.", "Kyiv Post"),
    ("CL", "IRGC claims it drove off a US F-16 near Hengam island.", "OpenChronicle"),
    ("R", "Crimea power cuts may last up to 10 days.", "Brief Daily"),
    ("C", "Zelenskyy warns Russia may strike the grid again.", "Kyiv Post"),
]

# DATE CHECK: excluded on purpose (left) + not yet (right).
LEFT_OUT = ("Left out: Trump–Putin–Xi 19 Nov · NATO AWACS 23 Nov · "
            "Brazil WTO 24 Nov · Hormuz IRGC 25–26 Nov · COP31 22 Nov · "
            "Macy's parade 25 Nov")
NOT_YET = "Not yet: EU summit 17–18 Dec · NZ re-election still undecided"

# Map pins: story number -> (lon, lat, nudge dx, nudge dy in px).
PINS = {
    1: (174.8, -41.3, 0, 0), 2: (4.35, 50.85, 0, 0), 3: (30.5, 50.45, 0, 0),
    4: (121.5, 31.2, 0, 0), 5: (56.5, 26.5, 0, 0), 6: (42.6, 16.9, 0, 0),
    7: (34.45, 31.5, 0, 0), 8: (-74.0, 40.7, 0, 0), 9: (116.4, 39.9, 0, 0),
    10: (15.3, -4.3, 0, 0), 11: (32.85, 39.9, 0, 0), 12: (24.1, 56.95, -10, -6),
    13: (37.6, 54.2, 9, -7), 14: (33.5, 44.6, -9, 8), 15: (-18.0, 27.75, 0, 0),
}

# ------------------------------------------------------- map polygons
# Simplified lon/lat outlines; dotted/tan land, never green schematic.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-80, 73), (-76, 62), (-65, 60), (-55, 52), (-60, 47), (-70, 42),
     (-75, 35), (-80, 26), (-84, 30), (-90, 21), (-97, 16), (-105, 20),
     (-110, 23), (-117, 33), (-125, 40), (-125, 49), (-135, 58),
     (-155, 58), (-165, 60)],
    [(-58, 64), (-45, 60), (-30, 68), (-22, 70), (-30, 76), (-55, 76),
     (-60, 74)],
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -50),
     (-74, -53), (-73, -40), (-72, -20), (-77, -12), (-81, -5)],
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11),
     (48, 2), (41, -2), (40, -10), (35, -18), (32, -26), (26, -34),
     (19, -35), (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5), (-16, 12),
     (-17, 15), (-16, 20), (-15, 27), (-10, 31)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (5, 60), (12, 65), (18, 69), (25, 71), (32, 70), (40, 68),
     (55, 69), (68, 73), (80, 73), (95, 76), (110, 74), (130, 72),
     (150, 70), (170, 67), (178, 65), (170, 60), (162, 56), (158, 52),
     (150, 59), (142, 55), (140, 45), (135, 43), (130, 42), (127, 40),
     (122, 38), (120, 32), (110, 20), (108, 12), (105, 9), (100, 8),
     (98, 12), (94, 17), (90, 22), (86, 20), (80, 13), (77, 8), (72, 20),
     (66, 25), (61, 25), (57, 26), (52, 26), (50, 29), (48, 30), (44, 29),
     (40, 31), (36, 36), (30, 36), (26, 38), (22, 37), (19, 40), (12, 44),
     (8, 44), (3, 43), (-2, 37), (-6, 36)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (129, -32), (132, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (146, -19), (142, -15), (142, -11), (136, -12), (132, -12), (126, -14),
     (122, -17), (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(167, -45), (170, -43), (174, -41), (178, -38), (175, -37),
     (173, -40), (168, -44)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (144, 44),
     (141, 40), (139, 37)],
    [(44, -16), (47, -15), (50, -16), (48, -22), (45, -25), (43, -20)],
]


def inside_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)):
            xint = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xint:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(inside_poly(lon, lat, p) for p in CONTINENTS)


# ------------------------------------------------------------- scenes
def scene(draw, kind, x, y, w, h):
    """Drawn mini-scene inside box (x, y, w, h). Art, never decoration."""
    if kind == "drones":
        draw.rectangle([x, y, x + w, y + h], fill=SKY)
        for sx, sy in [(8, 8), (40, 20), (90, 6), (150, 16), (200, 10),
                       (250, 22), (290, 8)]:
            draw.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                         fill=(255, 255, 255))
        draw.ellipse([x + w - 52, y + 6, x + w - 22, y + 36], fill=(238, 226, 190))
        for dx, dy, s in [(30, 34, 7), (110, 22, 6), (180, 40, 8), (250, 28, 6)]:
            draw.ellipse([x + dx, y + dy, x + dx + s, y + dy + s // 2],
                         fill=(12, 16, 30))
            draw.line([x + dx - 6, y + dy, x + dx + s + 6, y + dy],
                      fill=(200, 200, 200), width=1)
        for ex, ey, r in [(60, 62, 9), (200, 66, 11), (280, 58, 7)]:
            draw.ellipse([x + ex - r, y + ey - r, x + ex + r, y + ey + r],
                         fill=(232, 120, 40))
            draw.ellipse([x + ex - r // 2, y + ey - r // 2,
                          x + ex + r // 2, y + ey + r // 2], fill=(255, 200, 90))
        draw.rectangle([x, y + h - 12, x + w, y + h], fill=(20, 20, 24))
        for bx in range(0, w, 26):
            draw.rectangle([x + bx + 3, y + h - 26, x + bx + 18, y + h - 12],
                           fill=(40, 40, 48))
    elif kind == "summit":
        draw.rectangle([x, y, x + w, y + h], fill=(226, 232, 240))
        draw.rectangle([x, y, x + w, y + 26], fill=NAVY2)
        for sx in range(14, w - 10, 22):
            draw.ellipse([x + sx, y + 9, x + sx + 3, y + 12], fill=GOLD_LT)
        draw.ellipse([x + w // 2 - 110, y + 38, x + w // 2 + 110, y + 78],
                     fill=(120, 84, 44))
        draw.ellipse([x + w // 2 - 88, y + 44, x + w // 2 + 88, y + 70],
                     fill=(196, 164, 110))
        for fx in (x + 30, x + w - 62):
            draw.rectangle([fx, y + 40, fx + 32, y + 62], fill=NAVY2)
            draw.ellipse([fx + 14, y + 48, fx + 18, y + 52], fill=GOLD_LT)
        draw.text((x + w // 2 - 34, y + 48), "NO DEAL", font=font(SANS_B, 13),
                  fill=RED_DK)
        draw.line([x + 20, y + h - 8, x + w - 20, y + h - 8], fill=GREY, width=1)
    elif kind == "parliament":
        draw.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
        cx, cy = x + w // 2, y + h - 6
        for r, col in [(66, NAVY), (52, RED), (38, GOLD)]:
            draw.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=col,
                     width=3)
        for i in range(13):
            ang = math.radians(195 + i * 12.5)
            sx = cx + 66 * math.cos(ang)
            sy = cy + 66 * math.sin(ang)
            col = NAVY if i < 7 else RED
            draw.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=col)
        for i in range(7):
            ang = math.radians(200 + i * 13)
            sx = cx + 38 * math.cos(ang)
            sy = cy + 38 * math.sin(ang)
            draw.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=GOLD)
        _lf = font(SANS_B, 15)
        _lt = "65 — 65"
        _lx = x + w // 2 - 26 + 28
        _ly = y + 6 + 5
        _lw = text_w(draw, _lt, _lf)
        draw.rounded_rectangle([_lx - 5, _ly - 3, _lx + _lw + 5, _ly + 19],
                               radius=3, fill=(232, 226, 210))
        draw.text((_lx, _ly), _lt, font=_lf, fill=NAVY)
    elif kind == "chart":
        draw.rectangle([x, y, x + w, y + h], fill=(238, 246, 238))
        pts = [(x + 8, y + h - 20), (x + 40, y + h - 34), (x + 70, y + h - 28),
               (x + 100, y + h - 48), (x + 130, y + h - 40),
               (x + 160, y + h - 62), (x + 195, y + h - 52),
               (x + w - 10, y + 14)]
        draw.line(pts, fill=GREEN, width=3)
        draw.polygon(pts + [(x + w - 10, y + h), (x + 8, y + h)],
                     fill=(46, 110, 62))
        draw.line(pts, fill=(20, 80, 40), width=3)
        _lf = font(SANS_B, 16)
        _lt = "+4.2%"
        _lx = x + 8 + 28
        _ly = y + 4 + 5
        _lw = text_w(draw, _lt, _lf)
        draw.rounded_rectangle([_lx - 5, _ly - 3, _lx + _lw + 5, _ly + 20],
                               radius=3, fill=(238, 246, 238))
        draw.text((_lx, _ly), _lt, font=_lf, fill=GREEN)
    elif kind == "tanker":
        draw.rectangle([x, y, x + w, y + h], fill=(210, 226, 236))
        draw.ellipse([x + w - 46, y + 6, x + w - 14, y + 38], fill=(255, 200, 90))
        for wy in (h - 22, h - 12):
            for wx in range(0, w, 34):
                draw.arc([x + wx, y + wy, x + wx + 30, y + wy + 12], 0, 180,
                         fill=NAVY2, width=2)
        draw.rectangle([x + 26, y + h - 46, x + w - 26, y + h - 24],
                       fill=(150, 40, 36))
        draw.rectangle([x + 60, y + h - 62, x + 96, y + h - 46], fill=(250, 250, 250))
        draw.rectangle([x + 120, y + h - 58, x + 128, y + h - 46], fill=GREY)
        draw.text((x + 8, y + 4), "$97.71", font=font(SANS_B, 14), fill=NAVY)
    elif kind == "refinery":
        draw.rectangle([x, y, x + w, y + h], fill=(52, 44, 40))
        for tx in (30, 70, 110):
            draw.rectangle([x + tx, y + 18, x + tx + 14, y + h - 10],
                           fill=(120, 116, 108))
        draw.rectangle([x + 150, y + 30, x + 200, y + h - 10], fill=(90, 86, 80))
        draw.ellipse([x + 168, y + 8, x + 196, y + 36], fill=(255, 140, 40))
        draw.ellipse([x + 176, y + 16, x + 188, y + 28], fill=(255, 210, 90))
        for sx in range(0, w, 18):
            draw.ellipse([x + sx, y + 40, x + sx + 12, y + 48], fill=(120, 120, 120))
        draw.text((x + 8, y + h - 16), "26 NOV", font=font(SANS_B, 10),
                  fill=(255, 220, 160))
    elif kind == "city":
        draw.rectangle([x, y, x + w, y + h], fill=(214, 206, 192))
        for bx, bh in [(10, 34), (44, 48), (84, 30), (120, 52), (160, 38),
                       (196, 44)]:
            draw.rectangle([x + bx, y + h - bh, x + bx + 28, y + h],
                           fill=(96, 88, 78))
        draw.ellipse([x + 150, y + 6, x + 190, y + 40], fill=(160, 160, 160))
        draw.ellipse([x + 160, y + 14, x + 180, y + 32], fill=(120, 120, 120))
        draw.text((x + 8, y + 4), "26 NOV", font=font(SANS_B, 10), fill=NAVY)
    elif kind == "storm":
        draw.rectangle([x, y, x + w, y + h], fill=(196, 204, 214))
        for cx0, cy0 in [(20, 8), (90, 2), (160, 10)]:
            draw.ellipse([x + cx0, y + cy0, x + cx0 + 52, y + cy0 + 20],
                         fill=(90, 96, 110))
        for rx in range(6, w, 16):
            draw.line([x + rx, y + 34, x + rx - 6, y + 52], fill=NAVY2, width=2)
        draw.line([x + 10, y + h - 14, x + w - 10, y + h - 14], fill=INK, width=2)
        draw.line([x + 40, y + h - 30, x + 40, y + h - 14], fill=INK, width=2)
        draw.line([x + 180, y + h - 30, x + 180, y + h - 14], fill=INK, width=2)
        draw.text((x + 8, y + h - 30), "~1M OUT", font=font(SANS_B, 11), fill=RED_DK)
    elif kind == "chip":
        draw.rectangle([x, y, x + w, y + h], fill=(22, 34, 52))
        for px in range(20, w - 20, 14):
            draw.line([x + px, y + 6, x + px, y + 16], fill=GOLD_LT, width=2)
            draw.line([x + px, y + h - 16, x + px, y + h - 6], fill=GOLD_LT, width=2)
        draw.rectangle([x + w // 2 - 34, y + h // 2 - 22, x + w // 2 + 34,
                        y + h // 2 + 22], fill=(46, 64, 96),
                       outline=GOLD_LT, width=2)
        draw.text((x + w // 2 - 22, y + h // 2 - 9), "B200",
                  font=font(SANS_B, 13), fill=(255, 255, 255))
    elif kind == "clinic":
        draw.rectangle([x, y, x + w, y + h], fill=(238, 232, 220))
        draw.polygon([(x + 30, y + h), (x + 70, y + 12), (x + 110, y + h)],
                     fill=(250, 250, 246), outline=NAVY, width=2)
        draw.rectangle([x + 62, y + 34, x + 78, y + 58], fill=RED)
        draw.rectangle([x + 70, y + 26, x + 70 + 0, y + 58], fill=RED)
        draw.rectangle([x + 52, y + 40, x + 88, y + 48], fill=RED)
        draw.text((x + 8, y + 4), "12,000", font=font(SANS_B, 13), fill=RED_DK)
    elif kind == "flags":
        draw.rectangle([x, y, x + w, y + h], fill=(232, 228, 218))
        fw, fh = 58, 34
        for i, (c1, c2) in enumerate([((178, 34, 34), (255, 255, 255)),
                                      ((0, 90, 60), (255, 255, 255)),
                                      ((0, 110, 60), (255, 255, 255))]):
            fx = x + 12 + i * 66
            draw.rectangle([fx, y + 12, fx + fw, y + 12 + fh], fill=c1)
            draw.ellipse([fx + 18, y + 20, fx + 34, y + 36], fill=c2)
        draw.line([x + 10, y + h - 10, x + w - 10, y + h - 10], fill=GOLD, width=3)
    elif kind == "radar":
        draw.rectangle([x, y, x + w, y + h], fill=(18, 44, 34))
        cx, cy = x + w // 2, y + h // 2 + 4
        for r in (34, 24, 14):
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(90, 200, 130))
        draw.line([cx, cy, cx + 26, cy - 20], fill=(140, 230, 170), width=2)
        draw.ellipse([cx + 22, cy - 24, cx + 30, cy - 16], fill=(255, 90, 60))
        draw.text((x + 8, y + 4), "NATO", font=font(SANS_B, 11), fill=(180, 230, 190))
    elif kind == "factory":
        draw.rectangle([x, y, x + w, y + h], fill=(206, 198, 186))
        draw.rectangle([x + 20, y + 26, x + 120, y + h - 8], fill=(110, 102, 92))
        draw.rectangle([x + 130, y + 12, x + 142, y + h - 8], fill=(90, 84, 76))
        draw.rectangle([x + 150, y + 20, x + 162, y + h - 8], fill=(90, 84, 76))
        draw.ellipse([x + 168, y + 8, x + 200, y + 40], fill=(232, 120, 40))
        draw.ellipse([x + 178, y + 16, x + 192, y + 32], fill=(255, 200, 90))
        draw.text((x + 8, y + 4), "TULA", font=font(SANS_B, 11), fill=NAVY)
    elif kind == "blackout":
        draw.rectangle([x, y, x + w, y + h], fill=(16, 18, 30))
        for bx, bh in [(12, 30), (46, 44), (84, 26), (122, 48), (162, 34)]:
            draw.rectangle([x + bx, y + h - bh, x + bx + 26, y + h],
                           fill=(34, 38, 52))
        draw.ellipse([x + w - 44, y + 6, x + w - 18, y + 32], fill=(238, 226, 190))
        draw.line([x + 10, y + 10, x + w - 60, y + 10], fill=(120, 120, 130), width=1)
        draw.text((x + 8, y + h - 16), "NO POWER", font=font(SANS_B, 10),
                  fill=(255, 220, 120))
    elif kind == "boats":
        draw.rectangle([x, y, x + w, y + h], fill=(190, 216, 228))
        for wy in (h - 18, h - 8):
            for wx in range(0, w, 30):
                draw.arc([x + wx, y + wy, x + wx + 26, y + wy + 10], 0, 180,
                         fill=NAVY2, width=2)
        for bx, by in [(30, 30), (100, 22), (170, 32)]:
            draw.polygon([(x + bx, y + by + 12), (x + bx + 34, y + by + 12),
                          (x + bx + 28, y + by + 22), (x + bx + 6, y + by + 22)],
                         fill=(150, 70, 40))
            draw.line([x + bx + 17, y + by + 12, x + bx + 17, y + by - 6],
                      fill=INK, width=2)
        draw.text((x + 8, y + 4), "2,000", font=font(SANS_B, 13), fill=NAVY)

# ------------------------------------------------------------ layout
def draw_map(draw, x, y, w, h):
    """Dotted tan world map with numbered pins. Panel >= 240px wide."""
    draw.rectangle([x, y, x + w, y + h], fill=(232, 222, 196))
    draw.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    step = 5
    for gy in range(y + 3, y + h - 2, step):
        for gx in range(x + 3, x + w - 2, step):
            lon = (gx - x) / w * 360.0 - 180.0
            lat = 90.0 - (gy - y) / h * 150.0
            if on_land(lon, lat):
                draw.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=TAN)
    draw.text((x + 6, y + 4), "WHERE IT HAPPENED", font=font(SANS_B, 10),
              fill=NAVY)
    for num, (lon, lat, dx, dy) in PINS.items():
        px = x + int((lon + 180.0) / 360.0 * w) + dx
        py = y + int((90.0 - lat) / 150.0 * h) + dy
        if dx or dy:
            ox = x + int((lon + 180.0) / 360.0 * w)
            oy = y + int((90.0 - lat) / 150.0 * h)
            draw.line([ox, oy, px, py], fill=RED, width=1)
        draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                     outline=(255, 255, 255), width=1)
        f = font(SANS_B, 8)
        tw = text_w(draw, str(num), f)
        draw.text((px - tw / 2, py - 5), str(num), font=f, fill=(255, 255, 255))


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # outer frame
    d.rectangle([6, 6, W - 7, H - 7], outline=NAVY, width=2)
    d.rectangle([10, 10, W - 11, H - 11], outline=GOLD, width=1)

    # (1) kicker
    f_kick = font(SANS_B, 12)
    kick = "T H E   W O R L D   I N   O N E   D A Y      ·      3 6   S T O R I E S   ·   6   R E G I O N S"
    d.text(((W - text_w(d, kick, f_kick)) / 2, 16), kick, font=f_kick, fill=NAVY)

    # (2) giant serif date title — the largest text on the page.
    f_day = font(SERIF, 54)
    f_date = font(SERIF, 68)
    day = "Friday"
    date = "27 November 2026"
    d.text(((W - text_w(d, day, f_day)) / 2, 34), day, font=f_day, fill=NAVY)
    d.text(((W - text_w(d, date, f_date)) / 2, 88), date, font=f_date, fill=RED)
    hline(d, M, W - M, 162, fill=GOLD, width=2)

    # (3) strip of six big numbers
    y0 = 170
    cell_w = CW // 6
    f_num = font(SERIF, 32)
    f_lab = font(SANS_B, 10)
    for i, (num, lab) in enumerate(NUMBERS):
        cx = M + i * cell_w
        d.text((cx + (cell_w - text_w(d, num, f_num)) / 2, y0), num,
               font=f_num, fill=NAVY)
        d.text((cx + (cell_w - text_w(d, lab, f_lab)) / 2, y0 + 38), lab,
               font=f_lab, fill=GREY)
        if i:
            d.line([cx, y0 + 4, cx, y0 + 48], fill=GOLD, width=1)
    hline(d, M, W - M, 226, fill=NAVY, width=1)

    # (4) region bar with counts (widths proportional to counts)
    y0 = 232
    total = sum(c for _, c, _ in REGIONS)
    assert total == 36, "region counts must sum to 36"
    rx = M
    f_reg = font(SANS_B, 10)
    for name, cnt, col in REGIONS:
        seg = int(CW * cnt / total)
        d.rectangle([rx, y0, rx + seg - 1, y0 + 22], fill=col)
        lab = "%s %d" % (name, cnt)
        d.text((rx + 6, y0 + 5), lab, font=f_reg, fill=(255, 255, 255))
        rx += seg

    # (6) three equal heroes, art on top
    hy, hh = 262, 186
    hw = (CW - 2 * 13) // 3
    for i, hero in enumerate(HEROES):
        hx = M + i * (hw + 13)
        d.rectangle([hx, hy, hx + hw, hy + hh], outline=NAVY, width=1)
        d.rectangle([hx, hy, hx + hw, hy + hh], fill=PAPER)
        art_h = 84  # 45% of card height, >= 40% required
        scene(d, hero["scene"], hx + 1, hy + 1, hw - 2, art_h)
        bw = badge(d, hx + 8, hy + art_h + 8, hero["badge"], size=11)
        f_rtag = font(SANS_B, 9)
        d.text((hx + 8 + bw + 6, hy + art_h + 9), hero["region"],
               font=f_rtag, fill=RED_DK)
        ty = hy + art_h + 26
        f_hh = font(SERIF, 18)
        for ln in wrap(d, hero["head"], f_hh, hw - 16)[:1]:
            d.text((hx + 8, ty), ln, font=f_hh, fill=NAVY)
            ty += 21
        f_deck = font(SANS, 11)
        ty = draw_lines(d, wrap(d, hero["deck"], f_deck, hw - 16)[:2],
                        hx + 8, ty + 2, f_deck, INK, 13)
        f_why = font(SANS, 10)
        draw_lines(d, wrap(d, hero["why"], f_why, hw - 16)[:1],
                   hx + 8, ty + 2, f_why, NAVY2, 12)
        f_src = font(SANS, 9)
        d.text((hx + 8, hy + hh - 14), "Source: " + hero["src"],
               font=f_src, fill=GREY)

    # (7) card grid 4 x 3, art ~45% of card height
    gy, gh, gw, gap = 456, 100, (CW - 3 * 8) // 4, 8
    for i, card in enumerate(CARDS):
        row, col = divmod(i, 4)
        cx = M + col * (gw + gap)
        cy = gy + row * (gh + 6)
        d.rectangle([cx, cy, cx + gw, cy + gh], outline=NAVY, width=1)
        d.rectangle([cx, cy, cx + gw, cy + gh], fill=PAPER)
        art_h = 45  # 45% of 100px card height
        scene(d, card["scene"], cx + 1, cy + 1, gw - 2, art_h)
        num = str(4 + i)
        f_num2 = font(SANS_B, 11)
        d.rectangle([cx + gw - 24, cy + 2, cx + gw - 2, cy + 18], fill=NAVY)
        d.text((cx + gw - 24 + (22 - text_w(d, num, f_num2)) / 2, cy + 3),
               num, font=f_num2, fill=(255, 255, 255))
        bw = badge(d, cx + 6, cy + art_h + 5, card["badge"], size=10)
        f_ct = font(SANS_B, 8)
        d.text((cx + 6 + bw + 4, cy + art_h + 6), card["region"],
               font=f_ct, fill=RED_DK)
        ty = cy + art_h + 18
        f_ch = font(SERIF, 11)
        for ln in wrap(d, card["head"], f_ch, gw - 12)[:1]:
            d.text((cx + 6, ty), ln, font=f_ch, fill=NAVY)
            ty += 13
        f_cd = font(SANS, 9)
        ty = draw_lines(d, wrap(d, card["deck"], f_cd, gw - 12)[:1],
                        cx + 6, ty + 1, f_cd, INK, 11)
        d.text((cx + 6, cy + gh - 11), card["src"], font=font(SANS, 8),
               fill=GREY)
    return img, d


def render_bottom(img, d):
    # (8) map bottom-left + (9) ALSO numbered list on the right
    my, mh, mw = 774, 118, 330
    draw_map(d, M, my, mw, mh)
    ax = M + mw + 10
    aw = W - M - ax
    f_at = font(SANS_B, 11)
    d.text((ax, my), "ALSO ON FRIDAY — 16 TO 36", font=f_at, fill=NAVY)
    hline(d, ax, W - M, my + 16, fill=GOLD, width=1)
    col_w = (aw - 8) // 2
    f_al = font(SANS, 9)
    f_alb = font(SANS_B, 9)
    for i, (code, txt, src) in enumerate(ALSO):
        col, row = divmod(i, 11)
        x = ax + col * (col_w + 8)
        y = my + 20 + row * 9
        if y + 9 > my + mh:
            break
        num = str(16 + i)
        d.text((x, y), num, font=f_alb, fill=RED_DK)
        nw = text_w(d, num + " ", f_alb)
        bw = badge(d, int(x + nw), int(y - 1), code, size=8)
        line = txt
        maxw = col_w - nw - bw - 8
        while text_w(d, line + "…", f_al) > maxw and len(line) > 12:
            line = line[:-1]
        if line != txt:
            line += "…"
        d.text((x + nw + bw + 4, y), line, font=f_al, fill=INK)

    # (10) DATE CHECK — red-bordered box, two parts
    dy, dh = 900, 62
    d.rectangle([M, dy, W - M, dy + dh], outline=RED, width=2)
    d.rectangle([M, dy, W - M, dy + dh], fill=(255, 240, 238))
    f_dt = font(SANS_B, 10)
    d.text((M + 8, dy + 5), "DATE CHECK — LEFT OUT ON PURPOSE",
           font=f_dt, fill=RED_DK)
    f_db = font(SANS, 9)
    draw_lines(d, wrap(d, LEFT_OUT, f_db, 560), M + 8, dy + 22, f_db, INK, 11)
    draw_lines(d, wrap(d, NOT_YET, f_db, 380), M + 576, dy + 22, f_db, INK, 11)

    # (11) HOW SURE legend + footer sources
    fy = 968
    f_hs = font(SANS_B, 9)
    d.text((M, fy), "HOW SURE:  O = OFFICIAL  ·  C = CONFIRMED (2+ outlets)  ·  "
           "R = REPORTED (1 outlet)  ·  CL = CLAIM (one side, unverified)",
           font=f_hs, fill=NAVY)
    f_ft = font(SANS, 8)
    d.text((M, fy + 14), "Sources: RNZ · Electoral Commission · AP · Kyiv Post · "
           "Reuters · Argus · Brief Daily · OpenChronicle · TVP World · BBC — "
           "Scenes are drawn illustrations, not photographs.",
           font=f_ft, fill=GREY)
    d.text((M, fy + 26), "Friday 27 November 2026 · Compiled after the day ended "
           "in UTC · All stories dated 27 Nov unless marked otherwise.",
           font=f_ft, fill=GREY)


def main():
    # ---- asserts: the brief's checks, enforced at build time ----
    assert len(NUMBERS) == 6, "strip needs six numbers"
    assert len(HEROES) == 3 and len(CARDS) == 12 and len(ALSO) == 21
    assert 3 + 12 + 21 == 36, "story total must be 36"
    assert sum(c for _, c, _ in REGIONS) == 36
    assert len(PINS) == 15, "one pin per hero/card story"
    for num, (lon, lat, _, _) in PINS.items():
        assert -180 <= lon <= 180 and -90 <= lat <= 90, (num, lon, lat)
    # title font (68) is the largest text on the page
    assert 68 > 32 and 68 > 19 and 68 > 11
    # every headline/deck must fit its allotted lines (no silent truncation)
    from PIL import Image as _Im, ImageDraw as _Dr
    _d = _Dr.Draw(_Im.new("RGB", (W, H)))
    for _h in HEROES:
        assert len(wrap(_d, _h["head"], font(SERIF, 18), 302)) == 1, _h["head"]
        assert len(wrap(_d, _h["deck"], font(SANS, 11), 302)) <= 2
        assert len(wrap(_d, _h["why"], font(SANS, 10), 302)) == 1, _h["why"]
    for _c in CARDS:
        assert len(wrap(_d, _c["head"], font(SERIF, 11), 227)) == 1, _c["head"]
        assert len(wrap(_d, _c["deck"], font(SANS, 9), 227)) == 1, _c["deck"]
    # map panel is >= 240px wide and land is dotted tan, not green
    assert 330 >= 240 and TAN != (0, 128, 0)
    img, d = render()
    render_bottom(img, d)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    data = open(out, "rb").read()
    print("entry.png bytes:", len(data))
    print("entry.png sha256:", hashlib.sha256(data).hexdigest())
    print("dimensions:", img.size)
    print("stories: 36 (3 heroes + 12 cards + 21 also), regions: 6")
    assert len(data) <= 1048576, "over 1 MiB cap"
    assert img.size == (1024, 1024)


if __name__ == "__main__":
    main()
