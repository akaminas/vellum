"""check_overlap.py: find text that prints on top of other text in the built PDFs (matplotlib, ggplot2, LaTeX alike).

    python tools/check_overlap.py                  # every light PDF under docs/figures and docs/media
    python tools/check_overlap.py doubs            # only paths containing "doubs"

Word boxes come from Poppler (pdftotext -bbox). Each is cut to the middle 70 % of its height, so that ascender and
descender space does not count; two words collide when they then run into each other by more than 0.4 pt sideways
and a quarter of the lower box's height.
A word that crosses the page edge is reported too. It does not see text that only touches (abutting panel titles),
text drawn over marks (dots, bars, lines), text
turned into paths, or figures with no PDF: those still need to be looked at.
"""
import glob, html, os, re, subprocess, sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WORD = re.compile(r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">(.*?)</word>')
PAGE = re.compile(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', re.S)
TRIM, SHARE, ACROSS = 0.15, 0.25, 0.4          # share of the lower box's height; points


def collisions(pdf):
    xml = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, check=True).stdout.decode("utf-8", "replace")
    out = []
    for page, (W, H, body) in enumerate(PAGE.findall(xml), 1):
        words = []
        for x0, y0, x1, y1, w in WORD.findall(body):
            x0, y0, x1, y1 = map(float, (x0, y0, x1, y1))
            if x0 < -0.5 or y0 < -0.5 or x1 > float(W) + 0.5 or y1 > float(H) + 0.5:
                out.append((page, "off the page", html.unescape(w)))
            cut = TRIM * (y1 - y0)
            words.append((x0, y0 + cut, x1, y1 - cut, html.unescape(w)))
        words.sort()
        for i, a in enumerate(words):
            for b in words[i + 1:]:
                if b[0] >= a[2]: break
                dx = min(a[2], b[2]) - b[0]; dy = min(a[3], b[3]) - max(a[1], b[1])
                # a run into a word on the same line, or a clear vertical overlap
                if dx > ACROSS and dy > SHARE * min(a[3] - a[1], b[3] - b[1]): out.append((page, a[4], b[4]))
    return out


if __name__ == "__main__":
    pdfs = sorted(glob.glob(os.path.join(REPO, "docs", "figures", "**", "*_light.pdf"), recursive=True)
                  + [p for p in glob.glob(os.path.join(REPO, "docs", "media", "**", "*.pdf"), recursive=True)
                     if not p.endswith("_dark.pdf")])
    if sys.argv[1:]: pdfs = [p for p in pdfs if any(a in p for a in sys.argv[1:])]
    bad = 0
    for p in pdfs:
        c = collisions(p)
        if c:
            bad += 1
            print(f"{os.path.relpath(p, REPO)}: {len(c)}")
            for page, a, b in c[:12]: print(f"    p{page}  {a!r} / {b!r}")
    print(f"{len(pdfs)} PDFs checked, {bad} with colliding text")
    sys.exit(1 if bad else 0)
