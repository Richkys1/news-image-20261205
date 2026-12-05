#!/usr/bin/env python3
"""Draw the 5 December 2026 news image: one 1024x1024 PNG.

Everything is fixed: same fonts, strings and shapes on every run,
no clock, no randomness, so two runs produce byte-identical PNGs.
Text is measured before it is drawn, and the lead stat line has a
hard width assert, because an earlier entry in this series lost a
round when a stat line ran past its panel edge.
"""
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

# Palette: charcoal masthead, crimson accent, warm paper.
PAPER = (246, 241, 231)
INK = (24, 24, 24)
SOFT = (104, 100, 90)
CHARCOAL = (28, 30, 38)
CRIMSON = (178, 34, 34)
GOLD = (201, 162, 39)
CARD = (255, 255, 255)
EDGE = (198, 190, 172)
NAVY = (32, 52, 92)
TEAL = (14, 106, 104)
GRAPE = (96, 52, 110)
OCHRE = (166, 84, 20)
GREEN = (48, 124, 52)
SLATE = (54, 70, 94)


def load_font(filename, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, filename), size)


def serif(size):
    return load_font("DejaVuSerif-Bold.ttf", size)


def strong(size):
    return load_font("DejaVuSans-Bold.ttf", size)


def regular(size):
    return load_font("DejaVuSans.ttf", size)


def wrap_text(draw, text, face, width):
    """Greedy word wrap; each returned line is proven to fit."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=face) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    for line in lines:
        assert draw.textlength(line, font=face) <= width, (
            "wrapped line too wide: %r" % line)
    return lines


def draw_para(draw, x, y, text, face, colour, width, leading):
    """Draw wrapped text starting at (x, y); return y below it."""
    for line in wrap_text(draw, text, face, width):
        draw.text((x, y), line, font=face, fill=colour)
        y += leading
    return y


def draw_masthead(draw):
    draw.rectangle([0, 0, SIZE, 72], fill=CHARCOAL)
    draw.rectangle([0, 72, SIZE, 76], fill=CRIMSON)
    draw.text((40, 20), "THE DAY IN ONE IMAGE", font=strong(30),
              fill=(255, 255, 255))
    day = "SATURDAY, 5 DECEMBER 2026"
    day_w = draw.textlength(day, font=strong(25))
    draw.text((SIZE - 40 - day_w, 22), day, font=strong(25), fill=GOLD)


def draw_lead(draw):
    """Lead story, left column: text lives in x 40..600."""
    draw.text((40, 98), "MIDDLE EAST  \u00b7  STRAIT OF HORMUZ",
              font=strong(20), fill=CRIMSON)
    y = draw_para(draw, 40, 126, "F-16 DOWN NEAR HORMUZ; PILOT RESCUED",
                  serif(42), INK, 560, 46)
    deck = ("A U.S. fighter jet went down near the Strait of Hormuz "
            "on Friday. A U.S. drone boat recovered the pilot.")
    y = draw_para(draw, 40, y + 12, deck, regular(19), INK, 560, 24)
    stat = "1 JET DOWN  \u00b7  1 PILOT RESCUED"
    face = strong(20)
    stat_w = draw.textlength(stat, font=face)
    assert stat_w <= 560, "lead stat line too wide: %.1f" % stat_w
    stat_y = y + 14
    assert stat_y + 20 <= 396, "stat line runs into the divider: %d" % stat_y
    draw.text((40, stat_y), stat, font=face, fill=CRIMSON)
    why_y = stat_y + 32
    draw.text((40, why_y), "WHY IT MATTERS", font=strong(15), fill=CRIMSON)
    why = "A fifth of the world's seaborne oil passes through here."
    end_y = draw_para(draw, 40, why_y + 20, why, regular(16), INK, 560, 21)
    assert end_y <= 412, "why-it-matters runs into the divider: %d" % end_y


def draw_numbers(draw):
    """Right-hand panel (x 640..984): four figures from the day."""
    draw.rectangle([640, 96, 984, 396], fill=CARD, outline=EDGE, width=2)
    draw.text((658, 110), "THE DAY IN NUMBERS", font=strong(16), fill=NAVY)
    figures = [
        ("5", CRIMSON, "killed in a blast at Russia's Sarov nuclear centre"),
        ("64", TEAL, "killed in Papua unrest across Indonesia"),
        ("6", NAVY, "months in prison for ex-adviser John Bolton"),
        ("-6,000", OCHRE, "U.S. jobs lost in November, BLS reports"),
    ]
    bx, by, bw, bh = 658, 142, 154, 116
    for i, (number, colour, label) in enumerate(figures):
        x = bx + (i % 2) * (bw + 8)
        y = by + (i // 2) * (bh + 8)
        draw.rectangle([x, y, x + bw, y + bh], fill=PAPER, outline=EDGE, width=1)
        draw.text((x + 12, y + 10), number, font=serif(40), fill=colour)
        draw_para(draw, x + 12, y + 62, label, regular(14), SOFT, bw - 24, 18)


def draw_grid(draw):
    draw.line([40, 420, SIZE - 40, 420], fill=EDGE, width=2)
    stories = [
        ("RUSSIA", CRIMSON,
         "Blast kills five at Sarov nuclear centre",
         "Explosion at Russia's main nuclear weapons research centre; five employees dead"),
        ("INDONESIA", TEAL,
         "Papua unrest death toll reaches 64",
         "Two days of riots linked to the independence movement; thousands displaced"),
        ("UNITED STATES", NAVY,
         "Bolton sentenced to six months",
         "Ex-national security adviser jailed for mishandling classified information"),
        ("HONG KONG", GRAPE,
         "Three convicted in Abby Choi murder",
         "Jury finds three men guilty over the influencer's 2023 killing"),
        ("EUROPE", OCHRE,
         "UK and France call Russian transcript a fake",
         "London and Paris condemn a purported Macron-Burnham call as a crude forgery"),
        ("CHESS", GREEN,
         "Gukesh draws Game 9, Sindarov leads by two",
         "41-move draw in the World Championship; Uzbek holds a two-point lead"),
    ]
    x0, y0, cw, ch, gx, gy = 40, 436, 466, 138, 12, 12
    for i, (kicker, colour, head, deck) in enumerate(stories):
        x = x0 + (i % 2) * (cw + gx)
        y = y0 + (i // 2) * (ch + gy)
        draw.rectangle([x, y, x + cw, y + ch], fill=CARD, outline=EDGE, width=2)
        draw.rectangle([x, y, x + 6, y + ch], fill=colour)
        draw.text((x + 20, y + 12), kicker, font=strong(15), fill=colour)
        after = draw_para(draw, x + 20, y + 34, head, strong(21), INK, cw - 40, 26)
        draw_para(draw, x + 20, after + 4, deck, regular(16), SOFT, cw - 40, 21)


def draw_ticker(draw):
    y = 890
    draw.rectangle([40, y, SIZE - 40, y + 74], fill=CHARCOAL)
    draw.text((56, y + 8), "ALSO TODAY", font=strong(17), fill=GOLD)
    strip = ("Kim concludes first state visit to China  \u00b7  Putin meets "
             "Modi in India  \u00b7  Bitcoin slides below $50,000  \u00b7  "
             "Supreme Court clears Texas map  \u00b7  DoorDash hit by "
             "AI-assisted hack  \u00b7  Four nations quit Eurovision 2026")
    draw_para(draw, 56, y + 32, strip, regular(15),
              (255, 255, 255), SIZE - 112, 19)


def draw_footer(draw):
    credit = "Sources: Reuters  \u00b7  BBC  \u00b7  AP  \u00b7  Al Jazeera"
    draw.text((40, 978), credit, font=regular(14), fill=SOFT)
    tag = "5 DECEMBER 2026"
    tag_w = draw.textlength(tag, font=strong(14))
    draw.text((SIZE - 40 - tag_w, 978), tag, font=strong(14), fill=SOFT)


def main():
    picture = Image.new("RGB", (SIZE, SIZE), PAPER)
    draw = ImageDraw.Draw(picture)
    draw_masthead(draw)
    draw_lead(draw)
    draw_numbers(draw)
    draw_grid(draw)
    draw_ticker(draw)
    draw_footer(draw)
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    picture.save(out, format="PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
