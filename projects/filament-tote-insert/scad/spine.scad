// Filament tote insert v10 (all mm). Tote frame: x across, y along the spine, z up. Prints STANDING ON END (y = print z).
//  BODY : closed tube. Cross-section = flat floor + short vertical wing + the TRUE spool curve up to a pointed tip.
//         Closed end plate at y=0 (on the bed when printed). Open end at y=len gets an end plug.
//         Vent mesh on the two curved sides only (none on the floor, so dust stays in), none on the end plate.
//  PLUG : solid plug that slips into the open end, flush with the rim, held by a small detent (ridge in a groove).
//         Two-piece plug carries the half dovetail: male tail at +x, female pocket at -x, so the plug is one part printed twice
//         (the second set is rotated 180 deg about z). Single-piece plug is plain.
// part = see bottom (T = two-piece, S = single, c_ = coupon)
part = "assy2";
// v10: NO detent, NO dovetail. One slide-in plug with a lip (flange), crush ribs on the stub for grip, and two pull ears.
//      Two-piece set uses ONE union plug (stub in each body, flange between). Single set uses one end plug.

floor_L = 368.3; spool_D = 200; col_gap = 1.0; clear = 1.5;
cd_extra = 9;                                   // 177.3 in v7, +2 per feedback
cd = floor_L - 2*col_gap - spool_D + 4 + cd_extra;   // 179.3
R = spool_D/2; Rc = R + clear;
wall = 1.6;  wend = 2.0;                        // side wall, closed end plate
zw0  = 14;                                      // height of the vertical wing (sets floor half width)
tipw = 0.6;                                     // half width of the flat tip
clr  = 0.15;                                    // plug stub clearance per side
spine = 295.2;  tf = 3.0;  Lh = (spine - tf)/2;   // 146.1 per body in the 2-piece set (flange tf sits between them)

function fx(z) = cd/2 - sqrt(Rc*Rc - (R-z)*(R-z));
zt = R - sqrt(Rc*Rc - pow(cd/2 - tipw, 2));     // tip height
xw = fx(zw0);
function cpts(z0,z1,n=80) = [for (i=[0:n]) let(z=z0+(z1-z0)*i/n) [fx(z), z]];
module prof_out() { r = cpts(zw0, zt);
  polygon(concat([[-xw,0],[xw,0]], r, [for (i=[len(r)-1:-1:0]) [-r[i][0], r[i][1]]])); }
module ext(y0,y1) translate([0,y1,0]) rotate([90,0,0]) linear_extrude(y1-y0) children();

// ---- vent mesh (coupon-approved slat/post pattern) ----
module slotgrid_y(x0,x1,z0,z1,y0,y1) {
  difference() {
    translate([x0,y0,z0]) cube([x1-x0,y1-y0,z1-z0]);
    for (y=[y0 : 1.2 : y1-0.6+0.001]) translate([x0-1,y,z0-1]) cube([x1-x0+2,0.6,z1-z0+2]);
    n = round((z1-z0-0.55)/2.0); pz=(z1-z0-0.55)/n;
    for (i=[0:n]) translate([x0-1,y0-1,z0+i*pz]) cube([x1-x0+2,y1-y0+2,0.55]);
  }
}
vz0 = 8;  vz1 = 44;       // vent band height range (nothing below z 8, so dust stays at the bottom)
vy0 = 10;                 // vent start from the closed end
vend = 12.6;              // vent stops this far before the open rim (plug + margin)

// ---- body (v10: no groove) ----
module body(len) {
  difference() {
    union() {
      ext(0, len) difference() { prof_out(); offset(delta=-wall) prof_out(); }
      ext(0, wend) prof_out();
    }
    for (m=[0,1]) mirror([m,0,0]) slotgrid_y(1, xw+3, vz0, vz1, vy0, len-vend);
  }
}

// ---- plug ----
sd = 8;          // stub depth into the body
rhu = 0.25;      // union plug rib height, matched to the cap (rh). Raise to 0.35 if the union is still loose
rh = 0.25;       // crush rib height (net squeeze = rh - clr = 0.10)
rw = 1.6;        // rib width
rlead = 1.0;     // ribs start this far back from the stub tip
ez = 7;  ex = 7; // pull ear height, reach beyond the wing
module pe() offset(delta=-(wall+clr)) prof_out();
function dfx(z) = -(R-z)/sqrt(Rc*Rc-(R-z)*(R-z));
module rib2d(z, h=rh) { t = wall + clr; x = fx(z) - t*sqrt(1+dfx(z)*dfx(z));
  intersection() { difference() { offset(delta=h) pe(); pe(); } translate([x-rw/2, z-rw/2]) square([rw, rw]); } }
module ribs2d(wing=true, h=rh) { for (m=[0,1]) mirror([m,0,0]) { for (z=[18,29,39]) rib2d(z,h);
  if (wing) intersection() { difference() { offset(delta=h) pe(); pe(); } translate([xw-wall-clr-rw/2, 7-rw/2]) square([rw, rw]); } } }
module ears2d() offset(r=1.5) offset(delta=-1.5) union() { for (m=[0,1]) mirror([m,0,0]) translate([xw-2, 0]) square([ex+2, ez]); }
module stub(wing=true, h=rh) { ext(-sd, 0) pe(); ext(-sd+rlead, 0) ribs2d(wing, h); }
module flange() ext(0, tf) union() { prof_out(); ears2d(); }
// local frame: seam plane starts at y=0; stub A occupies y in [-sd,0], flange [0,tf], stub B [tf, tf+sd]
module uplug() { stub(true, rhu); intersection() { flange(); translate([-100,-1,wall+clr]) cube([200,tf+2,100]); } translate([0,tf,0]) mirror([0,1,0]) stub(true, rhu); }
// union plug underside is ONE flat plane at z = wall+clr (flange trimmed to the stub floor), so it prints flat with no overhang; leaves a small floor gap at the seam  // no wing ribs: nothing sticks out low on the vertical wing
module plug1() { stub(); flange(); }

module P2(sp) translate([0, sp, 0]) rotate([0,0,180]) children();
module set2(len=Lh, sp=undef) { s = is_undef(sp) ? spine : sp;
  color("dimgray") body(len); color("orange") translate([0,len,0]) uplug();
  P2(s) color("silver") body(len); }
L1 = spine - tf;
module set1() { color("dimgray") body(L1); color("orange") translate([0,L1,0]) plug1(); }

// print orientation. Body: stands on its closed end (y -> up). Plugs: lie as modelled, floor on the bed (y horizontal).
module print_body(len) rotate([90,0,0]) body(len);

CB = 50;  CS = 2*CB + tf;      // coupon: two 50 mm bodies
if (part=="body2") body(Lh);
else if (part=="uplug") uplug();
else if (part=="body1") body(L1);
else if (part=="plug1") plug1();
else if (part=="print_body2") print_body(Lh);
else if (part=="print_body1") print_body(L1);
else if (part=="c_body") body(CB);
else if (part=="print_c_body") print_body(CB);
else if (part=="assy2") set2();
else if (part=="assy1") set1();
else if (part=="c_assy") set2(CB, CS);
else if (part=="ov_bodies") intersection(){ body(Lh); P2(spine) body(Lh); }
else if (part=="ov_plug_body") union(){
  intersection(){ translate([0,Lh,0]) uplug(); union(){ body(Lh); P2(spine) body(Lh); } } }
else if (part=="ov_plug_body1") intersection(){ translate([0,L1,0]) plug1(); body(L1); }
else if (part=="cav") linear_extrude(1) offset(delta=-wall) prof_out();
echo(cd=cd, xw=xw, zt=zt, Lh=Lh, L1=L1);
