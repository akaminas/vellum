"""build_palettes.py: the Vellum categorical palette, built in OKLCH.
Six hue families, each with four steps of one hue angle: TINT (container fills), FILL (bright body of a bar, point or
shape), TONE (lines and unoutlined marks) and DEEP (outlines, text on a tint). The lightness of tone and fill is searched
so that neighbouring series, and all pairs of the first three, clear the floors in OKLab dE x100: 15 in normal vision and
8 under protanopia or deuteranopia (Machado 2009); tones also need 3:1 contrast on white. A fill need not: it is always
drawn with a deep outline, which carries the contrast."""
import json, sys
import numpy as np
from colorlab import *

NAMES = ["coral", "jade", "violet", "amber", "leaf", "berry"]      # slot order; blue is deliberately not a family
HUES = [35, 190, 300, 75, 135, 355]
SURFACE = "#FFFFFF"


def mk(L, C, H):
    h, ok = oklch_to_hex(L, C, H)
    if not ok:
        C = min(C, max_chroma(L, H)); h, ok = oklch_to_hex(L, C, H)
    return h


def score(pal, surface, floor=3.0):
    adj = [(i, i + 1) for i in range(len(pal) - 1)]
    allp = [(i, j) for i in range(3) for j in range(3) if i < j]
    s_nv = min(de(pal[i], pal[j]) for i, j in adj + allp)
    s_cvd = min(de_cvd(pal[i], pal[j]) for i, j in adj + allp)
    s_con = min(contrast(h, surface) for h in pal)
    pen = (floor - s_con) * 40 if s_con < floor else 0
    return min(s_nv - 15, (s_cvd - 8) * 2) - pen, s_nv, s_cvd, s_con


def search(L_range, C, surface, floor, seed, hues=HUES):
    """Random search then hill climb over the six lightness values at fixed hue and target chroma."""
    rng = np.random.default_rng(seed); n = len(hues); best = None
    for _ in range(3000):
        Ls = rng.uniform(*L_range, n); pal = [mk(L, C, H) for L, H in zip(Ls, hues)]
        sc = score(pal, surface, floor)
        if best is None or sc[0] > best[0][0]: best = (sc, pal, Ls)
    sc, pal, Ls = best
    for _ in range(2500):
        k = rng.integers(n); L2 = Ls.copy(); L2[k] = np.clip(L2[k] + rng.normal(0, 0.02), *L_range)
        pal2 = [mk(L, C, H) for L, H in zip(L2, hues)]; sc2 = score(pal2, surface, floor)
        if sc2[0] > sc[0]: sc, pal, Ls = sc2, pal2, L2
    return pal, sc


def grey_de(h1, h2):
    """OKLab distance x100 of two colours reduced to the grey of their relative luminance (a greyscale print)."""
    return float(abs(np.cbrt(luminance(h1)) - np.cbrt(luminance(h2))) * 100)


def separate_grey(pal, surface, L_range, C, floor=3.0, grey_floor=8.0, step=0.005, hues=HUES):
    """Smallest change of lightness that puts every neighbouring pair grey_floor apart in greyscale.

    Only the families of a failing pair move, on a grid of `step` inside L_range, at the search's hue and target chroma.
    Candidates are tried in order of the sum of squared lightness changes; the first that also keeps the floors of score()
    is returned, as (palette, score). Raises if none does."""
    pairs = range(len(pal) - 1)
    free = sorted({k for i in pairs if grey_de(pal[i], pal[i + 1]) < grey_floor for k in (i, i + 1)})
    if not free:
        return pal, score(pal, surface, floor)
    start = [float(hex_to_oklch(h)[0]) for h in pal]
    grid = np.arange(L_range[0], L_range[1] + step / 2, step)
    mesh = np.stack(np.meshgrid(*[grid] * len(free), indexing="ij"), axis=-1).reshape(-1, len(free))
    cost = ((mesh - [start[k] for k in free]) ** 2).sum(axis=1)
    colour = {(k, L): mk(L, C, hues[k]) for k in free for L in grid}
    for Ls in mesh[np.argsort(cost, kind="stable")]:
        new = list(pal)
        for k, L in zip(free, Ls):
            new[k] = colour[k, L]
        if all(grey_de(new[i], new[i + 1]) >= grey_floor for i in pairs):
            sc = score(new, surface, floor)
            if sc[1] >= 15 and sc[2] >= 8 and sc[3] >= floor:
                return new, sc
    raise ValueError(f"no lightness in {L_range} separates the palette in greyscale by {grey_floor}")


def checks(sc):
    return dict(min_nv=round(sc[1], 1), min_cvd=round(sc[2], 1), min_contrast=round(sc[3], 2))


if __name__ == "__main__":
    tone, sc_t = search((0.46, 0.68), 0.15, SURFACE, 3.0, seed=11)
    fill, sc_f = search((0.72, 0.84), 0.12, SURFACE, 0.0, seed=12)
    tint = [mk(0.925, 0.045, H) for H in HUES]
    deep = [mk(0.40, 0.11, H) for H in HUES]
    for label, pal in (("tone", tone), ("fill", fill)):
        print(label); print(report(pal, SURFACE))
    out = dict(surface=SURFACE, names=NAMES, hues=HUES, tone=tone, fill=fill, tint=tint, deep=deep,
               checks=checks(sc_t), fill_checks=checks(sc_f))
    json.dump(out, open(sys.argv[1], "w"), indent=1)
