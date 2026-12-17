# Self-contained column module (v5) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A column module (base, bodies, spines, rails, crown) that holds itself together, tiles side by side with one base and crown design, and offers a fixed dock mount.

**Architecture:** One new generator, `projects/coin-track/scripts/build_v5.py`, copied from `build_v4.py`, with its checks written first. Strips run down into the base, a one-piece lock comb ties the base halves, and detents hold strips to base and crown.

**Tech Stack:** Fusion Python API (TemporaryBRep), run through the Fusion MCP `script` tool.

**Spec:** `projects/coin-track/docs/2026-12-11-dock-design.md`

## Global Constraints
- No supports; overhangs ≤45°; bridges under 5 mm; no glue; no flex across layers.
- Never save a Fusion document; never touch `coin bank v5` or `coin_track` (v2). Export only when the user says so.
- Do not catch exceptions in `run()`; print every check result.
- Commit only when asked (this replaces the skill's commit steps). Log each geometry change in `projects/coin-track/NOTES.md`.
- Track space, mm: x across, y up, z depth. N=2: `Xo`=36.4, `zw`=6.5, `zt`=8.5, `zr`=11.0, `dc`=0.15, `ysp`=-19.8, base bottom y=-30.

## Review Focus
1. Lifted by the crown with 10 coins a lane: nothing separates. Detents are not positive locks, so only the print proves this (Task 6).
2. A seam between two modules behaves like an interior divider, including every detent (Tasks 2, 3).
3. N=1 (no spine) and N=5 build and pass all checks (Task 5).
4. A rail used on either side clicks at both ends (Tasks 2, 3).
5. Assembly order works: no part has to pass through a detent or key that blocks it (Task 4, by sweep test).

## How to run a check
Pass the full text of `build_v5.py` to `fusion_mcp_execute` (`featureType: "script"`). Output ends with one line per check: `PASS name` or `FAIL name detail`.

---

### Task 1: Check harness (all new requirements failing)

**Files:** Create `projects/coin-track/scripts/build_v5.py` (from `build_v4.py`).

**Interfaces (produces):**
- `parts: dict[str, BRepBody]` keys `body, spine, rail, crown, base_lo, base_up, shutter, comb, gangbar, spring, coin`
- `module(dx=0, left=True, right=True) -> list[(label, key, BRepBody)]`
- `report(name: str, ok: bool, detail='')`
- `hits(a, b) -> float` (overlap mm³), `locked(label, move=(dx,dy,dz), against: list) -> bool` (overlap > 1e-4 after the move)

- [ ] **Step 1:** Copy v4. Replace its rebuild-in-place test: reuse the active document only if its root has attribute `('coin_track','v5')`, clearing it first; otherwise create a new document and set the attribute. Never clear any other document.
- [ ] **Step 2:** Add checks:
  - `static`: no overlap among all of `module()`
  - `coin_path`: v4's sweep, every lane
  - `seam`: `module(right=False)` + `module(2*Xo, left=False, right=False)` + their right rail + one spine at x=`Xo`: no overlap
  - `width`: `base_lo`, `base_up`, `crown` x extent = 72.8 ±0.01
  - `strip_len`: spine and rail y extent = 356
  - `lumps`: every part is 1 lump
  - `locks` (each True): spine and both rails ±0.25 x, ±0.25 z, ±0.3 y; `base_lo` -0.3 y; `comb` -0.3 z; `crown` +0.3 y
- [ ] **Step 3:** Run. Expected: PASS `coin_path`; FAIL `width`, `strip_len`, `locks` (no `comb` yet). v4 behaviour otherwise unchanged.

### Task 2: Flush base with strip slots

**Files:** Modify `build_v5.py` (base section, `spine`, `rail`, instances).

**Interfaces (produces):** `E=12.0` (new param `strip_embed`); divider lines `lines = bxs + [-Xo, Xo]`; `ed=2.0` (new param `det_x`, base detent offset from a line).

- [ ] **Step 1:** `base_lo`, `base_up` and the heel become x=±`Xo`. Delete cheeks, cheek bumps and front tabs.
- [ ] **Step 2:** In `base_up`, for each line L: cut x L±(div/2+lip+dc), y -E-0.2..0, z `zw`..`zr`+dc; then union `male(L, -E-0.2, 0)` clipped to ±`Xo`. At ±`Xo` also cut the 2.0 back-edge chamfer over the same y.
- [ ] **Step 3:** Spine and rail run y=-E..T+stub. The rotated left rail uses dy = T+stub-E.
- [ ] **Step 4:** Front detent: sphere bumps r0.6 on the slot's front wall at x=L±`ed` (only inside ±`Xo`), y=-6, centre z=`zr`+0.45. Strips get r0.65 dimples at the same centre, at x=centreline±`ed`, 6 mm from **both** ends.
- [ ] **Step 5:** Run. Expected: PASS `static`, `coin_path`, `strip_len`; strip locks True; `width` fails on `crown` only.

### Task 3: Flush crown with click

**Files:** Modify `build_v5.py` (crown, `spine`, `rail`).

**Interfaces (consumes):** `lines`, strip y range. **(produces):** `ec=1.2` (param `det_crown_x`).

- [ ] **Step 1:** Crown head x=±`Xo` (funnel unchanged; it leaves a 0.7 land at the sides).
- [ ] **Step 2:** Bumps r0.6 on the crown stub's dovetail top face at x=L±`ec` (inside ±`Xo`), y=T+6, centre z=`zt`-0.25. Strips get r0.65 dimples at that centre, x=centreline±`ec`, 6 mm from both ends (cavity side).
- [ ] **Step 3:** Run. Expected: PASS `width`, `static`, `seam`; crown lock True.

### Task 4: Base lock comb and dock mount

**Files:** Modify `build_v5.py` (base halves, new part `comb`).

**Interfaces (produces):** dovetail profile used twice, params `m_neck=1.8`, `m_depth=1.5` (45°, wide end 4.8).

- [ ] **Step 1:** Lock grooves: for each lane centre cx, a bowtie (neck on `ysp`, 1.5 each side) along z=-15..-1.4, half in `base_up`, half in `base_lo`.
- [ ] **Step 2:** `comb`: one key per lane (groove inset 0.15 normal) joined by a 1.6 plate proud of the back face, y `ysp`±1.35, spanning cx±6 of the outer lanes. One r0.6 bump in each lower groove floor at z=-5 (0.15 interference), r0.65 dimple in the key. Keep the v4 pegs.
- [ ] **Step 3:** Mount grooves in the bottom face, full width along x, centred z=-8 and z=19: mouth `m_neck`, depth `m_depth`. At each cx a dimple r0.65 in the rear groove's roof, 0.2 deep.
- [ ] **Step 4:** Add check `mount`: a male rail (groove inset 0.15) full width in each groove overlaps nothing, and moving it -0.3 y collides. Add check `assembly`: sweep `shutter`+`spring` closure (`base_up` lowered from +10 mm in 1 mm steps) and `comb` inserted from -15 mm; the only overlaps allowed are comb/detent bump.
- [ ] **Step 5:** Run. Expected: every check PASS.

### Task 5: Sizes, print review, notes

**Files:** Modify `build_v5.py` (`N`), `projects/coin-track/NOTES.md`, `README.md`.

- [ ] **Step 1:** Run with N=1, 5, then 2. Expected: all PASS at each (`width` expects N×36.4).
- [ ] **Step 2:** Screenshot each part in print orientation (base_up split face down, base_lo flat, comb on a key face, crown top down, strips face down). List any flat overhang over 1.5 mm or bridge over 5 mm; fix and re-run.
- [ ] **Step 3:** Add a dated NOTES entry and update the README parts table, assembly order (base_lo + shutters + springs + base_up + comb → bodies → strips down until they click → crown) and mount interface.

### Task 6: Test coupons (ask before exporting)

**Files:** Create `artifacts/test-prints/coin-track/<date>_v5-joints/`.

- [ ] **Step 1:** Ask the user to approve export.
- [ ] **Step 2:** Export 3MF+STL+STEP+README.txt: (a) base_up slice y -19.8..12 with 40 mm of spine and rail; (b) top body slice + crown + 30 mm strip ends; (c) both base halves + comb; (d) 80 mm mount rail pair on a plate.
- [ ] **Step 3:** README.txt states what to test: strips click without forcing; (a) and (b) hold 500 g hanging; comb needs a deliberate pull; mount slides by hand with no rock.
