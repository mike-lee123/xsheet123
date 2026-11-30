# -*- coding: utf-8 -*-
"""Free background removal for drawings on plain white paper: flood-fill the paper from the border.

  python projects/houtong-cats/tools/white_cutout.py image.jpg cutout.png

Writes an RGBA copy whose alpha is 0 on the paper that touches the border and 255 inside the outline.
Use the result as --alpha for cel_tools.py cut. Drawings with gaps in the outline leak; check the result.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from walk_sheet import cutout

if __name__ == "__main__":
    im = Image.open(sys.argv[1]).convert("RGB")
    cutout(im).save(sys.argv[2])
    print("wrote", sys.argv[2])
