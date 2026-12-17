ENSO PARAMETRIC COIN SYSTEM - print files (33 mm x 3.0 mm defaults)
Exported 2026-12-15 by scripts/export_prints.py from Fusion doc "enso_parametric_coin_system".
Every part is already in print orientation, centered on the plate: print as-is, no supports.

Nozzle: 0.2 mm (fine text and 0.16 mm snap). Layers 0.08-0.12 mm. PLA / Silk PLA.
Plate: Cool Plate SuperTack or textured PEI. Elephant's foot compensation ~0.05-0.1 mm helps engraved plate-side text.

PART                                              QTY  SIZE (mm)            ORIENTATION            SWAP           g @100%
01 1P coin text back                              1    33.0 x 33.0 x 3.0    back down              1.50 optional  2.5
02 1P coin sunburst back                          1    33.0 x 33.0 x 3.0    back down              1.50 optional  2.5
03 2P ring-tail text back                         1    33.0 x 33.0 x 3.0    back down              none           1.7
04 2P ring-tail sunburst back                     1    33.0 x 33.0 x 3.0    back down              none           1.7
05 2P head                                        1    31.1 x 31.1 x 1.3    base down              0.80 art       0.8
06 3P ring                                        1    33.0 x 33.0 x 3.0    back down              none           0.4
07 3P head                                        1    31.1 x 31.1 x 1.3    base down              0.80 art       0.8
08 3P head stiffening ring                        1    31.1 x 31.1 x 1.5    base down              0.80 art       0.9
09 3P tail engraved text                          1    31.2 x 31.2 x 1.3    back face up           none           1.1
10 3P tail engraved sunburst                      1    31.2 x 31.2 x 1.3    back face up           none           1.1
11 3P tail raised text                            1    31.2 x 31.2 x 1.3    back face up           0.80 letters   0.8
12 3P tail raised sunburst                        1    31.2 x 31.2 x 1.3    back face up           0.80 design    0.9
13 3P tail raised text stiffening ring            1    31.2 x 31.2 x 1.3    back face up           0.80 letters   0.9
14 3P tail raised sunburst stiffening ring        1    31.2 x 31.2 x 1.3    back face up           0.80 design    0.9

One coin = 1-part: 01 or 02 | 2-part: 03 or 04 + 05 | 3-part: 06 + (07 or 08) + one of 09-14.

HARDWARE: none (glueless snap fit; CA glue optional if a coin should never come apart).

ASSEMBLY
  2-part: press the head into the ring-tail from the front until it snaps past the ridge.
  3-part: press the tail in from the front first (it snaps past the front ridge and seats on the
          back lip), then press the head in until it snaps. Both pieces are hard to remove afterwards.

TUNE (Fusion user parameters / .scad variables)
  snap_interference 0.16   head snap; lower if heads crack the ring, raise if they fall out
  tail_side_clearance 0.05 3P tail centering; raise to 0.10 if the tail is too hard to press in
  snap_axial_play 0        >0 lets the head click/rattle
  front_base 0.8           swap height for heads and raised tails
  coin_diameter / coin_thickness / text_* / art_scale
