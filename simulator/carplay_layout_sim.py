#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CarPlay layout simulator — an INDEPENDENT TEACHING TOOL.

THIS IS NOT BOSCH/PSA SOFTWARE. It is a standalone program written to visually
test the model reconstructed from public source code. No vehicle is ever run.

It models, as INDEPENDENT parameters:
  - source surface   = the image CarPlay produces (src_w x src_h)
  - destination rect = ilm_surfaceSetDestinationRectangle -> placement on the panel
  - mode             = source->destination mapping: stretch | crop | native
  - HMI bands        = the panel area outside CarPlay (separate surfaces)
  - touch map        = bSendTouchEvent model: panel point -> phone pixel

See docs/03-screenbroker-ilm.md and docs/04-touch-input.md for the source mapping.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "third_party", "DejaVuSans.ttf")
PANEL_W, PANEL_H = 1280, 480            # physical panel (measured on the real unit)

def font(sz):
    try: return ImageFont.truetype(FONT, sz)
    except Exception: return ImageFont.load_default()

def make_carplay_content(src_w, src_h):
    """The image the phone produces. Contains a CIRCLE that becomes an ellipse when
    stretched, so stretch/crop/native differences are visible to the eye."""
    im = Image.new("RGB", (src_w, src_h), (14, 18, 28))
    d = ImageDraw.Draw(im)
    step = max(src_w, src_h) // 16
    for x in range(0, src_w, step): d.line([(x, 0), (x, src_h)], fill=(32, 40, 56))
    for y in range(0, src_h, step): d.line([(0, y), (src_w, y)], fill=(32, 40, 56))
    r = int(src_h * 0.30); cx, cy = src_w // 2, src_h // 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(80, 200, 255), width=4)
    d.line([(cx, cy - r), (cx, cy + r)], fill=(80, 200, 255), width=2)
    d.line([(cx - r, cy), (cx + r, cy)], fill=(80, 200, 255), width=2)
    d.rectangle([0, 0, int(src_w * 0.12), src_h], fill=(22, 28, 40))
    cols, rows = 4, 2
    gx0, gy0 = int(src_w * 0.18), int(src_h * 0.18)
    gw, gh = int(src_w * 0.70), int(src_h * 0.64)
    iw, ih = gw // cols, gh // rows
    palette = [(90,200,90),(220,90,90),(90,150,230),(230,180,70),
               (170,110,220),(90,200,200),(230,140,60),(120,160,90)]
    k = 0
    for ry in range(rows):
        for cxi in range(cols):
            x0, y0 = gx0 + cxi*iw + 6, gy0 + ry*ih + 6
            x1, y1 = gx0 + (cxi+1)*iw - 6, gy0 + (ry+1)*ih - 6
            d.rounded_rectangle([x0, y0, x1, y1], radius=max(6, ih//8),
                                fill=palette[k % len(palette)]); k += 1
    d.text((6, 4), "CarPlay %dx%d" % (src_w, src_h), fill=(200, 220, 240), font=font(14))
    return im

def place(content, mode, dst):
    """Place content into dst=(x,y,w,h) according to mode. Returns (Image(dst size), info)."""
    sw, sh = content.size; dx, dy, dw, dh = dst
    if mode == "stretch":
        out = content.resize((dw, dh)); info = "resize %dx%d -> %dx%d (aspect IGNORED)" % (sw, sh, dw, dh)
    elif mode == "native":
        out = content.resize((dw, dh)) if (sw, sh) != (dw, dh) else content.copy()
        info = "1:1 (source == destination, natural)"
    elif mode == "crop":
        scale = max(dw/sw, dh/sh); rw, rh = int(sw*scale), int(sh*scale)
        tmp = content.resize((rw, rh)); ox, oy = (rw-dw)//2, (rh-dh)//2
        out = tmp.crop((ox, oy, ox+dw, oy+dh)); info = "scale %.3f + crop (aspect kept, overflow cropped)" % scale
    else: raise ValueError(mode)
    return out, info

def touch_map(panel_pt, mode, dst, src_w, src_h):
    """Map a panel touch point to a phone pixel (bSendTouchEvent model).
    CarPlay normalizes by m_u32Width/Height = the source resolution."""
    px, py = panel_pt; dx, dy, dw, dh = dst
    if not (dx <= px <= dx+dw and dy <= py <= dy+dh): return None  # outside CarPlay -> HMI
    u, v = (px-dx)/dw, (py-dy)/dh
    if mode == "crop":
        scale = max(dw/src_w, dh/src_h); rw, rh = src_w*scale, src_h*scale
        ox, oy = (rw-dw)/2, (rh-dh)/2
        return (round((ox+u*dw)/scale, 1), round((oy+v*dh)/scale, 1))
    return (round(u*src_w, 1), round(v*src_h, 1))

def render_panel(src_w, src_h, mode, dst, hmi_top=0, title=""):
    panel = Image.new("RGB", (PANEL_W, PANEL_H), (8, 10, 16)); d = ImageDraw.Draw(panel)
    dx, dy, dw, dh = dst
    d.rectangle([0, 0, PANEL_W, PANEL_H], fill=(20, 32, 52))
    if hmi_top > 0:
        d.rectangle([0, 0, PANEL_W, hmi_top], fill=(12, 20, 34))
        d.text((12, max(2, hmi_top//2 - 8)), "HMI status bar", fill=(150, 180, 210), font=font(13))
    if dx > 10: d.text((8, PANEL_H//2 - 8), "HMI", fill=(150, 180, 210), font=font(14))
    if dx + dw < PANEL_W - 10: d.text((PANEL_W-40, PANEL_H//2 - 8), "HMI", fill=(150, 180, 210), font=font(14))
    content = make_carplay_content(src_w, src_h)
    placed, info = place(content, mode, dst); panel.paste(placed, (dx, dy))
    d.rectangle([dx, dy, dx+dw-1, dy+dh-1], outline=(0, 200, 90), width=2)
    bar = Image.new("RGB", (PANEL_W, 26), (0, 0, 0)); ImageDraw.Draw(bar).text((8, 5), title, fill=(255,255,255), font=font(15))
    out = Image.new("RGB", (PANEL_W, PANEL_H + 26), (0, 0, 0)); out.paste(bar, (0, 0)); out.paste(panel, (0, 26))
    return out, info

SCENARIOS = {
    "A": dict(src=(800,480),  mode="native",  dst=(240,0,800,480),  hmi_top=0,
              title="A - 800x480 source, 800x480 dest (CENTERED; MyCitroen Play / this car)"),
    "B": dict(src=(800,480),  mode="stretch", dst=(0,0,1280,480),   hmi_top=0,
              title="B - 800x480 source, 1280x480 dest (STRETCH: circle becomes ellipse)"),
    "C": dict(src=(1280,480), mode="native",  dst=(0,0,1280,480),   hmi_top=0,
              title="C - 1280x480 source, 1280x480 dest (NATIVE wide, correct aspect)"),
    "D": dict(src=(1280,420), mode="native",  dst=(0,60,1280,420),  hmi_top=60,
              title="D - 1280x420 source, 60px top HMI (wide + status bar)"),
}

def main():
    outdir = os.path.abspath(os.path.join(HERE, "..", "diagrams", "scenarios"))
    os.makedirs(outdir, exist_ok=True)
    tiles = []
    print("CarPlay layout simulator - scenarios (independent source/dest/HMI/touch):\n")
    for key in ["A", "B", "C", "D"]:
        sc = SCENARIOS[key]
        img, info = render_panel(*sc["src"], sc["mode"], sc["dst"], sc["hmi_top"], sc["title"])
        img.save(os.path.join(outdir, "scenario_%s.png" % key)); tiles.append(img)
        tm = touch_map((PANEL_W//2, PANEL_H//2), sc["mode"], sc["dst"], *sc["src"])
        print("  [%s] %-9s %s" % (key, sc["mode"], info))
        print("      panel center (%d,%d) -> phone pixel %s" % (PANEL_W//2, PANEL_H//2, tm))
    gap = 12; th = (PANEL_H + 26) + gap
    sheet = Image.new("RGB", (PANEL_W + gap*2, th*4 + gap), (245, 246, 248))
    for i, t in enumerate(tiles): sheet.paste(t, (gap, gap + i*th))
    sheet.save(os.path.join(outdir, "comparison.png"))
    print("\nWrote images to:", outdir)
    print("\nTouch independence (fixed panel point (520,240)):")
    for key in ["A", "B", "C"]:
        sc = SCENARIOS[key]
        print("  [%s] -> %s" % (key, touch_map((520,240), sc["mode"], sc["dst"], *sc["src"])))

if __name__ == "__main__":
    main()
