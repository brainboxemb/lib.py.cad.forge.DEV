# Change 0014 — Correct the default Box origin

Status: explicitly approved by maintainer 2026-11-30; issue #29.
Production Forge Box defaults to Anchor.CENTER in all three axes. The
experimental base-at-zero convention was an unintended deviation.
Correct all existing snapshots S1–S4, not a new feature or compatibility
mode. Supersedes the origin proviso in change 0013.

## Contract

Box(length, width, height) is centered at (0,0,0). Bounds are
(-length/2, -width/2, -height/2) to (+length/2, +width/2, +height/2).
BoxIR carries the same dimensions, with centered semantics documented.
The native adapter maps this to its corner-based solid.box command.
No new IR fields, anchor enum, public parameter, or placement abstraction.

S4 stacked example:

~~~python
from forge import Box

lower = Box(10, 10, 5)
upper = Box(20, 20, 8).move(z=6.5)
model = lower | upper
~~~

Lower bounds are [-5,-5,-2.5] to [5,5,2.5], upper bounds are
[-10,-10,2.5] to [10,10,10.5]. Expected union volume is 3700 mm³;
actual execution remains S5. Retain the overlapping Join example
(expected union 25000 mm³) as an independent future S5 case.

## Acceptance

Update frontend and IR descriptions, native command lowering and
independent measurement expectations in S2–S4. The 60x40x10 box retains
volume 24000 mm³ and must measure bounds [-30,-20,-5] to [30,20,5].
Also test odd dimensions to prove fractional corner positions.
S1 stays backend-free; S3 stub still makes no geometry claims.
S4 integration verifies the exact move offset and operand tree.
Generate corrected documentation and qualify all four snapshots;
no implementation of native move/Join until S5.
