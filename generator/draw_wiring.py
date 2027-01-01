#!/usr/bin/env python3
"""Board-to-board wiring: uv run --with cairosvg python generator/draw_wiring.py"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("L", HERE.parent / "perma-half" / "draw_layout.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

s = L.Svg(1530, 850)
T = s.text
RAW, BAT, V5, GND, SNS, COIL = "#d9480f", "#c2255c", "#d62828", "#222", "#b08900", "#2f7d5b"


def wire(color, *pts, w=4):
    s.path("M " + " L ".join(f"{x} {y}" for x, y in pts), stroke=color, width=w)


def hop(color, x, y0, y1, *over):
    """Vertical wire that bridges the horizontal wires at the given heights."""
    d = f"M {x} {y0}"
    for y in over:
        d += f" L {x} {y - 9} A 9 9 0 0 1 {x} {y + 9}"
    s.path(d + f" L {x} {y1}", stroke=color, width=4)


def dot(x, y, color):
    s.circle(x, y, 7, fill=color)


def board(x, y, w, h, title, sub, fill, pins):
    s.rect(x, y, w, h, fill=fill, stroke="#333", width=2, rx=10)
    cy = y + h / 2 - 7 * (len(sub) - 1)
    T(x + w / 2, cy - 4, title, size=15, anchor="middle", weight="bold")
    for i, line in enumerate(sub):
        T(x + w / 2, cy + 14 + 15 * i, line, size=11, anchor="middle", fill="#444")
    for px, py, name in pins:
        s.circle(px, py, 6, fill="#fff", stroke="#333", width=2)
        if px == x:
            T(px + 11, py + 4, name, size=12, weight="bold")
        elif px == x + w:
            T(px - 11, py + 4, name, size=12, anchor="end", weight="bold")
        else:
            T(px, py + (20 if py == y else -11), name, size=12, anchor="middle", weight="bold")


T(30, 42, "Desk bike: pedal power, board to board", size=22, weight="bold")
T(30, 66, "Every wire between the boards. A dot is a join; a bump is a crossing with no connection.", size=13, fill="#444")

for y, n in ((160, "A"), (190, "A"), (250, "B"), (280, "B")):
    wire(COIL, (180, y), (270, y))
wire(RAW, (480, 180), (600, 180))
wire(GND, (480, 280), (600, 280))
wire(BAT, (810, 180), (1030, 180))
wire(GND, (810, 280), (1030, 280))
wire(V5, (1210, 180), (1320, 180))
wire(GND, (1210, 280), (1320, 280))
wire(BAT, (420, 330), (420, 355), (970, 355))
wire(SNS, (320, 330), (320, 790), (1410, 790), (1410, 330), w=3)
hop(BAT, 970, 180, 495, 280)
hop(GND, 850, 280, 495, 355)
wire(BAT, (970, 605), (970, 675))
wire(GND, (850, 605), (850, 675))
dot(970, 180, BAT); dot(970, 355, BAT); dot(850, 280, GND)
s.rect(957, 390, 26, 60, fill="#fff", stroke="#333", width=2, rx=4)
s.line(970, 390, 970, 450, stroke=BAT, width=3)
T(995, 417, "3 A fuse", size=13, weight="bold")
T(995, 433, "close to P+", size=11, fill="#444")

T(540, 170, "up to 24 V", size=11, anchor="middle", fill=RAW, weight="bold")
T(890, 170, "up to 4.2 V", size=11, anchor="middle", fill=BAT, weight="bold")
T(1265, 170, "5 V", size=11, anchor="middle", fill=V5, weight="bold")
T(540, 298, "GND", size=11, anchor="middle")
T(1265, 298, "GND", size=11, anchor="middle")
T(640, 347, "battery voltage, for sensing only", size=11, anchor="middle", fill=BAT)
T(700, 782, "battery sense, half the battery voltage (optional)", size=11, fill=SNS)

board(30, 130, 150, 200, "Stepper", ["NEMA 17"], "#e8f3ec",
      [(180, 160, "coil A"), (180, 190, "coil A"), (180, 250, "coil B"), (180, 280, "coil B")])
board(270, 130, 210, 200, "Generator board", ["rectifier, crowbar,", "D9 and C1"], "#eaf1f8",
      [(270, 160, "T1"), (270, 190, "T1"), (270, 250, "T2"), (270, 280, "T2"),
       (480, 180, "IN+"), (480, 280, "IN-"), (320, 330, "SNS"), (420, 330, "BAT")])
board(600, 130, 210, 200, "Solar charger", ["CN3791, 6 V version"], "#e6eefc",
      [(600, 180, "SOLAR +"), (600, 280, "SOLAR -"), (810, 180, "BAT +"), (810, 280, "BAT -")])
board(1030, 130, 180, 200, "5 V boost", ["TPS61023"], "#f3ecfb",
      [(1030, 180, "VIN"), (1030, 280, "GND"), (1210, 180, "5V"), (1210, 280, "GND")])
board(1320, 130, 180, 200, "Controller", ["ESP32-C6 board"], "#fdf3e0",
      [(1320, 180, "BP30"), (1320, 280, "BN30"), (1410, 330, "A8")])
board(790, 495, 240, 110, "1S protection", ["Li-ion, 5 A or more"], "#fdeaf0",
      [(850, 495, "P-"), (970, 495, "P+"), (850, 605, "B-"), (970, 605, "B+")])
board(790, 675, 240, 75, "18650 cell", ["3000 mAh"], "#f4f4f4", [(850, 675, "-"), (970, 675, "+")])


def notes(x, y, head, lines):
    T(x, y, head, size=14, weight="bold")
    for i, line in enumerate(lines):
        T(x, y + 20 + 18 * i, line, size=12, fill="#333")


notes(360, 440, "Keep these straight", [
    "B+ and B- go to the cell and nothing else.",
    "All grounds meet at P-, never at B-.",
    "The charger and the boost share the fuse.",
    "Printed + and - markings win over lead colors.",
    "Use 20 AWG for power, 22-26 AWG for BAT and SNS."])
notes(360, 590, "Connect in this order", [
    "1. Cell to B- and B+. Fuse out.",
    "2. The other wires, except SOLAR + and BP30.",
    "3. Fuse in, check for 5 V at the boost. Fuse out,",
    "    connect BP30, fuse in.",
    "4. Check IN+ while pedaling: it must stay below 25 V.",
    "5. Stop pedaling, then connect IN+ to SOLAR +."])
notes(1060, 560, "USB", [
    "Disconnect the boost's 5 V wire before",
    "plugging USB-C into the controller, so the",
    "two 5 V supplies never meet."])

out = HERE / "generator-wiring.svg"
out.write_text(s.render())
import cairosvg
cairosvg.svg2png(url=str(out), write_to=str(out.with_suffix(".png")))
