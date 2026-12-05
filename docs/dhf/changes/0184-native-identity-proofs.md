# Change 0184 — Native identity proofs for mirror, join chamfer and profiles

T06/T10 under #374, based on fully qualified #452 f162b8d7, run
47503198082, artifact 15926265044. Independent of #453 native gaps;
consolidate only qualified payloads before next modeling acceptance.

1. Mirror an asymmetric off-center body in the local component YZ plane
   and place two linked occurrences with different poses. Observe both
   native occurrence matrices and independent world bounds and volume.
   This distinguishes local reflection from reflection of the occurrence
   placement. Map VER-BMIRROR-OCCURRENCE-PLACEMENT.
2. Chamfer one actual concave root between named separately realized
   extrusion operands. Independent triangular-prism volume, unique
   diagonal bevel centroid, normal and area prove the intended edge
   rather than a similar-volume unrelated edge. Map
   VER-JOINEDGE-NATIVE-CHAMFER.
3. Select two initial fixed grid identities in a small face-attached
   cut, grow its count after reopening, verify exact native curve IDs
   and independent bore centers and volume, then shrink to remove a
   selected curve. Observe the actual native feature/error behavior;
   reject silent substitution. Map VER-PROFSEL-NATIVE-IDENTITIES only
   if its full criteria are independently demonstrated.

Three new owned native test functions, no existing assertion or source
changes. Use existing primitives, edge-lineage and patterns model
collections; add new module basenames to primary and relevant
collections. Full primary remains required before integration. If a
native expectation fails, distinguish test misuse from implementation
or backend gap; retain diagnostic evidence and do not weaken the
contract to claim green. No changes to frozen S94, public API,
production code or step.txt.
