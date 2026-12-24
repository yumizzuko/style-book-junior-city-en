"""Render exported screens at 3x for visual inspection, split tall pages.

Usage:
    python tools/prep_view.py <screens_dir> <out_dir>

Every screen becomes `<name>.png` at 3x. Screens taller than 384 pixels are cut
into vertical strips of at most 384 pixels, named `<name>__strip1.png`, etc.,
so a single image stays readable.
"""

import glob
import os
import sys

from PIL import Image

MAX_STRIP = 384


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    src, dst = argv[1], argv[2]
    os.makedirs(dst, exist_ok=True)

    for path in sorted(glob.glob(os.path.join(src, '*.png'))):
        name = os.path.splitext(os.path.basename(path))[0]
        im = Image.open(path).convert('RGB')
        w, h = im.size
        if h > MAX_STRIP:
            strips = (h + MAX_STRIP - 1) // MAX_STRIP
            for s in range(strips):
                top = s * MAX_STRIP
                box = im.crop((0, top, w, min(h, top + MAX_STRIP)))
                box.resize((w * 3, box.height * 3), Image.NEAREST).save(
                    os.path.join(dst, f'{name}__strip{s + 1}.png'))
        else:
            im.resize((w * 3, h * 3), Image.NEAREST).save(
                os.path.join(dst, f'{name}.png'))

    print('rendered', len(glob.glob(os.path.join(dst, '*.png'))), 'images to', dst)


if __name__ == '__main__':
    main(sys.argv)
