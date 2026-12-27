#!/usr/bin/env python3
"""Generator schematic: uv run --with schemdraw --with cairosvg python generator/draw_schematic.py"""
from pathlib import Path
import schemdraw
import schemdraw.elements as e

out = Path(__file__).with_name("generator-schematic.svg")
with schemdraw.Drawing(show=False) as d:
    d.config(unit=2.4, fontsize=12)
    TOP, BOT = 6.0, 0.0
    xs = [0, 2, 5, 7]
    for k, x in enumerate(xs):                       # four half-bridges
        e.Schottky().at((x, 3)).to((x, TOP)).label(f"D{2*k+1}", loc="bottom")
        e.Schottky().at((x, BOT)).to((x, 3)).label(f"D{2*k+2}", loc="bottom")
        e.Dot().at((x, 3)); e.Dot().at((x, TOP)); e.Dot().at((x, BOT))
    for a, b, n in ((0, 2, "A"), (5, 7, "B")):       # coils
        e.Inductor2(loops=4).at((a, 3)).to((b, 3)).label(f"coil {n}", loc="top")
    e.Label().at((-0.8, 7.0)).label("NEMA 17 stepper, turned by the flywheel. D1-D8: 1N5819", halign="left")
    e.Line().at((0, TOP)).to((16.0, TOP)); e.Line().at((0, BOT)).to((33.7, BOT))
    # crowbar
    e.Zener().at((9.5, 3.6)).to((9.5, TOP)).label("Z1\n22 V", loc="top"); e.Dot().at((9.5, TOP))
    e.Resistor().at((9.5, 3.6)).to((9.5, 1.6)).label("R1 100", loc="top")
    e.Line().at((9.5, 1.6)).to((12.0, 1.6)); e.Dot().at((9.5, 1.6)); e.Dot().at((11.0, 1.6))
    e.Resistor().at((9.5, 1.6)).to((9.5, BOT)).label("R2 1k", loc="top"); e.Dot().at((9.5, BOT))
    e.Capacitor().at((11.0, 1.6)).to((11.0, BOT)).label("C2\n100n", loc="bottom"); e.Dot().at((11.0, BOT))
    q = e.SCR().at((13.0, TOP)).to((13.0, BOT)).label("Q1 SCR\nTYN612", loc="bottom", ofst=0.5)
    e.Line().at((12.0, 1.6)).to((q.gate.x, 1.6)); e.Line().at((q.gate.x, 1.6)).to(q.gate)
    e.Dot().at((13.0, TOP)); e.Dot().at((13.0, BOT))
    e.Label().at((14.2, 6.6)).label("up to 24 V")
    e.Schottky().at((15.0, TOP)).to((17.4, TOP)).label("D9 SB260", loc="bottom")
    e.Line().at((17.4, TOP)).to((20.4, TOP)); e.Dot().at((17.8, TOP))
    e.Capacitor(polar=True).at((17.8, TOP)).to((17.8, BOT)).label("C1\n470u 35V", loc="bottom"); e.Dot().at((17.8, BOT))

    def box(x, w, text):
        e.Rect(corner1=(0, 0), corner2=(w, 2.6), fill="#eef3fb").at((x, 4.2)).theta(0)
        e.Label().at((x + w / 2, 5.0)).label(text)
        e.Line().at((x + w / 2, 4.2)).to((x + w / 2, BOT)); e.Dot().at((x + w / 2, BOT))
    box(20.4, 3.0, "CN3791\ncharger\n6 V panel, 1 A")
    e.Line().at((23.4, TOP)).to((24.6, TOP)); e.Dot().at((24.6, TOP))
    e.Fuse().at((24.6, TOP)).to((24.6, 3.6)).label("3 A", loc="bottom")
    e.BatteryCell().at((24.6, 3.6)).to((24.6, BOT)).label("18650\nprotected", loc="bottom"); e.Dot().at((24.6, BOT))
    e.Line().at((24.6, TOP)).to((28.8, TOP)); e.Dot().at((27.8, TOP))
    e.Resistor().at((27.8, TOP)).to((27.8, 3.0)).label("R3\n220k", loc="top")
    e.Dot().at((27.8, 3.0)); e.Resistor().at((27.8, 3.0)).to((27.8, BOT)).label("R4\n220k", loc="top"); e.Dot().at((27.8, BOT))
    e.Line().at((27.8, 3.0)).to((33.7, 3.0)); e.Dot().at((29.2, 3.0))
    e.Capacitor().at((29.2, 3.0)).to((29.2, BOT)).label("C3 100n", loc="bottom"); e.Dot().at((29.2, BOT))
    box(28.8, 3.0, "5 V boost\nTPS61023")
    e.Line().at((31.8, TOP)).to((33.7, TOP))
    e.Label().at((33.9, TOP - .1)).label("V+  5 V (BP30)", halign="left")
    e.Label().at((33.9, 2.9)).label("SNS  GP5 (A8)", halign="left")
    e.Label().at((33.9, -.1)).label("V-  GND (BN30)", halign="left")
    e.Label().at((35.4, 7.0)).label("Controller board")
    d.save(str(out))
import cairosvg
cairosvg.svg2png(url=str(out), write_to=str(out.with_suffix(".png")), output_width=1900, background_color="white")
