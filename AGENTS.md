# AGENTS.md: 3d-prints

These are the working rules for any agent (Claude, Codex, etc.) designing or editing parts in this repo. Read them before touching CAD, scripts or exports.

## Who you're working with
- Be direct. Lead with flaws in an idea before praising it. Push back when a request has a real problem (print failure, weak joint, tolerance stack, tipping), and say why with numbers.
- Keep it brief unless depth is asked for. No filler.
- When you need names in examples, test data or docs, use funny person names (e.g. Barb Dwyer, Hugh Mungus, Anita Bath, Justin Case, Sal Monella, Paige Turner). Never use real people's names.

## Printer and process (defaults unless a project says otherwise)
- **Printer:** Bambu Lab H2S. Build volume 340 × 320 × 340 mm. A 344 mm strip fits only angled on the plate (~20°). The plate diagonal is ~467 mm, which is the hard limit for long, thin parts.
- **Nozzle and layers:** 0.4 mm nozzle, 0.20 mm layers. Detail must suit that.
  - Minimum wall is 0.8 mm (2 perimeters). Prefer 1.2 mm or more for anything structural or edge-exposed.
  - Minimum feature is about 0.4 mm. Don't design detail smaller than that.
  - Also on hand: 0.2 mm stainless and 0.6 mm hardened. Design for them only when a project says so (limits in `docs/printer.md`).
- **Plates and AMS:** Textured PEI, Cool Plate SuperTack and Engineering Plate; AMS 2 Pro connected (4 slots). Details in `docs/printer.md`.
- **Material:** PLA/PETG by default. Silk PLA is for coins and show pieces only.
- **Units:** mm everywhere.

## Design rules
1. **No supports.** Design every part to print support-free in a stated orientation.
2. **Use 45° when an overhang is unavoidable.** Chamfers and bevels instead of flat ledges. Bridges under 5 mm.
   - Watch the visible face: a flat wing printed face-down is an overhang, so bevel it.
   - Undercut joints (dovetails, lips) get 45° flanks, so both mating parts print support-free.
3. **Glueless connections first:** dovetails, snaps, mortise and tenon with bumps, keyed laps, bowtie keys, detents.
   - Glue is acceptable only as a last resort, and say so explicitly.
   - Prefer **positive locks** (sliding 45° dovetails, hooks, laps) over friction or snap fits when the part is rarely taken apart. They don't wear and have a looser tuning window.
   - **Snaps and flex members must not bend across layer lines.** That is PLA's weakest direction. If one must, keep strain ≤ 2% and say it's the risk.
   - Fewer, larger parts beat many small fragile ones (keys, pegs, clips).
4. **Modular 1..N.** Parts should tile and stack.
   - **Side by side:** body edges are half-walls / half-joints, so two modules butted together form exactly one interior divider. Seams must look identical to interior joints, with no pitch change.
   - **End to end:** brick (stagger) joints so a covering part bridges every seam, or use a 45° male/female lap that self-aligns.
5. **Flow surfaces** (anything coins, balls or cards slide along) must never present an upward-facing edge at a joint.
   - Shingle principle: the upstream piece overlaps the downstream one.
   - Put a small 0.6–0.8 mm × 45° entry chamfer on the receiving edge.
6. **No knife edges.** Chamfers on thin walls must leave a flat land (≥ 0.4 mm).
7. **Split for colour.** Accent parts (lips, gates, rails, labels) are separate prints, so they can be different filaments.
8. **Stability.** Tall freestanding things get a tipping check: column height vs base depth. Flag anything that tips at < ~10° and propose a foot, a stand or a wall mount.

### Fit and clearance starting points (tune with coupons)
| Joint | Clearance |
|---|---|
| Sliding dovetail (long, > 150 mm) | 0.15–0.20 mm per flank, normal to the face |
| Short slide or drop-in | 0.2 mm |
| Peg / socket, pocket | 0.10–0.15 mm per side |
| Detent bump | 0.15 mm interference, matching dimple 0.05 mm clear |
| Lap or chamfer seat | male 0.15 mm smaller than female |

- **Print a test coupon** (a 20 mm slice of the joint) before committing to a long or large print.

## CAD workflow (Autodesk Fusion)
- **Source of truth:** the Fusion document is the source of truth for geometry. Generator scripts live in `projects/<name>/scripts/`. Keep a `.f3d` snapshot in `projects/<name>/cad/` when a version is worth keeping (local only: `.f3d`/`.f3z` are gitignored; STEP is text and is committed with exports).
- **Saving and exporting:**
  - Never save a Fusion document unless the user says to.
  - Never modify archived or frozen documents. Each project README lists them.
  - Export only when asked.
- **Checks before reporting done:**
  - Zero interference between all parts in the assembled state.
  - Functional path clear (e.g. the swept coin envelope).
  - Lock tests: shift a part 0.25–0.3 mm and confirm it collides.
- **Parameters:** keep driving dimensions as named user parameters with comments. Log every design change with its date in the project's `NOTES.md`.
- API gotchas are in `docs/fusion-api-notes.md`.

## Repo layout and where outputs go
```
projects/<project>/          one folder per project (kebab-case)
  README.md                  what it is, status, parts list, Fusion doc names
  NOTES.md                   dated design log
  scripts/                   generator scripts (scripts/archive/ = superseded)
  cad/                       .f3d snapshots (gitignored, local only)
  prints/                    FINAL, released print files only (always 3MF + STL, plus STEP)
  docs/                      handoffs, references, photos
artifacts/test-prints/<project>/<YYYY-MM-DD>_<short-desc>/
                             test-print dumps: 3MF + STL + STEP + README; disposable, never final
projects/_template/          copy this to start a new project
docs/                        repo-wide notes (printer, Fusion API)
```
- **Keep everything inside the project folder** (owner preference, 2026-12-30): new work puts exports, test prints, coupons and the final 3MF under `projects/<project>/` (for example `exports/`, `test-prints/`), not in the top-level `artifacts/`. The two lines below describe the older layout; follow the project folder when they conflict. Final STLs are unversioned names; the owner builds the final 3MF manually. Delete versioned exports once a project is complete.
- **Test prints** go to `artifacts/test-prints/...`. Promote to `projects/<project>/prints/` only when the user says a version is final.
- **Export formats:** every exported part ships as **3MF + STL + STEP**, all in print orientation, centered and on the plate.
  - **3MF** is what you slice. **STL** is the plain mesh. **STEP** is editable CAD for anyone without Fusion.
  - Test prints in `artifacts/` get all three.
  - A final draft promoted to `projects/<project>/prints/` must always include the STL and 3MF; include STEP too unless the user says otherwise.
  - Filename: `NN Part name (xQty).<ext>`.
  - Each export folder gets a `README.txt` listing:
    - qty, size and orientation per part
    - approximate grams at 100% infill
    - hardware to buy
    - assembly order
    - the parameters worth tuning
- **Not in git:** sliced output (`.gcode`, `.gcode.3mf`, `.bgcode`). See `.gitignore`.
