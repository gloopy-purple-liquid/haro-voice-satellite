# Haro base

A squat truncated cone that replaces the kit's stand. Haro sits in a dish on top, copied from the kit stand, and lifts off.

| | |
|---|---|
| Footprint | 76 mm (3 in) |
| Shell | 21.1 mm cone + 4.1 mm seat collar |
| Tray | 15 mm straight band underneath, clips into the shell |
| Haro sits | about 37 mm above the desk |

## Print

| File | Orientation | Supports |
|---|---|---|
| `stl/base_shell.stl` | wide foot down | tree supports |
| `stl/base_tray.stl` | floor down, tabs up | none |
| `stl/base_bottom.stl` | original flat plate, too shallow for real wiring | build plate only |
| `stl/base_plunger.stl` | flange down, only if your button can't reach through the wall | none |

PLA, 0.2 mm layers, 3 walls, about 15% infill. Put stick-on bumpers under the tray so the down-firing speaker can breathe.

## Layout

- **Speaker** (31 × 28 × 15 box, mounting ears cut off) face-down on the tray's grille, toward the front.
- **XIAO** at the rear, USB-C through the rear opening.
- **Amp** on the right.
- **Mic** under the ceiling, sound hole over the 2 mm top port.
- **Eye LED wires** go up through the hole in the center of the dish.

## Measured (2026-12-24 to 12-26)

- Kit stand: 38.45 mm foot, 29.56 mm top, 12.01 mm tall, 3.13 mm dish, no peg.
- Speaker box: 31.16 × 28 × 15.11 mm, without ears.

The XIAO, amp and mic positions use datasheet sizes.

## Build

```sh
openscad -o stl/base_shell.stl base.scad -D 'part="shell"'
openscad -o stl/base_tray.stl  base.scad -D 'part="tray"'
openscad -o fitcheck.stl       base.scad -D 'part="fitcheck"'   # must say "top level object is empty"
```

`tray_h` in `base.scad` sets the tray depth.
