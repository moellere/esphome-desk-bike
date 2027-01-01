#!/usr/bin/env python3
"""Generator front end for the desk bike, on a second half-size Perma-Proto.

A NEMA 17 stepper turned by the flywheel charges one 18650 cell, which runs the
controller. Uses the drawing code of ../perma-half/draw_layout.py with this
file's own data, checks the netlist, and writes generator-layout.svg / .png.

    uv run --with cairosvg python generator/draw_generator.py
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("L", HERE.parent / "perma-half" / "draw_layout.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
P, MM, hole = L.P, L.MM, L.hole

L.NET_COLOUR.update({"VG": "#f4b6b0", "AC1": "#d8c3ea", "AC2": "#bfe3bf", "VIN": "#f8d49b",
                     "ZK": "#e6e0c8", "GATE": "#f3eda0", "BAT": "#f6cfe0", "BATS": "#f3eda0",
                     "NC": "#eeeeee"})
AC = {3: "AC1", 5: "AC1", 8: "AC2", 10: "AC2"}
L.STRIPS = {(c, h): (n, "") for c, n in AC.items() for h in "TB"}
L.STRIPS.update({(13, "T"): ("GND", ""), (14, "T"): ("VG", ""), (15, "T"): ("GATE", ""),
                 (17, "T"): ("ZK", ""), (20, "T"): ("VIN", ""), (22, "T"): ("GND", ""),
                 (25, "T"): ("VIN", ""), (27, "T"): ("GND", ""),
                 (20, "B"): ("BAT", ""), (22, "B"): ("BATS", ""), (24, "B"): ("GND", "")})
L.RAILS = {"TN": ("GND", "#2b6cd6"), "TP": ("VG", "#d63a2b"),
           "BN": ("GND", "#2b6cd6"), "BP": ("NC", "#999999")}

PARTS = []
for n, c in enumerate(AC):
    PARTS.append((f"D{2*n+1}", "diode", "1N5819", [f"TP{c}", f"J{c}"], "band toward the TP rail"))
    PARTS.append((f"D{2*n+2}", "diode", "1N5819", [f"A{c}", f"BN{c}"], "band toward row A"))
PARTS += [
    ("T1", "term", "coil A", ["G3", "G5"], "2-way screw terminal: motor coil A"),
    ("T2", "term", "coil B", ["G8", "G10"], "2-way screw terminal: motor coil B"),
    ("Q1", "scr", "TYN612", ["H13", "H14", "H15"], "K A G, clip-on heatsink; its tab is live (VG)"),
    ("R1", "res", "100R", ["G15", "G17"], "zener to gate"),
    ("R2", "res", "1k", ["F13", "F15"], "gate to cathode"),
    ("C2", "cap", "100nF", ["J13", "J15"], "ceramic, gate noise filter"),
    ("Z1", "diode", "1N4744A", ["TP17", "J17"], "15 V 1 W zener, band toward the TP rail"),
    ("D9", "diode", "SR240", ["J20", "TP20"], "2 A 40 V. Band toward row J: keeps C1 out of the crowbar"),
    ("C1", "elco", "470uF 35V", ["G20", "G22"], "+ in G20, stripe (-) in G22"),
    ("T3", "term", "charger", ["G25", "G27"], "2-way screw terminal: G25 = IN+, G27 = IN-"),
    ("R3", "res", "220k", ["C20", "C22"], "battery sense, upper"),
    ("R4", "res", "220k", ["D22", "D24"], "battery sense, lower"),
    ("C3", "cap", "100nF", ["E22", "E24"], "ceramic, battery sense filter"),
]
WIRES = [(f"E{c}", f"F{c}", "under", "motor node across the channel", True) for c in AC] + [
    ("TN1", "BN1", "top", "GND: top rail to bottom rail", True),
    ("I13", "TN13", "under", "SCR cathode to GND (insulated)", True),
    ("J14", "TP14", "under", "SCR anode to VG", True),
    ("J22", "TN22", "under", "C1 - to GND (insulated)", True),
    ("F20", "F25", "under", "VIN to T3", True),
    ("J27", "TN27", "under", "T3 IN- to GND (insulated)", True),
    ("B24", "BN24", "under", "R4 / C3 to GND", False)]
EXTERNAL = [("BAT", "A20", ("#d63a2b", "#d63a2b"), "battery +, after the fuse"),
            ("SNS", "A22", ("#e6c34a", "#e6c34a"), "to A8 on the controller board (GP5)")]
L.PARTS, L.WIRES, L.EXTERNAL = PARTS, WIRES, EXTERNAL
L.LABEL_BELOW, L.LABEL_LEFT, L.LABEL_RIGHT = {"R1"}, {"C2"}, {"C3"}


def check():
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            a = parent[a]
        return a

    def node(h):
        if h[:2] in L.RAILS:
            return h[:2]
        return h[1:] + ("T" if h[0] in "FGHIJ" else "B")

    used, pins = {}, {}
    names = {"diode": "KA", "scr": "KAG", "elco": "+-"}

    def occupy(h, who):
        assert h not in used, f"hole {h} used twice: {used[h]} and {who}"
        used[h] = who

    for ref, kind, _, holes, _ in PARTS:
        for n, h in zip(names.get(kind, "12"), holes):
            pins[f"{ref}.{n}"] = h
            occupy(h, ref)
            parent[find(f"{ref}.{n}")] = find(node(h))
    for a, b, *_ in WIRES:
        occupy(a, "wire")
        occupy(b, "wire")
        parent[find(node(a))] = find(node(b))
    for tag, h, *_ in EXTERNAL:
        occupy(h, tag)
        parent[find(tag)] = find(node(h))
        pins[tag] = h
    expect = {
        "GND": "D2.A D4.A D6.A D8.A Q1.K R2.1 C2.1 C1.- T3.2 R4.2 C3.2",
        "VG": "D1.K D3.K D5.K D7.K Q1.A Z1.K D9.A",
        "A+": "T1.1 D1.A D2.K", "A-": "T1.2 D3.A D4.K",
        "B+": "T2.1 D5.A D6.K", "B-": "T2.2 D7.A D8.K",
        "ZK": "Z1.A R1.2", "GATE": "Q1.G R1.1 R2.2 C2.2",
        "VIN": "D9.K C1.+ T3.1", "BAT": "BAT R3.1", "SENSE": "SNS R3.2 R4.1 C3.1"}
    roots = {}
    for net, members in expect.items():
        rs = {find(m) for m in members.split()}
        assert len(rs) == 1, f"{net} is split"
        r = rs.pop()
        assert r not in roots, f"{net} shorted to {roots.get(r)}"
        roots[r] = net
    listed = {m for v in expect.values() for m in v.split()}
    assert listed == set(pins), listed ^ set(pins)
    print("NETLIST OK")


def draw_term(s, ref, value, holes):
    (x1, y), (x2, _) = hole(holes[0]), hole(holes[1])
    m = (x1 + x2) / 2
    s.rect(m - 5.08 * MM, y - 4 * MM, 10.16 * MM, 8 * MM, fill="#2f7d5b", stroke="#174a35", width=1.5, rx=3)
    for x in (x1, x2):
        s.circle(x, y, 0.33 * P, fill="#d9d9d9", stroke="#555")
        s.line(x - 6, y - 6, x + 6, y + 6, stroke="#555", width=2)
    s.text(m, y - 0.75 * P, f"{ref} {value}", size=10, anchor="middle", fill="#fff", weight="bold")
    if ref == "T3":
        s.text(x1, y + 0.72 * P, "IN+", size=10, anchor="middle", fill="#fff", weight="bold")
        s.text(x2, y + 0.72 * P, "IN-", size=10, anchor="middle", fill="#fff", weight="bold")


def draw_scr(s, ref, value, holes):
    cx, y = hole(holes[1])
    w = 10.16 * MM
    s.rect(cx - w / 2, y - 2.5 * MM, w, 4.4 * MM, fill="#2d2d2d", stroke="#000", width=1.5, rx=2, opacity=0.9)
    s.rect(cx - w / 2, y - 2.5 * MM, w, 1.3 * MM, fill="#a9adb3", stroke="#555")
    for h, lab in zip(holes, "KAG"):
        hx, hy = hole(h)
        s.circle(hx, hy, 0.2 * P, fill="#d9d9d9", stroke="#555")
        s.text(hx, hy + 4, lab, size=9, anchor="middle", weight="bold")
    s.text(cx, y - 0.42 * P, f"{ref} {value}", size=10, anchor="middle", fill="#fff", weight="bold")


def main():
    check()
    s = L.Svg(1700, 1260)
    s.text(L.X0, 40, "Desk-bike generator board, on a second half-size Perma-Proto", size=22, weight="bold")
    s.text(L.X0, 66, "Top view, component side. The top + rail carries the raw generator voltage (up to about "
           "17 V), NOT 5 V. The bottom + rail is unused.", size=12, fill="#a02010", weight="bold")
    s.text(L.X0, 84, "Dashed purple = insulated wire on the solder side. Solid green = jumper on top. "
           "Diodes stand upright; the band is the white end.", size=12, fill="#444")
    L.draw_board(s)
    for a, b, side, _, heavy in WIRES:
        L.draw_wire(s, a, b, side, heavy)
    for ref, kind, value, holes, _ in PARTS:
        if kind in ("res", "cap", "diode"):
            label = "" if ref[0] == "D" and ref != "D9" else value     # D1-D8: value in the table
            L.two_pin(s, kind, ref, label, holes)
    for ref, kind, value, holes, _ in PARTS:
        if kind == "term":
            draw_term(s, ref, value, holes)
        elif kind == "scr":
            draw_scr(s, ref, value, holes)
        elif kind == "elco":
            (x1, y), (x2, _) = hole(holes[0]), hole(holes[1])
            s.circle((x1 + x2) / 2, y, 5 * MM, fill="#20304a", stroke="#000", width=1.5, opacity=0.9)
            s.text((x1 + x2) / 2, y - 4, "C1", size=11, anchor="middle", fill="#fff", weight="bold")
            s.text((x1 + x2) / 2, y + 12, "470uF", size=9, anchor="middle", fill="#dbe7f5")
            s.text(x1 - 8, y + 5, "+", size=15, anchor="middle", fill="#ff6b5b", weight="bold")
    L.draw_external(s)
    lx, y = L.X0 + L.BOARD_W + 80, L.Y0 + 20
    s.text(lx, y, "Off the board", size=13, weight="bold")
    for line in ("T1, T2: the four motor wires. Each",
                 "coil's two wires share a terminal;",
                 "their order doesn't matter.", "",
                 "T3: to the CN3791 charger's solar",
                 "input, 6 V version.", "",
                 "Charger BAT+/BAT-: to the 18650",
                 "through a 1S protection board, with",
                 "a 3 A fuse at its +.", "",
                 "After the fuse: to the 5 V boost's",
                 "VIN, and to A20 here.", "",
                 "Boost 5 V / GND: to BP30 / BN30 on",
                 "the controller board, in place of",
                 "the USB-C breakout.", "",
                 "SNS: to A8 on the controller board."):
        y += 18
        s.text(lx, y, line, size=12, fill="#333")
    ty = L.Y0 + L.BOARD_H + 80
    rows = [("Tag", "Hole", "Wire")] + [(t, h, n) for t, h, _, n in EXTERNAL]
    L.table(s, L.X0, ty, "Off-board wires", rows, [46, 56, 250])
    rows = [("From", "To", "Side", "Purpose")] + [
        (a, b, side, n + (" (22 AWG)" if hv else "")) for a, b, side, n, hv in WIRES]
    L.table(s, L.X0 + 450, ty, "Jumpers and links", rows, [52, 52, 52, 300])
    rows = [("Ref", "Part", "Holes", "Note")] + [
        (r, v, " ".join(h), n) for r, _, v, h, n in PARTS]
    L.table(s, L.X0 + 960, ty, "Parts", rows, [36, 90, 100, 0], size=10)
    out = HERE / "generator-layout.svg"
    out.write_text(s.render())
    import cairosvg
    cairosvg.svg2png(url=str(out), write_to=str(out.with_suffix(".png")))


if __name__ == "__main__":
    main()
