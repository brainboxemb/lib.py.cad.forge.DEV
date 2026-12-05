# Change 0145 — Specification evidence freshness on Pages

T08 correction under #374, separate from the already approved deployment of
the trusted specification renderer (#393). No CAD implementation, API,
qualification selection, Git workflow or publication policy changes.

## Finding and plan

The active-root comparison excludes the two normative YAML directories
although CI treats those inputs as software-relevant. A change to a
specification or verification criterion alone can retain a passed label for
older evidence. Also, the verification matrix does not identify the source
or distinguish a full candidate from an accepted snapshot.

1. Include docs/specifications and docs/verification in the existing active
   signature. Preserve the existing exemption for ordinary planning Markdown.
2. Render step, qualified source, qualification and stale-sidecar warnings
   at the top of the matrix. Retained old observations are not new proof;
   retain their original source and stale label rather than discarding them.
3. Prove real Git comparison across isolated changes to each input directory,
   ordinary planning notes and restored inputs. Exercise candidate, stale
   sidecar and retained stale source matrix rendering in synthetic tests.
4. Focused static tooling qualification. Stage for a compatible modeling
   step; trusted main deployment of this additional correction is separately
   reviewed. No direct update of any accepted snapshot or branch protection.
