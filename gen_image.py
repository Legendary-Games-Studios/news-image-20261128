"""Draw one image that sums up the world news of Saturday 28 November 2026.

The picture is built for a reader who missed the day: a masthead that names the
date, one lead story, a strip of the day's numbers, twelve short story cards
ordered by region, a line of further items and a note on which stories were left
out because they belong to another day.

Run:  python3 gen_image.py  ->  entry.png (1024x1024, PNG)
"""

from PIL import Image, ImageDraw, ImageFont

SIDE = 1024
PAPER = (243, 239, 230)
INK = (17, 19, 25)
MUTED = (95, 99, 109)
RED = (170, 38, 34)
RULE = (198, 191, 178)
TINT = (232, 226, 214)

FONTS = "/usr/share/fonts/truetype/dejavu/"
SERIF_BOLD = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"
SANS_BOLD = "DejaVuSans-Bold.ttf"
COND_BOLD = "DejaVuSansCondensed-Bold.ttf"


def font(name, size):
    return ImageFont.truetype(FONTS + name, size)


# ---------------------------------------------------------------- the day's news

LEAD = {
    "tag": "LEAD \u00b7 IRAN WAR \u00b7 DAY 272",
    "head": "The Gulf stays shut",
    "body": (
        "Brent holds near $95 a barrel as traffic through the Strait of Hormuz runs at "
        "about one ship a day against eighty before the war. Italy says the drone that "
        "killed two of its technicians in Kuwait was made in Iran; Tehran denies it."
    ),
}

# A small honest chart of the lead story: what traffic the strait carries now.
CHART = {
    "title": "SHIPS A DAY THROUGH HORMUZ",
    "bars": [("85", "before the war", 85), ("1", "on 28 November", 1)],
}

LEAD_STATS = [("$95.44", "Brent crude at the close"), ("272", "days the strait has been shut")]

STATS = [
    ("400,000", "still without power in the US after the storm"),
    ("$13.1bn", "US online spend on Black Friday, up 11%"),
    ("14,000", "fled Sudan's Blue Nile for South Sudan in a week"),
    ("587m", "yuan in bribes, the fall of a Chinese ex-governor"),
    ("1.14", "Japan's fertility rate, a record low"),
    ("15", "wounded in a strike on Yemen's capital"),
]

CARDS = [
    ("YEMEN", "Mocha power station hit in coalition strikes",
     "Houthis report the Red Sea port ablaze; the government says it struck Taiz."),
    ("GAZA", "Two MSF guards killed at a clinic",
     "MSF calls it a direct attack; Israel says the men were Hamas fighters."),
    ("SPAIN", "Spain votes tomorrow, with Vox at the door",
     "Polls put the PP near 31% and Vox near 18%, enough together for a majority."),
    ("ALBANIA", "Petrol bombs in Tirana on Independence Day",
     "Students demanding Edi Rama resign fight police; water cannon, tear gas."),
    ("UNITED STATES", "A state of emergency after the storm",
     "Virginia joins New Jersey and New York; Pennsylvania still has the most outages."),
    ("SUDAN", "Army retakes Maqanza in Blue Nile",
     "Clashes with the Rapid Support Forces as refugees cross into South Sudan."),
    ("ETHIOPIA", "Federal and Tigrayan forces fight near Eritrea",
     "Both sides report fighting along the northern border, close to Eritrea."),
    ("CHINA", "Death sentence for a former governor",
     "Lan Tianli of Guangxi took 587 million yuan and gets a two-year reprieve."),
    ("AUSTRALIA", "Coalition poised to take Victoria",
     "Labor, twelve years in power, faces defeat in the state election."),
]

ALSO = [
    "RUSSIA \u00b7 jet-fuel exports banned to March 2027",
    "BRITAIN \u00b7 benefit systems offline after a cyber incident",
    "JAPAN \u00b7 a \u00a510m payment per third child proposed, near $62,700",
    "MECCA PACT \u00b7 T\u00fcrkiye, Pakistan and Saudi Arabia agree a joint command in principle",
    "GULF OF OMAN \u00b7 US forces disable a bulk carrier accused of running the blockade",
    "TECH \u00b7 42 attorneys general move to block the Character.AI sale",
    "CANADA \u00b7 the Supreme Court upholds most of Quebec's secularism law",
    "MARKETS \u00b7 chips lift the Nasdaq 1.1%; Nvidia slips on Blackwell chips seen in Shanghai",
    "NAMIBIA \u00b7 $2.9bn of rail planned to Walvis Bay",
    "SPORT \u00b7 Marc M\u00e1rquez retires after an eighth title; Anita DeFrantz of the IOC dies at 74",
]

LEFT_OUT = (
    "Left out, though tempting: the EU summit's Ukraine-loan deadlock, New Zealand's hung parliament and the "
    "storm's landfall were all 27 November. Spain's result comes only after polls close on the 29th."
)


# ---------------------------------------------------------------- drawing helpers

def wrap(draw, text, fnt, max_width):
    """Break text into lines that fit max_width."""
    lines, line = [], ""
    for word in text.split():
        trial = word if not line else line + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def paragraph(draw, x, y, text, fnt, max_width, fill=INK, leading=None):
    leading = leading or int(fnt.size * 1.32)
    return draw_lines(draw, x, y, wrap(draw, text, fnt, max_width), fnt, fill, leading)


def fit_lines(draw, text, fnt, max_width, max_lines):
    """Wrap text, trimming whole words until it fits max_lines."""
    lines = wrap(draw, text, fnt, max_width)
    while len(lines) > max_lines:
        words = " ".join(lines).split()
        words.pop()
        lines = wrap(draw, " ".join(words) + "\u2026", fnt, max_width)
    return lines


def fit_font(draw, text, name, size, max_width, floor=12):
    """Largest font at or below size whose text fits max_width on one line."""
    while size > floor and draw.textlength(text, font=font(name, size)) > max_width:
        size -= 1
    return font(name, size)


def line_height(draw, fnt):
    box = draw.textbbox((0, 0), "Ag", font=fnt)
    return box[3] - box[1]


def rule(draw, x0, y0, x1, y1, fill=RULE, width=1):
    draw.line([(x0, y0), (x1, y1)], fill=fill, width=width)


# ---------------------------------------------------------------- the page

def build():
    img = Image.new("RGB", (SIDE, SIDE), PAPER)
    d = ImageDraw.Draw(img)
    margin = 38
    col_gap = 16
    inner = SIDE - 2 * margin

    # ---- masthead
    y = 22
    f_kick = font(SANS_BOLD, 14)
    d.text((margin, y), "WORLD NEWS \u00b7 ONE PAGE", font=f_kick, fill=RED)
    right = "SATURDAY \u00b7 CUT-OFF 20:00 UTC \u00b7 20 STORIES \u00b7 5 REGIONS"
    d.text((SIDE - margin - d.textlength(right, font=f_kick), y), right, font=f_kick, fill=MUTED)
    y += 22
    rule(d, margin, y, SIDE - margin, y, INK, 3)
    y += 10

    f_date = font(SERIF_BOLD, 88)
    d.text((margin - 3, y), "28 NOV 2026", font=f_date, fill=INK)
    y += line_height(d, f_date) + 20
    rule(d, margin, y, SIDE - margin, y, RED, 2)
    y += 9
    f_sub = fit_font(d, "The world on Saturday: war in the Gulf, a storm's aftermath, a continent voting",
                     SERIF, 22, inner)
    d.text((margin, y), "The world on Saturday: war in the Gulf, a storm's aftermath, a continent voting",
           font=f_sub, fill=INK)
    y += line_height(d, f_sub) + 14
    rule(d, margin, y, SIDE - margin, y, RULE, 1)
    print("masthead ->", y)
    y += 14

    # ---- lead block: story on the left, three numbers on the right
    lead_w = 612
    f_tag = font(SANS_BOLD, 13)
    d.text((margin, y), LEAD["tag"], font=f_tag, fill=RED)
    y += 20
    f_head = font(SERIF_BOLD, 46)
    head_y = y
    for line in wrap(d, LEAD["head"], f_head, lead_w):
        d.text((margin, head_y), line, font=f_head, fill=INK)
        head_y += line_height(d, f_head) + 6
    body_y = head_y + 6
    f_body = font(SANS, 15)
    body_y = draw_lines(d, margin, body_y,
                        fit_lines(d, LEAD["body"], f_body, lead_w, 3), f_body, MUTED, 20)

    # the lead's chart and its two numbers, to the right
    sx = margin + lead_w + 34
    sw = SIDE - margin - sx
    sy = y - 20
    f_chart = font(SANS_BOLD, 10)
    f_barn = font(SANS_BOLD, 11)
    f_barl = font(SANS, 10)
    d.text((sx, sy), CHART["title"], font=f_chart, fill=MUTED)
    sy += 16
    longest = max(value for _, _, value in CHART["bars"])
    bar_max = sw - 46
    for figure, label, value in CHART["bars"]:
        width = max(4, int(bar_max * value / longest))
        colour = RED if value == longest else RED
        d.text((sx, sy), figure, font=f_barn, fill=INK)
        d.rectangle([sx + 24, sy + 1, sx + 24 + width, sy + 11], fill=(176, 42, 38) if value != longest else (120, 124, 132))
        sy += 14
        d.text((sx + 24, sy), label, font=f_barl, fill=MUTED)
        sy += 15
    sy += 4
    f_num = font(SERIF_BOLD, 30)
    f_lab = font(SANS, 12)
    for value, label in LEAD_STATS:
        d.text((sx, sy), value, font=f_num, fill=RED)
        sy += line_height(d, f_num) + 2
        sy = draw_lines(d, sx, sy, fit_lines(d, label, f_lab, sw, 2), f_lab, INK, 15) + 6
    y = max(body_y, sy) + 8
    rule(d, margin, y, SIDE - margin, y, INK, 2)
    print("lead ->", y)
    y += 11

    # ---- strip of the day's numbers
    f_stat_n = font(SERIF_BOLD, 30)
    f_stat_l = font(SANS, 11)
    tile_w = (inner - 5 * 8) / 6
    num_lh = line_height(d, f_stat_n)
    lab_lh = 14
    labels = [fit_lines(d, label, f_stat_l, tile_w - 16, 3) for _, label in STATS]
    tile_h = 8 + num_lh + 4 + max(len(l) for l in labels) * lab_lh + 8
    for i, (value, _) in enumerate(STATS):
        tx = margin + i * (tile_w + 8)
        d.rectangle([tx, y, tx + tile_w, y + tile_h], fill=TINT)
        d.text((tx + 8, y + 7), value, font=f_stat_n, fill=INK)
        ly = y + 7 + num_lh + 4
        for line in labels[i]:
            d.text((tx + 8, ly), line, font=f_stat_l, fill=MUTED)
            ly += lab_lh
    y += tile_h + 12
    rule(d, margin, y, SIDE - margin, y, INK, 2)
    print("stats ->", y)
    y += 11

    # ---- twelve story cards, three across
    f_card_tag = font(SANS_BOLD, 11)
    f_card_head = font(SANS_BOLD, 20)
    f_card_body = font(SANS, 13)
    cols = 3
    card_w = (inner - (cols - 1) * col_gap) / cols
    head_lh = line_height(d, f_card_head) + 4
    rows = len(CARDS) // cols
    cy = y
    for row in range(rows):
        for col in range(cols):
            region, head, detail = CARDS[row * cols + col]
            cx = margin + col * (card_w + col_gap)
            ty = cy
            d.text((cx, ty), region, font=f_card_tag, fill=RED)
            ty += 15
            for line in fit_lines(d, head, f_card_head, card_w, 2):
                d.text((cx, ty), line, font=f_card_head, fill=INK)
                ty += head_lh
            ty += 2
            draw_lines(d, cx, ty, fit_lines(d, detail, f_card_body, card_w, 2), f_card_body, MUTED, 16)
        cy += 15 + 2 * head_lh + 2 + 2 * 16 + 7
    y = cy - 2
    rule(d, margin, y, SIDE - margin, y, INK, 2)
    print("cards ->", y)
    y += 12

    # ---- further items, two columns
    f_also = font(SANS, 12)
    d.text((margin, y), "ALSO ON THE DAY", font=font(SANS_BOLD, 11), fill=RED)
    y += 15
    y = draw_lines(d, margin, y, wrap(d, "  \u00b7  ".join(ALSO), f_also, inner), f_also, INK, 13)
    print("also ->", y)
    y += 0

    # ---- footer: the date check and the sources
    f_note = font(SERIF, 12)
    f_src = font(SANS, 10)
    sunk = draw_lines  # keep the note and the sources from touching
    box_top = SIDE - margin - 58
    d.rectangle([margin, box_top, SIDE - margin, SIDE - margin], outline=RULE, width=1)
    note_end = sunk(d, margin + 10, box_top + 7,
                    wrap(d, LEFT_OUT, f_note, inner - 20), f_note, MUTED, 14)
    src = "Compiled 28 November 2026 from Reuters, AP, Anadolu, Al Jazeera, CBS News, CNBC, The Guardian and ABC."
    d.text((margin + 10, max(note_end + 2, SIDE - margin - 16)), src, font=f_src, fill=MUTED)

    if y > box_top - 2:
        raise SystemExit("content ends at %d, over the footer box at %d" % (y, box_top))

    img.save("entry.png", "PNG")
    return img


if __name__ == "__main__":
    build()
