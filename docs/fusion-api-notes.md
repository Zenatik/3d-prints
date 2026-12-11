# Fusion API notes (learned the hard way)

- **Units:** API lengths are **cm**. Scripts use `MM = 0.1` and work in mm.
- **Geometry:** build solids with `TemporaryBRepManager` (boxes, cylinders, oriented boxes, booleans). Add them to a component through a base feature: `bf = comp.features.baseFeatures.add(); bf.startEdit(); comp.bRepBodies.add(body, bf); bf.finishEdit()`. Always use try/finally around edits.
- **Editing an existing base-feature body:** `bf.startEdit(); bf.updateBody(old, new); bf.finishEdit()`. Inside an edit, root body references fail. Capture volumes and boxes before the edit and match bodies by volume plus bounding box.
- **Half-space helper:** a big oriented box with its height along the normal n. Its length axis must be perpendicular to n (`la = n × axis`), or the cut is wrong.
- **45° square prism on an edge** (`obox(center, l, w, q, q, len)` with l, w at ±45°) is a quick chamfer tool. Check which axis the box height lands on: `height = l × w`. Getting it wrong punches thin diagonal sheets through the part.
- **Parametric designs:**
  - Setting `occurrence.transform2` reverts unless you then call `design.snapshots.add()`.
  - For instances, use `root.occurrences.addExistingComponent(comp, matrix)`, then delete the prototype occurrence.
- **Display:** after edits, call `design.activateRootComponent()`, or the view can stay ghosted.
- **Export:** export a *body* in print orientation. Copy it with the temp BRep manager, transform it, add it to a throwaway component, export, then delete. Identity-matrix temp occurrences can export in the wrong orientation. Use `exportManager.createC3MFExportOptions(body, path)`.
- **Names:** component names can gain " (1)" suffixes, so match with `startswith`.
- **Timeline:** `timeline.markerPosition = n` lets you read old geometry. Call `moveToEnd()` afterwards.
- Never save the active document from a script unless the user asked.
