# -*- coding: utf-8 -*-
"""Turn AI-edited images into cels that stack without flicker.

Image AIs redraw the whole picture on every edit, so a textured (pastel / pencil) character "boils" when its
mouth variants are swapped. Instead, keep ONE base image and transplant only the changed region (mouth, eyes,
a paw) from each edited image onto it. Every cel then shares the base's pixels everywhere else, and one alpha
mask and one crop box, so the cels stack exactly.

  transplant  base.jpg donor.jpg out.png --box x0,y0,x1,y1 [--feather 7] [--search 12]
      Finds the donor's offset against the base around the box, then pastes the box from the donor onto the
      base through a feathered ellipse. Box is in base pixels (use an image viewer to read it).

  cut  image.png --alpha cutout.png --char boss
      Applies the alpha of `cutout.png` (a background-removed copy of the base) to `image.png`, crops it with the
      character's fixed crop box and writes assets/characters/<char>/<name>.png at the canvas size.
      The crop box is computed once from the alpha and stored in tools/crops.json, so every cel uses the same one.
      --name sets the output name (default: the input file's stem).

Run from the repo root, e.g.
  python projects/houtong-cats/tools/cel_tools.py transplant 01.jpeg 02.jpeg open.png --box 1050,640,1210,760
  python projects/houtong-cats/tools/cel_tools.py cut open.png --alpha base_cut.png --char boss --name stand_open
"""
import argparse, json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
CROPS = os.path.join(HERE, "crops.json")
CANVAS = {"boss": (1024, 1536), "tourist": (1024, 1536), "ama": (1024, 1536), "stray": (1024, 1024)}
FILL, FEET = 0.88, 0.04  # character height as a share of the canvas; gap under the feet


def best_offset(base, donor, box, search):
    """Integer (dx, dy) that best aligns donor to base on a ring around `box` (normalised cross-correlation).
    The box itself is left out: that is the part that changed on purpose."""
    pad = 80
    region = (max(0, box[0] - pad), max(0, box[1] - pad), min(base.width, box[2] + pad), min(base.height, box[3] + pad))
    ring = np.ones((region[3] - region[1], region[2] - region[0]), bool)
    ring[box[1] - region[1]:box[3] - region[1], box[0] - region[0]:box[2] - region[0]] = False
    a = np.asarray(base.crop(region).convert("L"), np.float32)[ring]; a -= a.mean()
    best = (-2.0, 0, 0)
    for dy in range(-search, search + 1):
        for dx in range(-search, search + 1):
            r = (region[0] + dx, region[1] + dy, region[2] + dx, region[3] + dy)
            b = np.asarray(donor.crop(r).convert("L"), np.float32)[ring]; b -= b.mean()
            c = float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6))
            if c > best[0]:
                best = (c, dx, dy)
    return best


def keep_main_figure(alpha):
    """Drop everything but the largest blob (bits of neighbouring cells in a grid image), keeping soft edges."""
    from scipy import ndimage
    a = np.asarray(alpha)
    labels, n = ndimage.label(a > 128)
    if n <= 1:
        return alpha
    sizes = ndimage.sum(np.ones_like(a), labels, range(1, n + 1))
    keep = ndimage.binary_dilation(labels == (int(np.argmax(sizes)) + 1), iterations=4)
    return Image.fromarray((a * keep).astype(np.uint8))


def transplant(args):
    base, donor = Image.open(args.base).convert("RGB"), Image.open(args.donor).convert("RGB")
    if base.size != donor.size:
        donor = donor.resize(base.size, Image.LANCZOS)
    box = tuple(int(v) for v in args.box.split(","))
    corr, dx, dy = best_offset(base, donor, box, args.search)
    print(f"offset dx={dx} dy={dy}  correlation={corr:.3f}" + ("   (low: check the result)" if corr < 0.8 else ""))
    patch = donor.crop((box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy))
    f = args.feather
    mask = Image.new("L", patch.size, 0)
    shape = ImageDraw.Draw(mask).rectangle if args.shape == "rect" else ImageDraw.Draw(mask).ellipse
    shape((f, f, patch.width - f, patch.height - f), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(f))
    out = base.copy()
    out.paste(patch, box[:2], mask)
    out.save(args.out)
    print("wrote", args.out)
    if args.alpha_base:  # the change reaches outside the body (a paw held out): merge the two cutouts the same way
        ab = Image.open(args.alpha_base).convert("RGBA").getchannel("A")
        ad = Image.open(args.alpha_donor).convert("RGBA").getchannel("A")
        ad = keep_main_figure(ad)
        ab.paste(ad.crop((box[0] + dx, box[1] + dy, box[2] + dx, box[3] + dy)), box[:2], mask)
        merged = Image.new("RGBA", ab.size, (0, 0, 0, 0)); merged.putalpha(ab)
        merged.save(args.alpha_out)
        print("wrote", args.alpha_out)


def ink_bbox(im, thresh=235):
    """Bounding box of everything that is not (near-)white paper."""
    g = np.asarray(im.convert("L"))
    ys, xs = np.nonzero(g < thresh)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def extract(args):
    """Cut one character out of a grid image and scale/place it onto a white page the size of the base, so that
    its cap-to-boots height and position match the base character. `transplant` then fixes the last few px."""
    base = Image.open(args.base).convert("RGB")
    grid = Image.open(args.grid).convert("RGB")
    cell = grid.crop(tuple(int(v) for v in args.cell.split(",")))
    bx0, by0, bx1, by1 = ink_bbox(base)
    cx0, cy0, cx1, cy1 = ink_bbox(cell)
    s = (by1 - by0) / (cy1 - cy0)  # match heights (widths differ when a paw sticks out)
    cell = cell.resize((round(cell.width * s), round(cell.height * s)), Image.LANCZOS)
    page = Image.new("RGB", base.size, "white")
    # align the tops and the horizontal centres of the heads (top 25% of the figure)
    def head_cx(im, y0, y1):
        g = np.asarray(im.convert("L"))[y0:y0 + (y1 - y0) // 4]
        xs = np.nonzero(g < 235)[1]
        return (xs.min() + xs.max()) / 2
    bcx = head_cx(base, by0, by1)
    ccx = head_cx(cell, round(cy0 * s), round(cy1 * s))
    page.paste(cell, (round(bcx - ccx), round(by0 - cy0 * s)))
    page.save(args.out)
    print(f"scaled x{s:.2f} -> {args.out}")


def crop_box(alpha, canvas):
    x0, y0, x1, y1 = alpha.point(lambda v: 255 if v > 16 else 0).getbbox()
    cw, ch = canvas
    H = int((y1 - y0) / FILL)
    W = int(H * cw / ch)
    if W < x1 - x0:  # wide character (e.g. a walking cat): fit the width instead
        W = int((x1 - x0) / FILL); H = int(W * ch / cw)
    left = (x0 + x1) // 2 - W // 2
    top = y1 + int(H * FEET) - H
    return [left, top, left + W, top + H]


def cut(args):
    img = Image.open(args.image).convert("RGB")
    alpha = Image.open(args.alpha).convert("RGBA").getchannel("A")
    if alpha.size != img.size:
        alpha = alpha.resize(img.size, Image.LANCZOS)
    crops = json.load(open(CROPS, encoding="utf-8")) if os.path.exists(CROPS) else {}
    canvas = CANVAS[args.char]
    if args.char not in crops or args.recrop:
        frame = alpha
        for extra in (args.crop_alpha or "").split(","):  # union of every pose, so props held out are not cut off
            if extra:
                a2 = Image.open(extra).convert("RGBA").getchannel("A").resize(img.size)
                frame = Image.fromarray(np.maximum(np.asarray(frame), np.asarray(a2)))
        crops[args.char] = {"box": crop_box(frame, canvas), "source_size": list(img.size)}
        json.dump(crops, open(CROPS, "w", encoding="utf-8"), indent=1)
        print("crop box for", args.char, crops[args.char]["box"])
    if list(img.size) != crops[args.char]["source_size"]:
        raise SystemExit(f"{args.image} is {img.size}, but the {args.char} crop box was made for "
                         f"{crops[args.char]['source_size']}: transplant onto the same base first")
    rgba = img.copy(); rgba.putalpha(alpha)
    box = crops[args.char]["box"]
    canvas_img = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    canvas_img.paste(rgba.crop(box), (0, 0))
    name = args.name or os.path.splitext(os.path.basename(args.image))[0]
    dst = os.path.join(PROJ, "assets", "characters", args.char, name + ".png")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    canvas_img.resize(canvas, Image.LANCZOS).save(dst)
    print("wrote", os.path.relpath(dst, PROJ))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("transplant"); t.add_argument("base"); t.add_argument("donor"); t.add_argument("out")
    t.add_argument("--box", required=True); t.add_argument("--feather", type=int, default=7)
    t.add_argument("--search", type=int, default=12)
    t.add_argument("--shape", choices=["ellipse", "rect"], default="ellipse",
                   help="rect for big regions (arms, props) whose corners must come along")
    t.add_argument("--alpha-base", help="cutout of the base; with --alpha-donor and --alpha-out, also merges the masks")
    t.add_argument("--alpha-donor", help="cutout of the donor (same size as the donor)")
    t.add_argument("--alpha-out", help="where to write the merged mask (use it as --alpha for `cut`)")
    t.set_defaults(fn=transplant)
    e = sub.add_parser("extract", help="cut one cell out of a grid image and match it to the base's size")
    e.add_argument("grid"); e.add_argument("out"); e.add_argument("--base", required=True)
    e.add_argument("--cell", required=True, help="x0,y0,x1,y1 of the cell in the grid image (without its label)")
    e.set_defaults(fn=extract)
    c = sub.add_parser("cut"); c.add_argument("image"); c.add_argument("--alpha", required=True)
    c.add_argument("--char", required=True, choices=sorted(CANVAS)); c.add_argument("--name")
    c.add_argument("--recrop", action="store_true", help="recompute the crop box (only when the base changes)")
    c.add_argument("--crop-alpha", help="with --recrop: comma-separated extra masks the crop box must also cover")
    c.set_defaults(fn=cut)
    a = ap.parse_args(); a.fn(a)
