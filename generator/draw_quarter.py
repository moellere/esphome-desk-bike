#!/usr/bin/env python3
"""The generator circuit on an ElectroCookie quarter-size board (17 rows, no rails).

Same circuit as generator-schematic.png. Checks the netlist and the clearance
between part bodies, then writes generator-quarter.svg / .png.

    uv run --with cairosvg python generator/draw_quarter.py
"""
import importlib.util
import itertools
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("L", HERE.parent / "perma-half" / "draw_layout.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

P = 46.0                                     # px per 0.1 in
X0, Y0 = 70.0, 120.0                         # board corner
COL = {c: i for i, c in enumerate("ABCDE")} | {c: i + 7 for i, c in enumerate("FGHIJ")}


def pos(h):                                  # in pitches: letters across, rows down
    return COL[h[0]], int(h[1:])


def px(x, y):
    return X0 + (x + 1.95) * P, Y0 + (y + 1.0) * P


NET = {3: "VG", 9: "GND"}
STRIPS = {(r, s): n for r, n in NET.items() for s in "LR"}
STRIPS.update({(5, "L"): "A1", (7, "L"): "A2", (5, "R"): "B1", (7, "R"): "B2",
               (10, "R"): "GND", (11, "R"): "VG", (12, "R"): "GATE", (14, "R"): "ZK", (15, "R"): "BAT",
               (10, "L"): "GND", (12, "L"): "VIN", (14, "L"): "VG", (15, "L"): "SNS", (17, "L"): "GND"})
COLOUR = {"VG": "#f4b6b0", "GND": "#b7c9ea", "A1": "#d8c3ea", "A2": "#d8c3ea", "B1": "#bfe3bf",
          "B2": "#bfe3bf", "GATE": "#f3eda0", "ZK": "#e6e0c8", "VIN": "#f8d49b", "BAT": "#f6cfe0",
          "SNS": "#fff2a8"}

# ref, value, {pin: hole}, kind, note. Upright diodes: "stand" is the hole under the body.
PARTS = [
    ("T1", "coil A", {"1": "A5", "2": "A7"}, "term", "2-way 5 mm screw terminal, motor coil A"),
    ("T2", "coil B", {"1": "J5", "2": "J7"}, "term", "2-way 5 mm screw terminal, motor coil B"),
    ("D1", "1N5819", {"K": "C3", "A": "C5"}, "up:C3", "upright, body over C3, band down"),
    ("D2", "1N5819", {"K": "E5", "A": "E9"}, "flat", "flat, band toward row 5; slide body toward row 9"),
    ("D3", "1N5819", {"K": "D3", "A": "D7"}, "flat", "flat, band toward row 3; slide body toward row 3"),
    ("D4", "1N5819", {"K": "C7", "A": "C9"}, "up:C9", "upright, body over C9, band up"),
    ("D5", "1N5819", {"K": "H3", "A": "H5"}, "up:H3", "upright, body over H3, band down"),
    ("D6", "1N5819", {"K": "F5", "A": "F9"}, "flat", "flat, band toward row 5; slide body toward row 9"),
    ("D7", "1N5819", {"K": "G3", "A": "G7"}, "flat", "flat, band toward row 3; slide body toward row 3"),
    ("D8", "1N5819", {"K": "H7", "A": "H9"}, "up:H9", "upright, body over H9, band up"),
    ("Q1", "TYN612", {"K": "J10", "A": "J11", "G": "J12"}, "scr",
     "metal tab toward the right edge; tab is live (VG)"),
    ("R2", "1k", {"1": "H10", "2": "H12"}, "up:H12", "gate to cathode, body over H12"),
    ("C2", "100nF", {"1": "G10", "2": "G12"}, "cap", "ceramic, gate noise filter"),
    ("R1", "100R", {"1": "I12", "2": "I14"}, "up:I14", "zener to gate, body over I14"),
    ("Z1", "1N4744A", {"K": "E14", "A": "F14"}, "flat", "15 V 1 W zener, flat, band toward E"),
    ("D9", "SR240", {"A": "C14", "K": "D12"}, "big:C14", "2 A 40 V. Upright over C14, band up; sleeve the long lead"),
    ("C1", "220uF 35V", {"+": "B12", "-": "B10"}, "elco", "8 mm can. + in B12, stripe (-) in B10"),
    ("R3", "220k", {"1": "G15", "2": "E15"}, "flat", "battery sense, upper; flat"),
    ("R4", "220k", {"1": "A15", "2": "A17"}, "up:A17", "battery sense, lower; body over A17"),
    ("C3", "100nF", {"1": "B15", "2": "B17"}, "cap", "ceramic, battery sense filter"),
]
WIRES = [("E3", "F3", "VG across the channel"), ("I3", "I11", "VG to Q1's middle leg"),
         ("F11", "D14", "VG to D9 and Z1"), ("D9", "G9", "GND across the channel"),
         ("I9", "I10", "GND to Q1's cathode"), ("A9", "A10", "GND to C1 -"),
         ("D10", "D17", "GND to IN-, R4 and C3")]
EXT = [("IN+", "E12", "charger SOLAR IN +", "#d63a2b"), ("IN-", "C17", "charger SOLAR IN -", "#222222"),
       ("BAT", "J15", "battery +, after the fuse", "#d63a2b"),
       ("SNS", "D15", "to A8 on the controller board (GP5)", "#e6c34a")]


SHIFT = {"D2": 0.2, "D6": 0.2, "D3": -0.2, "D7": -0.2}     # flat bodies slid along their leads


def body(ref, pins, kind):
    """Bodies as (circles) or (boxes), in pitches; flat parts run along their longer axis."""
    pts = [pos(h) for h in pins.values()]
    cx, cy = (sum(p[i] for p in pts) / len(pts) for i in (0, 1))
    cy += SHIFT.get(ref, 0)
    if kind.startswith("up"):
        x, y = pos(kind[3:])
        return ("c", x, y, 0.53 if ref[0] == "D" else 0.46)
    if kind.startswith("big"):
        return ("c", *pos(kind[4:]), 0.75)
    if kind == "elco":
        return ("c", cx, cy, 1.58)
    if kind == "cap":
        return ("b", cx - 0.5, cy - 0.95, cx + 0.5, cy + 0.95)
    if kind == "term":
        return ("b", cx - 1.58, cy - 2, cx + 1.58, cy + 2)
    if kind == "scr":                         # tab outward (right), 1.0 behind and 0.75 in front
        return ("b", cx - 0.75, cy - 2, cx + 1.0, cy + 2)
    half, r = (1.02, 0.53) if ref[0] in "DZ" else (1.25, 0.46)
    if pts[0][1] == pts[1][1]:
        return ("b", cx - half, cy - r, cx + half, cy + r)
    return ("b", cx - r, cy - half, cx + r, cy + half)


def gap(a, b):
    if a[0] == b[0] == "c":
        return ((a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5 - a[3] - b[3]
    if a[0] == "c":
        a, b = b, a
    if b[0] == "c":
        dx, dy = max(a[1] - b[1], 0, b[1] - a[3]), max(a[2] - b[2], 0, b[2] - a[4])
        return (dx * dx + dy * dy) ** 0.5 - b[3]
    dx, dy = max(a[1] - b[3], b[1] - a[3]), max(a[2] - b[4], b[2] - a[4])
    return max(dx, dy) if min(dx, dy) < 0 else (dx * dx + dy * dy) ** 0.5


def check():
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            a = parent[a]
        return a

    def strip(h):
        return h[1:] + ("L" if h[0] in "ABCDE" else "R")

    used, pins = {}, set()

    def occupy(h, who):
        assert h not in used, f"{h}: {used[h]} and {who}"
        used[h] = who

    for ref, _, pp, *_ in PARTS:
        for n, h in pp.items():
            occupy(h, ref)
            pins.add(f"{ref}.{n}")
            parent[find(f"{ref}.{n}")] = find(strip(h))
    for a, b, _ in WIRES:
        occupy(a, "wire")
        occupy(b, "wire")
        parent[find(strip(a))] = find(strip(b))
    for tag, h, *_ in EXT:
        occupy(h, tag)
        pins.add(tag)
        parent[find(tag)] = find(strip(h))
    expect = {
        "GND": "D2.A D4.A D6.A D8.A Q1.K R2.1 C2.1 C1.- IN- R4.2 C3.2",
        "VG": "D1.K D3.K D5.K D7.K Q1.A Z1.K D9.A",
        "A1": "T1.1 D1.A D2.K", "A2": "T1.2 D3.A D4.K",
        "B1": "T2.1 D5.A D6.K", "B2": "T2.2 D7.A D8.K",
        "ZK": "Z1.A R1.2", "GATE": "Q1.G R1.1 R2.2 C2.2",
        "VIN": "D9.K C1.+ IN+", "BAT": "BAT R3.1", "SNS": "SNS R3.2 R4.1 C3.1"}
    roots = {}
    for net, m in expect.items():
        rs = {find(x) for x in m.split()}
        assert len(rs) == 1, f"{net} is split"
        r = rs.pop()
        assert r not in roots, f"{net} shorted to {roots.get(r)}"
        roots[r] = net
    assert {x for m in expect.values() for x in m.split()} == pins
    for (r, s), n in STRIPS.items():
        assert roots.get(find(f"{r}{s}")) == n, f"strip {r}{s} drawn as {n}"
    print("NETLIST OK")
    bodies = {ref: body(ref, pp, k) for ref, _, pp, k, _ in PARTS}
    bodies["M3 top"], bodies["M3 bottom"] = ("c", 5.5, 1, 1.2), ("c", 5.5, 17, 1.2)   # screw heads
    for (a, A), (b, B) in itertools.combinations(bodies.items(), 2):
        g = gap(A, B)
        if g < 0.1:
            print(f"close: {a} / {b} {g * 2.54:+.2f} mm")
    for tag, h, *_ in EXT:                                        # wires need an open hole
        for b, B in bodies.items():
            if gap(("c", *pos(h), 0.3), B) < 0:
                print(f"wire {tag} at {h} is under {b}")


def main():
    check()
    s = L.Svg(1500, 1110)
    T = s.text
    T(X0, 40, "Desk-bike generator board, ElectroCookie quarter-size", size=22, weight="bold")
    T(X0, 64, "Top view, component side, letters A-J across and rows 1-17 down, as printed on the board. Each row is two "
      "5-hole strips, A-E and F-J.", size=12, fill="#444")
    T(X0, 82, "Dashed purple = insulated wire on the solder side. Red strips carry the raw generator voltage, up to "
      "about 17 V.", size=12, fill="#a02010", weight="bold")
    x, y = px(-1.9, -0.95)
    s.rect(x, y, 15 * P, 20 * P, fill="#eaf1f8", stroke="#24507a", width=2, rx=18)
    for (r, side), n in STRIPS.items():
        a = 0 if side == "L" else 7
        x, y = px(a - 0.42, r - 0.42)
        s.rect(x, y, 4.84 * P, 0.84 * P, fill=COLOUR[n], rx=8)
    for r in range(1, 18):
        for c in COL:
            x, y = px(COL[c], r)
            s.circle(x, y, 0.2 * P, fill="#c9a227")
            s.circle(x, y, 0.1 * P, fill="#4a3a10")
        for cx in (-2.25,) if r == 15 else (-2.25, 13.3):   # BAT leaves at row 15
            x, y = px(cx, r)
            T(x, y + 4, str(r), size=12, anchor="middle", fill="#24507a", weight="bold")
    for c in COL:
        for r in (0.05, 17.95):
            x, y = px(COL[c], r)
            T(x, y + 4, c, size=12, anchor="middle", fill="#24507a", weight="bold")
    for cx, cy, r in ((5.5, 1, 0.63), (5.5, 17, 0.63), (-0.75, 0.2, 0.43), (11.75, 0.2, 0.43), (-0.75, 17.8, 0.43), (11.75, 17.8, 0.43)):
        x, y = px(cx, cy)
        s.circle(x, y, r * P, fill="#fff", stroke="#888", width=1.5)
    for a, b, _ in WIRES:
        (x1, y1), (x2, y2) = px(*pos(a)), px(*pos(b))
        s.path(f"M {x1} {y1} L {x2} {y2}", stroke="#7d3cc2", width=5, dash="9 6", opacity=0.9)
        for x, y in ((x1, y1), (x2, y2)):
            s.circle(x, y, 0.17 * P, fill="#fff", stroke="#7d3cc2", width=2)
    for ref, val, pp, kind, _ in PARTS:
        B = body(ref, pp, kind)
        pts = {n: px(*pos(h)) for n, h in pp.items()}
        v = list(pts.values())
        if kind not in ("term", "scr", "elco"):
            s.line(*v[0], *v[1], stroke="#777", width=4)
        dark, fg = {"D": ("#222", "#fff"), "Z": ("#8a3b12", "#fff"), "R": ("#d9b98a", "#3a2500"), "C": ("#e8a33a", "#3a2500"),
                    "T": ("#2f7d5b", "#fff"), "Q": ("#2d2d2d", "#fff")}[ref[0]]
        if kind == "elco":
            dark, fg = "#20304a", "#fff"
        if B[0] == "c":
            x, y = px(B[1], B[2])
            s.circle(x, y, B[3] * P, fill=dark, stroke="#000", width=1.5, opacity=0.9)
        else:
            (x1, y1), (x2, y2) = px(B[1], B[2]), px(B[3], B[4])
            s.rect(x1, y1, x2 - x1, y2 - y1, fill=dark, stroke="#000", width=1.5, rx=5, opacity=0.9)
            x, y = (x1 + x2) / 2, (y1 + y2) / 2
            if kind == "scr":
                s.rect(x2 - 0.45 * P, y1, 0.45 * P, y2 - y1, fill="#a9adb3", stroke="#555")
            if kind == "flat" and ref[0] in "DZ":                 # cathode band
                kx, ky = pts["K"]
                if abs(kx - x) > abs(ky - y):
                    s.rect(x1 + 5 if kx < x else x2 - 12, y1, 7, y2 - y1, fill="#eee")
                else:
                    s.rect(x1, y1 + 5 if ky < y else y2 - 12, x2 - x1, 7, fill="#eee")
        for n, (hx, hy) in pts.items():
            if kind[:2] in ("up", "bi") and pp[n] == kind.split(":")[1]:
                continue                              # hole is under the body
            s.circle(hx, hy, 0.13 * P, fill="#ddd", stroke="#444", width=1.2)
            if n in "KAG+-" and (kind in ("scr", "elco")):
                T(hx - 0.34 * P, hy + 5, n, size=13, anchor="middle", fill="#fff", weight="bold")
        if kind == "term":
            T(x, y + 5, f"{ref} {val}", size=12, anchor="middle", fill=fg, weight="bold", rotate=-90)
        elif kind == "scr":
            T(x2 - 0.12 * P, y + 4, f"{ref} {val}  (tab)", size=11, anchor="middle", fill="#000", weight="bold", rotate=-90)
        elif kind in ("elco",) or kind.startswith("big"):
            T(x, y - 1, ref, size=14, anchor="middle", fill=fg, weight="bold")
            T(x, y + 15, val.split()[0], size=11, anchor="middle", fill=fg)
        else:
            T(x, y + 5, ref, size=13, anchor="middle", fill=fg, weight="bold")
    for tag, h, _, c in EXT:
        x, y = px(*pos(h))
        if tag == "BAT":
            ex, ey = px(13.9, pos(h)[1])
        else:
            ex, ey = px(pos(h)[0], 19.6)
        s.line(x, y, ex, ey, stroke="#444", width=8, opacity=0.8)
        s.line(x, y, ex, ey, stroke=c, width=5)
        s.circle(x, y, 0.17 * P, fill=c, stroke="#000", width=1.5)
        s.rect(ex - 20, ey - 3, 40, 20, fill="#fff", stroke="#444", rx=4)
        T(ex, ey + 12, tag, size=12, anchor="middle", weight="bold")
    tx = X0 + 15 * P + 90
    y = L.table(s, tx, Y0 + 10, "Parts", [("Ref", "Part", "Holes", "Note")] + [
        (r, v, "  ".join(f"{n} {h}" if not n.isdigit() else h for n, h in pp.items()), n2)
        for r, v, pp, _, n2 in PARTS], [34, 76, 120, 330])
    y = L.table(s, tx, y + 24, "Wires on the solder side (22 AWG, insulated)", [("From", "To", "Purpose")] + WIRES, [50, 50, 460])
    y = L.table(s, tx, y + 24, "Wires leaving the board", [("Tag", "Hole", "Goes to")] + [(t, h, n) for t, h, n, _ in EXT], [50, 50, 460])
    y += 24
    T(tx, y, "Notes", size=13, weight="bold")
    for line in ("Upright parts: the body stands over the named hole, and the other lead folds down",
                 "beside it. Sleeve that lead if it passes near another part.",
                 "T1 and T2: a coil's two wires go in the same terminal; their order doesn't matter.",
                 "Mount with the two M3 holes on the centre line. Q1 needs a clip-on heatsink on",
                 "its outer face, over the board edge, touching nothing: it is live.",
                 "C2 and C3 are ceramic, 50 V, 5 mm lead spacing; either way round."):
        y += 18
        T(tx, y, line, size=12, fill="#333")
    out = HERE / "generator-quarter.svg"
    out.write_text(s.render())
    import cairosvg
    cairosvg.svg2png(url=str(out), write_to=str(out.with_suffix(".png")))


if __name__ == "__main__":
    main()
