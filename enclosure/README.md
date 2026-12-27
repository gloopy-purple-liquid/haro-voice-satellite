# Haro base

A short cone that replaces the kit’s stand. Haro sits in a dish on top (copied from the stock stand) and lifts right off.

It’s 76mm across at the bottom. The cone is about 21mm tall with a 4mm collar for the dish, and the tray adds a 15mm band underneath. Haro ends up about 37mm off the desk.

| File | Orientation | Supports |
|---|---|---|
| `stl/base_shell.stl` | wide end down | tree supports |
| `stl/base_tray.stl` | flat side down, tabs up | none |
| `stl/base_bottom.stl` | the first flat bottom, too shallow once everything is wired | build plate only |
| `stl/base_plunger.stl` | only if your button can’t reach through the wall | none |

I printed in PLA at 0.2mm with 3 walls and 15% infill. Put stick-on bumpers under the tray so the speaker (which fires down) can breathe.

Inside, the speaker sits face down on the grille toward the front with its mounting ears cut off. The XIAO goes at the back with the USB-C through the opening, the amp on the right and the mic under the ceiling with its sound hole over the small hole on top. The eye LED wires go up through the hole in the middle of the dish.

I measured the stock stand (38.45mm bottom, 29.56mm top, 12mm tall, 3.13mm dish, no peg) and the speaker box (31.16 x 28 x 15.11mm without the ears). The XIAO, amp and mic sizes come from their datasheets.

To rebuild the STLs:

```
openscad -o stl/base_shell.stl base.scad -D 'part="shell"'
openscad -o stl/base_tray.stl  base.scad -D 'part="tray"'
openscad -o fitcheck.stl       base.scad -D 'part="fitcheck"'
```

The fit check should come out empty (OpenSCAD says “top level object is empty”). `tray_h` in `base.scad` sets how deep the tray is.
