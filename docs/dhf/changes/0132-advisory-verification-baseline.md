# Change 0132 — Advisory verification baseline comparison

Status: T07 preparation under #374, after the qualified T06 candidate #391.
S88 is the first accepted step publishing the existing T03 artifact contract.
No new CI enforcement, selection rule, schema in authored specifications or
mandatory marker requirement. No change to production source or snapshot.

## Design impact

REQ-004/008/023/025. Compare the accepted baseline's stable VER IDs and TEST
links with a candidate's revision-bound generated evidence. Existing unmapped
obligations are explicit debt, not permission to increase it. Separate newly
unmapped, lost mapping, removed obligations, removed tests/links, resolved
debt, and changed verification criteria or linked functional/backend clauses.
A changed clause requires review, not an automatic assertion-adequacy claim.
A declaration is not an executed proof; report nonpassing/uncollected cases
separately. Do not compare raw global coverage percentages or count a renamed
node as a lost semantic test.

## Ordered work and checkpoints

1. Read the actual accepted S88 spec/verification/manifest records. Require
   a clean nonexploratory passing primary baseline and exact source SHA.
   A candidate with clean focused evidence is advisory only.
2. Implement a read-only comparison CLI over the same files already emitted
   by the runner. Validate IDs, dangling links and exact step/source before
   comparing. Report changed clauses, exact link deltas and remaining debt.
   Missing or stale evidence is unavailable, never a zero-debt baseline.
3. Exercise addition, loss, repair, removed IDs, changed clauses, focused
   outcomes, and invalid evidence using independent small fixtures. Static
   tooling qualification only, no native runtime.
4. Review the report using the actual S88 and T06 candidate artifacts (the
   latter is from S87, so same-contract comparison is diagnostic only).
   Stage for compatible S89+; retain full acceptance gates.

## Proposed future enforcement — not implemented here

After the expanded pilot is integrated and its accepted artifact reviewed:
new VER IDs should have an explicit TEST link; previously accepted mappings
must not silently disappear; intentional removal or deferred proof requires
a reviewed issue/reason and an explicit ID-specific exception. Criteria and
linked clause changes trigger review of assertion adequacy. No auto-skip.
Changes to standalone API signatures need review through existing API
contract validation; API-content delta integration is a later bounded T05/T07
follow-up. Do not add a CI gate or exception schema until the maintainer
reviews the advisory report and this policy.
