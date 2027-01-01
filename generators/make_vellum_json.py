"""make_vellum_json.py: the single source of truth for the Vellum style, computed in OKLCH and written as JSON.
Every hex in every asset and note is generated from this file."""
import json, sys
import numpy as np
from colorlab import *
from build_palettes import mk, search, checks, grey_de, separate_grey

A = json.load(open("palettes.json"))
names = A["names"]; hues = A["hues"]

# ---- neutrals (cool greys on hue 300, chroma ~0.015: the outlines and text are a plum-charcoal, not black)
light = dict(surface="#FFFFFF", card="#F7F5FA", grid="#E9E6EE", rule="#C6C1CE", muted="#6F6A7A", secondary="#4F4A59", ink="#231F2B")
dark = dict(surface="#1F1C26", card="#2A2633", grid="#37323F", rule="#524C5E", muted="#A29CAC", secondary="#C9C4D1", ink="#EFECF4")

# ---- light families: tint (containers), fill (bodies), tone (lines), deep (outlines, text on tint)
tone_l, fill_l, tint_l, deep_l = A["tone"], A["fill"], A["tint"], A["deep"]
checks_l, fill_checks_l = A["checks"], A["fill_checks"]

# ---- dark twin: same hue angles, steps searched again on the dark surface; deeps become light outlines
tone_d, sc = search((0.68, 0.86), 0.13, dark["surface"], 3.0, seed=3, hues=hues)
tone_d, sc = separate_grey(tone_d, dark["surface"], (0.68, 0.86), 0.13, 3.0, hues=hues)
fill_d, sc_f = search((0.60, 0.74), 0.12, dark["surface"], 0.0, seed=4, hues=hues)
tint_d = [mk(0.36, 0.055, H) for H in hues]; deep_d = [mk(0.91, 0.06, H) for H in hues]
checks_d, fill_checks_d = checks(sc), checks(sc_f)
assert all(grey_de(a, b) >= 8 for tones in (tone_l, tone_d) for a, b in zip(tones, tones[1:])), "tones merge in greyscale"


def ramp(H, dark_mode):
    Ls = [0.93, 0.84, 0.74, 0.64, 0.54, 0.45, 0.36]
    Cs = [0.04, 0.08, 0.12, 0.14, 0.14, 0.12, 0.09]
    if dark_mode: Ls = Ls[::-1]; Cs = Cs[::-1]
    return [mk(L, C, H) for L, C in zip(Ls, Cs)]


seq_l = {n: ramp(H, False) for n, H in zip(names, hues)}
seq_d = {n: ramp(H, True) for n, H in zip(names, hues)}

# ---- diverging: coral (warm) <-> jade (cool) through a neutral midpoint
div_l = seq_l["coral"][5:0:-1] + ["#E6E3EA"] + seq_l["jade"][1:6]
div_d = seq_d["coral"][1:6][::-1] + ["#55505E"] + seq_d["jade"][1:6]

# ---- status: reserved, never a series colour (checked: far from every tone or clearly deeper)
status_l = dict(good="#007835", warning="#DAB327", serious="#CA6719", critical="#B02A2D")  # saturated on purpose: status is small marks plus an icon, never a series
status_d = dict(good="#5FC27A", warning="#DAB327", serious="#F08A3C", critical="#F06B6B")

# ---- semantic slots: what each family is used for by default
slots = dict(primary="coral", secondary="jade", tertiary="violet", quaternary="amber", quinary="leaf", senary="berry",
             highlight="coral", baseline="violet", reference="amber", model="jade", data="coral", mainland="violet", island="jade")


# ---- gradients: multi-hue sequential scales between neighbouring families, interpolated in OKLCH with monotone lightness
def gradient(knots, dark_mode, n=9, cmax=0.14):
    """knots: hue angles at equal spacing along the gradient (unwrapped, degrees). Light mode runs from near white to deep;
    dark mode from near the surface to light. Chroma follows a bell so the middle stops are the most coloured."""
    Ls = np.linspace(0.34, 0.90, n) if dark_mode else np.linspace(0.94, 0.36, n)
    t = np.linspace(0, 1, n)
    Cs = 0.02 + (cmax - 0.02) * np.sin(np.pi * t) ** 0.8
    xs = np.linspace(0, 1, len(knots))
    Hs = np.interp(t, xs, knots) % 360
    return [mk(L, C, H) for L, C, H in zip(Ls, Cs, Hs)]


GRAD_KNOTS = dict(lagoon=[135, 190, 300], ember=[80, 35, -5], shore=[75, 135, 190])
GRAD_USE = dict(lagoon="general magnitude with more range than one family: leaf to jade to violet",
                ember="warm magnitude, a heat or a risk: amber to coral to berry",
                shore="neutral-warm to cool magnitude: amber to leaf to jade")
gradients = {k: dict(hues=v, use=GRAD_USE[k], light=gradient(v, False), dark=gradient(v, True)) for k, v in GRAD_KNOTS.items()}
for k, g in gradients.items():
    for m in ("light", "dark"):
        Ls = [hex_to_oklch(h)[0] for h in g[m]]
        assert all(np.diff(Ls) < 0) if m == "light" else all(np.diff(Ls) > 0), (k, m, "lightness not monotone")
        print("gradient", k, m, g[m], "min dL", round(min(abs(np.diff(Ls))), 3), "min adjacent dE", round(min(de(a, b) for a, b in zip(g[m][:-1], g[m][1:])), 1))

out = dict(
    name="Vellum", version="2.0",
    description="White page, six bright-but-soft hue families led by coral, each in four steps of one hue angle (tint, fill, tone, deep). "
                "Every filled shape carries a deep outline of its own hue. Dark twin on plum charcoal.",
    families=[dict(name=n, hue=h, light=dict(tint=tint_l[i], fill=fill_l[i], tone=tone_l[i], deep=deep_l[i]),
                   dark=dict(tint=tint_d[i], fill=fill_d[i], tone=tone_d[i], deep=deep_d[i])) for i, (n, h) in enumerate(zip(names, hues))],
    order=names, slots=slots,
    light=dict(neutrals=light, tone=tone_l, fill=fill_l, tint=tint_l, deep=deep_l, sequential=seq_l, diverging=div_l, status=status_l, checks=checks_l, fill_checks=fill_checks_l),
    dark=dict(neutrals=dark, tone=tone_d, fill=fill_d, tint=tint_d, deep=deep_d, sequential=seq_d, diverging=div_d, status=status_d, checks=checks_d, fill_checks=fill_checks_d),
    gradients=gradients,
    typography=dict(title="Arial", body="Arial", mono="Consolas",
                    latex=dict(title="TeX Gyre Heros (tgheros)", body="TeX Gyre Heros (tgheros)", engine="any; lualatex or xelatex for fontspec"),
                    web=dict(title="Arial, Helvetica, 'Liberation Sans', sans-serif", body="Arial, Helvetica, 'Liberation Sans', sans-serif")),
    marks=dict(line_pt=1.8, thin_line_pt=0.7, ring_pt=0.9, marker_pt2=30, outline_pt=0.9, corner_pt=3, bar_gap_px=2, band_alpha=0.7, grid_pt=0.5, dotted=[1, 3]),
    sizes=dict(title=10, subtitle=8, panel_title=10, unit_line=8, axis_label=8, tick=8, annotation=8, footer=6),
)
json.dump(out, open(sys.argv[1], "w"), indent=1)
# verification printout
print("dark tones", tone_d, checks_d)
print("status light min dE to tones:", {k: round(min(de(v, t) for t in tone_l), 1) for k, v in status_l.items()})
print("status dark contrast:", {k: round(contrast(v, dark["surface"]), 2) for k, v in status_d.items()})
print("text contrast light: ink", round(contrast(light["ink"], light["surface"]), 2), "secondary", round(contrast(light["secondary"], light["surface"]), 2), "muted", round(contrast(light["muted"], light["surface"]), 2))
print("text contrast dark: ink", round(contrast(dark["ink"], dark["surface"]), 2), "secondary", round(contrast(dark["secondary"], dark["surface"]), 2), "muted", round(contrast(dark["muted"], dark["surface"]), 2))
print("deep on tint (light):", [round(contrast(d, t), 2) for d, t in zip(deep_l, tint_l)])
print("deep on tint (dark):", [round(contrast(d, t), 2) for d, t in zip(deep_d, tint_d)])
print("div light", div_l); print("div dark", div_d)
