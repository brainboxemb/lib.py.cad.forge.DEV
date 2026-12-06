# Product design history

This directory retains completed product milestone reviews and accepted historical
product/verification design decisions. It is not a second source of current
requirements, specifications or implementation instructions.

- [Step reviews](reviews/README.md): written after permanent qualification and
  immutable archive, named stepNNNN-topic.md.
- [Historical product design](design/): retained design and verification
  decisions; use current DHF sources for the active contract.
- [Infrastructure history](../../notes/archive/infrastructure/README.md) and
  [repository migration history](../../notes/archive/migrations/README.md):
  non-product maintenance records outside the DHF.

The byte-identical technical migration records live with their owners:
[archive register](../../../modules/archive/data/legacy-snapshots.json) and
[build migration proofs](../../../modules/build/data/migrations/README.md).
The archive register covers step0000–step0082 only; subsequent accepted
steps use Git tags. Immutable historical checkouts retain their old paths.

Original pre-relocation paths are preserved in the
[pinned documentation tree](https://github.com/brainboxemb/lib.py.cad.cbpf/tree/14fa447be7728a6d2cd9d804008de0649f546e36/docs).
