# Pedal-powered supply

**Design only: simulated and netlist-checked, not built yet.**

A NEMA 17 stepper turned by the flywheel charges one 18650 cell, and the cell
runs the controller. Use it with the firmware's **Auto Sleep** switch.

![Board-to-board wiring](generator-wiring.png)

![Schematic](generator-schematic.png)

![Board layout](generator-layout.png)

It is a second half-size Perma-Proto beside the controller board, because the
free columns there are crossed by the rail jumpers and this side carries up to
about 17 V. The controller board needs only three wires: 5 V to BP30 and GND to
BN30, in place of the USB-C breakout, and battery sense to A8 (GP5). The
firmware doesn't read battery sense yet.

### Quarter-size version

The same circuit on an ElectroCookie quarter-size board (38 x 51 mm, 17 rows, no
power rails). Build either one.

![Quarter-size layout](generator-quarter.png)

- It is tight, and the spacing assumes typical part sizes: place every part before
  soldering any.
- Four of the rectifier diodes, D9, R1, R2 and R4 stand upright.
- C1 is 220 uF instead of 470 uF so that an 8 mm can fits. The charger board has
  its own input capacitor.
- The charger, battery protection, fuse and boost boards stay off this board.

## How it works

- **D1-D8** rectify the two motor coils.
- **D9 and C1** feed the CN3791 charger, the 6 V panel version. The common blue
  45 x 20 mm board has an R050 sense resistor, about 2.4 A. D9 must then be a 2 A
  part or larger (SR240, or SB260/SR560), not a 1N5819. A DO-27 part such as the SR560
  may need 22 AWG wire tails to fit the holes. For 1 A, fit a 0.12 ohm 1 W 2512.
- **Battery.** One genuine 3000 mAh 18650 rated for at least 2.5 A charging
  (Samsung 30Q), behind a 1S lithium-ion protection board (4.2 V, 5 A or more).
  The boost would otherwise drain the cell far too low. Avoid cells labelled
  above about 4000 mAh: no 18650 holds that much.
- **Crowbar (Z1, R1, R2, C2, Q1).** With no load, for instance once the cell is
  full, the voltage rises with speed. At about 16 V (Z1, 15 V) Q1 shorts the generator until you stop pedaling. The coils limit the
  current to about 1.7 A, inside the motor's 2 A rating. Q1 then dissipates about
  2.4 W, so give it a clip-on heatsink; its tab is live.
- **Why 15 V for Z1.** The CN3791 chip accepts 28 V, but the charger board's own
  limit isn't published, so the crowbar trips well below that. Charging runs at
  about 6 V and isn't affected. With a full battery it trips sooner, and charging
  stays off until you stop pedaling.
- **Boost.** Use one with a low idle current (TPS61023 type). Power-bank boards
  switch off at the controller's sleep current.

## Choosing the drive wheel

Simulated for a 17HS19-2004S1 (0.59 Nm, 2 A, 3 mH; 1.4 ohm assumed) with
silicon-diode drops:

| Motor speed | Open-circuit voltage | Power into the charger, held at 6 V |
|---|---|---|
| 400 rpm | 7 V | 0.2 W |
| 500 rpm | 9 V | 1.8 W |
| 600 rpm | 11 V | 3.6 W |
| 800 rpm | 16 V: about where the crowbar trips if unloaded | 6.9 W |
| 1000 rpm | 20 V | 8.3 W |
| 1300 rpm | 27 V | 9.3 W |

The controller needs roughly 0.6 W, so aim for **600 rpm at an easy cadence and
no more than about 1000 rpm at your fastest**. Measure the flywheel's rpm and its
diameter where the wheel will touch, then:

    wheel diameter = flywheel diameter x flywheel rpm / motor rpm

A bigger wheel turns the motor more slowly. If the wheel comes out impractically
large, run it on a smaller radius of the flywheel. Before connecting the
charger, check with a meter that the voltage collapses at about 16 V. If it
passes 18 V, stop.

## Rebuilding the drawings

    uv run --with cairosvg python generator/draw_generator.py
    uv run --with cairosvg python generator/draw_quarter.py
    uv run --with cairosvg python generator/draw_wiring.py
    uv run --with schemdraw --with cairosvg python generator/draw_schematic.py
