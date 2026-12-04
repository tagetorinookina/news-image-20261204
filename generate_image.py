#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news summary image (1024x1024).

Layout: a dotted world map (land grid rasterised from Natural Earth
country polygons) with numbered badges + emoji for the six main
stories, six story cards under the map, then 28 one-line briefs.
Pure Pillow drawing, no randomness: two runs are byte-identical.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (12, 20, 36)
PANEL = (19, 30, 52)
PANEL_EDGE = (52, 74, 110)
CREAM = (244, 241, 230)
MUTED = (159, 180, 200)
GOLD = (242, 193, 78)
DOT = (70, 104, 156)
BADGE = (228, 87, 46)
WHITE = (255, 255, 255)

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

# Land grid, 122 cols x 43 rows. Cell (c, r) centre is
# lon = -180 + (c + .5) * 360 / 122, lat = 84 - (r + .5) * 144 / 43.
LAND = (
    "................................########.....########.....................................................................",
    ".........................#...##.###...################...........###.........................###..........................",
    ".....................##.#.##..#.##.......#############...........................##.........########........##............",
    "..................##.####..#..#####.......###########..........................#....#####################...###...........",
    ".....################.##.....#..#..###......########...............#######........#.##################################.###",
    "###.############################....##.#...#####.....###.........###..###..###############################################",
    ".....#########################.....#..#.....###................####.################################################.####.",
    ".......##.....###############.....####.#.......................#.##..########################################...#..#......",
    "......#.........################...######..................#.....#..#######################################.......##......",
    "................#.###############.########................####################################################....#.......",
    "..................#####################..##.................#################################################.............",
    "...................#####################.....................####.#####.#.###..#############################..............",
    "...................##################.....................####...#.###.....##..##########################...##............",
    "...................#################......................###.....#.#.########.######################..#....#.............",
    "....................###############.........................#####.......##############################..#.###.............",
    ".....................#############........................########..#....#############################...#................",
    "......................#######....#.......................####################.########################....................",
    "........................####.....#......................#################.####...##.#################.....................",
    ".........................###....#.#....................##################.#######...###############.......................",
    "..........................###.#.....##..................##################.#####......####...####.........................",
    ".............................####......................#######################........##......####........................",
    "................................#......................#####################...........#......#.##.....#..................",
    ".................................#######.................#####################..........#.....#........#..................",
    "...................................########...............###..##############................#.#....#.....................",
    "..................................##########....................############..................##...##.....................",
    "..................................############..................###########....................#..#####..#................",
    ".................................###############.................#########......................#..........###..#.........",
    "..................................###############................#########........................##........###...........",
    "...................................#############..................#########...............................................",
    "...................................#############.................##########..#.........................#.##..#.......#....",
    ".....................................###########.................########...##........................#########..........#",
    ".....................................##########...................#######...#.......................############..........",
    ".....................................########.....................#######...#.......................#############.........",
    ".....................................########.....................######............................#############.........",
    ".....................................#######.......................####.............................#####.#######.........",
    ".....................................####...........................................................#......#####..........",
    "....................................#####....................................................................##.........#.",
    "....................................###.......................................................................#........#..",
    "....................................###...............................................................................#...",
    "...................................####...................................................................................",
    "...................................###..#.................................................................................",
    ".....................................##...................................................................................",
    "..........................................................................................................................",
)
COLS = 122
ROWS = 43
MAP_X = 30
MAP_Y = 110
PITCH = 8
LAT_TOP, LAT_SPAN = 84.0, 144.0


def proj(lon, lat):
    fx = (lon + 180.0) / 360.0 * COLS - 0.5
    fy = (LAT_TOP - lat) / LAT_SPAN * ROWS - 0.5
    return MAP_X + fx * PITCH, MAP_Y + fy * PITCH


def font(path, size):
    return ImageFont.truetype(path, size)


_emoji_cache = {}


def emoji_tile(draw_img, char, px):
    """Render one colour emoji at its native strike size, scaled to px."""
    if char not in _emoji_cache:
        ef = ImageFont.truetype(EMOJI, 109)
        tile = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((8, 8), char, font=ef, embedded_color=True)
        box = tile.getbbox()
        tile = tile.crop(box) if box else tile
        _emoji_cache[char] = tile
    src = _emoji_cache[char]
    w, h = src.size
    scale = px / max(w, h)
    return src.resize((max(1, round(w * scale)), max(1, round(h * scale))),
                      Image.LANCZOS)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


MAIN = [
    ("💥", "SAROV, RUSSIA", 43.3, 54.9, (30, -8),
     "Explosion at nuclear weapons centre kills 5; officials say no threat"),
    ("⚖️", "WASHINGTON, USA", -77.0, 38.9, (32, 18),
     "Ex-Trump adviser John Bolton jailed 6 months over classified material"),
    ("🔥", "JAYAPURA, INDONESIA", 140.7, -2.5, (-32, 12),
     "Riots linked to Papua independence movement kill at least 64"),
    ("🗳️", "CARACAS, VENEZUELA", -66.9, 10.5, (30, 20),
     "Opposition figure González returns from exile after Maduro crackdown"),
    ("🌍", "OTTAWA, CANADA", -75.7, 45.4, (-30, -20),
     "Carney ditches 2030 emissions target as House fast-tracks infrastructure"),
    ("✈️", "HAVANA, CUBA", -82.4, 23.1, (-32, 16),
     "Cuba condemns mystery planes dropping leaflets over Havana"),
]

BRIEFS = [
    "Trump defends Nvidia CEO Huang after Congress grilling",
    "Nvidia shares tumble as US markets slide on AI concerns",
    "Surprise 6,000 fall in US jobs in November before Fed call",
    "Trump posthumously pardons jazz legend Billie Holiday",
    "Second US judge blocks Trump's plan for a giant arch",
    "Supreme Court won't halt Fort Hood attacker's execution",
    "Billionaire count hits record; wealth near $20tn — UBS",
    "Botswana's 1,098-carat diamond to tour world before auction",
    "UK, France: Russia's Burnham–Macron call claim 'a new low'",
    "Wall Street to launch all-night share trading from Sunday",
    "Remains of 21 more infants at ex mother-and-baby home",
    "Girl dies after Channel small-boat crossing attempt",
    "Man jailed for murder copying the Dexter TV show",
    "£12m lottery prize claimed 6 months after ticket binned",
    "Ex-husband, in-laws guilty of Abby Choi murder — Hong Kong",
    "Thousands hunt shipwreck goods washed up on Cuban beach",
    "Barbados honours the enslaved at Newton memorial",
    "France returns 6 Indigenous remains kept in 'human zoo'",
    "Kenya reserve head arrested after 17 black rhinos die",
    "Gambia votes with marbles, bells and metal drums",
    "Nearly 30m Americans lack health insurance in 2026 — CDC",
    "Colombia arrests 3 over bomb attacks on media outlets",
    "Trump joins TSMC Arizona groundbreaking; $100bn boost",
    "Outgoing ECB chief Lagarde to head World Economic Forum",
    "Iran hosts ECO summit, seeks collective cooperation",
    "Uzbek president's daughter elected ruling party leader",
    "Hamilton urges urgent flood relief effort for Gaza",
    "Activists open spoof Ray-Ban store in Meta glasses protest",
]


def draw_badge(img, draw, cx, cy, number, emoji, emoji_px=25):
    r = 13
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BADGE,
                 outline=WHITE, width=2)
    nf = font(BOLD, 15)
    label = str(number)
    tw = draw.textlength(label, font=nf)
    draw.text((cx - tw / 2, cy - 9), label, font=nf, fill=WHITE)
    tile = emoji_tile(img, emoji, emoji_px)
    img.paste(tile, (round(cx + r + 5), round(cy - tile.size[1] / 2)),
              tile)


def build():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    # Header
    draw.text((36, 28), "WORLD NEWS IN ONE IMAGE", font=font(BOLD, 37),
              fill=CREAM)
    date_f = font(BOLD, 26)
    date_text = "4 DECEMBER 2026"
    dw = draw.textlength(date_text, font=date_f)
    draw.text((W - 36 - dw, 30), date_text, font=date_f, fill=GOLD)
    day_f = font(SANS, 17)
    day_text = "FRIDAY · 34 STORIES"
    dw2 = draw.textlength(day_text, font=day_f)
    draw.text((W - 36 - dw2, 66), day_text, font=day_f, fill=MUTED)
    draw.text((36, 70), "The day's world, summed up in a single frame",
              font=font(SANS, 17), fill=MUTED)
    draw.line([36, 100, W - 36, 100], fill=GOLD, width=3)

    # Dotted world map
    for r, row in enumerate(LAND):
        for c, cell in enumerate(row):
            if cell == "#":
                x = MAP_X + c * PITCH
                y = MAP_Y + r * PITCH
                draw.ellipse([x - 2.2, y - 2.2, x + 2.2, y + 2.2], fill=DOT)

    # Markers: true point, leader tick, badge + emoji
    for idx, (emoji, _place, lon, lat, (dx, dy), _head) in enumerate(MAIN, 1):
        px, py = proj(lon, lat)
        bx, by = px + dx, py + dy
        draw.line([px, py, bx, by], fill=GOLD, width=2)
        draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=WHITE)
        draw_badge(img, draw, bx, by, idx, emoji)
        draw = ImageDraw.Draw(img)

    # Main story cards: 3 across, 2 rows
    draw.text((36, 466), "TOP STORIES", font=font(BOLD, 19), fill=GOLD)
    card_w, card_h, gap = 312, 104, 8
    place_f, head_f = font(BOLD, 16), font(SANS, 15.5)
    for i, (emoji, place, _lon, _lat, _off, head) in enumerate(MAIN):
        col, rowi = i % 3, i // 3
        x = 36 + col * (card_w + gap)
        y = 492 + rowi * (card_h + gap)
        draw.rounded_rectangle([x, y, x + card_w, y + card_h], radius=10,
                               fill=PANEL, outline=PANEL_EDGE, width=1)
        draw_badge(img, draw, x + 24, y + 24, i + 1, emoji, emoji_px=23)
        draw = ImageDraw.Draw(img)
        draw.text((x + 78, y + 13), place, font=place_f, fill=CREAM)
        lines = wrap(draw, head, head_f, card_w - 24)[:3]
        for j, line in enumerate(lines):
            draw.text((x + 12, y + 42 + j * 19), line, font=head_f,
                      fill=(232, 236, 240))

    # One-line briefs: 2 columns x 14 rows
    draw.text((36, 724), "MORE HEADLINES", font=font(BOLD, 19), fill=GOLD)
    brief_f = font(SANS, 13.5)
    num_f = font(BOLD, 13.5)
    for i, brief in enumerate(BRIEFS):
        col, rowi = i // 14, i % 14
        x = 36 + col * 494
        y = 750 + rowi * 16.6
        num = str(i + 7)
        draw.text((x, y), num, font=num_f, fill=GOLD)
        nw = draw.textlength(num, font=num_f)
        text = brief
        if draw.textlength(text, font=brief_f) > 452 - nw:
            words = text.split()
            text = ""
            for word in words:
                trial = word if not text else text + " " + word
                if draw.textlength(trial + "…", font=brief_f) > 452 - nw:
                    break
                text = trial
            text += "…"
        draw.text((x + nw + 7, y), text, font=brief_f, fill=(214, 222, 230))

    # Footer
    draw.line([36, 988, W - 36, 988], fill=PANEL_EDGE, width=1)
    draw.text((36, 996),
              "Sources: BBC · The Guardian · Al Jazeera — every story dated "
              "Friday, 4 December 2026",
              font=font(SANS, 13), fill=MUTED)
    return img


if __name__ == "__main__":
    build().save("image.png")
    print("wrote image.png")
