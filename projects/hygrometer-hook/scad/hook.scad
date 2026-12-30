// Hygrometer holder v9 (mm). Two parts. World frame: x across, y up the wall (v), z = distance from the tote wall (t). Wall inner face = z 0.
//  HOOK    : the v8 J hook, but the wall side of the stem is a U-channel (per the user's sketch): two side posts, back FEET (the T catch, thickness ft) with a gap as wide as the neck,
//            and a SOLID front wall. The channel runs the full height, open at the bottom, closed at the top (stop).
//  CARRIER : disc (flange recess on the wall side, body hole) + strip + neck (3.6 thick) + T ears. The ears are only 2.3 thick (notched at the back) so they sit between the feet and the front wall.
//  ASSEMBLY: hang the hook on the lip, put the hygrometer in the carrier, slide the T up the channel from below until it stops. Crush ribs on the ear ends hold it against gravity.
//  PRINT   : hook TOP DOWN (bridge on the bed): channel, gap and feet are plain vertical features, nothing bridges. Carrier wall face UP (recess opens upward).
part = "assy";
Rp = 20.75;  Rc = 23.5;  fl = 1.5;  Ro = 27;  pt = 3.6;   // body hole radius, flange recess radius and depth, disc radius, carrier thickness
sw = 24;  vs = 42;  dd = 20;  nk0 = 29.5;                 // strip width, top of the ears (v), drop, v4 strip top
ew = 22;  nw = 10;  eh = 5;                               // ear width, neck width, ear height
pc = 0.10;  ft = 1.4;                                     // clearance per side, feet thickness
rb = 0.20;  et = pt;  ze = ft+pc;  ts = ft+pc+et+pc;   // T bar thickness, carrier offset from wall, front-lip start                                                // crush rib height on the ear ends (net squeeze rb - pc)
slot = 2.3;  hl = 2.0;  hw = 32;  hs = 7.4;  hb = 33.5;   // J slot, leg, hook width, stem thickness, stem bottom (v)
zb = vs + 2.2;
module R(t0,t1,v0,v1) polygon([[v0,t0],[v1,t0],[v1,t1],[v0,t1]]);     // 2D coords are [v, t]
module ex(x0,x1) translate([x0,0,0]) rotate([90,0,90]) linear_extrude(x1-x0) children();
module plate() {
  yn = nk0-dd;
  translate([0,0,ze]) difference() {   // whole carrier sits ze off the wall: solid back wall of the hook is behind it
   union() {
    difference() {
      translate([0,-dd,0]) union() { cylinder(r=Ro, h=pt, $fn=160); translate([-sw/2, Ro-3, 0]) cube([sw, nk0-(Ro-3), pt]); }
      translate([0,-dd,-1]) cylinder(r=Rp, h=pt+2, $fn=160);
      translate([0,-dd,-1]) cylinder(r=Rc, h=fl+1, $fn=160);
    }
    linear_extrude(pt) polygon([[-sw/2,yn-0.01],[sw/2,yn-0.01],[nw/2+2,yn+6],[-nw/2-2,yn+6]]);
    translate([-nw/2, yn+5, 0]) cube([nw, vs-yn-5, pt]);              // neck, runs up to the top of the T
    translate([-ew/2, vs-eh, 0]) cube([ew, eh, et]);                    // T bars, thinner than the neck, sit behind the front lips
    for (m=[0,1]) mirror([m,0,0]) translate([0,0,0.5]) linear_extrude(et-1.0)
      polygon([[ew/2-0.01,vs-eh],[ew/2+rb,vs-eh+1],[ew/2+rb,vs-0.3],[ew/2-0.01,vs-0.3]]);
   }
  }
}
module head() {
  a = -slot;
  difference() {
    ex(-hw/2, hw/2) union() {
      R(0, hs, hb, zb+2.2);
      R(a-hl, 0.01, zb, zb+2.2);
      R(a-hl, a, zb-8, zb+2.2);
      polygon([[zb-8, a],[zb-4.8, a],[zb-6.8, a+0.45],[zb-7.1, a+0.45]]);
    }
    translate([-(ew/2+pc), vs-eh, ft]) cube([ew+2*pc, 20, ts-ft]);                 // T pocket, open out the TOP, floor under the bars
    translate([-(nw/2+pc), hb-1, ft]) cube([nw+2*pc, 40, hs+1-ft]);                // neck slot through the FRONT lips and floor, open out the top
  }
}
module assy() { color("gray") plate(); color("orange") head(); }
if (part=="plate") plate(); else if (part=="head") head(); else if (part=="assy") assy();
else if (part=="ov") intersection(){ plate(); head(); }
