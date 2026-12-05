# Design History File (DHF)

Controlled engineering sources and historical records. This is a repository
documentation convention, not a claim of regulatory compliance.

| Location | Role |
| --- | --- |
| [requirements](requirements/README.md) | Current system requirements (REQ) |
| [architecture](architecture/README.md) | Current ownership and dependency boundaries |
| [testing](architecture/testing.md) | Current test ownership and review rules |
| [traceability](architecture/traceability.md) | Current specification-led relationship model |
| [documentation](architecture/documentation.md) | Current API/docs generation ownership |
| [specifications](specifications/) | Functional SPEC and backend BKS contracts |
| [verification](verification/authoring.md) | VER methods and acceptance criteria |
| [risks](risks/design-impact.md) | Design impact, constraints and deferred decisions |
| [changes](changes/) | Numbered controlled change records, approval, scope, verification and acceptance |
| [history](history/) | Retained evidence and historical design records; not live authority |

The public API remains at [root api/](../../api/). It is formal and not
duplicated here. TEST identities live in test source, observed outcomes
in exact-revision qualification artifacts, not in manually maintained prose.

## Document control

Use one authoritative source per subject. Update it in an approved change
before creating another document that claims the same responsibility.
Status and approved scope must be explicit. A numbered change may be
proposed, approved, implemented, qualified, accepted or superseded; its
presence here is not approval. Record its design impact and planned
acceptance criteria before implementation, and link actual qualification
evidence and review after. Preserve historical records and immutable
snapshots. Do not reconstruct current design from historical records or
use historical notes as a new requirement.

New research, proposals and working notes go to ../notes/. If a proposal
is accepted, update the relevant authoritative document through a controlled
change and retain the prior proposal as historical context. The website is
a generated view; it must not create another contract.
