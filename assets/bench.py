#!/usr/bin/env python3
"""Draws the "What's on the bench" graph: python3 assets/bench.py writes bench-dark.svg and bench-light.svg.

Every line in EDGES runs from the sender to the receiver: the dots travel along the path from its first point to its
last, and the arrowhead sits on the last. The script stops if a line does not start on its sender's edge or does not
end on its receiver's edge. A two-way link is two lines. Standard library only.
"""
from math import hypot
from pathlib import Path

W, H = 960, 1010
C1, C2, C3, C4 = 134, 365, 595, 826          # the four columns

THEMES = {
    "dark": dict(text="#e6edf3", sub="#9198a1", panel="#0d1117", inner="#131920", pill="#1c232c", line="#30363d",
                 pillline="#3d444d", flow="#7dd3fc", ring="#d2a8ff", pub="#10283a", ringfill="#241a35", led="#3fb950",
                 band=("#4b535d", "#aab4bf", "#d5dce3", "#2b323a"), rail=".38", glow=".22"),
    "light": dict(text="#1f2328", sub="#59636e", panel="#ffffff", inner="#f6f8fa", pill="#ffffff", line="#d1d9e0",
                  pillline="#c3ccd5", flow="#0b5cad", ring="#7a3fd1", pub="#e8f3ff", ringfill="#f5efff", led="#1a7f37",
                  band=("#4b535d", "#9aa5b1", "#c9d1d9", "#30363d"), rail=".38", glow=".14"),
}

# id: (centre x, centre y, width, title, subtitle, style). Styles: pub = public repo, ring = public ring repo.
NODES = {
    "firmware":  (C1, 120, 196, "colmi-ring-firmware", "patched firmware", "ring"),
    "rings":     (480, 120, 204, "", "", "rings"),
    "app":       (C4, 88, 196, "RingLab", "Android app", "ring"),
    "tools":     (C4, 152, 196, "colmi-ring-tools", "sync to a PC", "ring"),

    "game":      (C1, 268, 150, "4v4 tactics game", "TypeScript · Three.js", ""),
    "discord":   (C1, 384, 150, "Discord", "chat · alerts · devlog", ""),
    "vcc":       (C2, 268, 164, "hermes-vcc-engine", "context compaction", "pub"),
    "hermes":    (C2, 384, 164, "Hermes Agent", "AI agent · cron jobs", ""),
    "llama":     (C3, 384, 164, "llama.cpp router", "local Qwen4 35B", ""),
    "comfy":     (C4, 384, 164, "ComfyUI", "image generation", ""),

    "control":   (C1, 562, 190, "Control Room", "uptime · GPUs · spend", ""),
    "transmute": (C2, 562, 190, "Transmute", "offline file converter", ""),
    "lookout":   (C3, 562, 190, "Lookout", "watches for opportunities", ""),
    "gallery":   (C4, 562, 190, "AI Gallery", "rates image models", ""),
    "deck":      (C1, 624, 190, "The Deck", "home page for every app", ""),
    "transcribe": (C2, 624, 190, "Transcribe", "Whisper speech to text", ""),
    "leadradar": (C3, 624, 190, "Lead Radar", "municipal lead tracker", ""),
    "benchbook": (C4, 624, 190, "Benchbook", "before/after benchmarks", ""),
    "loom":      (C1, 686, 190, "Loom", "network defence", ""),
    "pifleet":   (C2, 686, 190, "Pi Fleet", "Raspberry Pis", ""),
    "smarthub":  (C3, 686, 190, "Smart Hub", "smart home devices", ""),
    "modeller":  (C4, 686, 190, "3D Modeller", "viewer · slicer · printer", ""),

    "pihole":    (249, 822, 300, "Pi-hole", "DNS and DHCP on a Pi Zero 2 W", ""),
    "govee":     (C3, 822, 190, "Govee", "lights · plugs · sensors", ""),
    "p1s":       (C4, 822, 190, "Bambu P1S", "3D printer", ""),

    "airborne":  (C1, 938, 196, "airborne-oxide", "Rust drone flight software", "pub"),
    "attendex":  (C2, 938, 196, "Attendex", "attendance · live demo", "pub"),
    "oasis":     (C3, 938, 196, "OxidizedOasis", "Rust data catalog", ""),
    "vpn":       (C4, 938, 196, "Rust VPN", "dual encryption", ""),
}
PILL_H, RING_H = 46, 68
HUB = (26, 488, 908, 238)                    # x, y, width, height of the Home Hub panel

# sender, receiver, points, label (what is sent), label x, label y, text-anchor
EDGES = [
    ("firmware", "rings", [(232, 120), (378, 120)], "patched image", 305, 111, "middle"),
    ("firmware", "app", [(134, 97), (134, 74), (733, 74)], "which readings the stock firmware makes up", 431, 66, "middle"),
    ("rings", "app", [(582, 104), (734.5, 104)], "readings", 655, 97, "middle"),
    ("rings", "tools", [(582, 136), (734.5, 136)], "readings", 655, 129, "middle"),

    ("game", "discord", [(134, 291), (134, 361)], "devlog", 143, 330, "start"),
    ("discord", "hermes", [(209, 377), (283, 377)], "messages", 237.5, 368, "middle"),
    ("hermes", "discord", [(283, 393), (209, 393)], "replies", 237.5, 410, "middle"),
    ("vcc", "hermes", [(365, 291), (365, 361)], "compacted context", 374, 330, "start"),
    ("llama", "hermes", [(513, 384), (447, 384)], "answers", 471.5, 375, "middle"),
    ("comfy", "llama", [(744, 384), (677, 384)], "unload", 711, 375, "middle"),
    ("control", "discord", [(134, 539), (134, 407)], "uptime alerts", 143, 466, "start"),
    ("hermes", "transmute", [(306, 407), (306, 539)], "nightly PRs", 298, 466, "end"),
    ("hermes", "HUB", [(374, 407), (374, 488)], "API calls", 366, 466, "end"),
    ("lookout", "hermes", [(552, 539), (552, 448), (424, 448), (424, 407)], "finds to send", 488, 466, "middle"),
    ("llama", "lookout", [(638, 407), (638, 539)], "answers", 646, 466, "start"),
    ("comfy", "gallery", [(826, 407), (826, 539)], "images", 834, 466, "start"),

    ("pihole", "loom", [(152, 799), (152, 709)], "DNS log", 144, 762, "end"),
    ("loom", "pihole", [(184, 709), (184, 799)], "device names", 192, 762, "start"),
    ("pifleet", "pihole", [(334, 709), (334, 799)], "commands", 342, 762, "start"),
    ("govee", "smarthub", [(579, 799), (579, 709)], "readings", 571, 762, "end"),
    ("smarthub", "govee", [(611, 709), (611, 799)], "commands", 619, 762, "start"),
    ("p1s", "modeller", [(810, 799), (810, 709)], "status · camera", 802, 762, "end"),
    ("modeller", "p1s", [(842, 709), (842, 799)], "print jobs", 850, 762, "start"),
]


def box(name):
    """x, y, width, height of a node, or of the Home Hub panel."""
    if name == "HUB":
        return HUB
    x, y, w, *_, style = NODES[name]
    h = RING_H if style == "rings" else PILL_H
    return x - w / 2, y - h / 2, w, h


def on_edge(p, name):
    """True when p is within 2 px of the node's outline, rounded corners included."""
    x, y, w, h = box(name)
    r = 20 if name == "rings" else 14 if name == "HUB" else h / 2
    dx, dy = abs(p[0] - x - w / 2) - w / 2 + r, abs(p[1] - y - h / 2) - h / 2 + r
    return abs(hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - r) <= 2


def path(points, r=12, gap=3):
    """An SVG path through the points with rounded corners, stopped just short of the receiver."""
    (ax, ay), (bx, by) = points[-2:]
    n = abs(bx - ax) + abs(by - ay)
    pts = points[:-1] + [(bx - (bx - ax) / n * gap, by - (by - ay) / n * gap)]
    d = f"M{pts[0][0]:g},{pts[0][1]:g}"
    for (px, py), (x, y), (qx, qy) in zip(pts, pts[1:], pts[2:]):
        a, b = abs(x - px) + abs(y - py), abs(qx - x) + abs(qy - y)
        k = min(r, a / 2, b / 2)
        d += (f" L{x - (x - px) / a * k:g},{y - (y - py) / a * k:g}"
              f" Q{x:g},{y:g} {x + (qx - x) / b * k:g},{y + (qy - y) / b * k:g}")
    return d + f" L{pts[-1][0]:g},{pts[-1][1]:g}"


def ring_icon(cx, cy, t):
    """A smart ring lying flat: the band, its rim, and the sensor lights on the inside wall."""
    y, tall = cy - 8, 16                     # centre of the rim, height of the band
    return (f'<clipPath id="hole"><ellipse cx="{cx}" cy="{y}" rx="27" ry="10.5"/></clipPath>'
            f'<linearGradient id="band"><stop offset="0" stop-color="{t["band"][0]}"/>'
            f'<stop offset=".3" stop-color="{t["band"][1]}"/><stop offset="1" stop-color="{t["band"][0]}"/></linearGradient>'
            f'<path d="M{cx - 32},{y} v{tall} a32,14 0 0 0 64,0 v-{tall} Z" fill="url(#band)"/>'
            f'<ellipse cx="{cx}" cy="{y}" rx="32" ry="14" fill="{t["band"][2]}"/>'
            f'<ellipse cx="{cx}" cy="{y}" rx="27" ry="10.5" fill="{t["band"][3]}"/>'
            f'<ellipse cx="{cx}" cy="{y + tall}" rx="27" ry="10.5" fill="{t["ringfill"]}" clip-path="url(#hole)"/>'
            f'<circle class="p" cx="{cx - 4}" cy="{y - 5}" r="2.4"/>'
            f'<circle cx="{cx - 4}" cy="{y - 5}" r="2.4" fill="{t["led"]}"/>'
            f'<circle cx="{cx + 5}" cy="{y - 5}" r="1.8" fill="#f85149"/>')


def node(name, t):
    x, y, w, title, sub, style = NODES[name]
    bx, by, _, h = box(name)
    if style == "rings":
        return (f'<rect x="{bx:g}" y="{by:g}" width="{w}" height="{h}" rx="20" fill="{t["ringfill"]}" '
                f'stroke="{t["ring"]}" stroke-width="1.6"/>'
                + ring_icon(x - 52, y, t)
                + f'<text class="l" x="{x + 44}" y="{y - 12}" text-anchor="middle">Colmi rings</text>'
                f'<text class="s" x="{x + 44}" y="{y + 6}" text-anchor="middle">R09 and R12</text>'
                f'<text class="s" x="{x + 44}" y="{y + 22}" text-anchor="middle">Bluetooth LE</text>')
    fill, stroke, sw = {"pub": (t["pub"], t["flow"], 1.6), "ring": (t["ringfill"], t["ring"], 1.6)}.get(
        style, (t["pill"], t["pillline"], 1))
    return (f'<rect x="{bx:g}" y="{by:g}" width="{w}" height="{h}" rx="{h / 2:g}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}"/>'
            f'<text class="l" x="{x}" y="{y - 3}" text-anchor="middle">{title}</text>'
            f'<text class="s" x="{x}" y="{y + 14}" text-anchor="middle">{sub}</text>')


def draw(t):
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">What's on the bench</title>
<desc id="d">My Colmi smart ring projects, the apps and services on my home server, and my other projects. Dots move from sender to receiver, and each label says what is sent.</desc>
<style>
text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}}
.l{{font-size:14px;font-weight:600;fill:{t["text"]}}}
.s{{font-size:11.5px;fill:{t["sub"]}}}
.h{{font-size:12px;font-weight:700;letter-spacing:.1em;fill:{t["sub"]}}}
.e{{font-size:11.5px;fill:{t["sub"]}}}
.r,.f,.g{{fill:none;stroke:{t["flow"]}}}
.r{{stroke-opacity:{t["rail"]};stroke-width:1.5}}
.f,.g{{stroke-linecap:round;stroke-dasharray:.01 27.99;animation:flow 1.3s linear infinite}}
.f{{stroke-width:4.5}}
.g{{stroke-width:10;stroke-opacity:{t["glow"]}}}
.c .r,.c .f,.c .g{{stroke:{t["ring"]}}}
.p{{fill:none;stroke:{t["led"]};stroke-width:1.4;opacity:0;transform-box:fill-box;transform-origin:center;animation:pulse 2.4s ease-out infinite}}
@keyframes flow{{to{{stroke-dashoffset:-28}}}}
@keyframes pulse{{0%{{opacity:.9;transform:scale(1)}}100%{{opacity:0;transform:scale(3)}}}}
@media (prefers-reduced-motion:reduce){{.f,.g,.p{{animation:none;display:none}}}}
</style>
<defs>''']
    for key in ("flow", "ring"):
        out.append(f'<marker id="a-{key}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="8" markerHeight="8" '
                   f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="{t[key]}"/></marker>')
    out.append("</defs>")

    panel = f'fill="{t["panel"]}" stroke="{t["line"]}"'
    out += [
        f'<rect x="12" y="12" width="936" height="184" rx="16" {panel}/>',
        '<text class="h" x="30" y="37">COLMI SMART RINGS</text>',
        # the home server: an L, so what lives outside it (the game, Discord) sits in the notch
        f'<path d="M282,216 H932 a16,16 0 0 1 16,16 V728 a16,16 0 0 1 -16,16 H28 a16,16 0 0 1 -16,-16 V448 '
        f'a16,16 0 0 1 16,-16 H250 a16,16 0 0 0 16,-16 V232 a16,16 0 0 1 16,-16 Z" {panel}/>',
        f'<text class="h" x="930" y="241" text-anchor="end">HOME SERVER</text>',
        f'<rect x="496" y="316" width="430" height="104" rx="14" fill="{t["inner"]}" stroke="{t["line"]}"/>',
        '<text class="h" x="512" y="339">TWO PASCAL GPUS</text>',
        '<text class="s" x="910" y="339" text-anchor="end">GTX 1080 + GTX 1070</text>',
        f'<rect x="{HUB[0]}" y="{HUB[1]}" width="{HUB[2]}" height="{HUB[3]}" rx="14" fill="{t["inner"]}" stroke="{t["line"]}"/>',
        '<text class="h" x="338" y="513">HOME HUB</text><text class="s" x="420" y="513">one Python server</text>',
        f'<rect x="12" y="872" width="936" height="104" rx="16" {panel}/>',
        '<text class="h" x="30" y="897">ALSO ON THE BENCH</text>',
    ]

    for i, (src, dst, pts, *_) in enumerate(EDGES):
        assert on_edge(pts[0], src), f"{src} -> {dst}: starts off its sender"
        assert on_edge(pts[-1], dst), f"{src} -> {dst}: ends off its receiver"
        ring = "firmware" in (src, dst) or "rings" in (src, dst)
        d, late = path(pts), f'style="animation-delay:-{i * 0.37 % 1.3:.2f}s"'
        out.append(f'<g data-from="{src}" data-to="{dst}"{" class=" + chr(34) + "c" + chr(34) if ring else ""}>'
                   f'<path class="r" d="{d}" marker-end="url(#a-{"ring" if ring else "flow"})"/>'
                   f'<path class="g" d="{d}" {late}/><path class="f" d="{d}" {late}/></g>')
    out += [f'<g id="n-{n}">{node(n, t)}</g>' for n in NODES]
    out += [f'<text class="e" x="{x}" y="{y}" text-anchor="{anchor}">{label}</text>' for *_, label, x, y, anchor in EDGES]
    out.append('<text class="s" x="30" y="998">Dots move from sender to receiver. Labels say what is sent.</text>'
               '<text class="s" x="930" y="998" text-anchor="end">Coloured outline = public repo, linked below</text>')
    return "\n".join(out) + "\n</svg>\n"


if __name__ == "__main__":
    for theme, colours in THEMES.items():
        Path(__file__).with_name(f"bench-{theme}.svg").write_text(draw(colours))
