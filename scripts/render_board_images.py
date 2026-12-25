"""Card-style images for the kstoffice board, matching the existing look.
Fonts: Pretendard OTF files (github.com/orioncactus/pretendard releases), path in env PRETENDARD_DIR.

Usage: python3 render.py spec.json OUT_DIR
spec.json: {"slug": ..., "category": ..., "thumb_title": ..., "thumb_sub": ...,
            "bodies": [ {type, tag, title, hl, sub, ...}, ... ]}
"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = os.environ.get("PRETENDARD_DIR", "pretendard/public/static")
def F(w, s):
    return ImageFont.truetype(os.path.join(FONT_DIR, f"Pretendard-{w}.otf"), s)

NAVY = (17, 24, 39); NAVY2 = (28, 37, 64); GOLD = (201, 162, 77); GOLD_L = (226, 196, 140)
CREAM = (248, 245, 238); WHITE = (255, 255, 255); GRAY = (100, 110, 125); BORDER = (226, 230, 238)
INK = (17, 24, 39); SOFT = (255, 250, 238); RED = (190, 70, 60)

def tw(d, t, f):
    return d.textlength(t, font=f)

def wrap(d, text, f, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for ch in para.split(" "):
            cand = ch if not line else line + " " + ch
            if tw(d, cand, f) <= maxw:
                line = cand
            else:
                if line:
                    out.append(line)
                # hard-break very long tokens
                while tw(d, ch, f) > maxw:
                    k = len(ch)
                    while k > 1 and tw(d, ch[:k], f) > maxw:
                        k -= 1
                    out.append(ch[:k]); ch = ch[k:]
                line = ch
        out.append(line)
    return out

# ---------------- thumbnail ----------------
def thumbnail(spec, path):
    W = H = 800
    im = Image.new("RGB", (W, H), NAVY)
    px = im.load()
    for y in range(H):
        for x in range(0, W, 1):
            t = (x + y) / (W + H)
            px[x, y] = tuple(int(NAVY2[i] * (1 - t) + (30, 40, 70)[i] * t) for i in range(3))
    d = ImageDraw.Draw(im)
    d.ellipse((460, -130, 860, 330), outline=(55, 62, 90), width=1)
    d.ellipse((-190, 610, 210, 1010), outline=(55, 62, 90), width=1)
    # small scale mark
    c = (160, 125, 80)
    d.line((80, 76, 80, 98), fill=c, width=3); d.line((64, 80, 96, 80), fill=c, width=3)
    d.polygon([(60, 90), (72, 90), (66, 82)], outline=c); d.polygon([(88, 90), (100, 90), (94, 82)], outline=c)
    d.line((70, 99, 90, 99), fill=c, width=3)
    fc = F("Bold", 22)
    d.text((W / 2, 290), spec["category"], font=fc, fill=GOLD_L, anchor="mm")
    d.line((372, 333, 428, 333), fill=GOLD_L, width=2)
    size = 60
    while True:
        ft = F("ExtraBold", size)
        lines = wrap(d, spec["thumb_title"], ft, 660)
        if len(lines) <= 2 or size <= 40:
            break
        size -= 4
    y = 410 if len(lines) == 1 else 385
    for ln in lines:
        d.text((W / 2, y), ln, font=ft, fill=WHITE, anchor="mm"); y += size + 14
    fs = F("Regular", 24)
    for ln in wrap(d, spec["thumb_sub"], fs, 640):
        d.text((W / 2, y + 30), ln, font=fs, fill=(180, 186, 200), anchor="mm"); y += 36
    d.text((W / 2, 738), "리더스 합동 법무사", font=F("SemiBold", 18), fill=(120, 126, 145), anchor="mm")
    im.save(path, optimize=True)

# ---------------- body cards (drawn at 2x, width 1520) ----------------
W = 1520; PAD = 80; S = 2

def header(d, b, y0, draw=True):
    y = y0
    ft = F("Bold", 34)
    tag = b.get("tag", "")
    w = tw(d, tag, ft) + 76
    if draw:
        d.rounded_rectangle((PAD, y, PAD + w, y + 82), radius=41, fill=NAVY)
        d.text((PAD + 38, y + 41), tag, font=ft, fill=GOLD_L, anchor="lm")
    y += 82 + 44
    fh = F("ExtraBold", 76)
    title, hl = b["title"], b.get("hl", "")
    lines = wrap(d, title, fh, W - 2 * PAD)
    for ln in lines:
        if draw:
            x = PAD
            if hl and hl in ln:
                a, c = ln.split(hl, 1)
                d.text((x, y), a, font=fh, fill=INK); x += tw(d, a, fh)
                d.text((x, y), hl, font=fh, fill=GOLD); x += tw(d, hl, fh)
                d.text((x, y), c, font=fh, fill=INK)
            else:
                d.text((x, y), ln, font=fh, fill=INK)
        y += 96
    fs = F("Regular", 44)
    if b.get("sub"):
        y += 14
        for ln in wrap(d, b["sub"], fs, W - 2 * PAD):
            if draw:
                d.text((PAD, y), ln, font=fs, fill=GRAY)
            y += 60
    y += 30
    if draw:
        d.rounded_rectangle((PAD, y, PAD + 128, y + 12), radius=6, fill=GOLD_L)
    return y + 12 + 72

def steps(d, b, y0, draw=True):
    y = y0
    ft, fs = F("Bold", 50), F("Regular", 40)
    n = len(b["items"])
    for i, it in enumerate(b["items"]):
        last = (i == n - 1) and b.get("highlight_last", True)
        tl = wrap(d, it[0], ft, W - 2 * PAD - 260)
        sl = wrap(d, it[1], fs, W - 2 * PAD - 260) if len(it) > 1 and it[1] else []
        h = 70 + len(tl) * 64 + len(sl) * 54 + 50
        h = max(h, 240)
        if draw:
            d.rounded_rectangle((PAD, y, W - PAD, y + h), radius=36, fill=SOFT if last else WHITE,
                                outline=GOLD_L if last else BORDER, width=4)
            bx, by = PAD + 52, y + h / 2 - 64
            d.rounded_rectangle((bx, by, bx + 128, by + 128), radius=32, fill=GOLD_L if last else NAVY)
            d.text((bx + 64, by + 64), str(i + 1), font=F("ExtraBold", 60), fill=INK if last else GOLD_L, anchor="mm")
            ty = y + (h - (len(tl) * 64 + len(sl) * 54 + 8)) / 2
            for ln in tl:
                d.text((PAD + 228, ty), ln, font=ft, fill=INK); ty += 64
            ty += 8
            for ln in sl:
                d.text((PAD + 228, ty), ln, font=fs, fill=GRAY); ty += 54
        y += h
        if i < n - 1:
            if draw:
                cx = W / 2
                d.polygon([(cx - 28, y + 30), (cx + 28, y + 30), (cx, y + 74)], fill=GOLD)
            y += 104
    return y

def table(d, b, y0, draw=True):
    cols = b["cols"]; rows = b["rows"]
    widths = b.get("widths") or [1] * len(cols)
    tot = sum(widths); inner = W - 2 * PAD
    cw = [inner * w / tot for w in widths]
    fh, fb, fb0 = F("Bold", 40), F("Regular", 38), F("Bold", 38)
    y = y0
    def row_h(cells, fonts):
        mx = 1
        for j, c in enumerate(cells):
            mx = max(mx, len(wrap(d, c, fonts[j], cw[j] - 56)))
        return 44 + mx * 52
    hh = row_h(cols, [fh] * len(cols))
    if draw:
        d.rounded_rectangle((PAD, y, W - PAD, y + hh + 20), radius=28, fill=NAVY)
        x = PAD
        for j, c in enumerate(cols):
            ty = y + 22
            for ln in wrap(d, c, fh, cw[j] - 56):
                d.text((x + 28, ty), ln, font=fh, fill=GOLD_L); ty += 52
            x += cw[j]
    y += hh
    for r_i, r in enumerate(rows):
        fonts = [fb0] + [fb] * (len(r) - 1)
        h = row_h(r, fonts)
        if draw:
            d.rectangle((PAD, y, W - PAD, y + h), fill=WHITE if r_i % 2 == 0 else (252, 250, 245))
            d.line((PAD, y + h, W - PAD, y + h), fill=BORDER, width=3)
            x = PAD
            for j, c in enumerate(r):
                ty = y + 22
                for ln in wrap(d, c, fonts[j], cw[j] - 56):
                    d.text((x + 28, ty), ln, font=fonts[j], fill=INK if j == 0 else (55, 65, 81)); ty += 52
                x += cw[j]
        y += h
    if draw:
        d.rectangle((PAD, y0 + hh, PAD + 3, y), fill=BORDER); d.rectangle((W - PAD - 3, y0 + hh, W - PAD, y), fill=BORDER)
    return y + 10

def cards(d, b, y0, draw=True):
    """b['items']: [[title, body, tone]] tone: 'good'|'warn'|'plain'"""
    y = y0
    ft, fs = F("Bold", 48), F("Regular", 40)
    for it in b["items"]:
        title, body = it[0], it[1]
        tone = it[2] if len(it) > 2 else "plain"
        tl = wrap(d, title, ft, W - 2 * PAD - 200)
        bl = wrap(d, body, fs, W - 2 * PAD - 200)
        h = 60 + len(tl) * 62 + 12 + len(bl) * 54 + 52
        if draw:
            fill = SOFT if tone == "good" else ((253, 244, 242) if tone == "warn" else WHITE)
            line = GOLD_L if tone == "good" else ((235, 190, 180) if tone == "warn" else BORDER)
            d.rounded_rectangle((PAD, y, W - PAD, y + h), radius=36, fill=fill, outline=line, width=4)
            cx, cy = PAD + 92, y + 60 + 31
            col = GOLD if tone == "good" else (RED if tone == "warn" else NAVY)
            d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=col)
            mark = "!" if tone == "warn" else "✓"
            fm = F("ExtraBold", 42)
            if mark == "✓":
                d.line((cx - 15, cy + 1, cx - 4, cy + 13), fill=WHITE, width=8)
                d.line((cx - 4, cy + 13, cx + 17, cy - 12), fill=WHITE, width=8)
            else:
                d.text((cx, cy), mark, font=fm, fill=WHITE, anchor="mm")
            ty = y + 60
            for ln in tl:
                d.text((PAD + 168, ty), ln, font=ft, fill=INK); ty += 62
            ty += 12
            for ln in bl:
                d.text((PAD + 168, ty), ln, font=fs, fill=GRAY); ty += 54
        y += h + 36
    return y - 36

def note(d, b, y0, draw=True):
    if not b.get("note"):
        return y0
    fs = F("SemiBold", 40)
    lines = wrap(d, b["note"], fs, W - 2 * PAD - 100)
    h = 50 + len(lines) * 56 + 40
    y = y0 + 56
    if draw:
        d.rounded_rectangle((PAD, y, W - PAD, y + h), radius=28, fill=NAVY)
        ty = y + 46
        for ln in lines:
            d.text((PAD + 50, ty), ln, font=fs, fill=(235, 225, 200)); ty += 56
    return y + h

KIND = {"steps": steps, "table": table, "cards": cards}

def body(b, path):
    tmp = Image.new("RGB", (W, 100)); d = ImageDraw.Draw(tmp)
    y = header(d, b, 90, draw=False); y = KIND[b["type"]](d, b, y, draw=False); y = note(d, b, y, draw=False)
    H = int(y + 100)
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    y = header(d, b, 90); y = KIND[b["type"]](d, b, y); note(d, b, y)
    im.save(path, optimize=True)

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    slug = spec["slug"]
    thumbnail(spec, os.path.join(out, f"{slug}-thumbnail.png"))
    for i, b in enumerate(spec["bodies"], 1):
        body(b, os.path.join(out, f"{slug}-body-{i}.png"))
    print("ok", slug, 1 + len(spec["bodies"]))
