# Change 0067 — Basic 2D primitives and named-geometry API cleanup

Approved by maintainer 2026-12-02 (#198): separate RoundedRectangle2D, Ellipse2D, RegularPolygon2D with mutually exclusive across_flats/across_corners; Shape 2D named geometry documentation and removal of redundant public contour name methods. YAML modeling contracts are the public API source of truth, authored before implementation. Internal IR name helpers remain unchanged. Preserve historical snapshots.

Native-only geometry; one typed neutral entity per constructor. Round radius below half shorter side. Ellipse independent X/Y diameters, initially larger native major axis; equality and axis-crossing edits not qualified. Polygon even literal side count 4–200; corner diameter converted to apothem with cos(pi/sides), same native orientation for both. Native polygon centers are literal; reject symbolic movement rather than freeze. Track returned construction curves separately; never send them as material boundaries. No new named topology promises, general 2D Boolean lowering or backend-independent approximation.

Qualification: standalone and Sketch authoring, move, extrusion, analytic area/volume, exact native curves, native parameter edits, documentation and architecture. Reconcile this candidate with accepted S43 before final qualification; no out-of-order merge.
