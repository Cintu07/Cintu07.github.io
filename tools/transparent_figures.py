"""makes the hand-made figures transparent, so they sit on any background: the blog's sheet in day or night,
pawann.dev's pink, anything. photos, memes and renders are left alone.

    python tools/transparent_figures.py

the background colour is turned into alpha the way gimp's colour to alpha does it: every pixel keeps its
look over that colour, but the colour itself becomes see-through, so anti-aliased edges stay smooth.

- line diagrams (the engineering standard): png and webp rewritten with alpha. in dark mode the css inverts
  them, so dark ink becomes light ink and there is no box behind it.
- figures with screenshots or renders inside (kasumi): inverting would turn the screenshots white, so they
  get a second file, <name>-dark.webp, where only the thin hand-drawn lines and lettering are lightened and
  the screenshots stay as they are. build.py shows it in dark mode instead of inverting.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "assets" / "img"

SHEET = (246, 242, 231)    # tools/engineering_standard_figures.py paints on this
KASUMI = (238, 234, 223)   # the kasumi figures' paper
LIGHT_INK = np.array([236, 232, 222], dtype=np.float32)

LINE_DIAGRAMS = [f"engineering-standard/{n}.png" for n in (
    "amdahl", "channels", "constraints", "feedback", "flashattention", "frame-budget", "hyatt", "latency",
    "lookup", "pairs", "regex", "roofline", "same-mean", "spec-code-evidence", "tail-at-scale", "three-things")]
WITH_SCREENSHOTS = [f"kasumi-fig-{n}.jpg" for n in (
    "auto", "broken", "caught", "checkbench", "judge", "pipeline", "strands", "three")]


def colour_to_alpha(rgb, bg, noise=6):
    """rgb: h x w x 3 floats 0..255. returns rgba with bg made transparent. differences up to `noise`
    (jpeg speckle on the paper) count as paper"""
    bg = np.array(bg, dtype=np.float32)
    d = rgb - bg
    room = np.where(d > 0, 255 - bg, bg)                    # how far each channel can move from bg
    a = np.max(np.abs(d) / np.maximum(room, 1), axis=2)     # the least alpha that explains the pixel
    a = np.where(np.max(np.abs(d), axis=2) <= noise, 0, a)
    a = np.clip(a, 0, 1)
    safe = np.maximum(a, 1e-6)[..., None]
    colour = np.clip(bg + d / safe, 0, 255)
    return np.dstack([colour, a * 255])


def save(rgba, path_png=None, path_webp=None):
    im = Image.fromarray(rgba.round().astype(np.uint8), "RGBA")
    if path_png:
        im.save(path_png, optimize=True)
    if path_webp:
        im.save(path_webp, "WEBP", quality=90, alpha_quality=100, method=6)


def solid_areas(rgb, bg, noise):
    """large areas that are not paper (screenshots, renders), found by an opening: shrink the not-paper mask
    by 11 px and grow it back, so thin lines and lettering drop out and only big blocks remain"""
    off_paper = np.max(np.abs(rgb - np.array(bg, dtype=np.float32)), axis=2) > noise
    mask = Image.fromarray((off_paper * 255).astype(np.uint8))
    solid = mask.filter(ImageFilter.MinFilter(11)).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.MaxFilter(3))
    # the 3 px growth catches the screenshots' anti-aliased rims; it must not take the paper next to them, or
    # a thin cream outline shows on a dark page
    paperish = np.max(np.abs(rgb - np.array(bg, dtype=np.float32)), axis=2) <= 3 * noise
    return (np.array(solid) > 0) & ~paperish


def with_screenshots(rgb, bg, noise):
    """paper becomes transparent, lines and lettering get smooth alpha, and the screenshots keep every pixel
    fully opaque (colour to alpha would make their colours see-through and dim them on a dark page)"""
    rgba = colour_to_alpha(rgb, bg, noise)
    solid = solid_areas(rgb, bg, noise)
    rgba[solid, :3] = rgb[solid]
    rgba[solid, 3] = 255
    return rgba, solid


def lighten_strokes(rgba, solid):
    """the dark-mode copy: dark, unsaturated pixels outside the screenshots (lines, lettering) become light"""
    rgb = rgba[..., :3]
    lum = rgb @ np.array([.299, .587, .114], dtype=np.float32)
    grey = (rgb.max(axis=2) - rgb.min(axis=2)) < 60
    strokes = (lum < 140) & grey & (rgba[..., 3] > 0) & ~solid
    out = rgba.copy()
    out[..., :3][strokes] = LIGHT_INK
    return out


def main():
    for rel in LINE_DIAGRAMS:
        png = IMG / rel
        src = Image.open(png)
        if src.mode == "RGBA" and src.getchannel("A").getextrema()[0] < 255:
            print("already transparent", rel)    # safe to run again: never treat see-through as black
            continue
        rgb = np.asarray(src.convert("RGB"), dtype=np.float32)
        rgba = colour_to_alpha(rgb, SHEET, noise=2)
        save(rgba, png, png.with_suffix(".webp"))
        print("transparent", rel)
    for rel in WITH_SCREENSHOTS:
        jpg = IMG / rel
        rgb = np.asarray(Image.open(jpg).convert("RGB"), dtype=np.float32)
        rgba, solid = with_screenshots(rgb, KASUMI, noise=7)
        # the .jpg stays as the fallback for browsers without webp; every current browser takes the webp
        save(rgba, path_webp=jpg.with_suffix(".webp"))
        save(lighten_strokes(rgba, solid), path_webp=jpg.with_name(jpg.stem + "-dark.webp"))
        print("transparent + dark copy", rel)


if __name__ == "__main__":
    main()
