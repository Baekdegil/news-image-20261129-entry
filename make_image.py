#!/usr/bin/env python3
"""Sunday 29 November 2026 front page, version 2.

Builds one 1024x1024 newspaper poster from the saved scene art in
art/ and the story tables below it in this file, then writes it to
entry.png beside this program. The program runs with no network, no
clock and no randomness: the same art files always give the same PNG.

Layout, top to bottom: navy masthead with the date; a red strapline;
a strip of six big numbers; a UTC timeline; the Spain lead story
beside a world map with numbered pins; twelve more illustrated
panels in three rows of four; a three-column ALSO list of 35 more
dated stories; a DATE CHECK box; and a footer.

48 stories, 13 regions, 30 fields, 13 drawn scenes. Every story
happened on, or was first reported on, Sunday 29 November 2026.
"""

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ART = HERE / "art"
OUT = HERE / "entry.png"

PAGE = 1024
EDGE = 8
WIDE = PAGE - 2 * EDGE

# ---- palette: ink on paper, navy masthead, red accents ------------------
NAVY = (13, 27, 60)
NAVY2 = (26, 42, 82)
GOLD = (206, 164, 44)
PAPER = (246, 242, 233)
CARD = (255, 255, 255)
INK = (22, 22, 20)
MID = (104, 100, 90)
PALE = (214, 207, 190)
LINE = (180, 172, 154)
RED = (176, 32, 32)
GREEN = (31, 122, 63)
AMBER = (176, 118, 14)
TAN = (238, 229, 206)
SEA = (198, 214, 222)
LAND = (196, 198, 166)
LAND_LINE = (140, 148, 118)
BLUE = (31, 78, 121)
VOX_GREEN = (46, 125, 50)
PSOE_RED = (192, 57, 43)
GREY_SEG = (150, 146, 136)

# ---- fonts --------------------------------------------------------------
# Look for DejaVu first, then Liberation, then anything under /usr/share.
FONT_ROOTS = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts",
)
_cache = {}


def _find(name):
    for root in FONT_ROOTS:
        for base, _dirs, files in os.walk(root):
            if name in files:
                return os.path.join(base, name)
    return None


def font(name, size):
    key = (name, size)
    if key not in _cache:
        path = _find(name)
        if path:
            _cache[key] = ImageFont.truetype(path, size)
        else:
            _cache[key] = ImageFont.load_default(size)
    return _cache[key]


def serif(size):
    return font("DejaVuSerif-Bold.ttf", size)


def bold(size):
    return font("DejaVuSans-Bold.ttf", size)


def plain(size):
    return font("DejaVuSans.ttf", size)


def italic(size):
    return font("DejaVuSans-Oblique.ttf", size)


# ---- small drawing helpers ----------------------------------------------
def wrap(draw, text, fnt, width, limit=None):
    """Greedy word wrap; at most `limit` lines, last one ellipsised."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if draw.textlength(word, font=fnt) <= width:
                cur = word
            else:
                cut = len(word)
                while cut > 1 and draw.textlength(word[:cut], font=fnt) > width:
                    cut -= 1
                lines.append(word[:cut])
                cur = word[cut:]
        if limit and len(lines) == limit:
            return lines
    if cur:
        lines.append(cur)
    if limit and len(lines) > limit:
        lines = lines[:limit]
        while lines and draw.textlength(lines[-1] + " …", font=fnt) > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + " …"
    return lines


def squeeze(draw, text, fnt, width):
    """Shorten text with an ellipsis until it fits on one line."""
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + " …", font=fnt) > width:
        text = text[:-1]
    return text + " …"


def fill_crop(picture, box_w, box_h):
    """Centre-crop a picture to fill a box of the given size."""
    iw, ih = picture.size
    scale = max(box_w / iw, box_h / ih)
    nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
    resized = picture.resize((nw, nh), Image.LANCZOS)
    left = (nw - box_w) // 2
    top = (nh - box_h) // 2
    return resized.crop((left, top, left + box_w, top + box_h))


def art_image(name):
    path = ART / name
    with Image.open(path) as im:
        return im.convert("RGB")


def badge(draw, cx, cy, number, r=8):
    """Red numbered circle used on art and on the map."""
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED,
                 outline=(255, 255, 255), width=1)
    fnt = bold(9 if r <= 8 else 10)
    tw = draw.textlength(str(number), font=fnt)
    draw.text((cx - tw / 2, cy - r + 2), str(number), font=fnt,
              fill=(255, 255, 255))


STATUS_FILL = {"CONFIRMED": GREEN, "CLAIM": RED, "REPORTED": AMBER,
               "OFFICIAL": NAVY2}


def status_chip(draw, x, y, label):
    """Small status tag at the top-right corner of a picture."""
    fnt = bold(8)
    pad = 4
    tw = int(draw.textlength(label, font=fnt))
    w = tw + 2 * pad
    h = 13
    draw.rounded_rectangle((x - w, y, x, y + h), radius=2,
                           fill=STATUS_FILL[label])
    draw.text((x - w + pad, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w

# ---- the day's stories ---------------------------------------------------
# Panels 2-13. Each one: picture file, place, beat, status, headline,
# summary, source line. Panel 1 (Spain) is drawn separately as the lead.

PANELS = [
    dict(art="media-generation-v2-tanker-mines-0-38a2bc97-6d3c-4fc0-83e5-bcc261561238.webp",
         place="STRAIT OF HORMUZ", beat="SHIPPING", status="CLAIM",
         head="Iran says 3 tankers hit mines in Hormuz",
         body="IRGC: a supertanker and two more struck mines on Sunday; no vessel named. US says the lanes are clear after it destroyed an Iranian sea drone.",
         src="Sun 29 Nov · IRNA · Al Jazeera · CENTCOM"),
    dict(art="media-generation-v2-kyiv-ceasefire-0-5076a0f4-e55f-4cc9-9193-ddedf013a27e.webp",
         place="KYIV", beat="WAR", status="REPORTED",
         head="Zelensky offers ceasefire on the front line",
         body="“A very big compromise,” he tells Al Jazeera: stop where we stand and talk. Moscow had not replied by Sunday night.",
         src="Sun 29 Nov · Al Jazeera · Kyiv Post"),
    dict(art="media-generation-panel-02-cop31-0-c1ea523b-7d99-4564-9c75-e9b7592889b5.webp",
         place="ANTALYA", beat="CLIMATE", status="CONFIRMED",
         head="COP31 collapses with no deal",
         body="Summit ends two days late with no final pact — the first COP to fail since Copenhagen 2009. Some 130 nations rejected a text with no fossil-fuel language.",
         src="Sun 29 Nov · Guardian · Al Jazeera"),
    dict(art="media-generation-panel-03-ukraine-0-a3f0e8ee-fff0-4dc3-a7d4-97dea31b7e3e.webp",
         place="UKRAINE", beat="WAR", status="CONFIRMED",
         head="140 Russian drones hit Ukraine overnight",
         body="Defences down 101; Kyiv, Zaporizhzhia, Odesa and Kharkiv hit. Two killed, 11 hurt in Kharkiv, incl. two children.",
         src="Sun 29 Nov · Ukraine Air Force"),
    dict(art="media-generation-panel-04-pakistan-troops-0-e089c729-780f-4f94-8176-74ca4a8457b3.webp",
         place="SAUDI ARABIA", beat="DEFENCE", status="CONFIRMED",
         head="Pakistan sends troops to Saudi Arabia",
         body="First deployment under the Mecca defence pact, to shield the kingdom from Houthi attacks. No numbers or dates given.",
         src="Sun 29 Nov · AP · Reuters"),
    dict(art="media-generation-panel-05-houthi-0-dfab4f7c-b059-4c78-9db3-c840cda07f4a.webp",
         place="SANAA", beat="DIPLOMACY", status="CLAIM",
         head="Houthis offer ceasefire as Saudis down 3 missiles",
         body="Coalition says it stopped two missiles aimed at the Eastern Province and one at Riyadh. Houthi leader offers a halt on land, sea and air.",
         src="Sun 29 Nov · Fana News · AP"),
    dict(art="media-generation-v2-sudan-drones-0-f2bd23f7-1fb6-4435-a248-2cba18f6a618.webp",
         place="W KORDOFAN", beat="CONFLICT", status="REPORTED",
         head="Drone strikes kill 14 civilians in Sudan",
         body="Eight die in a car heading to market, six in a restaurant. Monitors blame army drones; the army denies targeting civilians.",
         src="Sun 29 Nov · AFP · Radio Dabanga"),
    dict(art="media-generation-v2-swiss-vote-0-c1488fa7-0140-4187-a5e3-5f37d336e8d3.webp",
         place="BERN", beat="REFERENDUM", status="CONFIRMED",
         head="Swiss voters ease arms export rules",
         body="54.3% yes on a 48% turnout. War materiel can now go to 36 partner states, even at war — but not to Ukraine.",
         src="Sun 29 Nov · Reuters · swissinfo"),
    dict(art="media-generation-v2-shenzhou-landing-0-5e5167bb-b39a-43f9-8a79-e4a4aad90a68.webp",
         place="INNER MONGOLIA", beat="SPACE", status="CONFIRMED",
         head="Shenzhou-23 lands with Pakistan's first astronaut",
         body="Capsule touches down 21:21 UTC. Zeeshan Ali is the first Pakistani in orbit and the first foreigner aboard Tiangong.",
         src="Sun 29 Nov · Xinhua · CMSA"),
    dict(art="media-generation-panel-11-qatar-gp-0-238522e6-b725-4da3-9be7-ca5e8c99fcfc.webp",
         place="LUSAIL", beat="MOTORSPORT", status="CONFIRMED",
         head="Antonelli wins Qatar Grand Prix",
         body="Mercedes rookie wins by 31.5s after debris and a slow stop cost Russell the lead. Piastri 3rd, Verstappen 4th.",
         src="Sun 29 Nov · F1 · Speedcafe"),
    dict(art="media-generation-panel-12-balochistan-0-5abda5d5-ff65-4711-8283-eb06b950ea1e.webp",
         place="KOHLU", beat="CONFLICT", status="CONFIRMED",
         head="Gunmen kill 11 coal miners in Balochistan",
         body="Ambush on two trucks; drivers freed, miners taken to the hills and shot. Seven of the dead were Afghan nationals.",
         src="Sun 29 Nov · Reuters · AP"),
    dict(art="media-generation-panel-13-cygnus-0-d696272e-3c02-4f43-bbe3-de98ebc13bd7.webp",
         place="CAPE CANAVERAL", beat="SPACE", status="CONFIRMED",
         head="Cygnus XL cargo ship launches to the ISS",
         body="Falcon 9 lifts the S.S. Jim Lovell with about 11,000 lb of science and supplies; capture planned 1 Dec.",
         src="Sun 29 Nov 15:47 UTC · NASA"),
]

LEAD = dict(
    art="media-generation-panel-01-spain-0-b7774087-2d70-47dd-aa01-cf42f7441184.webp",
    place="MADRID · S EUROPE · ELECTIONS", status="CONFIRMED",
    head="Spain's right wins 186 of 350 seats; Sánchez concedes",
    body=("PP 132, Vox 52, PSOE 116. Turnout 79.5%, the highest since 1982. "
          "Feijóo to govern with Vox — the first far-right party in power "
          "since Franco. New Congress meets 23 Dec."),
    src="Sun 29 Nov · AP · Xinhua · El País · Interior Ministry",
    seats=[("PP + UPN", 134, BLUE), ("Vox", 52, VOX_GREEN),
           ("PSOE", 116, PSOE_RED), ("Others", 48, GREY_SEG)],
)

# The ALSO list: stories 14-48, one line each with its source.
ALSO = [
    ("Italy beat Spain 2–1 for a 4th Davis Cup", "Reuters"),
    ("Arsenal 2–2 Man City; Liverpool 1–1 in derby", "AFP"),
    ("England beat Australia by 7 runs, take T20 series", "Cricinfo"),
    ("Algeria local results: FLN leads, turnout ~35%", "APS"),
    ("Bangladesh: 2 killed as clashes open lockdown", "Dhaka Trib."),
    ("Okinawa M5.0 quake, 38 km deep; no tsunami", "USGS"),
    ("LA aftershocks pass 100; M3.6 felt Sunday", "AP"),
    ("Thanksgiving travel: 5,800+ US flights delayed", "FlightAware"),
    ("Hunger Games prequel tops box office, $83.5m", "Exhibitor Rel."),
    ("Ecuador votes in local polls amid El Niño floods", "Rio Times"),
    ("El Niño floods batter Peru and Ecuador; 34 dead", "Guardian"),
    ("Jordan upholds death sentences in church attack", "Reuters"),
    ("Iran: Hormuz shut until Tehran's terms met", "ISNA · CLAIM"),
    ("SpaceX denies Iran used Starlink vs US forces", "Reuters · CLAIM"),
    ("Innospace rocket succeeds on 2nd test flight", "Innospace"),
    ("Como 3–0 Juventus; Leverkusen end Dortmund run", "LiveScore"),
    ("NFL: Patriots rout Chargers 35–10; Texans win in OT", "SI"),
    ("Queensland crash kills four teenagers at substation", "Qld Police"),
    ("Guatemala's Cabal party names 2027 ticket", "Rio Times"),
    ("Brazil top court to vote on shortening coup terms", "Rio Times"),
    ("Ukraine offers Black Sea ceasefire for grain ships", "Reuters"),
    ("Iran leaves Doha talks as draft US deal circulates", "Reuters"),
    ("Israel backs pilot force to disarm Hamas in Gaza", "Press reports"),
    ("Myanmar air strikes kill at least 50, tolls unverified", "Reuters"),
    ("Gaza: two Palestinians killed in Israeli attacks", "Anadolu"),
    ("Trump and Israel's Sa'ar hail Spain's rightward turn", "AP"),
    ("DR Congo Ebola deaths pass 6,000, worst on record", "Xinhua"),
    ("Iranian rial crosses 3 million per dollar, record low", "Reuters"),
    ("Netanyahu–Eisenkot unity talks end with no deal", "AP"),
    ("Albania protests violent for a 2nd day; 12 more hurt", "Reuters"),
    ("US destroys Iranian sea drone in Hormuz", "CENTCOM · CLAIM"),
    ("OPEC+ fails to agree 2027 quotas; decision deferred", "Reuters"),
    ("Crete surge: 1,000+ rescued in a day, 2 dead off Gavdos", "Reuters"),
    ("Bondi hero al-Ahmed awarded Cross of Valour", "Reuters"),
    ("Kazakhstan snap council polls; turnout 58.55%", "Qazinform"),
]

STATS = [
    ("186", "PP+Vox seats"),
    ("3", "tankers mined"),
    ("140", "drones overnight"),
    ("54.3%", "Swiss yes vote"),
    ("6,025", "Ebola deaths"),
    ("21:21", "Shenzhou lands"),
]

TIMELINE = [
    ("04:17", "Okinawa M5.0"),
    ("08:00", "Zelensky offer"),
    ("11:00", "Swiss polls shut"),
    ("15:47", "Cygnus lifts off"),
    ("19:00", "Spain polls shut"),
    ("21:21", "Shenzhou lands"),
    ("22:30", "Sánchez concedes"),
]

# Map pins: (number, label, x, y) inside the map box.
PINS = [
    (1, "Madrid", 172, 38), (2, "Hormuz", 252, 50), (3, "Kyiv", 214, 16),
    (4, "Antalya", 204, 34), (5, "Kharkiv", 232, 18), (6, "Riyadh", 230, 46),
    (7, "Sanaa", 220, 58), (8, "W Kordofan", 202, 56), (9, "Bern", 196, 20),
    (10, "Inner Mongolia", 290, 32), (11, "Lusail", 250, 30),
    (12, "Kohlu", 266, 40), (13, "Cape Canaveral", 103, 40),
]

# Rough continent outlines for the schematic map (map-box coordinates).
CONTINENTS = [
    [(14, 30), (30, 14), (80, 10), (120, 16), (128, 28), (100, 40),
     (70, 48), (40, 46), (16, 40)],
    [(108, 58), (128, 54), (146, 62), (140, 88), (126, 106), (112, 92),
     (104, 72)],
    [(176, 26), (190, 16), (215, 14), (226, 20), (222, 30), (205, 34),
     (186, 34), (176, 30)],
    [(172, 40), (200, 36), (232, 42), (238, 58), (224, 84), (204, 100),
     (186, 88), (170, 62)],
    [(228, 28), (260, 12), (320, 10), (366, 16), (372, 28), (350, 44),
     (310, 52), (270, 50), (240, 44)],
    [(304, 70), (330, 66), (344, 74), (336, 88), (312, 88), (302, 78)],
]

DATE_CHECK = ("DATE CHECK — big stories LEFT OUT because they broke on other "
              "days: Taiwan + Victoria votes · Kamchatka quake · LA quake · "
              "Black Friday sales · Palmeiras win Libertadores · Mike Love "
              "dies — all Sat 28 Nov · Duterte trial opens Mon 30 Nov.")
LEGEND = ("HOW SURE:  CONFIRMED  2+ outlets  ·  OFFICIAL  an authority's word  "
          "·  REPORTED  one credible outlet  ·  CLAIM  one side's account, unverified")

FIELDS = ("Elections · Referendums · Climate · War in Ukraine · War at Sea · "
          "Defence · Diplomacy · Economy · Energy · Health · Humanitarian · "
          "Politics · Protests · Motorsport · Conflict · Space · Tennis · "
          "Football · Cricket · Courts · Disasters · Transport · Aviation · "
          "Film · Technology · Sport · Shipping · Migration · Honours · Weather")

# ---- section drawing -----------------------------------------------------
def draw_masthead(draw):
    draw.rectangle((0, 0, PAGE, 60), fill=NAVY)
    draw.text((14, 6), "THE WORLD IN ONE DAY", font=bold(13), fill=GOLD)
    draw.text((14, 24), "Sunday 29 November 2026", font=serif(36),
              fill=(255, 255, 255))
    right = bold(12)
    draw.text((1010, 7), "48 STORIES · 13 REGIONS · 30 FIELDS",
              font=right, fill=GOLD, anchor="ra")
    small = plain(10)
    draw.text((1010, 26), "EVERY ONE FROM THIS SUNDAY", font=small,
              fill=(255, 255, 255), anchor="ra")
    draw.text((1010, 41), "THE 29 NOVEMBER FRONT PAGE", font=small,
              fill=(255, 255, 255), anchor="ra")


def draw_strapline(draw):
    line = ("Spain swings right  ·  Iran claims 3 tankers mined  ·  "
            "Zelensky offers a front-line ceasefire")
    fnt = italic(15)
    tw = draw.textlength(line, font=fnt)
    draw.text(((PAGE - tw) / 2, 64), line, font=fnt, fill=RED)


def draw_stats(draw, y0=82, y1=112):
    cell = WIDE // len(STATS)
    for i, (num, label) in enumerate(STATS):
        x = EDGE + i * cell
        if i:
            draw.line((x, y0 + 4, x, y1 - 4), fill=PALE, width=1)
        fnt = bold(21)
        tw = draw.textlength(num, font=fnt)
        draw.text((x + (cell - tw) / 2, y0), num, font=fnt, fill=NAVY)
        f2 = plain(9)
        tw2 = draw.textlength(label, font=f2)
        draw.text((x + (cell - tw2) / 2, y0 + 23), label, font=f2, fill=MID)
    draw.line((EDGE, y1, EDGE + WIDE, y1), fill=LINE, width=1)


def draw_timeline(draw, y=116):
    x = EDGE
    draw.text((x, y), "SUNDAY IN UTC", font=bold(10), fill=NAVY)
    x += draw.textlength("SUNDAY IN UTC", font=bold(10)) + 10
    for time, what in TIMELINE:
        draw.text((x, y), time, font=bold(10), fill=RED)
        x += draw.textlength(time, font=bold(10)) + 4
        draw.text((x, y), what, font=plain(10), fill=INK)
        x += draw.textlength(what, font=plain(10)) + 12


def draw_map_panel(img, draw, x, y, w, h):
    draw.rectangle((x, y, x + w, y + h), fill=CARD, outline=LINE, width=1)
    draw.text((x + 6, y + 4), "WHERE IT HAPPENED", font=bold(11), fill=NAVY)
    note = plain(9)
    draw.text((x + w - 6, y + 5), "pins = picture numbers", font=note,
              fill=MID, anchor="ra")
    # Schematic map on its own canvas, then scaled into the panel.
    mw, mh = 372, 118
    canvas = Image.new("RGB", (mw, mh), SEA)
    md = ImageDraw.Draw(canvas)
    for poly in CONTINENTS:
        md.polygon(poly, fill=LAND, outline=LAND_LINE)
    for num, _label, px, py in PINS:
        badge(md, px, py, num, r=6)
    box_w, box_h = w - 16, 110
    img.paste(canvas.resize((box_w, box_h), Image.LANCZOS),
              (x + 8, y + 20))
    legend = "  ·  ".join("%d %s" % (n, lab) for n, lab, _px, _py in PINS)
    lines = wrap(draw, legend, plain(9), w - 12, limit=3)
    ly = y + 20 + box_h + 4
    for line in lines:
        draw.text((x + 6, ly), line, font=plain(9), fill=MID)
        ly += 11


def draw_lead(img, draw, x, y, w, h):
    lead = LEAD
    draw.rectangle((x, y, x + w, y + h), fill=CARD, outline=LINE, width=1)
    art_w = 250
    picture = fill_crop(art_image(lead["art"]), art_w, h)
    img.paste(picture, (x, y))
    badge(draw, x + 12, y + 12, 1, r=9)
    status_chip(draw, x + art_w - 4, y + 4, lead["status"])
    tx = x + art_w + 10
    tw = w - art_w - 20
    draw.text((tx, y + 6), lead["place"], font=bold(10), fill=RED)
    head_lines = wrap(draw, lead["head"], serif(19), tw, limit=2)
    hy = y + 22
    for line in head_lines:
        draw.text((tx, hy), line, font=serif(19), fill=INK)
        hy += 22
    body_lines = wrap(draw, lead["body"], plain(12), tw, limit=3)
    by = hy + 4
    for line in body_lines:
        draw.text((tx, by), line, font=plain(12), fill=INK)
        by += 15
    # Seat bars: PP+UPN 134, Vox 52, PSOE 116, Others 48; majority 176.
    bar_y = y + h - 40
    bar_w = tw
    bx = tx
    for _name, seats, colour in lead["seats"]:
        seg = int(bar_w * seats / 350)
        draw.rectangle((bx, bar_y, bx + seg, bar_y + 11), fill=colour)
        bx += seg
    maj_x = tx + int(bar_w * 176 / 350)
    draw.line((maj_x, bar_y - 3, maj_x, bar_y + 14), fill=(255, 255, 255),
              width=2)
    labels = "  ·  ".join("%s %d" % (n, s)
                           for n, s, _c in lead["seats"])
    draw.text((tx, bar_y + 15), labels + " — majority 176",
              font=plain(9), fill=MID)
    draw.text((tx, y + h - 12), lead["src"], font=plain(9), fill=MID)


def draw_panel(img, draw, x, y, w, h, number, data):
    draw.rectangle((x, y, x + w, y + h), fill=CARD, outline=LINE, width=1)
    art_h = 52
    picture = fill_crop(art_image(data["art"]), w, art_h)
    img.paste(picture, (x, y))
    badge(draw, x + 11, y + 11, number, r=8)
    status_chip(draw, x + w - 3, y + 3, data["status"])
    inner = w - 12
    cy = y + art_h + 4
    kicker = "%s · %s" % (data["place"], data["beat"])
    draw.text((x + 6, cy), squeeze(draw, kicker, bold(9), inner),
              font=bold(9), fill=RED)
    cy += 12
    head_lines = wrap(draw, data["head"], bold(13), inner, limit=2)
    for line in head_lines:
        draw.text((x + 6, cy), line, font=bold(13), fill=INK)
        cy += 15
    cy += 1
    body_lines = wrap(draw, data["body"], plain(10), inner, limit=3)
    for line in body_lines:
        draw.text((x + 6, cy), line, font=plain(10), fill=INK)
        cy += 12
    draw.text((x + 6, y + h - 11),
              squeeze(draw, data["src"], plain(8), inner),
              font=plain(8), fill=MID)


def draw_also(draw, y0=760):
    draw.text((EDGE, y0), "ALSO ON SUNDAY 29 NOVEMBER",
              font=bold(12), fill=NAVY)
    note = plain(10)
    draw.text((EDGE + WIDE, y0 + 1), "35 more dated stories, each with its source",
              font=note, fill=MID, anchor="ra")
    draw.line((EDGE, y0 + 17, EDGE + WIDE, y0 + 17), fill=LINE, width=1)
    col_w = 328
    cols = [EDGE, EDGE + 336, EDGE + 672]
    per_col = [12, 12, 11]
    idx = 0
    for c, count in enumerate(per_col):
        cy = y0 + 21
        for _ in range(count):
            text, src = ALSO[idx]
            num = 14 + idx
            line = "%d %s (%s)" % (num, text, src)
            fnt = plain(9)
            shown = squeeze(draw, line, fnt, col_w)
            draw.text((cols[c], cy), shown, font=fnt, fill=INK)
            cy += 13
            idx += 1


def draw_datecheck(draw, y0=950):
    draw.rectangle((EDGE, y0, EDGE + WIDE, y0 + 38), fill=TAN,
                   outline=RED, width=1)
    lines = wrap(draw, DATE_CHECK, plain(10), WIDE - 12, limit=2)
    ly = y0 + 3
    for line in lines:
        draw.text((EDGE + 6, ly), line, font=plain(10), fill=INK)
        ly += 12
    draw.text((EDGE + 6, ly), LEGEND, font=plain(9), fill=MID)


def draw_footer(draw):
    draw.rectangle((0, 994, PAGE, PAGE), fill=NAVY)
    line1 = ("SUNDAY 29 NOVEMBER 2026 — All 48 stories happened on, or were "
             "first reported on, 29 Nov 2026.")
    line2 = ("Sources: Reuters, AP, AFP, BBC, Al Jazeera, Guardian, Xinhua, "
             "El País, NASA, USGS, APS, F1  ·  Scenes are drawings, not photographs.")
    fnt = plain(10)
    for i, line in enumerate((line1, line2)):
        tw = draw.textlength(line, font=fnt)
        draw.text(((PAGE - tw) / 2, 997 + i * 13), line, font=fnt,
                  fill=(255, 255, 255))


# ---- assembly ------------------------------------------------------------
def build():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_strapline(draw)
    draw_stats(draw, 82, 117)
    draw_timeline(draw, 120)
    lead_x, lead_y, lead_h = EDGE, 134, 168
    map_x, map_w = EDGE + 652, 356
    draw_lead(img, draw, lead_x, lead_y, 644, lead_h)
    draw_map_panel(img, draw, map_x, lead_y, map_w, lead_h)
    rows_y = (306, 457, 608)
    cols_x = (EDGE, 261, 514, 767)
    for r, ry in enumerate(rows_y):
        for c, cx in enumerate(cols_x):
            number = 2 + r * 4 + c
            draw_panel(img, draw, cx, ry, 247, 148, number,
                       PANELS[number - 2])
    draw_also(draw)
    draw_datecheck(draw)
    draw_footer(draw)
    return img


def main():
    picture = build()
    picture.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    print("wrote %s (%d bytes, %dx%d)" % (OUT, size, *picture.size))
    assert picture.size == (1024, 1024), picture.size
    assert size <= 1048576, size


if __name__ == "__main__":
    main()
