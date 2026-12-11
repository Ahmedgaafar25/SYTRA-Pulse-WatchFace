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
            r1, r2, col, wd = 202, 214, CYAN + (255,), 2
            d.line([C+r1*S*math.cos(a), C+r1*S*math.sin(a),
                    C+r2*S*math.cos(a), C+r2*S*math.sin(a)], fill=col, width=wd*S)
        else:
            x, y = C+208*S*math.cos(a), C+208*S*math.sin(a)
            d.ellipse([x-1*S, y-1*S, x+1*S, y+1*S], fill=(0, 170, 190, 190))
    img.convert("RGB").save(f"{DRAW}/dial.png")
    return img

def make_hand(name, w_units, len_units, tail=18):
    """Hollow rounded outline hand (white, tinted at runtime) + grey stem."""
    w, h = w_units * S, (len_units + tail) * S
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = w / 2; pivot = len_units * S
    # stem from pivot up to outline start
    d.line([cx, pivot + tail*S, cx, pivot - 14*S], fill=(90, 90, 90, 255), width=2*S)
    # hollow outline
    d.rounded_rectangle([1*S, 1*S, w-1*S, pivot-12*S], radius=(w/2-1*S),
                        outline=(255, 255, 255, 255), width=2*S)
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
    x, y = C + 208*S*math.cos(a), C + 208*S*math.sin(a)
    d.ellipse([x-4*S, y-4*S, x+4*S, y+4*S], fill=YELLOW + (255,))
    # data list bottom-left
    d.line([116*S, 264*S, 178*S, 264*S], fill=CYAN + (255,), width=1*S)
    d.line([116*S, 336*S, 178*S, 336*S], fill=CYAN + (255,), width=1*S)
    rows = [("👣", "3,267"), ("♥", "92"), ("🌡", "29°"), ("🔔", "8")]
    for i, (icon, val) in enumerate(rows):
        y = 274 + i*18
        if icon == "♥":
            d.text((121*S, y*S), icon, font=F(SANS_B, 10), fill=(244,63,94,255), anchor="mm")
        else:
            e = Image.new("RGBA", (128, 128), (0,0,0,0))
            ImageDraw.Draw(e).text((64, 64), icon, font=ImageFont.truetype(EMOJI, 109),
                                   anchor="mm", embedded_color=True)
            e = e.resize((11*S, 11*S), Image.LANCZOS)
            img.alpha_composite(e, (116*S, y*S - 5*S))
            d = ImageDraw.Draw(img, "RGBA")
        d.text((132*S, y*S), val, font=F(SANS, 11), fill=WHITE+(255,), anchor="lm")
    # date + digital bottom-right
    d.text((364*S, 298*S), "THU 10", font=F(SANS, 13), fill=(203,213,225,255), anchor="rm")
    d.text((320*S, 328*S), "10", font=F(SANS, 31), fill=CYAN+(255,), anchor="rm")
    d.text((323*S, 328*S), "08", font=F(SANS, 31), fill=WHITE+(255,), anchor="lm")
    # battery bar
    d.text((272*S, 354*S), "⚡", font=F(SANS_B, 11), fill=YELLOW+(255,), anchor="mm")
    d.rounded_rectangle([282*S, 351*S, 364*S, 357*S], radius=3*S, fill=(51,65,85,255))
    d.rounded_rectangle([282*S, 351*S, (282+82*0.82)*S, 357*S], radius=3*S, fill=YELLOW+(255,))
    paste_hand(img, hour, CYAN, (10+8/60)*30, 78)
    paste_hand(img, minute, CYAN, 8*6+3.2, 128)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([C-6*S, C-6*S, C+6*S, C+6*S], outline=(100,116,139,255), width=2*S)
    img.convert("RGB").save(f"{DRAW}/preview.png")
    img.convert("RGB").resize((720, 720), Image.LANCZOS).save(f"{ROOT}/preview.jpg", quality=92)

if __name__ == "__main__":
    dial = make_dial()
    hour = make_hand("hour", 9, 78)
    minute = make_hand("minute", 8, 128)
    make_preview(dial, hour, minute)
    print("assets done")
