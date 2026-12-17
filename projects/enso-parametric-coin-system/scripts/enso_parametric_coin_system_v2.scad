// =====================================================================
//  ENSO PARAMETRIC COIN SYSTEM
//  Snap-fit, multicolor coins without an AMS - just filament swaps.
//  OpenSCAD 2021.01 / MakerWorld Parametric Model Maker.
//
//  1-part : one body. Swap filament at half thickness for a split ring.
//  2-part : ring + tail in one piece (back on the plate), head pops in.
//  3-part : tail drops in from the front, head snaps in and locks it.
//           Both faces print as top surfaces (cleanest detail).
//
//  Every part is exported in print orientation - print as-is.
//  Filament swap for heads and raised tails: k_front_base (0.8 mm default).
//  Fit defaults are tuned for a 0.2 mm nozzle, PLA / Silk PLA.
//  Engraved text and patterns get an inward 45 deg chamfer built as
//  layer steps, so the slicer reproduces it exactly.
//
//  Enso: the Zen circle drawn in a single brushstroke.
// =====================================================================
//
//  Head (front) and tail (back) have the same options: text, your own SVG,
//  a sunburst or nothing; raised or engraved; each with its own diameter.
//  One design_depth drives both faces.
//
//  Parameters: the customizer shows only the settings below. Everything
//  tuned from test prints is a k_ constant under [Hidden] (edit the file
//  to change it); c_ values are calculated and never edited.
// =====================================================================

/* [What to make] */
coin_type = "3part"; // [1part:1-part single body, 2part:2-part ring+tail + head, 3part:3-part tail + ring + head]
// Which part to output (all = every part of this coin type laid out for printing)
part = "all"; // [all, ring, head, tail, ringtail, coin]
// 3-part only. "no" = a "no" ring: circle plus a slanted cross bar that clears a raised head design
ring_style = "standard"; // [standard:Standard ring, no:"No" ring (circle + slash)]
// print = laid out flat for printing, assembly = exploded preview
view = "print"; // [print, assembly]

/* [Coin] */
coin_diameter = 33;      // [25:0.5:45]
coin_thickness = 3.0;    // [2.4:0.1:4.0]
// Metal disk trapped under the head, 2/3-part (0 = none). The coin gets thicker by this plus 0.1
disk_thickness = 0;      // [0:0.05:1.2]
// Relief height (raised) or cut depth (engraved), both faces
design_depth = 0.5;      // [0.2:0.05:0.8]
// Perimeter wall around a raised 3-part tail (raised heads always have a rim, so one ring fits all heads)
stiffening_ring = false;

/* [Head (front)] */
head_type = "sunburst";  // [text:Text, svg:SVG file, sunburst:Sunburst, none:None]
head_style = "raised";   // [raised, engraved]
// Design diameter in mm (SVG: its width). Capped to the usable face.
head_diameter = 20;      // [5:0.5:30]
// SVG file (black fills; any size, it is rescaled and centered)
head_svg = "head.svg";
head_text_top = "HEADS";
head_text_center = "1";
head_text_bottom = "COIN";

/* [Tail (back)] */
tail_type = "text";      // [text:Text, svg:SVG file, sunburst:Sunburst, none:None]
tail_style = "engraved"; // [engraved, raised]
tail_diameter = 29;      // [5:0.5:30]
tail_svg = "tail.svg";
tail_text_top = "IN COIN WE TRUST";
tail_text_center = "1";
tail_text_bottom = "ONE";

/* [Hidden] */
// ---- fixed (tuned from test prints, 0.2 mm nozzle, PLA / Silk PLA) ----
k_recess = 0.2;            // art tops / tail field sit this far below the ring faces
k_front_rim_width = 1.1;
k_back_rim_width = 1.6;
k_fit_clearance = 0.1;
k_snap_interference = 0.16;
k_snap_axial_play = 0;     // 0 = no click
// "no" ring
k_no_lip_width = 3;        // radial width of the front lip
k_no_lip_t = 0.7;          // lip height above the head top
k_no_bar_t = 0.5;          // cross bar thickness (hangs down from the lip top)
k_no_bar_w = 3;            // cross bar width
k_no_bar_angle = 45;       // slash angle, degrees (45 = "/")
k_no_bar_clearance = 0.15; // gap left around a raised head design under the bar
k_tail_side_clearance = 0.05; // 3-part tail centering (raise to 0.10 if too hard to press in)
k_tail_top_chamfer = 0.2;
k_disk_gap = 0.1;          // axial slack added to disk_thickness
k_front_base = 0.8;        // head base = filament swap height
k_wall_width = 0.8;        // raised head rim and tail stiffening ring
k_edge_chamfer = 0.3;
k_bottom_edge_chamfer = 0.01;
k_inner_chamfer = 0.2;
k_groove_width = 0.6;
k_groove_depth = 0.3;
k_engrave_angle = 45;      // inward wall chamfer, built as layer steps
k_chamfer_step = 0.1;      // match your layer height
// text (sizes are for a 14.9 mm radius and scale with the design diameter)
k_text_arc_height = 2.7;
k_text_center_height = 11.5;
k_text_margin = 1.6;
k_text_kerning = 0;
k_font = "Liberation Sans:style=Bold";   // width table is Liberation Sans Bold / Arial Bold
// sunburst
k_ray_count = 24;
k_ray_width = 0.081;       // x design radius

$fn = 180;
eps = 0.01;
CAP = 0.9555;   // OpenSCAD: cap height = CAP * size (Liberation Sans Bold)
EM  = 1.3567;   // em = EM * size

// ---------------- calculated (Fusion: c_ parameters) ------------------
disk_cavity = disk_thickness > 0 ? disk_thickness + k_disk_gap : 0;
H   = coin_thickness + disk_cavity;
Ro  = coin_diameter / 2;
Rr  = Ro - k_front_rim_width;            // ridge
Rf  = Rr + k_snap_interference;          // head radius
Rm  = Rf + k_fit_clearance;              // bore below the ridge
sd  = Rf - Rr + k_fit_clearance;         // snap chamfer height
c   = k_fit_clearance;
head_raised = head_style == "raised";
tail_raised = tail_style == "raised";
zfi = H - k_recess - design_depth - k_front_base;      // head underside (same for both head styles)
zfd = zfi - disk_cavity;                             // disk seat: tail top / ringtail floor
zft = zfi + k_front_base + design_depth;              // head plate top (2/3-part, both styles: one ring)
zfld = zft - design_depth;                             // raised-design floor
zr  = zft - c + k_snap_axial_play;       // ridge contact height
Rl  = Ro - k_back_rim_width;             // back lip bore
Rt  = Rr - c;                            // tail lead-in start
Rto = Rm - k_tail_side_clearance;        // tail snap edge
lead = Rto - Rt;
zl  = k_recess + design_depth;           // back lip top = tail field
U3  = Rl - c;                            // usable back radius
ring_on = stiffening_ring;
head_max_r = Rr - c - 0.3;
tail_max_r = U3 - (ring_on && tail_raised ? k_wall_width : 0);
if (disk_thickness > 0) echo(str("Disk: up to ", 2 * (Rr - c), " mm diameter, ", disk_thickness, " mm thick; coin is ", H, " mm"));
Uh = min(head_diameter / 2, head_max_r);
Ut = min(tail_diameter / 2, tail_max_r);
if (head_type != "none" && head_diameter / 2 > head_max_r) echo(str("WARNING: head_diameter capped to ", 2 * head_max_r, " mm"));
if (tail_type != "none" && tail_diameter / 2 > tail_max_r) echo(str("WARNING: tail_diameter capped to ", 2 * tail_max_r, " mm"));

assert(design_depth >= 0.2, "design_depth below 0.2 mm will not print");
assert(zl < zfi, "design_depth too large for this thickness (tail field must stay below the head)");
assert(Rl < Rt, "k_back_rim_width must be wider than k_front_rim_width");

// ---------------- section profiles (r, z) ------------------------------
outer  = [[Ro - k_bottom_edge_chamfer, 0], [Ro, k_bottom_edge_chamfer], [Ro, H - k_edge_chamfer], [Ro - k_edge_chamfer, H]];
front  = [[Rr + k_inner_chamfer, H], [Rr, H - k_inner_chamfer]];
groove = [[0, 0], [Rr - k_groove_width / 2, 0], [Rr, k_groove_depth], [Rr + k_groove_width / 2, 0]];
bore   = [[Rr, zr], [Rm, zr - (Rm - Rr)]];

P1   = concat(groove, outer, front, [[Rr, head_raised ? zfld : zft], [0, head_raised ? zfld : zft]]);
P2RT = concat(groove, outer, front, bore, [[Rm, zfd], [0, zfd]]);
HEAD = [[0, zfi], [Rr - c, zfi], [Rf, zfi + sd], [Rf, zft - sd], [Rr - c, zft], [0, zft]];
P3R  = concat([[Rl + k_inner_chamfer, 0]], outer, front, bore, [[Rm, zl], [Rl, zl], [Rl, k_inner_chamfer]]);
TAIL = [[0, zl], [Rt, zl], [Rto, zl + lead], [Rto, zfd - k_tail_top_chamfer], [Rto - k_tail_top_chamfer, zfd], [0, zfd]];

// "no" ring: lip on the front, parts go in from the back, ridge at the bottom
Rn   = Ro - k_no_lip_width;
zNt  = zft + k_no_lip_t;                 // lip / bar top
zNr  = zl + c - k_snap_axial_play;       // ridge top
P3N  = [[Rn + k_inner_chamfer, zNt], [Ro - k_edge_chamfer, zNt], [Ro, zNt - k_edge_chamfer],
        [Ro, k_bottom_edge_chamfer], [Ro - k_bottom_edge_chamfer, 0], [Rr + k_inner_chamfer, 0], [Rr, k_inner_chamfer],
        [Rr, zNr], [Rm, zNr + Rm - Rr], [Rm, zft], [Rn, zft], [Rn, zNt - k_inner_chamfer]];

// ---------------- text on an arc --------------------------------------
CHARS = " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~";
WIDTHS = [278,333,474,556,556,889,722,238,333,333,389,584,278,333,278,278,556,556,556,556,556,556,556,556,556,556,333,333,584,584,584,611,975,722,722,722,722,667,611,778,722,278,556,722,611,833,722,778,667,778,722,667,611,722,667,944,667,667,611,333,278,333,584,556,333,556,611,556,611,556,333,611,611,278,278,556,278,889,611,611,611,611,389,556,333,611,556,778,556,556,500,389,280,389,584];
function cw(ch) = let(s = search(ch, CHARS)) is_num(s[0]) ? WIDTHS[s[0]] : 556;
function adv(ch, size) = cw(ch) / 1000 * EM * size;
function cum(t, size, kern, i) = i <= 0 ? 0 : cum(t, size, kern, i - 1) + adv(t[i - 1], size) + kern;

// One text field laid around an arc. Baseline radius r_base.
// top = letters outside the arc reading clockwise; bottom = inside, upright.
module arc_text(t, cap, r_base, top, kern) {
    n = len(t);
    if (n > 0) {
        size = cap / CAP;
        rs = top ? r_base + cap / 2 : r_base - cap / 2;   // space letters at mid-height
        total = cum(t, size, kern, n) - kern;
        for (i = [0 : n - 1]) {
            s = cum(t, size, kern, i) + adv(t[i], size) / 2;
            ang = (s - total / 2) / rs * 180 / PI;
            if (top) rotate(-ang) translate([0, r_base]) text(t[i], size = size, font = k_font, halign = "center");
            else     rotate(ang)  translate([0, -r_base]) text(t[i], size = size, font = k_font, halign = "center");
        }
    }
}

// ---------------- face designs (2D, read from outside the face) ---------
module face_text_2d(U, top, center, bottom) {
    s = U / 14.9;
    cap = k_text_arc_height * s;
    arc_text(top, cap, U - k_text_margin * s - 1.05 * cap, true, k_text_kerning);   // 1.05: round-letter overshoot
    arc_text(bottom, cap, U - k_text_margin * s - 0.03 * cap, false, k_text_kerning);   // 0.03: round-letter overshoot
    if (len(center) > 0)
        text(center, size = k_text_center_height * s / CAP, font = k_font, halign = "center", valign = "center");
}
module face_sunburst_2d(U) {
    circle(r = U * 0.15);
    difference() { circle(r = U * 0.36); circle(r = U * 0.27); }
    for (i = [0 : k_ray_count - 1]) rotate(i * 360 / k_ray_count)
        translate([-U * k_ray_width / 2, U * 0.45]) square([U * k_ray_width, U * 0.45]);
}
// SVG is centered on its bounding box and scaled so its width = 2U, then
// clipped to the usable face so it cannot reach the snap ridge or the rim.
module face_svg_2d(U, Umax, file) {
    intersection() {
        circle(r = Umax);
        resize([2 * U, 0], auto = true) import(file, center = true);
    }
}
module head_art_2d() {
    if (head_type == "text") face_text_2d(Uh, head_text_top, head_text_center, head_text_bottom);
    if (head_type == "sunburst") face_sunburst_2d(Uh);
    if (head_type == "svg") face_svg_2d(Uh, head_max_r, head_svg);
}
// The back is read from below, so it is mirrored.
module back_art_2d() mirror([1, 0]) {
    if (tail_type == "text") face_text_2d(Ut, tail_text_top, tail_text_center, tail_text_bottom);
    if (tail_type == "sunburst") face_sunburst_2d(Ut);
    if (tail_type == "svg") face_svg_2d(Ut, tail_max_r, tail_svg);
}

// ---------------- 3D helpers -------------------------------------------
module rev(p) rotate_extrude() polygon(p);
module annulus(ri, ro, z0, h) translate([0, 0, z0]) linear_extrude(h) difference() { circle(r = ro); circle(r = ri); }

// Engrave up into a downward-facing surface at z0 (inward chamfer as layer steps)
module engrave_up(z0, depth = design_depth) {
    hs = k_chamfer_step / tan(k_engrave_angle);
    steps = ceil(depth / k_chamfer_step);
    for (k = [0 : steps - 1])
        translate([0, 0, z0 - eps]) linear_extrude(min(depth, (k + 1) * k_chamfer_step) + eps)
            offset(delta = -k * hs) children();
}
// Engrave down into an upward-facing surface at z0
module engrave_down(z0, depth = design_depth) translate([0, 0, z0]) mirror([0, 0, 1]) engrave_up(0, depth) children();
// Raise down from a downward-facing surface at z0
module raise_down(z0, h) translate([0, 0, z0 - h]) linear_extrude(h + eps) children();

// Back of a 1-part / 2-part body: flat for engraving, or recessed with a raised design
module back_body(p) {
    difference() { rev(p); if (tail_raised && tail_type != "none") translate([0, 0, -eps]) cylinder(r = Rl, h = zl + eps); }
    if (tail_raised && tail_type != "none") raise_down(zl, design_depth) back_art_2d();
}
module back_cut() { if (!tail_raised) engrave_up(0, design_depth) back_art_2d(); }

// Head design on top of a face at zft
module head_add() { if (head_raised) translate([0, 0, zfld - eps]) linear_extrude(design_depth + eps) head_art_2d(); }
module head_cut() { if (!head_raised) engrave_down(zft, design_depth) head_art_2d(); }

// ---------------- parts (assembled coordinates) -------------------------
module coin_1part() difference() {
    union() { back_body(P1); head_add(); }
    head_cut();
    back_cut();
}
module ringtail_2part() difference() { back_body(P2RT); back_cut(); }
module head() difference() {
    union() {
        // raised heads: same plate as engraved, field sunk inside a k_wall_width rim
        difference() {
            rev(HEAD);
            if (head_raised) translate([0, 0, zfld]) cylinder(r = Rr - c - k_wall_width, h = design_depth + eps);
        }
        head_add();
    }
    head_cut();
}
// Cross bar; where a raised head design would touch it, the design (grown by the clearance) is cut out of its underside.
module no_bar() difference() {
    translate([0, 0, zNt - k_no_bar_t]) linear_extrude(k_no_bar_t)
        rotate(k_no_bar_angle) square([2 * (Rn + 1), k_no_bar_w], center = true);
    if (head_raised && head_type != "none")
        translate([0, 0, zfld - eps]) linear_extrude(design_depth + k_no_bar_clearance + eps)
            offset(delta = k_no_bar_clearance) head_art_2d();
}
module ring_3part() { if (ring_style == "no") { rev(P3N); no_bar(); } else rev(P3R); }
module tail_3part() {
    if (!tail_raised) difference() {
        union() { rev(TAIL); translate([0, 0, k_recess]) cylinder(r = U3, h = design_depth + eps); }
        if (tail_type != "none") engrave_up(k_recess, design_depth) back_art_2d();
    } else union() {
        rev(TAIL);
        raise_down(zl, design_depth) back_art_2d();
        if (ring_on) annulus(U3 - k_wall_width, U3, k_recess, design_depth + eps);
    }
}

// ---------------- print orientation ------------------------------------
module print_head() translate([0, 0, -zfi]) head();
module print_tail() translate([0, 0, zfd]) rotate([0, 180, 0]) tail_3part();   // back faces up, text upright

module out(name) {
    if (name == "coin") coin_1part();
    if (name == "ringtail") ringtail_2part();
    if (name == "ring") ring_3part();
    if (name == "head") { if (view == "print") print_head(); else head(); }
    if (name == "tail") { if (view == "print") print_tail(); else tail_3part(); }
}
parts = coin_type == "1part" ? ["coin"] : coin_type == "2part" ? ["ringtail", "head"] : ["ring", "head", "tail"];
if (part == "all") {
    for (i = [0 : len(parts) - 1])
        if (view == "print") translate([i * (coin_diameter + 5), 0, 0]) out(parts[i]);
        else translate([0, 0, (parts[i] == "head" ? 2 : parts[i] == "tail" ? -2 : 0) * H]) out(parts[i]);
} else out(part);
