"""asset_version.py: one version stamp for the site's CSS, JavaScript and vellum.json.

GitHub Pages and browsers cache these files by URL, so a rebuilt page can be drawn with an old stylesheet (black icons
after a colour family was renamed). build_site.py appends ?v=<stamp> to every link to them; the stamp is a hash of
their contents, so it changes only when one of them does. check_site.py fails on a missing or stale stamp.
"""
import glob, hashlib, json, os, re

DOCS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs"))
# a local link to a .css or .js under assets/, from a page at any depth, with or without an old stamp
LINK = re.compile(r'((?:href|src)=")((?:\.\./)*assets/(?:css|js)/[^"?#:]+\.(?:css|js))(?:\?v=[0-9a-f]+)?(")')


def scripts():
    """The site's JavaScript files, as paths relative to docs/."""
    return sorted(os.path.relpath(p, DOCS).replace("\\", "/")
                  for p in glob.glob(os.path.join(DOCS, "assets", "js", "**", "*.js"), recursive=True))


def version():
    names = sorted(scripts() + ["assets/css/site.css", "assets/css/vellum-tokens.css", "assets/vellum.json"])
    h = hashlib.sha256()
    for name in names:
        with open(os.path.join(DOCS, name), "rb") as f:
            h.update(name.encode() + b"\0" + f.read().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()[:10]


def import_map(v):
    """Modules import each other by bare path; the map sends each of those to the stamped URL too."""
    imports = {f"./{s}": f"./{s}?v={v}" for s in scripts()}
    return f'<script type="importmap">{json.dumps({"imports": imports}, separators=(",", ":"))}</script>'


def pages():
    """Every built HTML page (docs/dev holds test harnesses)."""
    return [p for p in sorted(glob.glob(os.path.join(DOCS, "**", "*.html"), recursive=True))
            if not os.path.relpath(p, DOCS).startswith("dev")]
