// Filament tote insert v1 (all units mm)
// Tote: IRIS WeatherPro 32 qt (HD model 500205). Floor 368.3 x 292.1, rim 381 x 304.8, interior height 260.35.
// Spools stand on their rims, axes along Y. Two columns of 4 along X.
// part = "spine" | "rail" | "cap" | "assembly"
part = "assembly";

// ---- tote ----
floor_L = 368.3;        // X, long wall at floor
floor_W = 292.1;        // Y, narrow wall at floor
inner_H = 260.35;

// ---- spool (Bambu standard, ASSUMED: confirm) ----
spool_D   = 200;
spool_W   = 66;         // flange outer to flange outer
flange_t  = 3;          // ASSUMED flange thickness
n_per_col = 4;
col_gap   = 1.0;        // wall clearance each side

// ---- derived layout ----
clear   = 1.5;                             // gap between insert and spool flange rim
cd      = floor_L - 2*col_gap - spool_D + 4; // column centre distance (+4: wall is ~2 mm wider at spool mid-height). CONFIRM by measuring.
stagger = 24;                              // column B shifted along +Y
y_pitch = spool_W;
col_len = n_per_col*y_pitch;               // 264
R       = spool_D/2;

// ---- parts ----
web_t     = 1.2;   // floor web under rail (raises spool rim by this much)
chock_h   = 14;
chock_w   = 30;   // X width of each chock (kept clear of spine)
chock_len = spool_W - 2*flange_t - 1.0;   // fits between flanges with 0.5 mm per side
wall      = 1.6;
spine_len = col_len + stagger + 2;        // ~290
slot_w    = 1.2;   // vent slots, smaller than 1.6 mm sieve beads

module spine_profile() {
  difference() {
    translate([-cd/2, 0]) square([cd, 60]);
    for (s=[-1,1]) translate([s*cd/2, R]) circle(r=R+clear, $fn=180);
  }
}

module spine_solid() { rotate([90,0,0]) translate([0,0,-spine_len]) linear_extrude(spine_len) spine_profile(); }

module spine() {
  // hollow wedge for desiccant beads; slots on both sloped faces; open at -Y end (filled via cap)
  difference() {
    spine_solid();
    // inner cavity
    rotate([90,0,0]) translate([0,0,-(spine_len - wall)]) linear_extrude(spine_len) offset(delta=-wall) spine_profile();
    // vent slots through sloped faces
    for (s=[-1,1]) for (i=[0:floor((spine_len-30)/14)])
      translate([s*18, 15 + i*14, 14]) rotate([0,s*55,0]) cube([30, 6, slot_w], center=true);
  }
}

module cap() {
  // press-fit end cap: 8 mm plug into the open end (y=0..8) plus 1.6 mm lip outside
  rotate([90,0,0]) translate([0,0,-8]) linear_extrude(8) offset(delta=-wall-0.2) spine_profile();
  rotate([90,0,0]) linear_extrude(1.6) spine_profile();
}

module rail() {
  // one column rail: web + 4 chocks that sit between flange pairs
  translate([-chock_w/2, 0, 0]) cube([chock_w, col_len, web_t]);
  for (k=[0:n_per_col-1])
    translate([-chock_w/2, k*y_pitch + flange_t + 0.5, 0]) cube([chock_w, chock_len, chock_h]);
}

module assembly() {
  color("khaki") translate([0, 0, 0]) spine();
  color("tomato") translate([-cd/2-2, 0, 0]) rail();          // chocks sit 2 mm outboard of spool centre to clear the spine
  color("steelblue") translate([cd/2+2, stagger, 0]) rail();
}

if (part=="spine") spine();
else if (part=="rail") rail();
else if (part=="cap") cap();
else assembly();
