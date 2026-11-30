"""Front page for Sunday 29 November 2026.

Composites the thirteen generated scene panels in art/ into one 1024x1024
newspaper front page: masthead, stat strip, region pills, a UTC timeline,
the panel grid, a world map with numbered pins, the 27-item ALSO list, a
DATE CHECK box and a footer. Everything is drawn from the data tables in
this file; the only inputs are the panel images in art/.

Deterministic: no network, no clock, no randomness. The same inputs
always produce the same PNG bytes.
"""

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 8
CONTENT_W = PAGE - 2 * MARGIN

# ---- palette ------------------------------------------------------------
NAVY = (14, 28, 62)
NAVY_SOFT = (28, 44, 84)
GOLD = (201, 162, 39)
GOLD_LIGHT = (232, 196, 84)
PAPER = (247, 243, 234)
CARD = (255, 255, 255)
INK = (24, 24, 22)
GREY = (110, 106, 96)
FAINT = (201, 194, 178)
RED = (178, 34, 34)
RED_DARK = (140, 24, 24)
TAN = (238, 229, 206)
TAN_DARK = (226, 214, 182)
MAP_GREEN = (168, 178, 150)
MAP_LINE = (120, 132, 104)

# ---- fonts --------------------------------------------------------------
FONT_DIRS = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts",
)


def load_font(basename, size):
    """Find a TTF by name under the usual font directories."""
    for directory in FONT_DIRS:
        for root, _dirs, files in os.walk(directory):
            if basename in files:
                try:
                    return ImageFont.truetype(os.path.join(root, basename), size)
                except OSError:
                    continue
    return ImageFont.load_default(size)


def serif_bold(size):
    return load_font("DejaVuSerif-Bold.ttf", size)


def sans_bold(size):
    return load_font("DejaVuSans-Bold.ttf", size)


def sans(size):
    return load_font("DejaVuSans.ttf", size)


def sans_italic(size):
    return load_font("DejaVuSans-Oblique.ttf", size)


# ---- text helpers -------------------------------------------------------
def wrap_text(draw, text, font, max_width, limit=None):
    """Greedy word wrap. Returns at most `limit` lines, last one ellipsised."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            if draw.textlength(word, font=font) <= max_width:
                current = word
            else:
                # One very long word: hard-split it.
                current = ""
                while word:
                    cut = len(word)
                    while cut > 1 and draw.textlength(word[:cut], font=font) > max_width:
                        cut -= 1
                    lines.append(word[:cut])
                    word = word[cut:]
    if current:
        lines.append(current)
    if limit is not None and len(lines) > limit:
        lines = lines[:limit]
        last = lines[-1]
        while last and draw.textlength(last + " …", font=font) > max_width:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
        lines[-1] = (last + " …") if last else "…"
    return lines


def fit_text(draw, text, font, max_width):
    """Shorten text with an ellipsis until it fits on one line."""
    if draw.textlength(text, font=font) <= max_width:
        return text
    while text and draw.textlength(text + " …", font=font) > max_width:
        text = text.rsplit(" ", 1)[0] if " " in text else text[:-1]
    return text + " …" if text else "…"


# ---- data ---------------------------------------------------------------
STATS = [
    ("184", "PP+Vox seats of 350"),
    ("79.5%", "Spain turnout, since 1982"),
    ("140", "Russian drones overnight"),
    ("6,025", "Ebola dead, DR Congo"),
    ("3m", "rial per $1, record low"),
    ("5,800+", "US flights delayed Sun"),
]

REGIONS = [
    ("N AMER 7", (31, 58, 110)),
    ("LAT AM 5", (110, 62, 140)),
    ("W EUR 1", (28, 128, 110)),
    ("S EUR 5", (140, 34, 34)),
    ("E EUR 2", (110, 110, 40)),
    ("M EAST 11", (32, 96, 64)),
    ("AFRICA 2", (196, 110, 40)),
    ("S ASIA 2", (140, 96, 48)),
    ("E ASIA 1", (40, 130, 140)),
    ("SE ASIA 1", (90, 110, 140)),
    ("OCEANIA 2", (70, 84, 96)),
    ("TÜRKIYE 1", (130, 44, 60)),
]

TIMELINE = [
    ("00:00", "Dhaka clashes"),
    ("04:17", "Okinawa M5.0"),
    ("13:30", "Kohlu miners"),
    ("15:47", "Cygnus lifts off"),
    ("19:00", "Spain polls close"),
    ("22:30", "Sánchez concedes"),
]

# Each panel: region, field, source, status, top chip, bottom chip,
# headline, body, why-it-matters line, optional grey note, optional seats.
PANELS = [
    {
        "region": "S EUROPE", "field": "ELECTIONS", "source": "AP / XINHUA",
        "status": "CONFIRMED", "chip": "PP 132 · VOX 52", "chip_below": None,
        "headline": "SPAIN VOTES RIGHT: PP WINS, PP+VOX TAKE MAJORITY",
        "body": "Sánchez concedes after 8 years as PM; Feijóo to lead a "
                "government with Vox — the first far-right party in power "
                "since Franco.",
        "why": "Turnout 79.5%, the highest since 1982.",
        "note": None,
        "seats": [("PP", 132, (178, 34, 34)), ("PSOE", 116, (36, 113, 163)),
                  ("VOX", 52, (30, 132, 73)), ("OTH", 50, (127, 140, 141))],
    },
    {
        "region": "TÜRKIYE", "field": "CLIMATE", "source": "GUARDIAN",
        "status": "CONFIRMED", "chip": "NO DEAL", "chip_below": None,
        "headline": "COP31 COLLAPSES: NO DEAL, NO FOSSIL-FUEL WORD",
        "body": "Summit ends two days late with no cover decision — the "
                "first COP to fail to adopt a final pact since "
                "Copenhagen 2009.",
        "why": "Fossil-fuel language stripped out by producers.",
        "note": "Antalya · closing plenary",
        "seats": None,
    },
    {
        "region": "E EUROPE", "field": "WAR", "source": "UKR AIR FORCE",
        "status": "CONFIRMED", "chip": "140 DRONES", "chip_below": None,
        "headline": "140 RUSSIAN DRONES HIT UKRAINE OVERNIGHT",
        "body": "Defences down 101; Kyiv, Zaporizhzhia, Odesa and Kharkiv "
                "hit. A woman killed in Zaporizhzhia, one in Odesa, "
                "11 hurt in Kharkiv.",
        "why": "November among the war's deadliest months.",
        "note": "Overnight · air force tally",
        "seats": None,
    },
    {
        "region": "M EAST", "field": "DEFENCE", "source": "AP",
        "status": "CONFIRMED", "chip": None, "chip_below": "MECCA PACT",
        "headline": "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
        "body": "First deployment under the Mecca defence pact, to shield "
                "the kingdom from Houthi attacks.",
        "why": None, "note": None, "seats": None,
    },
    {
        "region": "M EAST", "field": "DIPLOMACY", "source": "FANA / AP",
        "status": "CLAIM", "chip": None, "chip_below": "3 DOWNED",
        "headline": "HOUTHIS OFFER CEASEFIRE AS SAUDIS DOWN 3 MISSILES",
        "body": "Coalition downs three Houthi missiles aimed at Riyadh "
                "and the east; al-Mashat offers a halt.",
        "why": None, "note": None, "seats": None,
    },
    {
        "region": "M EAST", "field": "WAR", "source": "CENTCOM",
        "status": "CLAIM", "chip": None, "chip_below": "SEA DRONE",
        "headline": "US DESTROYS IRANIAN SEA DRONE IN HORMUZ",
        "body": "US aircraft hits an unmanned surface vessel before it "
                "can lay mines, CENTCOM says. Iran silent.",
        "why": None, "note": None, "seats": None,
    },
    {
        "region": "M EAST", "field": "ECONOMY", "source": "REUTERS",
        "status": "CONFIRMED", "chip": None, "chip_below": "3,000,000/$",
        "headline": "RIAL CROSSES 3 MILLION TO THE DOLLAR",
        "body": "Record low on the free market. October inflation 88.7% "
                "y/y; the official rate stays near 1.96m.",
        "why": None, "note": None, "seats": None,
    },
    {
        "region": "AFRICA", "field": "HEALTH", "source": "XINHUA",
        "status": "CONFIRMED", "chip": None, "chip_below": "6,025 DEAD",
        "headline": "EBOLA TOLL PASSES 6,000 IN DR CONGO",
        "body": "12,254 cases across eight provinces, 49.2% case "
                "fatality — the country's worst outbreak on record.",
        "why": None, "note": None, "seats": None,
    },
    {
        "region": "M EAST", "field": "POLITICS", "source": "AP",
        "status": "CONFIRMED", "chip": None, "chip_below": "NO DEAL",
        "headline": "NETANYAHU–EISENKOT UNITY TALKS FAIL",
        "body": "Two hours in Tel Aviv end with no agreement, no further "
                "meetings planned. Eisenkot has until 6 Dec.",
        "why": None, "note": None, "seats": None,
    },
    {
        "region": "S EUROPE", "field": "PROTESTS", "source": "REUTERS",
        "status": "CONFIRMED", "chip": None, "chip_below": "DAY 2",
        "headline": "TIRANA PROTESTS TURN VIOLENT AGAIN",
        "body": "Students demand Rama resign; tear gas and water cannon "
                "meet stones and firecrackers.",
        "why": None, "note": None, "seats": None,
    },
    {
        "region": "M EAST", "field": "MOTORSPORT", "source": "F1",
        "status": "CONFIRMED", "chip": None, "chip_below": "31.5s",
        "headline": "ANTONELLI WINS QATAR GRAND PRIX",
        "body": "Mercedes rookie beats Russell by 31.5s; Piastri 3rd, "
                "Verstappen 4th — enough for 2nd overall.",
        "why": None, "note": None, "seats": None,
    },
    {
        "region": "S ASIA", "field": "CONFLICT", "source": "REUTERS",
        "status": "CONFIRMED", "chip": None, "chip_below": "11 DEAD",
        "headline": "GUNMEN KILL 11 COAL MINERS IN BALOCHISTAN",
        "body": "Ambush in Kohlu; miners taken to nearby mountains and "
                "killed. Seven of the dead were Afghan nationals.",
        "why": None, "note": None, "seats": None,
    },
    {
        "region": "N AMERICA", "field": "SPACE", "source": "NASA",
        "status": "CONFIRMED", "chip": None, "chip_below": "15:47 UTC",
        "headline": "CYGNUS XL BLASTS OFF FOR THE ISS",
        "body": "Falcon 9 carries the S.S. Jim Lovell with 11,000 lb of "
                "science and supplies; capture planned 1 Dec.",
        "why": None, "note": None, "seats": None,
    },
]

ALSO = [
    "Italy beat Spain 2–1 to win a fourth straight Davis Cup (Reuters)",
    "Arsenal 2–2 Man City; Liverpool held 1–1 in the derby (AFP)",
    "England beat Australia by 7 runs, clinch T20 series (ESPNcricinfo)",
    "Algeria announces local-election results; FLN leads, turnout ~35% (APS)",
    "Bangladesh: 2 killed as clashes open a 48-hour lockdown (Dhaka Tribune)",
    "Okinawa M5.0 quake, 38 km deep; no tsunami, no damage (USGS)",
    "LA aftershocks pass 100 after Saturday's M5.0; M3.6 felt Sunday (AP)",
    "Thanksgiving travel: 5,800+ US flights delayed, 639 cancelled (FlightAware)",
    "Hunger Games prequel tops box office, $83.5m in 5 days (Exhibitor Rel.)",
    "WLFI slides to a record low near $0.015, down ~50% in a day (Finnhub)",
    "Ecuador votes in local elections amid El Niño floods (Rio Times)",
    "El Niño floods batter Peru and Ecuador; 34 dead in Ecuador since Aug (Guardian)",
    "Jordan court upholds death sentences over Karak church attack (Reuters)",
    "Iran army chief: Hormuz stays closed until Tehran's conditions met (ISNA) · CLAIM",
    "SpaceX denies Iran used Starlink vs US forces (Reuters) · CLAIM",
    "South Korea's Innospace SEBIT rocket succeeds on 2nd test flight (Innospace)",
    "Como thrash Juventus 3–0; Leverkusen end Dortmund's run (LiveScore)",
    "NFL: Patriots rout Chargers 35–10; Texans beat Ravens in OT (SI)",
    "Queensland crash kills four teenagers at a substation (Qld Police)",
    "Guatemala's Cabal party names its 2027 presidential ticket (Rio Times)",
    "Brazil's top court to vote 4 Dec on shortening coup sentences (Rio Times)",
    "Ukraine offers Black Sea ceasefire to protect grain exports (Reuters)",
    "Iran leaves Doha talks as draft US deal circulates (Reuters)",
    "Israel authorises pilot Gaza stabilisation force to disarm Hamas (press reports)",
    "Myanmar weekend air strikes kill at least 50; tolls unverified (Reuters)",
    "Gaza: two Palestinians killed in Israeli attacks on Sunday (Anadolu)",
    "Trump and Israel's Sa'ar welcome Spain's rightward turn (AP)",
]

DATE_CHECK_ITEMS = [
    "Taiwan elections — Sat 28 Nov", "Victoria election — Sat 28 Nov",
    "LA M5.0 quake — Sat 28 Nov", "Kamchatka quake — Sat 28 Nov",
    "Black Friday sales — Fri 27 Nov", "Macy's parade do-over — Sat 28 Nov",
    "Libertadores final — Sat 28 Nov", "MSF Gaza deaths — Fri 27 Nov",
    "Niger Sanam attack — Thu 26 Nov", "Duterte trial opens Mon 30 Nov",
]

# Simplified continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-155, 71), (-140, 70), (-130, 71), (-125, 72), (-115, 73),
     (-105, 73), (-95, 80), (-85, 80), (-82, 74), (-78, 69), (-76, 62),
     (-70, 60), (-65, 60), (-60, 58), (-55, 52), (-60, 47), (-65, 44),
     (-70, 42), (-74, 39), (-76, 35), (-80, 32), (-81, 26), (-84, 30),
     (-89, 29), (-94, 29), (-97, 26), (-97, 20), (-94, 17), (-90, 15),
     (-87, 13), (-83, 9), (-80, 8), (-83, 12), (-88, 14), (-92, 15),
     (-97, 16), (-102, 18), (-106, 22), (-110, 24), (-114, 28), (-117, 32),
     (-122, 37), (-124, 42), (-124, 48), (-128, 52), (-132, 56), (-140, 60),
     (-150, 61), (-158, 58), (-163, 60), (-168, 66)],
    # Greenland
    [(-58, 64), (-52, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70),
     (-22, 74), (-25, 78), (-35, 80), (-50, 80), (-58, 76), (-60, 70),
     (-58, 64)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-79, -9), (-76, -13),
     (-71, -18), (-70, -23), (-70, -28), (-72, -33), (-73, -38), (-73, -44),
     (-74, -49), (-72, -53), (-68, -55), (-66, -52), (-68, -48), (-65, -44),
     (-63, -41), (-59, -37), (-55, -35), (-51, -31), (-48, -27), (-43, -23),
     (-40, -21), (-37, -13), (-35, -8), (-35, -6), (-38, -4), (-42, -2),
     (-46, 0), (-50, 0), (-53, 4), (-56, 6), (-59, 8), (-62, 10),
     (-66, 11), (-70, 12), (-73, 11), (-76, 9), (-79, 9)],
    # Africa
    [(-17, 15), (-17, 21), (-15, 27), (-11, 30), (-6, 35), (-1, 35),
     (3, 37), (9, 37), (11, 34), (15, 32), (19, 32), (23, 33), (27, 31),
     (30, 31), (32, 31), (34, 28), (35, 24), (36, 21), (37, 18), (38, 16),
     (40, 15), (43, 12), (46, 11), (51, 11), (51, 7), (48, 3), (44, -1),
     (41, -4), (40, -9), (39, -13), (37, -17), (35, -20), (34, -24),
     (32, -27), (29, -31), (26, -34), (21, -35), (18, -33), (16, -29),
     (14, -24), (13, -18), (12, -13), (12, -8), (9, -3), (9, 1), (8, 4),
     (5, 5), (1, 6), (-3, 5), (-7, 4), (-11, 7), (-14, 9), (-17, 12),
     (-17, 15)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
     (43, -22), (43, -18), (44, -16)],
    # Eurasia
    [(-10, 36), (-9, 43), (-3, 48), (2, 50), (6, 54), (9, 58), (14, 57),
     (19, 56), (22, 58), (26, 60), (30, 63), (35, 67), (42, 68), (50, 69),
     (60, 69), (70, 72), (80, 73), (90, 75), (100, 76), (110, 75),
     (120, 73), (130, 72), (140, 72), (150, 71), (160, 70), (170, 67),
     (178, 65), (170, 61), (162, 58), (156, 52), (150, 58), (142, 55),
     (140, 48), (135, 43), (130, 40), (126, 38), (122, 36), (120, 31),
     (115, 26), (110, 21), (107, 17), (104, 9), (100, 8), (97, 12),
     (94, 17), (91, 22), (87, 22), (83, 18), (80, 13), (77, 8), (74, 13),
     (71, 20), (67, 24), (62, 25), (57, 26), (52, 28), (48, 30), (43, 30),
     (38, 32), (36, 36), (31, 36), (27, 37), (23, 37), (19, 40), (15, 42),
     (11, 44), (7, 44), (3, 43), (-1, 44), (-5, 44), (-9, 43), (-10, 38),
     (-10, 36)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-1, 51),
     (-3, 50), (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 37),
     (141, 39), (141, 41), (140, 44), (142, 44), (143, 42), (141, 39),
     (139, 37), (137, 35), (134, 33), (131, 32), (130, 31)],
    # Australia
    [(114, -22), (114, -30), (115, -33), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (140, -17), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14),
     (122, -17), (118, -20), (114, -22)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (147, -9),
     (143, -8), (139, -8), (135, -6), (132, -4), (131, -1)],
    # Sumatra
    [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (104, -5), (101, -1),
     (98, 2), (95, 5)],
    # Borneo
    [(109, 1), (112, 2), (116, 4), (118, 0), (117, -3), (113, -4),
     (110, -2), (109, 1)],
]

# Pins: (panel number, lon, lat, extra pixel offset x, y) — offsets keep
# the crowded Gulf cluster readable.
PINS = [
    (1, -4, 40, 0, 0),
    (2, 31, 37, 0, -3),
    (3, 31, 50, 0, -3),
    (4, 47, 25, 0, -3),
    (5, 44, 15, 0, 3),
    (6, 57, 27, 7, -4),
    (7, 51, 36, 0, -4),
    (8, 24, -3, 0, 0),
    (9, 35, 32, 0, 5),
    (10, 20, 41, -3, -2),
    (11, 51, 25, 6, 4),
    (12, 69, 30, 8, 2),
    (13, -81, 28, 0, 0),
]

FOOTER_TEXT = (
    "SUNDAY 29 NOVEMBER 2026  ·  All 40 stories happened or were first "
    "reported on 29 Nov 2026  ·  Sources: Reuters, AP, AFP, BBC, "
    "Al Jazeera, Guardian, Xinhua, El País, NASA, USGS, APS, F1"
)


# ---- image helpers ------------------------------------------------------
def cover_crop(image, target_w, target_h, focus_y=0.5):
    """Centre-crop (vertically biased by focus_y) then resize to target."""
    src_w, src_h = image.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h
    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        box = (left, 0, left + new_w, src_h)
    else:
        new_h = int(src_w / target_ratio)
        top = int((src_h - new_h) * focus_y)
        top = max(0, min(src_h - new_h, top))
        box = (0, top, src_w, top + new_h)
    return image.crop(box).resize((target_w, target_h), Image.LANCZOS)


def panel_art(art_dir, number):
    """Load one panel's generated scene, matched by its file prefix."""
    prefix = "media-generation-panel-%02d-" % number
    matches = sorted(p for p in Path(art_dir).glob(prefix + "*.webp"))
    if not matches:
        raise FileNotFoundError("no art for panel %d in %s" % (number, art_dir))
    return Image.open(matches[0]).convert("RGB")


def chip(draw, x, y, text, font, fill, text_fill=(255, 255, 255)):
    """A small filled label; returns its width."""
    pad_x, pad_y = 6, 3
    w = int(draw.textlength(text, font=font)) + 2 * pad_x
    h = font.size + 2 * pad_y
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    draw.text((x + pad_x, y + pad_y), text, font=font, fill=text_fill)
    return w


# ---- sections -----------------------------------------------------------
def draw_header(draw):
    draw.rectangle([0, 0, PAGE, 82], fill=NAVY)
    title = serif_bold(40)
    draw.text((14, 8), "THE WORLD IN ONE DAY", font=title, fill=(255, 255, 255))
    draw.text((14, 54), "SUNDAY 29 NOVEMBER 2026", font=sans_bold(20),
              fill=GOLD_LIGHT)
    right = sans_bold(13)
    draw.text((1010, 10), "40 STORIES · 12 REGIONS · 22 FIELDS",
              font=right, fill=(255, 255, 255), anchor="ra")
    draw.text((1010, 30), "EVERY ONE FROM THIS SUNDAY", font=right,
              fill=GOLD_LIGHT, anchor="ra")
    draw.text((1010, 50), "THE 29 NOVEMBER FRONT PAGE", font=right,
              fill=(255, 255, 255), anchor="ra")
    draw.rectangle([0, 82, PAGE, 84], fill=GOLD)


def draw_subhead(draw):
    draw.text((MARGIN, 88), "Spain votes right · COP31 collapses with no deal · "
              "140 drones over Ukraine", font=sans_bold(13), fill=RED)


def draw_stats(draw):
    col_w = CONTENT_W / len(STATS)
    for i, (value, label) in enumerate(STATS):
        cx = MARGIN + i * col_w
        draw.text((cx + 4, 104), value, font=sans_bold(21), fill=RED)
        draw.text((cx + 4, 129), label, font=sans(9), fill=GREY)
        if i:
            draw.line([cx, 106, cx, 136], fill=FAINT, width=1)


def draw_region_pills(draw):
    font = sans_bold(10)
    x = MARGIN
    y = 141
    for label, colour in REGIONS:
        w = int(draw.textlength(label, font=font)) + 14
        draw.rounded_rectangle([x, y, x + w, y + 17], radius=8, fill=colour)
        draw.text((x + 7, y + 3), label, font=font, fill=(255, 255, 255))
        x += w + 5


def draw_timeline(draw):
    draw.rectangle([0, 162, PAGE, 180], fill=TAN)
    # Shrink the type until the whole strip fits with room to spare.
    for size in (11, 10, 9):
        label_font = sans_bold(size)
        time_font = sans_bold(size)
        text_font = sans(size)
        parts = [("SUNDAY IN UTC", label_font, NAVY)]
        for index, (when, what) in enumerate(TIMELINE):
            parts.append(("  " + when + " ", time_font, NAVY))
            tail = "  ·" if index < len(TIMELINE) - 1 else ""
            parts.append((what + tail, text_font, INK))
        total = sum(draw.textlength(t, font=f) for t, f, _ in parts)
        if total <= CONTENT_W - 4:
            break
    x = MARGIN
    for text, font, colour in parts:
        draw.text((x, 166), text, font=font, fill=colour)
        x += draw.textlength(text, font=font)
    draw.rectangle([0, 180, PAGE, 181], fill=TAN_DARK)


def draw_panel(draw, page, panel, number, x, y, w, h, big):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=FAINT, width=1)
    img_h = 96 if big else 78
    art = panel_art(ART_DIR, number)
    focus = 0.58 if number == 1 else 0.5
    page.paste(cover_crop(art, w - 2, img_h, focus), (x + 1, y + 1))
    # Number badge, top left of the picture.
    badge_r = 11 if big else 10
    bx, by = x + 4 + badge_r, y + 4 + badge_r
    draw.ellipse([bx - badge_r, by - badge_r, bx + badge_r, by + badge_r],
                 fill=RED, outline=(255, 255, 255), width=1)
    badge_font = sans_bold(13 if big else 12)
    draw.text((bx, by), str(number), font=badge_font, fill=(255, 255, 255),
              anchor="mm")
    # Top-right chip: a fact for the three big panels, the status otherwise.
    chip_font = sans_bold(9 if big else 8)
    if panel["chip"]:
        label = panel["chip"]
        fill = NAVY
    else:
        label = panel["status"]
        fill = RED if panel["status"] == "CLAIM" else NAVY
    cw = int(draw.textlength(label, font=chip_font)) + 12
    ch = chip_font.size + 6
    cx = x + w - cw - 4
    cy = y + 4
    draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=3, fill=fill)
    draw.text((cx + 6, cy + 3), label, font=chip_font, fill=(255, 255, 255))
    # Bottom chip on the picture, when the panel has one.
    if panel["chip_below"]:
        bfont = sans_bold(9 if big else 8)
        bw = int(draw.textlength(panel["chip_below"], font=bfont)) + 12
        bh = bfont.size + 6
        bx2 = x + 5
        by2 = y + img_h - bh - 4
        draw.rounded_rectangle([bx2, by2, bx2 + bw, by2 + bh], radius=3,
                               fill=NAVY)
        draw.text((bx2 + 6, by2 + 3), panel["chip_below"], font=bfont,
                  fill=(255, 255, 255))
    # Text block under the picture.
    tx = x + 6
    tw = w - 12
    ty = y + img_h + 6
    kicker_size = 10 if big else 8
    if big:
        kicker = "%d · %s · %s · %s · %s" % (
            number, panel["region"], panel["field"], panel["source"],
            panel["status"])
    else:
        kicker = "%d · %s · %s · %s" % (
            number, panel["region"], panel["field"], panel["source"])
    kicker = fit_text(draw, kicker, sans_bold(kicker_size), tw)
    draw.text((tx, ty), kicker, font=sans_bold(kicker_size), fill=RED)
    ty += kicker_size + 4
    head_size = 15 if big else 12
    head_lines = wrap_text(draw, panel["headline"], sans_bold(head_size), tw,
                           limit=2 if big else 3)
    for line in head_lines:
        draw.text((tx, ty), line, font=sans_bold(head_size), fill=INK)
        ty += head_size + 2
    ty += 1
    body_size = 11 if big else 10
    body_lines = wrap_text(draw, panel["body"], sans(body_size), tw,
                           limit=3 if big else 3)
    for line in body_lines:
        draw.text((tx, ty), line, font=sans(body_size), fill=(52, 52, 48))
        ty += body_size + 3
    if panel["why"]:
        why_size = 10 if big else 9
        why_font = sans(why_size)
        lead = "WHY IT MATTERS  "
        lead_font = sans_bold(why_size)
        lead_w = draw.textlength(lead, font=lead_font)
        why_lines = wrap_text(draw, panel["why"], why_font, tw - lead_w,
                              limit=2)
        if why_lines:
            draw.text((tx, ty), lead, font=lead_font, fill=RED_DARK)
            draw.text((tx + lead_w, ty), why_lines[0], font=why_font,
                      fill=(52, 52, 48))
            ty += why_size + 2
            for line in why_lines[1:]:
                draw.text((tx, ty), line, font=why_font, fill=(52, 52, 48))
                ty += why_size + 2
    if panel["note"]:
        draw.text((tx, ty), panel["note"], font=sans_italic(9), fill=GREY)
        ty += 12
    if panel["seats"]:
        total = sum(seats for _name, seats, _colour in panel["seats"])
        bar_y = ty + 2
        bar_h = 8
        bx = tx
        for _name, seats, colour in panel["seats"]:
            seg_w = tw * seats / total
            draw.rectangle([bx, bar_y, bx + seg_w, bar_y + bar_h], fill=colour)
            bx += seg_w
        label = "  ·  ".join("%s %d" % (name, seats)
                             for name, seats, _c in panel["seats"])
        draw.text((tx, bar_y + bar_h + 1), label, font=sans_bold(9),
                  fill=(52, 52, 48))


def draw_panels(draw, page):
    gap = 6
    # Top row: three large panels.
    row_y, row_h = 184, 226
    big_w = (CONTENT_W - 2 * gap) // 3
    for i in range(3):
        x = MARGIN + i * (big_w + gap)
        draw_panel(draw, page, PANELS[i], i + 1, x, row_y, big_w, row_h,
                   big=True)
    # Two rows of five smaller panels.
    small_w = (CONTENT_W - 4 * gap) // 5
    for row, row_y, row_h in ((0, 416, 188), (1, 610, 184)):
        for i in range(5):
            number = 4 + row * 5 + i
            x = MARGIN + i * (small_w + gap)
            draw_panel(draw, page, PANELS[number - 1], number, x, row_y,
                       small_w, row_h, big=False)


def draw_map(draw):
    x0, y0, x1, y1 = MARGIN, 800, 308, 946
    draw.rectangle([x0, y0, x1, y1], fill=CARD, outline=FAINT, width=1)
    draw.text((x0 + 6, y0 + 5), "WHERE IT HAPPENED — pins = pictures 1–13",
              font=sans_bold(11), fill=NAVY)
    mx0, my0, mx1, my1 = x0 + 6, y0 + 24, x1 - 6, y1 - 6

    def project(lon, lat):
        px = mx0 + (lon + 180.0) / 360.0 * (mx1 - mx0)
        py = my0 + (78.0 - lat) / 136.0 * (my1 - my0)
        return px, py

    for polygon in CONTINENTS:
        draw.polygon([project(lon, lat) for lon, lat in polygon],
                     fill=MAP_GREEN, outline=MAP_LINE)
    pin_font = sans_bold(8)
    for number, lon, lat, dx, dy in PINS:
        px, py = project(lon, lat)
        px += dx
        py += dy
        r = 5
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                     outline=(255, 255, 255), width=1)
        draw.text((px, py), str(number), font=pin_font,
                  fill=(255, 255, 255), anchor="mm")


def draw_also(draw):
    x0, y0 = 316, 800
    draw.text((x0, y0 + 5), "ALSO ON SUNDAY 29 NOVEMBER — 27 MORE DATED STORIES",
              font=sans_bold(11), fill=NAVY)
    draw.line([x0, y0 + 22, PAGE - MARGIN, y0 + 22], fill=FAINT, width=1)
    col_w = 344
    font = sans(8)
    num_font = sans_bold(8)
    left = ALSO[:14]
    right = ALSO[14:]
    for col, items in ((0, left), (1, right)):
        cx = x0 + col * (col_w + 8)
        cy = y0 + 28
        for i, item in enumerate(items):
            number = 14 + col * 14 + i
            num_text = "%d. " % number
            draw.text((cx, cy), num_text, font=num_font, fill=RED)
            text_x = cx + draw.textlength(num_text, font=num_font)
            fitted = fit_text(draw, item, font, cx + col_w - text_x)
            draw.text((text_x, cy), fitted, font=font, fill=(52, 52, 48))
            cy += 9


def draw_date_check(draw):
    x0, y0, x1, y1 = MARGIN, 949, PAGE - MARGIN, 986
    draw.rectangle([x0, y0, x1, y1], fill=TAN, outline=NAVY, width=1)
    draw.text((x0 + 6, y0 + 4),
              "DATE CHECK — big stories LEFT OUT because they broke on other days:",
              font=sans_bold(10), fill=NAVY)
    line = "  ·  ".join(DATE_CHECK_ITEMS)
    font = sans(9)
    # Wrap on item boundaries so no item is split across lines.
    lines = []
    current = ""
    for item in DATE_CHECK_ITEMS:
        trial = item if not current else current + "  ·  " + item
        if draw.textlength(trial, font=font) <= x1 - x0 - 12:
            current = trial
        else:
            lines.append(current)
            current = item
    if current:
        lines.append(current)
    ty = y0 + 18
    for text in lines:
        draw.text((x0 + 6, ty), text, font=font, fill=INK)
        ty += 10


def draw_how_sure(draw):
    draw.text((MARGIN, 989),
              "HOW SURE:  CONFIRMED — 2+ outlets   ·   OFFICIAL — an authority's "
              "own word   ·   REPORTED — one credible outlet   ·   CLAIM — one "
              "side's account, attributed",
              font=sans_bold(9), fill=NAVY)


def draw_footer(draw):
    draw.rectangle([0, 1000, PAGE, PAGE], fill=NAVY)
    draw.text((PAGE // 2, 1009), FOOTER_TEXT, font=sans(10),
              fill=(255, 255, 255), anchor="ma")


# ---- build ----------------------------------------------------------------
ART_DIR = Path(__file__).resolve().parent / "art"


def build_page():
    page = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(page)
    draw_header(draw)
    draw_subhead(draw)
    draw_stats(draw)
    draw_region_pills(draw)
    draw_timeline(draw)
    draw_panels(draw, page)
    draw_map(draw)
    draw_also(draw)
    draw_date_check(draw)
    draw_how_sure(draw)
    draw_footer(draw)
    return page


def render(output_path):
    """Render the front page and write it as a PNG."""
    page = build_page()
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    page.save(output_path, format="PNG", optimize=True)
    return output_path
