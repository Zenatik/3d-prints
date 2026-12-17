# 3d-prints

Zenatik's 3D-printed projects: designs, generator scripts, CAD snapshots and print files.

| Project | Status | Notes |
|---|---|---|
| [coin-track](projects/coin-track/) | Test print v4 (2-lane, 10 high) | Modular Connect-4-style coin columns for the chore economy |
| [coin-bank-v7](projects/coin-bank-v7/) | Final (joinery rework 2026-12-12 untested) | Vault-styled chore-coin bank: cartridges, coin runs, two-key vault drawer |
| [enso-parametric-coin-system](projects/enso-parametric-coin-system/) | Final (template v1; 1P/2P untested) | Snap-fit multicolor coin templates (1/2/3-part) + OpenSCAD customizer for MakerWorld |

- `projects/<name>/prints/` holds **final** print files.
- `artifacts/test-prints/<name>/<date>_<desc>/` holds **test** prints (disposable).
- Design rules for humans and agents are in [AGENTS.md](AGENTS.md).
- Printer: Bambu Lab H2S (340 × 320 × 340 mm), 0.4 mm nozzle, 0.20 mm layers.

Start a new project with `cp -r projects/_template projects/<new-name>`.
