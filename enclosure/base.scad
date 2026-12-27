// Haro base: squat truncated cone that replaces the kit's stand.
// DRAFT 2026-11-21: part sizes are from listings and datasheets, not measured yet.
// 2026-12-24: Haro seat measured (kit stand); electronics still unmeasured.
// Every value marked MEASURE must be replaced with caliper numbers (Task 7 step 1).
//
// Render:  openscad -o stl/base_shell.stl  base.scad -D 'part="shell"'
//          openscad -o stl/base_bottom.stl base.scad -D 'part="bottom"'
//          openscad -o stl/base_tray.stl  base.scad -D 'part="tray"'        (deeper bottom, replaces the plate)
//          openscad -o stl/plunger.stl    base.scad -D 'part="plunger"'     (print flange-down)
//          openscad -o stl/fitcheck.stl    base.scad -D 'part="fitcheck"'   (must be EMPTY)
//          part="preview" shows everything with ghosted parts.
//
// Axes: +X right, -Y front (button side), +Y rear (USB-C), Z up. Origin = center of the footprint, on the desk.

part = "preview";

/* ---------------- measured parts (MEASURE) ---------------- */
// Speaker: DWEII 4 ohm 3 W enclosed box. MEASURED 2026-12-26: 31.16 x 28 x 15.11. Lies face DOWN on the bottom plate grille.
spk = [31.16 + 0.4, 28 + 0.4, 15.11];   // +0.4 slip clearance in XY
spk_pos = [0, -8];              // center XY
// Seeed XIAO ESP32-S3: 21 x 17.8 PCB; tallest = USB-C (~3.2 on a 1.2 board). USB-C points to the rear (+Y).
xiao = [17.8, 21, 5.0];         // envelope incl. shield + USB-C
xiao_pos = [0, 19];
xiao_standoff = 1.0;            // gap under the board for bottom-side solder joints
// MAX98357A breakout (clone): ~19 x 18 PCB, wires soldered direct (no terminal block).
amp = [18, 19, 4.0];
amp_pos = [21, -1];
// INMP441 breakout: ~14 x 14 PCB, bottom-port mic. Mounted to the ceiling, port facing up.
mic = [14, 14, 3.0];
mic_pos = [0, 19];               // moved out from 16.5 so the port clears the seat collar
// 6x6 tactile button mounted on its side, actuator facing FRONT (-Y); a printed
// plunger pin in the 4 mm wall hole reaches it. Envelope: 6.2 wide, 5 deep (body + actuator), 6.2 tall.
btn = [6.2, 5.0, 6.2];

/* ---------------- Haro seat (measured from the kit stand, 2026-12-24) ---------------- */
// The kit stand is a 12.01 mm tall cone, 38.45 mm foot, 29.56 mm top, with a 3.13 mm deep
// dish in the top. No peg: Haro just rests in the dish. We copy the dish on a short collar.
dish_rim_d = 29.56;             // kit stand top outer dia
dish_depth = 3.13;              // kit stand dish depth at center
dish_in_d = dish_rim_d - 2.4;   // assume ~1.2 mm rim (photo); dish surface inside it
dish_R = (pow(dish_in_d / 2, 2) + pow(dish_depth, 2)) / (2 * dish_depth);  // sphere radius that fits (~31 mm, Haro ~62 mm ball)
collar_h = dish_depth + 1.0;    // collar height above the shell top; 1 mm floor under the dish center
collar_foot_d = 34;             // collar flares out a bit, like the kit stand (keeps clear of the mic port)
wire_hole_d = 3.2;              // 4 thin LED leads (2 pre-wired 0603 LEDs, 2 wires each)
/* ---------------- shell ---------------- */
foot_d = 76;                    // hard limit (3 in)
top_d = 56;
wall = 2.0;
top_t = 2.5;
clear = 1.0;                    // air above the tallest part
plate_t = 2.5;                  // bottom plate thickness (sits in a recess)
feet_h = 1.5;                   // feet under the plate: lets the down-firing speaker breathe
H = plate_t + spk[2] + clear + top_t;   // shell height: the speaker is the tallest part

// Bottom plate: clip-in. Flexible tabs rise from the plate, run parallel to the
// sloped inner wall, and their hooks snap into shallow grooves in the wall.
// Hooks are ramped on both sides: a firm pull at the pry notch releases them.
clip_angles = [30, 150, 230, 310];     // clear of USB (90), button (270), amp, speaker
clip_w = 8;                     // tab width
clip_t = 1.0;                   // tab thickness (flex)
clip_len = 8;                   // tab height above the plate
clip_gap = 0.25;                // tab outer face to the inner wall
hook_p = 1.3;                   // hook protrusion into the groove
hook_h = 1.6;                   // hook height
pry_angle = 180;                // fingernail/screwdriver notch in the shell bottom edge

// USB-C plug opening (plug overmold ~12.5 x 6.5)
usb_w = 13; usb_h = 7.5;

$fn = 96;
eps = 0.01;
fit_gap = 0.05;                 // envelopes float this far off surfaces they rest on, so the fit check ignores mere contact

module cone(r0, r1, h) cylinder(h = h, r1 = r0, r2 = r1);

module outer() cone(foot_d / 2, top_d / 2, H);
// inner radius follows the outer slope, so the wall is a constant `wall` thick (measured horizontally)
function inner_r(z) = foot_d / 2 - wall - (foot_d - top_d) / 2 * z / H;
module inner() translate([0, 0, -eps]) cone(inner_r(0), inner_r(H - top_t), H - top_t + eps);

/* ---------- part envelopes (for the fit check and preview) ---------- */
xiao_z = plate_t + xiao_standoff;
module p_speaker() translate([spk_pos[0] - spk[0] / 2, spk_pos[1] - spk[1] / 2, plate_t + fit_gap]) cube(spk);
module p_xiao() translate([xiao_pos[0] - xiao[0] / 2, xiao_pos[1] - xiao[1] / 2, xiao_z]) cube(xiao);
module p_amp() translate([amp_pos[0] - amp[0] / 2, amp_pos[1] - amp[1] / 2, plate_t + fit_gap]) cube(amp);
module p_mic() translate([mic_pos[0] - mic[0] / 2, mic_pos[1] - mic[1] / 2, H - top_t - mic[2] - fit_gap]) cube(mic);
// actuator face sits just behind the inner wall at the button's top edge
btn_front_y = -inner_r(plate_t + btn[2]) + 0.3;
btn_z = plate_t + btn[2] / 2;           // actuator center height
module p_button() translate([-btn[0] / 2, btn_front_y, plate_t + fit_gap]) cube(btn);
module parts() { p_speaker(); p_xiao(); p_amp(); p_mic(); p_button(); }

/* ---------- shell ---------- */
clip_z1 = plate_t + clip_len;          // tab top (shell coordinates, plate seated)
module clip_tab() {
    // slanted slab following the inner wall
    hull() {
        translate([inner_r(plate_t) - clip_gap - clip_t, -clip_w / 2, plate_t - eps]) cube([clip_t, clip_w, eps]);
        translate([inner_r(clip_z1) - clip_gap - clip_t, -clip_w / 2, clip_z1 - eps]) cube([clip_t, clip_w, eps]);
    }
    // hook: ramp in on the way up (top) and a steeper ramp on the bottom so a firm pull releases it
    zb = clip_z1 - hook_h;
    hull() {
        translate([inner_r(zb) - clip_gap - eps, -clip_w / 2, zb]) cube([eps, clip_w, eps]);
        translate([inner_r(zb + 0.5) - clip_gap, -clip_w / 2, zb + 0.5]) cube([hook_p, clip_w, eps]);
        translate([inner_r(clip_z1) - clip_gap - eps, -clip_w / 2, clip_z1 - eps]) cube([eps, clip_w, eps]);
    }
}
module clip_grooves() {
    // follows the wall slope so it never cuts through the outside (min 0.6 mm skin left)
    zb = clip_z1 - hook_h - 0.3; zt = clip_z1 + 0.3;
    d = min(hook_p - clip_gap + 0.3, wall - 0.6);
    for (a = clip_angles) rotate(a) hull() {
        translate([inner_r(zb) - 1, -(clip_w + 0.8) / 2, zb]) cube([1 + d, clip_w + 0.8, eps]);
        translate([inner_r(zt) - 1, -(clip_w + 0.8) / 2, zt]) cube([1 + d, clip_w + 0.8, eps]);
    }
}

module shell() {
    difference() {
        union() {
            difference() { outer(); inner(); }
            // mic/speaker acoustic wall hanging from the ceiling, between them
            translate([-11, spk_pos[1] + spk[1] / 2 + 0.6, plate_t + spk[2] - 4])
                cube([22, 1.2, H - top_t - (plate_t + spk[2] - 4) + eps]);
            // Haro seat collar (copy of the kit stand's top)
            translate([0, 0, H - eps]) cylinder(h = collar_h + eps, d1 = collar_foot_d, d2 = dish_rim_d);
        }
        // recess for the bottom plate
        translate([0, 0, -eps]) cylinder(r = foot_d / 2 - wall + 0.01, h = plate_t + eps);
        // clip grooves + pry notch
        clip_grooves();
        rotate(pry_angle) translate([foot_d / 2 - wall - 1, -4, -eps]) cube([wall + 2, 8, 1.2]);
        // dish Haro rests in
        translate([0, 0, H + collar_h - dish_depth + dish_R]) sphere(r = dish_R, $fn = 192);
        // LED wire channel through the dish center
        translate([0, 0, H - top_t - 1]) cylinder(d = wire_hole_d, h = top_t + collar_h + 2);
        // mic port (top, over the mic)
        translate([mic_pos[0], mic_pos[1], H - top_t - 1]) cylinder(d = 2.0, h = top_t + 2);
        // USB-C opening, rear
        translate([xiao_pos[0] - usb_w / 2, 20, xiao_z + 1.2 + 1.6 - usb_h / 2]) cube([usb_w, 30, usb_h]);
        // button actuator hole, front lower edge
        translate([0, -20, btn_z]) rotate([90, 0, 0]) cylinder(d = 4.0, h = 30);
    }
}

/* ---------- button plunger (OPTIONAL: owner's button has a long actuator that reaches through the hole itself, 2026-12-26) ---------- */
function outer_r(z) = foot_d / 2 - (foot_d - top_d) / 2 * z / H;
plg_d = 3.6;                            // in the 4.0 hole
plg_out = 1.0;                          // sticks out past the outer wall
plg_shaft = outer_r(btn_z) - inner_r(btn_z) + plg_out;
plg_gap = inner_r(btn_z) - (-btn_front_y);      // inner wall to the actuator face, along the hole axis
plg_flange_d = 5.8;                     // must stay above the bottom plate (btn_z - 2.9 > plate_t)
plg_flange_t = plg_gap - 0.3;           // 0.3 slack so it doesn't pre-press the button
module plunger() {                      // modeled along +Z, flange at z = 0
    cylinder(d = plg_flange_d, h = plg_flange_t);
    translate([0, 0, plg_flange_t - eps]) cylinder(d = plg_d, h = plg_shaft + eps);
    translate([0, 0, plg_flange_t + plg_shaft - 0.6]) cylinder(d1 = plg_d, d2 = plg_d - 1.2, h = 0.6 + eps);  // rounded-ish cap
}
// in place: flange against the inner wall, shaft out the front (-Y)
module plunger_placed() translate([0, -inner_r(btn_z) + plg_flange_t, btn_z]) rotate([90, 0, 0]) plunger();

/* ---------- bottom plate ---------- */
plate_r = foot_d / 2 - wall - 0.25;     // 0.25 mm fit clearance
module bottom() {
    difference() {
        union() {
            cylinder(r = plate_r, h = plate_t);
            for (a = clip_angles) rotate(a) clip_tab();
            for (a = [0, 90, 180, 270] + [22.5, 22.5, 22.5, 22.5]) rotate(a)
                translate([plate_r - 5, 0, -feet_h]) cylinder(d = 6, h = feet_h + eps);
        }
        // speaker grille (hex-ish hole field under the speaker face)
        for (ix = [-4 : 4], iy = [-3 : 3])
            let (x = spk_pos[0] + ix * 3.2 + (iy % 2) * 1.6, y = spk_pos[1] + iy * 3.0)
                if (abs(x - spk_pos[0]) < spk[0] / 2 - 3 && abs(y - spk_pos[1]) < spk[1] / 2 - 3)
                    translate([x, y, -1]) cylinder(d = 1.8, h = plate_t + 2, $fn = 12);
    }
}

/* ---------- tray (2026-12-26): replaces the flat plate when the wiring needs more height ----------
   Same top as the plate (fits the shell's bottom recess, same clip tabs), but the floor drops
   tray_h lower inside a straight 76 mm band, so the interior gains tray_h of height.
   The speaker sits face-down on the tray floor grille. Only this part is reprinted. */
tray_ring_r = plate_r - 2;             // inner radius of the band AND the lip, so the lip sits right on the band (no overhang)
tray_h = 15;                            // extra interior height
module tray() {
    difference() {
        union() {
            // band: straight outer wall continuing the shell's foot
            translate([0, 0, -tray_h]) difference() {
                cylinder(r = foot_d / 2, h = tray_h);
                translate([0, 0, plate_t]) cylinder(r = tray_ring_r, h = tray_h);
            }
            // lip that seats in the shell recess (annulus, plate_t tall)
            difference() {
                cylinder(r = plate_r, h = plate_t);
                translate([0, 0, -eps]) cylinder(r = tray_ring_r, h = plate_t + 2 * eps);
            }
            for (a = clip_angles) rotate(a) clip_tab();
            // no printed feet (owner 2026-12-26: print flat); add stick-on bumpers so the grille can breathe
        }
        // open the band's inside up through the lip
        translate([0, 0, -tray_h + plate_t]) cylinder(r = tray_ring_r, h = tray_h + plate_t);
        // speaker grille in the tray floor
        for (ix = [-4 : 4], iy = [-3 : 3])
            let (x = spk_pos[0] + ix * 3.2 + (iy % 2) * 1.6, y = spk_pos[1] + iy * 3.0)
                if (abs(x - spk_pos[0]) < spk[0] / 2 - 3 && abs(y - spk_pos[1]) < spk[1] / 2 - 3)
                    translate([x, y, -tray_h - 1]) cylinder(d = 1.8, h = plate_t + 2, $fn = 12);
        // USB-C plug overmold can hang low: notch the band at the rear
        translate([xiao_pos[0] - usb_w / 2, 20, -4]) cube([usb_w, 30, 4 + plate_t + 1]);   // only the top 4 mm of the band
    }
}

/* ---------- outputs ---------- */
if (part == "shell") shell();
else if (part == "plunger") plunger();
else if (part == "tray") translate([0, 0, tray_h]) tray();
else if (part == "preview_tray") { shell(); color("gray") tray(); }
else if (part == "bottom") translate([0, 0, feet_h]) bottom();
else if (part == "fitcheck") {
    // Must render EMPTY: any solid here is a part colliding with the shell or the plate.
    intersection() { union() { shell(); bottom(); } parts(); }
    intersection() { plunger_placed(); union() { p_button(); bottom(); } }
}
else {  // preview
    shell();
    bottom();
    color("orange") plunger_placed();
    %parts();
}

echo(str("plunger: shaft ", plg_shaft, " flange_t ", plg_flange_t));
echo(str("HARO_BASE shell height = ", H, " mm; with seat collar = ", H + collar_h, " mm; Haro sits at ", H + collar_h - dish_depth, " mm; dish R = ", dish_R, "; footprint = ", foot_d, " mm"));
