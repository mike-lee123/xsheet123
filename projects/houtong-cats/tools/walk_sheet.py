# -*- coding: utf-8 -*-
"""Cut a row of walk poses out of one Gemini sheet (white background, labels underneath) into cels.

  python projects/houtong-cats/tools/walk_sheet.py SHEET --char tourist --ref stand_closed --names walk_01,walk_02,...
      [--label-frac 0.12] [--row y0,y1]

Each figure is cut out by flood-filling the white paper from the border (the dark outline closes the figure), so
no paid background removal is needed. All drawings get ONE common scale (so the body bob of the passing poses is
kept), their feet are put on the reference cel's baseline and their heads on the reference cel's head centre.
"""
import argparse, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)


def runs(mask, min_len):
    out, start = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            if i - start >= min_len:
                out.append((start, i))
            start = None
    return out


def cutout(rgb, core=None):
    """core = (x0, x1): keep the figure that covers most of these columns (neighbours' tails reach in)."""
    a = np.asarray(rgb.convert("RGB")).astype(np.int16)
    paper = a.min(axis=2) > 232
    lab, n = ndimage.label(paper)
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(edge))
    fig = ~bg
    lab2, n2 = ndimage.label(fig)
    if n2 > 1:
        region = fig if core is None else np.zeros_like(fig)
        if core is not None:
            region[:, core[0]:core[1]] = fig[:, core[0]:core[1]]
        sizes = ndimage.sum(region, lab2, range(1, n2 + 1))
        fig = lab2 == (int(np.argmax(sizes)) + 1)
    fig = ndimage.binary_fill_holes(fig) | (fig & ~bg)
    alpha = Image.fromarray((fig * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    out = rgb.convert("RGBA"); out.putalpha(alpha)
    return out


def head_cx(alpha, frac=0.25):
    a = np.asarray(alpha) > 128
    ys, xs = np.nonzero(a)
    y0, y1 = ys.min(), ys.max()
    band = a[y0:y0 + int((y1 - y0) * frac)]
    cols = np.nonzero(band.any(axis=0))[0]
    return (cols.min() + cols.max()) / 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sheet"); ap.add_argument("--char", required=True); ap.add_argument("--ref", help="existing cel to match")
    ap.add_argument("--canvas", default="1024,1024", help="W,H when there is no --ref")
    ap.add_argument("--names", required=True); ap.add_argument("--label-frac", type=float, default=0.12)
    ap.add_argument("--row", help="y0,y1 of the row of figures (default: whole sheet minus the label strip)")
    ap.add_argument("--equal", action="store_true", help="split the row into equal-width cells")
    ap.add_argument("--fill",type=float, default=1.0, help="extra scale factor on top of the height match")
    a = ap.parse_args()
    sheet = Image.open(a.sheet).convert("RGB")
    W, H = sheet.size
    y0, y1 = (int(v) for v in a.row.split(",")) if a.row else (0, int(H * (1 - a.label_frac)))
    band = np.asarray(sheet.crop((0, y0, W, y1)).convert("L")) < 225
    names = a.names.split(",")
    cols = runs(band.any(axis=0), 40)
    if a.equal:  # tails reach into the next cell: split the sheet into equal columns instead
        w = W / len(names); cols = [(round(i * w) + 12, round((i + 1) * w) - 12) for i in range(len(names))]
    if len(cols) != len(names):
        raise SystemExit(f"found {len(cols)} figures {cols}, expected {len(names)}")
    figs = []
    for (x0, x1) in cols:
        m = 260 if a.equal else 12  # wide crop so a tail reaching into the next cell is kept
        cx0 = max(0, x0 - m)
        cell = sheet.crop((cx0, y0, min(W, x1 + m), y1))
        c = cutout(cell, core=(x0 - cx0, x1 - cx0))
        figs.append(c.crop(c.getchannel("A").getbbox()))
    if a.ref:  # match an existing cel: same height, same baseline, same head centre
        ref = Image.open(os.path.join(PROJ, "assets", "characters", a.char, a.ref + ".png")).convert("RGBA")
        size = ref.size
        rb = ref.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox()
        ref_h, ref_feet = rb[3] - rb[1], rb[3]
        ref_cx = head_cx(ref.getchannel("A"))
        s = ref_h / float(np.median([f.height for f in figs])) * a.fill
        cx = lambda f: head_cx(f.getchannel("A"))
    else:  # no cel yet (a four-legged animal): fit the median width into --canvas, centred, feet 4% above the bottom
        size = tuple(int(v) for v in a.canvas.split(","))
        s = size[0] * 0.88 / float(np.median([f.width for f in figs])) * a.fill
        ref_feet, ref_cx = int(size[1] * 0.96), size[0] * 0.95  # nose (facing right) at 95% of the width
        cx = lambda f: f.width  # align the noses, not the centres: tails differ in length
    for name, f in zip(names, figs):
        f = f.resize((round(f.width * s), round(f.height * s)), Image.LANCZOS)
        canvas = Image.new("RGBA", size, (0, 0, 0, 0))
        x = round(ref_cx - cx(f))
        canvas.alpha_composite(f, (x, ref_feet - f.height)) if x >= 0 else canvas.paste(f, (x, ref_feet - f.height), f)
        dst = os.path.join(PROJ, "assets", "characters", a.char, name + ".png")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        canvas.save(dst)
        print("wrote", os.path.relpath(dst, PROJ), f.size)
    print(f"scale x{s:.3f}")


if __name__ == "__main__":
    main()
