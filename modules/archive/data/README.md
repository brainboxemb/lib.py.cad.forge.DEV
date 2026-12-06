# Legacy snapshot migration register

[legacy-snapshots.json](legacy-snapshots.json) is the original, byte-identical
S83 migration record for step0000–step0082. It maps each original step
directory to its immutable archived commit and tree, pinned to the original
source. It is not a registry for newer steps and must not be extended or
regenerated. The archive module verifies it against real Git history.
Historical readers also accept the two former documentation paths.

Subsequent accepted steps are identified by snapshot/stepNNNN Git tags.
