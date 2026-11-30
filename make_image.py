#!/usr/bin/env python3
"""Build entry.png for news-image-20261129, v1: the world in one day,
Sunday 29 November 2026. Deterministic: composites the 13 saved
illustrated panels in art/ with code-drawn layout, map, timeline,
stat strip, region pills, ALSO list and DATE CHECK. No network, no
randomness. Run:
    python3 make_image.py
Writes entry.png (1024x1024) next to this file.

Structure follows the proven 28 Nov v2 layout (13 large panels with art
on top, map + ALSO list below, DATE CHECK footer): the lead is Spain's
snap election, with a stacked seat bar in the lead panel instead of a
seat grid. The Gulf map pins carry short leader stems so Riyadh, Lusail
and Hormuz do not collide.
"""
import glob
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "art")
W, H = 1024, 1024

NAVY = (13, 27, 62)
NAVY2 = (24, 48, 96)
PAPER = (247, 243, 234)
INK = (18, 18, 18)
GREY = (90, 88, 80)
RED = (178, 34, 34)
GOLD = (197, 146, 44)
LINE = (180, 172, 150)
WHITE = (255, 255, 255)
TEAL = (14, 94, 90)
BLUE = (31, 76, 160)
GREEN = (34, 120, 60)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(SANS, size)


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


ART_MAP = {
    1: "media-generation-panel-01-*.webp",   # Spain election
    2: "media-generation-panel-02-*.webp",   # COP31
    3: "media-generation-panel-03-*.webp",   # Ukraine drones
    4: "media-generation-panel-04-*.webp",   # Pakistan troops
    5: "media-generation-panel-05-*.webp",   # Houthi missiles
    6: "media-generation-panel-06-*.webp",   # Hormuz sea drone
    7: "media-generation-panel-07-*.webp",   # Rial
    8: "media-generation-panel-08-*.webp",   # Ebola
    9: "media-generation-panel-09-*.webp",   # Netanyahu-Eisenkot
    10: "media-generation-panel-10-*.webp",  # Albania protests
    11: "media-generation-panel-11-*.webp",  # Qatar GP
    12: "media-generation-panel-12-*.webp",  # Balochistan miners
    13: "media-generation-panel-13-*.webp",  # Cygnus launch
}


def art_for(num):
    """Saved scene art for panel num (1..13), cropped to fill (w, h)."""
    pat = os.path.join(ART, ART_MAP[num])
    files = sorted(glob.glob(pat))
    if not files:
        raise FileNotFoundError(pat)
    return Image.open(files[0]).convert("RGB")


def crop_fill(im, w, h):
    """Centre-crop im to fill w x h exactly."""
    iw, ih = im.size
    scale = max(w / iw, h / ih)
    nw, nh = int(iw * scale + 0.5), int(ih * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = (nh - h) // 2
    return im.crop((x, y, x + w, y + h))


# ---------------------------------------------------------------- stories
# (num, region, beat, source, label, badge, headline, summary, why, time)
TOP = [
    (1, "S EUROPE", "ELECTIONS", "AP / XINHUA", "CONFIRMED",
     "PP 132 \u00b7 VOX 52",
     "SPAIN VOTES RIGHT: PP WINS, PP+VOX TAKE MAJORITY",
     "S\u00e1nchez concedes after 8 years; Feij\u00f3o to lead a government "
     "with Vox \u2014 the first far-right party in power since Franco.",
     "WHY IT MATTERS  Turnout 79.5%, the highest since 1982.",
     "19:00 UTC \u00b7 polls close"),
    (2, "T\u00dcRKIYE", "CLIMATE", "GUARDIAN", "CONFIRMED",
     "NO DEAL",
     "COP31 COLLAPSES: NO DEAL, NO FOSSIL-FUEL WORD",
     "Summit ends two days late with no cover decision \u2014 the first "
     "failure since Copenhagen 2009. ~130 nations led by the EU reject it.",
     "WHY IT MATTERS  Fossil-fuel language stripped out by producers.",
     "Antalya \u00b7 closing plenary"),
    (3, "E EUROPE", "WAR", "UKR AIR FORCE", "CONFIRMED",
     "140 DRONES",
     "140 RUSSIAN DRONES HIT UKRAINE OVERNIGHT",
     "Defences down 101; Kyiv, Zaporizhzhia, Odesa and Kharkiv hit. A "
     "woman killed in Zaporizhzhia, one in Odesa, 11 hurt in Kharkiv.",
     "WHY IT MATTERS  November among the war's deadliest months.",
     "Overnight \u00b7 air force tally"),
]

GRID = [
    (4, "M EAST", "DEFENCE", "AP", "CONFIRMED", "MECCA PACT",
     "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
     "First deployment under the Mecca defence pact, to shield the "
     "kingdom from Houthi attacks. No numbers disclosed."),
    (5, "M EAST", "DIPLOMACY", "FANA / AP", "CLAIM", "3 DOWNED",
     "HOUTHIS OFFER CEASEFIRE AS SAUDIS DOWN 3 MISSILES",
     "Coalition intercepts three missiles aimed at Riyadh and the east; "
     "al-Mashat offers a halt via Oman."),
    (6, "M EAST", "WAR", "CENTCOM", "CLAIM", "SEA DRONE",
     "US DESTROYS IRANIAN SEA DRONE IN HORMUZ",
     "US aircraft hits an unmanned vessel before it can lay mines, "
     "CENTCOM says. Iran has not responded."),
    (7, "M EAST", "ECONOMY", "REUTERS", "CONFIRMED", "3,000,000/$",
     "RIAL CROSSES 3 MILLION TO THE DOLLAR",
     "Record low on the free market; October inflation 88.7%. The "
     "official rate stays near 1.96m."),
    (8, "AFRICA", "HEALTH", "XINHUA", "CONFIRMED", "6,025 DEAD",
     "EBOLA TOLL PASSES 6,000 IN DR CONGO",
     "12,254 cases across eight provinces, 49.2% fatal \u2014 the "
     "country's worst outbreak on record."),
    (9, "M EAST", "POLITICS", "AP", "CONFIRMED", "NO DEAL",
     "NETANYAHU\u2013EISENKOT UNITY TALKS FAIL",
     "Two hours in Tel Aviv end with no agreement on a rotation "
     "government; no further meetings planned."),
    (10, "S EUROPE", "PROTESTS", "REUTERS", "CONFIRMED", "DAY 2",
     "TIRANA PROTESTS TURN VIOLENT AGAIN",
     "Students demand Rama resign; tear gas, water cannon, rubber "
     "bullets. 12 more hurt after 60+ Saturday."),
    (11, "M EAST", "MOTORSPORT", "F1", "CONFIRMED", "31.5s",
     "ANTONELLI WINS QATAR GRAND PRIX",
     "Mercedes rookie beats Russell by 31.5s; Verstappen 4th, enough "
     "for 2nd in the title race."),
    (12, "S ASIA", "CONFLICT", "REUTERS", "CONFIRMED", "11 DEAD",
     "GUNMEN KILL 11 COAL MINERS",
     "Ambush in Kohlu: trucks stopped, miners taken to the mountains "
     "and shot. Seven were Afghan nationals."),
    (13, "N AMERICA", "SPACE", "NASA", "CONFIRMED", "15:47 UTC",
     "CYGNUS XL BLASTS OFF FOR THE ISS",
     "Falcon 9 carries the S.S. Jim Lovell with 11,000 lb of science "
     "and supplies; capture due 1 Dec."),
]

ALSO = [
    (14, "Italy beat Spain 2\u20131 to win a 4th straight Davis Cup (Reuters)"),
    (15, "Arsenal 2\u20132 Man City; Liverpool held 1\u20131 in the derby (AFP)"),
    (16, "England beat Australia by 7 runs, clinch T20 series (ESPNcricinfo)"),
    (17, "Algeria announces local results; FLN leads, ~35% turnout (APS)"),
    (18, "Bangladesh: 2 killed as Awami\u2013BNP clashes open lockdown (Dhaka Tribune)"),
    (19, "Okinawa M5.0 quake, 38 km deep; no tsunami, no damage (USGS)"),
    (20, "LA aftershocks pass 100 after Saturday's M5.0; M3.6 felt (AP)"),
    (21, "Thanksgiving travel: 5,800+ US flights delayed (FlightAware)"),
    (22, "Hunger Games tops Thanksgiving box office, $83.5m (Exhibitor Rel.)"),
    (23, "WLFI slides to a record low near $0.015, down ~50% (Finnhub)"),
    (24, "Ecuador votes in local elections amid El Ni\u00f1o floods (Rio Times)"),
    (25, "El Ni\u00f1o floods batter Peru and coastal Ecuador (Guardian)"),
    (26, "Jordan court upholds death sentences, Karak attack (Reuters)"),
    (27, "Iran army chief: Hormuz stays closed till conditions met \u2014 CLAIM (ISNA)"),
    (28, "SpaceX denies Iran used Starlink vs US forces \u2014 CLAIM (Reuters)"),
    (29, "SEBIT rocket succeeds on its 2nd test flight from Brazil (Innospace)"),
    (30, "Como thrash Juventus 3\u20130; Leverkusen end Dortmund run (LiveScore)"),
    (31, "NFL: Patriots rout Chargers 35\u201310; Texans win in OT (SI)"),
    (32, "Queensland crash kills four teenagers at a substation (Qld Police)"),
    (33, "Guatemala's Cabal party names its 2027 ticket (Rio Times)"),
    (34, "Brazil court to vote 4 Dec on shortening coup sentences (Rio Times)"),
    (35, "Ukraine offers a Black Sea ceasefire for grain exports (Reuters)"),
    (36, "Iran leaves Doha talks as draft US deal circulates (Reuters)"),
    (37, "Israel authorises Gaza stabilisation force pilot deployment (press)"),
    (38, "Myanmar weekend air strikes kill at least 50 \u2014 tolls unverified (Reuters)"),
    (39, "Gaza: 2 killed in Israeli attacks on Sunday despite ceasefire (AA)"),
    (40, "Trump and Israel's Sa'ar welcome Spain's rightward turn (AP)"),
]

STATS = [
    ("184", "PP+Vox seats of 350"),
    ("79.5%", "Spain turnout, since 1982"),
    ("140", "Russian drones overnight"),
    ("6,025", "Ebola dead, DR Congo"),
    ("3m", "rial per $1, record low"),
    ("5,800+", "US flights delayed Sun"),
]

PILLS = [
    ("N AMER", 7, NAVY), ("LAT AM", 5, (120, 60, 20)),
    ("W EUR", 1, (90, 60, 120)), ("S EUR", 5, TEAL),
    ("E EUR", 2, (90, 40, 40)), ("M EAST", 11, (150, 110, 20)),
    ("AFRICA", 2, (60, 110, 60)), ("S ASIA", 2, (170, 60, 90)),
    ("E ASIA", 1, (30, 90, 140)), ("SE ASIA", 1, (90, 110, 40)),
    ("OCEANIA", 2, (40, 120, 130)), ("T\u00dcRKIYE", 1, (80, 80, 90)),
]

TIMELINE = [
    ("00:00", "Dhaka clashes"),
    ("04:17", "Okinawa M5.0"),
    ("13:30", "Kohlu miners"),
    ("15:47", "Cygnus lifts off"),
    ("19:00", "Spain polls close"),
    ("22:30", "S\u00e1nchez concedes"),
]

# (num, lon, lat, dx_px, dy_px): dx/dy shift the drawn pin off its true
# spot with a leader stem, used only where pins would collide (the Gulf
# cluster and Tel Aviv / Sanaa).
PINS = [
    (1, -4, 40, 0, 0), (2, 31, 37, 0, 0), (3, 31, 50, 0, 0),
    (4, 47, 25, 0, 0), (5, 44, 15, -8, -6), (6, 56, 26, 18, -8),
    (7, 51, 36, 0, 0), (8, 25, -2, 0, 0), (9, 35, 32, 6, 14),
    (10, 20, 41, 0, 0), (11, 51, 25, 0, -12), (12, 69, 29, 0, 0),
    (13, -81, 28, 0, 0),
]

# Rough continent outlines in (lon, lat), equirectangular, schematic.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 62), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 26), (-85, 30), (-90, 21), (-97, 26), (-105, 20), (-110, 23),
     (-117, 32), (-125, 40), (-125, 49), (-135, 58), (-155, 58),
     (-165, 60), (-168, 66)],
    # South America
    [(-80, 9), (-72, 11), (-62, 9), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
     (-70, -52), (-74, -54), (-73, -44), (-72, -32), (-77, -20),
     (-80, -8), (-81, 0), (-80, 9)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (3, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62),
     (32, 70), (40, 68), (45, 66), (50, 60), (48, 55), (40, 48),
     (35, 46), (30, 45), (28, 41), (23, 36), (19, 40), (12, 44),
     (8, 44), (3, 42), (0, 39), (-2, 37), (-10, 36)],
    # Africa
    [(-17, 15), (-16, 21), (-10, 30), (0, 35), (10, 37), (20, 32),
     (30, 31), (35, 28), (38, 22), (42, 15), (51, 12), (51, 2),
     (48, -5), (40, -12), (36, -20), (33, -26), (28, -33), (20, -35),
     (17, -29), (14, -22), (12, -15), (10, -4), (9, 4), (0, 6),
     (-8, 5), (-13, 8), (-17, 15)],
    # Asia
    [(50, 60), (55, 65), (65, 69), (75, 72), (90, 75), (110, 74),
     (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (162, 56),
     (156, 51), (142, 46), (135, 43), (130, 38), (127, 35), (122, 30),
     (120, 22), (110, 20), (105, 10), (100, 8), (97, 15), (92, 21),
     (88, 22), (80, 15), (77, 8), (73, 20), (67, 25), (60, 25),
     (55, 27), (50, 29), (48, 30), (50, 37), (50, 44), (45, 50),
     (40, 52), (35, 55), (30, 60), (35, 64), (45, 68), (50, 60)],
    # Australia
    [(114, -22), (114, -32), (118, -35), (124, -33), (130, -32),
     (135, -35), (140, -38), (146, -39), (150, -37), (153, -27),
     (153, -20), (146, -19), (142, -11), (137, -12), (132, -12),
     (126, -14), (120, -20), (114, -22)],
]


def lonlat_to_xy(lon, lat, x0, y0, w, h):
    x = x0 + (lon + 170.0) / 360.0 * w
    y = y0 + (80.0 - lat) / 140.0 * h
    return x, y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = font(SERIF_B, 44)
    f_date = font(SANS_B, 21)
    f_sub = font(SANS_B, 13)
    f_subhead = font(SERIF_I, 14)
    f_stat_n = font(SANS_B, 18)
    f_stat_l = font(SANS, 8)
    f_pill = font(SANS_B, 10)
    f_sec = font(SANS_B, 12)
    f_tl = font(SANS, 11)
    f_tlb = font(SANS_B, 11)
    f_top_h = font(SANS_B, 15)
    f_top_s = font(SANS, 10)
    f_why = font(SANS_B, 9)
    f_time = font(SANS, 9)
    f_tag = font(SANS_B, 8)
    f_head = font(SANS_B, 12)
    f_sum = font(SANS, 9)
    f_also = font(SANS, 9)
    f_also_b = font(SANS_B, 9)
    f_check = font(SANS, 10)
    f_foot = font(SANS, 10)
    f_pin = font(SANS_B, 9)
    f_badge = font(SANS_B, 8)

    # ---- header band ----
    d.rectangle([0, 0, W, 84], fill=NAVY)
    d.rectangle([0, 84, W, 88], fill=GOLD)
    d.text((16, 8), "THE WORLD IN ONE DAY", font=f_mast, fill=WHITE)
    d.text((16, 58), "SUNDAY 29 NOVEMBER 2026",
           font=f_date, fill=(255, 214, 90))
    right = "40 STORIES  \u00b7  12 REGIONS  \u00b7  22 FIELDS"
    d.text((W - 16 - d.textlength(right, font=f_sub), 16),
           right, font=f_sub, fill=WHITE)
    right2 = "EVERY ONE FROM THIS SUNDAY"
    d.text((W - 16 - d.textlength(right2, font=f_sub), 36),
           right2, font=f_sub, fill=(255, 214, 90))
    d.text((W - 16 - d.textlength("THE 29 NOVEMBER FRONT PAGE",
                                  font=f_sub), 58),
           "THE 29 NOVEMBER FRONT PAGE", font=f_sub, fill=WHITE)

    # ---- subhead: the three top stories ----
    d.text((16, 92),
           "Spain votes right \u00b7 COP31 collapses with no deal \u00b7 "
           "140 drones over Ukraine",
           font=f_subhead, fill=RED)

    # ---- stat strip: the day in numbers ----
    sy = 110
    d.rectangle([0, sy, W, sy + 32], fill=(233, 226, 208))
    cell = W // 6
    for i, (num, label) in enumerate(STATS):
        cx = i * cell + 14
        d.text((cx, sy + 2), num, font=f_stat_n, fill=RED)
        d.text((cx, sy + 21), label, font=f_stat_l, fill=INK)
        if i:
            d.line([i * cell, sy + 4, i * cell, sy + 28], fill=LINE)

    # ---- region pills ----
    py = 142
    x = 16
    for label, count, colour in PILLS:
        text = "%s %d" % (label, count)
        w = d.textlength(text, font=f_pill) + 14
        if x + w > W - 12:
            break
        d.rounded_rectangle([x, py + 3, x + w, py + 19], radius=8, fill=colour)
        d.text((x + 7, py + 5), text, font=f_pill, fill=WHITE)
        x += w + 5

    # ---- UTC timeline strip (measured so it cannot overflow) ----
    ty = 164
    d.rectangle([0, ty, W, ty + 26], fill=(233, 226, 208))
    d.text((16, ty + 7), "SUNDAY IN UTC", font=f_sec, fill=NAVY)
    x = 140
    for t, label in TIMELINE:
        tw = d.textlength(t, font=f_tlb)
        lw = d.textlength(label, font=f_tl)
        if x + tw + 6 + lw > W - 12:
            break
        d.text((x, ty + 7), t, font=f_tlb, fill=RED)
        x += tw + 6
        d.text((x, ty + 7), label, font=f_tl, fill=INK)
        x += lw + 14
        if x < W - 20:
            d.text((x - 8, ty + 7), "\u00b7", font=f_tl, fill=GREY)

    # ---- top row: 3 large panels, art on top ----
    top_y, top_h = 190, 222
    tpw = 330
    tgap = 9
    for i, p in enumerate(TOP):
        (num, region, beat, src, label, badge, head, summ, why, time) = p
        px = 8 + i * (tpw + tgap)
        d.rectangle([px, top_y, px + tpw, top_y + top_h], fill=WHITE,
                    outline=NAVY, width=1)
        art = crop_fill(art_for(num), tpw, 104)
        img.paste(art, (px, top_y))
        d.rectangle([px, top_y, px + tpw, top_y + 104], outline=NAVY, width=1)
        # number badge on the art, top left
        d.ellipse([px + 6, top_y + 6, px + 28, top_y + 28], fill=RED)
        s = str(num)
        d.text((px + 17 - d.textlength(s, font=f_pin) / 2, top_y + 10),
               s, font=f_pin, fill=WHITE)
        # stat badge chip, top right on the art
        bw = d.textlength(badge, font=f_badge) + 12
        d.rounded_rectangle(
            [px + tpw - bw - 6, top_y + 6, px + tpw - 6, top_y + 21],
            radius=7, fill=NAVY)
        d.text((px + tpw - bw, top_y + 8), badge, font=f_badge, fill=WHITE)
        tx = px + 8
        tw = tpw - 16
        tag = "%d \u00b7 %s \u00b7 %s \u00b7 %s \u00b7 %s" % (
            num, region, beat, src, label)
        d.text((tx, top_y + 110), tag, font=f_tag, fill=RED)
        hl = wrap(d, head, f_top_h, tw)
        yy = top_y + 124
        for line in hl[:2]:
            d.text((tx, yy), line, font=f_top_h, fill=INK)
            yy += 18
        sm = wrap(d, summ, f_top_s, tw)
        for line in sm[:2]:
            d.text((tx, yy), line, font=f_top_s, fill=(50, 50, 50))
            yy += 13
        d.text((tx, top_y + 190), why, font=f_why, fill=TEAL)
        if num == 1:
            # stacked seat bar: PP 132 blue, PSOE 116 red, Vox 52 green,
            # others 50 grey, over 350 seats
            bx, bw_total = tx, tw
            by = top_y + 203
            segments = [(132, BLUE), (116, RED), (52, GREEN), (50, GREY)]
            xx = bx
            for seats, col in segments:
                sw = bw_total * seats / 350.0
                d.rectangle([xx, by, xx + sw, by + 7], fill=col)
                xx += sw
            d.text((tx, top_y + 212),
                   "PP 132 \u00b7 PSOE 116 \u00b7 VOX 52 \u00b7 OTH 50",
                   font=f_time, fill=INK)
        else:
            d.text((tx, top_y + 206), time, font=f_time, fill=GREY)

    # ---- grid: 2 rows x 5 panels, art on top ----
    gy = 418
    gpw, gph, ggap = 195, 156, 8
    for i, p in enumerate(GRID):
        (num, region, beat, src, label, badge, head, summ) = p
        col = i % 5
        row = i // 5
        px = 8 + col * (gpw + ggap)
        py = gy + row * (gph + 2)
        d.rectangle([px, py, px + gpw, py + gph], fill=WHITE,
                    outline=LINE, width=1)
        art = crop_fill(art_for(num), gpw, 68)
        img.paste(art, (px, py))
        d.rectangle([px, py, px + gpw, py + 68], outline=NAVY, width=1)
        # number badge, top left on the art
        d.ellipse([px + 4, py + 4, px + 22, py + 22], fill=RED)
        s = str(num)
        d.text((px + 13 - d.textlength(s, font=f_pin) / 2, py + 7),
               s, font=f_pin, fill=WHITE)
        # CONFIRMED / CLAIM chip, top right on the art
        ccol = NAVY if label == "CONFIRMED" else RED
        cw = d.textlength(label, font=f_badge) + 10
        d.rounded_rectangle(
            [px + gpw - cw - 4, py + 4, px + gpw - 4, py + 17],
            radius=6, fill=ccol)
        d.text((px + gpw - cw + 1, py + 5), label, font=f_badge, fill=WHITE)
        # stat badge, bottom right on the art
        bw = d.textlength(badge, font=f_badge) + 10
        d.rounded_rectangle(
            [px + gpw - bw - 4, py + 68 - 17, px + gpw - 4, py + 68 - 4],
            radius=6, fill=(255, 255, 255))
        d.text((px + gpw - bw + 1, py + 68 - 16), badge,
               font=f_badge, fill=RED)
        tx = px + 6
        tw = gpw - 12
        tag = "%d \u00b7 %s \u00b7 %s \u00b7 %s" % (num, region, beat, src)
        d.text((tx, py + 72), tag, font=f_tag, fill=RED)
        hl = wrap(d, head, f_head, tw)
        yy = py + 85
        for line in hl[:2]:
            d.text((tx, yy), line, font=f_head, fill=INK)
            yy += 15
        sm = wrap(d, summ, f_sum, tw)
        for line in sm[:3]:
            d.text((tx, yy), line, font=f_sum, fill=(50, 50, 50))
            yy += 12

    # ---- bottom band: map (left) + ALSO list (right) ----
    by = 738
    bh = 168
    # map
    d.rectangle([8, by, 330, by + bh], fill=(222, 232, 238),
                outline=NAVY, width=1)
    d.text((16, by + 4), "WHERE IT HAPPENED \u2014 pins = pictures 1\u201313",
           font=f_sec, fill=NAVY)
    mx0, my0, mw = 8, by + 22, 322
    mhh = bh - 24
    for lon in range(-150, 181, 30):
        gx, _ = lonlat_to_xy(lon, 0, mx0, my0, mw, mhh)
        d.line([gx, my0, gx, my0 + mhh], fill=(200, 212, 220), width=1)
    for cont in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat, mx0, my0, mw, mhh)
               for lon, lat in cont]
        d.polygon(pts, fill=(120, 150, 130), outline=(70, 100, 80))
    f_pin2 = font(SANS_B, 8)
    for num, lon, lat, dx, dy in PINS:
        x, y = lonlat_to_xy(lon, lat, mx0, my0, mw, mhh)
        cx, cy = x + dx, y + dy
        if dx or dy:
            d.line([x, y, cx, cy], fill=RED, width=1)
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=RED)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED,
                  outline=WHITE, width=1)
        s = str(num)
        d.text((cx - d.textlength(s, font=f_pin2) / 2, cy - 5),
               s, font=f_pin2, fill=WHITE)
    # ALSO list, 2 columns x 14 rows
    ax0 = 338
    d.text((ax0, by + 4), "ALSO ON SUNDAY 29 NOVEMBER \u2014 27 MORE DATED STORIES",
           font=f_sec, fill=NAVY)
    d.line([ax0, by + 20, W - 8, by + 20], fill=NAVY, width=1)
    col_w = (W - 8 - ax0) // 2
    for j, (num, text) in enumerate(ALSO):
        col = j // 14
        row = j % 14
        ax = ax0 + col * col_w
        ayy = by + 26 + row * 10
        d.text((ax, ayy), "%d." % num, font=f_also_b, fill=RED)
        shown = text
        while (d.textlength(shown, font=f_also) > col_w - 24
               and len(shown) > 10):
            shown = shown[:-4] + "\u2026" if not shown.endswith("\u2026") \
                else shown[:-5] + "\u2026"
        d.text((ax + 22, ayy), shown, font=f_also, fill=INK)

    # ---- DATE CHECK ----
    cy = 910
    d.rectangle([8, cy, W - 8, cy + 42], fill=(233, 226, 208),
                outline=NAVY, width=1)
    d.text((16, cy + 3),
           "DATE CHECK \u2014 big stories LEFT OUT because they broke on other days:",
           font=f_sec, fill=NAVY)
    d.text((16, cy + 17),
           "Taiwan elections \u2014 Sat 28 Nov  \u00b7  Victoria election \u2014 Sat 28 Nov  "
           "\u00b7  LA M5.0 quake \u2014 Sat 28 Nov  \u00b7  Kamchatka quake \u2014 Sat 28 Nov  "
           "\u00b7  Black Friday sales \u2014 Fri 27 Nov",
           font=f_check, fill=INK)
    d.text((16, cy + 30),
           "Macy's parade do-over \u2014 Sat 28 Nov  \u00b7  Libertadores final \u2014 Sat 28 Nov  "
           "\u00b7  MSF Gaza deaths \u2014 Fri 27 Nov  \u00b7  Niger Sanam attack \u2014 Thu 26 Nov  "
           "\u00b7  Duterte trial opens Mon 30 Nov",
           font=f_check, fill=INK)

    # ---- legend ----
    ly = 958
    d.text((16, ly),
           "HOW SURE:  CONFIRMED \u2014 2+ outlets  \u00b7  OFFICIAL \u2014 an authority's own word  "
           "\u00b7  REPORTED \u2014 one credible outlet  \u00b7  CLAIM \u2014 one side's account, attributed",
           font=f_check, fill=GREY)

    # ---- footer ----
    fy = H - 26
    d.rectangle([0, fy, W, H], fill=NAVY)
    foot = ("SUNDAY 29 NOVEMBER 2026  \u00b7  All 40 stories happened or were "
            "first reported on 29 Nov 2026  \u00b7  Sources: Reuters, AP, AFP, "
            "BBC, Al Jazeera, Guardian, Xinhua, El Pa\u00eds, NASA, USGS, APS, F1")
    d.text((16, fy + 7), foot, font=f_foot, fill=WHITE)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    if size > 1048576:
        img.save(out, "JPEG", quality=88, optimize=True)
        size = os.path.getsize(out)
    if size > 1048576:
        img.save(out, "JPEG", quality=80, optimize=True)
        size = os.path.getsize(out)
    print("wrote %s %d bytes %s" % (out, size, img.size))


if __name__ == "__main__":
    main()
