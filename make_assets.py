#!/usr/bin/env python3
"""SYTRA Pulse assets: black dial, hollow neon hands, preview."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = "/home/hatch/workspace/sytra-pulse"
DRAW = f"{ROOT}/project/res/drawable"
S = 2; W = 450 * S; C = W // 2
CYAN = (0, 229, 255); YELLOW = (250, 204, 21); WHITE = (248, 250, 252)
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def F(p, size): return ImageFont.truetype(p, size * S)

def make_dial():
    img = Image.new("RGB", (W, W), (0, 0, 0))
    # faint centre glow
    ov = Image.new("RGB", (W, W), (0, 0, 0)); od = ImageDraw.Draw(ov)
    od.ellipse([C-260, C-260, C+260, C+260], fill=(0, 26, 32))
    ov = ov.filter(ImageFilter.GaussianBlur(140))
    img = Image.blend(img, ov, 0.7).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(60):
        a = math.radians(i * 6 - 90)
        if i % 5 == 0:
            r1, r2, col, wd = 196, 214, CYAN + (255,), 4
            d.line([C+r1*S*math.cos(a), C+r1*S*math.sin(a),
                    C+r2*S*math.cos(a), C+r2*S*math.sin(a)], fill=col, width=wd*S)
        else:
            x, y = C+205*S*math.cos(a), C+205*S*math.sin(a)
            d.ellipse([x-2*S, y-2*S, x+2*S, y+2*S], fill=(0, 180, 200, 200))
    img.convert("RGB").save(f"{DRAW}/dial.png")
    return img

def make_hand(name, w_units, len_units, tail=18):
    """Hollow rounded outline hand (white, tinted at runtime) + grey stem."""
    w, h = w_units * S, (len_units + tail) * S
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = w / 2; pivot = len_units * S
    # stem from pivot up to outline start
    d.line([cx, pivot + tail*S, cx, pivot - 16*S], fill=(90, 90, 90, 255), width=5*S)
    # hollow outline
    d.rounded_rectangle([2*S, 2*S, w-2*S, pivot-14*S], radius=(w/2-2*S),
                        outline=(255, 255, 255, 255), width=5*S)
    img.save(f"{DRAW}/{name}.png")
    return img

def tint(img, color):
    solid = Image.new("RGBA", img.size, color + (255,))
    solid.putalpha(img.split()[3]); return solid

def paste_hand(canvas, hand, color, angle, pivot_units):
    h = tint(hand, color)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.alpha_composite(h, (C - h.width//2, C - pivot_units*S))
    glow = layer.filter(ImageFilter.GaussianBlur(6))
    canvas.alpha_composite(glow.rotate(-angle, resample=Image.BICUBIC, center=(C, C)))
    canvas.alpha_composite(layer.rotate(-angle, resample=Image.BICUBIC, center=(C, C)))

def make_preview(dial, hour, minute):
    img = dial.copy(); d = ImageDraw.Draw(img, "RGBA")
    # yellow second dot at ~32s position
    a = math.radians(32*6 - 90)
    x, y = C + 205*S*math.cos(a), C + 205*S*math.sin(a)
    d.ellipse([x-7*S, y-7*S, x+7*S, y+7*S], fill=YELLOW + (255,))
    # data list bottom-left
    d.line([88*S, 248*S, 206*S, 248*S], fill=CYAN + (255,), width=2*S)
    d.line([88*S, 376*S, 206*S, 376*S], fill=CYAN + (255,), width=2*S)
    rows = [("👣", "3,267"), ("♥", "92"), ("🌡", "29°"), ("🔔", "8")]
    for i, (icon, val) in enumerate(rows):
        y = 267 + i*30
        if icon == "♥":
            d.text((104*S, y*S), icon, font=F(SANS_B, 22), fill=(244,63,94,255), anchor="mm")
        else:
            e = Image.new("RGBA", (128, 128), (0,0,0,0))
            ImageDraw.Draw(e).text((64, 64), icon, font=ImageFont.truetype(EMOJI, 109),
                                   anchor="mm", embedded_color=True)
            e = e.resize((24*S, 24*S), Image.LANCZOS)
            img.alpha_composite(e, (92*S, y*S - 12*S))
            d = ImageDraw.Draw(img, "RGBA")
        d.text((126*S, y*S), val, font=F(SANS_B, 26), fill=WHITE+(255,), anchor="lm")
    # date + digital bottom-right
    d.text((392*S, 276*S), "THU 10", font=F(SANS, 24), fill=(203,213,225,255), anchor="rm")
    d.text((322*S, 320*S), "10", font=F(SANS_B, 62), fill=CYAN+(255,), anchor="rm")
    d.text((326*S, 320*S), "08", font=F(SANS_B, 62), fill=WHITE+(255,), anchor="lm")
    # battery bar
    d.text((252*S, 368*S), "⚡", font=F(SANS_B, 20), fill=YELLOW+(255,), anchor="mm")
    d.rounded_rectangle([268*S, 362*S, 386*S, 375*S], radius=6*S, fill=(51,65,85,255))
    d.rounded_rectangle([268*S, 362*S, (268+118*0.82)*S, 375*S], radius=6*S, fill=YELLOW+(255,))
    d.text((392*S, 392*S), "82%", font=F(SANS, 15), fill=(148,163,184,255), anchor="rm")
    paste_hand(img, hour, CYAN, (10+8/60)*30, 105)
    paste_hand(img, minute, CYAN, 8*6+3.2, 160)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([C-11*S, C-11*S, C+11*S, C+11*S], outline=(100,116,139,255), width=3*S)
    img.convert("RGB").save(f"{DRAW}/preview.png")
    img.convert("RGB").resize((720, 720), Image.LANCZOS).save(f"{ROOT}/preview.jpg", quality=92)

if __name__ == "__main__":
    dial = make_dial()
    hour = make_hand("hour", 26, 105)
    minute = make_hand("minute", 22, 160)
    make_preview(dial, hour, minute)
    print("assets done")
