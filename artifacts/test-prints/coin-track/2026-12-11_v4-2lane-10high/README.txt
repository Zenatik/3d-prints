coin_track v4 test print (2-lane, 10 coins high) - exported 2026-12-11
Already in print orientation. Qty = number to print.
Formats: .3mf (slice this), .stl (mesh), .step (editable CAD) for every part.

01 U body 2-lane  x2  72.8x166.6x8.5 mm  ~49.9 g each @100%  - back face down
02 Spine 10-high  x1  10.4x344.0x4.5 mm  ~14.8 g each @100%  - front face down, angle ~20 deg on plate (344 long)
03 Rail 10-high  x2  10.0x344.0x11.0 mm  ~30.2 g each @100%  - front face down, angle on plate; same part both sides
04 Crown 2-lane  x1  82.4x11.0x24.6 mm  ~10.5 g each @100%  - top face down
05 Base upper 2-lane  x1  88.7x42.0x31.8 mm  ~104.9 g each @100%  - split face down, socket up
06 Base lower 2-lane  x1  88.7x42.0x13.2 mm  ~39.1 g each @100%  - flat bottom down, shutter pockets up
07 Shutter  x2  32.0x30.8x8.0 mm  ~2.8 g each @100%  - plate flat, tab up
08 Gang bar 2-lane  x1  72.2x6.0x7.0 mm  ~2.9 g each @100%  - as oriented

Total ~338 g @100% infill (less at your normal infill).
Buy: 2x compression spring 5 mm OD x 15 mm.
Assembly: base lower + shutters + springs + base upper (pegs) -> stack U bodies in socket -> slide spine + rails down until rails click -> crown.
Tuning (user params): dt_clr 0.15 (raise to 0.2 if strips bind), back_ch 2.0 rail back lip, cham 0.8 / lap 0.65.
Rail/spine 344 mm: angle on the 340x320 plate (~20 deg). 15-high needs BRICK=True (split strips).
