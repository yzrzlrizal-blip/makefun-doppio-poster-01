#!/usr/bin/env python3
"""Render the Doppio poster (1200x675 PNG) for the make.fun bounty.

Draws the official Doppio logo from its SVG geometry (two circles + the
" Doppio" wordmark in Outfit 700, text in #F3EEE9 on the dark background,
second "p" in #F0664A), then a poster about Doppio: AI note taker for
meetings in 60+ languages, no bot joins, audio never kept.

Facts shown are only the ones the bounty brief lists. No invented
features or prices. Output: poster.png next to this script.
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUTFIT = "/tmp/Outfit-VF.ttf"  # Outfit variable font, fetched from Google Fonts
BENGALI = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
CJK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
DEJAVU_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

W, H = 1200, 675
CREAM = (243, 238, 233)
PLUM = (59, 44, 86)
ORANGE = (240, 102, 74)
PEACH = (244, 164, 126)
INK = (23, 16, 34)
MUTED = (201, 191, 214)
CARD_INK = (38, 28, 56)


def outfit(size, weight=400):
    f = ImageFont.truetype(OUTFIT, size)
    f.set_variation_by_axes([weight])
    return f


def logo(scale=2):
    """Official Doppio logo, rendered from the brief's SVG geometry.

    viewBox 0 0 330 100: plum circle (42,46,r26), orange circle (62,58,r22)
    with a peach overlap clipped to the plum circle, wordmark at x=100 y=68,
    Outfit 700 size 50, "Dop" plum + "p" orange + "io" plum. On a dark
    background the plum text becomes cream (#F3EEE9).
    """
    s = scale
    img = Image.new("RGBA", (330 * s, 100 * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([(42 - 26) * s, (46 - 26) * s, (42 + 26) * s, (46 + 26) * s],
              fill=PLUM + (255,))
    d.ellipse([(62 - 22) * s, (58 - 22) * s, (62 + 22) * s, (58 + 22) * s],
              fill=ORANGE + (255,))
    # Peach overlap: orange circle clipped to the plum circle.
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([(42 - 26) * s, (46 - 26) * s, (42 + 26) * s, (46 + 26) * s],
               fill=255)
    peach = Image.new("RGBA", img.size, (0, 0, 0, 0))
    pd = ImageDraw.Draw(peach)
    pd.ellipse([(62 - 22) * s, (58 - 22) * s, (62 + 22) * s, (58 + 22) * s],
               fill=PEACH + (255,))
    img.paste(peach, (0, 0), mask)
    font = outfit(50 * s, 700)
    d.text((100 * s, 68 * s), "Dop", font=font, fill=CREAM + (255,),
           anchor="ls")
    w_dop = d.textlength("Dop", font=font)
    d.text((100 * s + w_dop, 68 * s), "p", font=font, fill=ORANGE + (255,),
           anchor="ls")
    w_p = d.textlength("p", font=font)
    d.text((100 * s + w_dop + w_p, 68 * s), "io", font=font,
           fill=CREAM + (255,), anchor="ls")
    return img


def gradient(w, h, top, bottom):
    base = Image.new("RGB", (1, h))
    px = base.load()
    for y in range(h):
        t = y / max(h - 1, 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t)
                         for i in range(3))
    return base.resize((w, h))


def glow(canvas, cx, cy, r, color, alpha):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.55))
    canvas.alpha_composite(layer)


def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(" "), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def main():
    img = gradient(W, H, (43, 27, 62), (23, 16, 42)).convert("RGBA")
    glow(img, 1080, 60, 260, (240, 102, 74), 46)
    glow(img, 120, 640, 300, (122, 92, 255), 34)
    glow(img, 640, 330, 200, (244, 164, 126), 18)
    d = ImageDraw.Draw(img)

    # Official logo, top left.
    lg = logo(2).resize((330, 100), Image.LANCZOS)
    img.paste(lg, (56, 44), lg)

    # Headline.
    d.text((56, 200), "Meetings, noted.", font=outfit(68, 700),
           fill=CREAM)
    d.text((56, 288), "in ", font=outfit(68, 700), fill=CREAM)
    w_in = d.textlength("in ", font=outfit(68, 700))
    d.text((56 + w_in, 288), "60+ languages.", font=outfit(68, 700),
           fill=ORANGE)
    d.text((56, 388), "No bot joins. Audio is never kept.",
           font=outfit(30, 500), fill=MUTED)

    # CTA pill.
    cta = "Try free — heydoppio.com"
    cta_font = outfit(30, 700)
    pill_w = int(d.textlength(cta, font=cta_font)) + 56
    d.rounded_rectangle([56, 452, 56 + pill_w, 516], radius=32,
                        fill=ORANGE)
    d.text((56 + 28, 484), cta, font=cta_font, fill=(255, 255, 255),
           anchor="lm")
    d.text((56, 540), "2 hours free a month · No card needed",
           font=outfit(24, 500), fill=MUTED)

    # Language strip along the bottom.
    langs = [("English", outfit(22, 500)),
             ("বাংলা", ImageFont.truetype(BENGALI, 22)),
             ("Español", outfit(22, 500)),
             ("Français", outfit(22, 500)),
             ("Deutsch", outfit(22, 500)),
             ("日本語", ImageFont.truetype(CJK, 22)),
             ("العربية", ImageFont.truetype(
                 "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
                 22)),
             ("+ 54 more", outfit(22, 700))]
    x = 56
    for text, font in langs:
        d.text((x, 632), text, font=font, fill=MUTED, anchor="lm")
        x += int(d.textlength(text, font=font)) + 26
        if text != "+ 54 more":
            d.text((x - 15, 632), "·", font=outfit(22, 700), fill=ORANGE,
                   anchor="lm")

    # Live-notes card, right side.
    cx0, cy0, cw, ch = 688, 168, 456, 322
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([cx0 + 6, cy0 + 10, cx0 + cw + 6, cy0 + ch + 10],
                         radius=26, fill=(0, 0, 0, 110))
    img.paste(Image.alpha_composite(img, shadow.filter(
        ImageFilter.GaussianBlur(10))), (0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=26,
                        fill=CREAM)
    d.ellipse([cx0 + 28, cy0 + 30, cx0 + 42, cy0 + 44], fill=ORANGE)
    d.text((cx0 + 54, cy0 + 37), "LIVE NOTES", font=outfit(20, 700),
           fill=CARD_INK, anchor="lm")
    spk = "2 speakers"
    d.text((cx0 + cw - 28, cy0 + 37), spk, font=outfit(20, 500),
           fill=(120, 108, 138), anchor="rm")
    d.line([cx0 + 28, cy0 + 62, cx0 + cw - 28, cy0 + 62],
           fill=(222, 214, 226), width=2)

    # Speaker blocks.
    y = cy0 + 84
    name_f, body_f = outfit(23, 700), outfit(23, 400)
    for name, lines in [
            ("Aisha", ["Budget approved —", "launch in March."]),
            ("Rahim", ["আমি agree — let's", "ship it Friday."])]:
        d.text((cx0 + 28, y), name, font=name_f, fill=CARD_INK)
        tx = cx0 + 28 + int(d.textlength(name + "  ", font=name_f))
        if name == "Rahim":
            # Mixed script: Bengali segment in Noto Sans Bengali, rest Outfit.
            bfont = ImageFont.truetype(BENGALI, 23)
            seg1, seg2 = "আমি ", "agree — let's"
            d.text((tx, y), seg1, font=bfont, fill=CARD_INK)
            d.text((tx + int(d.textlength(seg1, font=bfont)), y), seg2,
                   font=body_f, fill=CARD_INK)
            d.text((cx0 + 28, y + 32), "ship it Friday.", font=body_f,
                   fill=CARD_INK)
        else:
            for i, ln in enumerate(lines):
                d.text((tx if i == 0 else cx0 + 28, y + i * 32), ln,
                       font=body_f, fill=CARD_INK)
        y += 88

    # Chips at the card's foot.
    chip_y = cy0 + ch - 58
    for label, xx in [("✓ Summary ready", cx0 + 28),
                      ("✓ 3 action items", cx0 + 236)]:
        cf = ImageFont.truetype(DEJAVU_BOLD, 19)
        bf = outfit(19, 700)
        tw = int(d.textlength("✓ ", font=cf) +
                 d.textlength(label[2:], font=bf))
        d.rounded_rectangle([xx, chip_y, xx + tw + 28, chip_y + 38],
                            radius=19, fill=(238, 228, 240))
        d.text((xx + 14, chip_y + 19), "✓", font=cf, fill=ORANGE,
               anchor="lm")
        d.text((xx + 14 + int(d.textlength("✓ ", font=cf)), chip_y + 19),
               label[2:], font=bf, fill=CARD_INK, anchor="lm")

    img.convert("RGB").save(os.path.join(HERE, "poster.png"))
    print("wrote poster.png", os.path.getsize(
        os.path.join(HERE, "poster.png")), "bytes")


if __name__ == "__main__":
    main()
