# Change 0001 — Architecture baseline

Status: accepted by maintainer in chat on 2026-11-30 (issue #1, PR #2). No Python implementation or CI changes in this change.

Purpose: establish a reviewable incremental design before writing code. Requirements and first proof phases are in ../requirements.md; architecture and design impact in ../architecture.md and ../design-impact.md. The documentation and test design live under ../design/.

Alternatives: refactor production Forge (rejected for this experiment because existing abstractions constrain learning); use an existing CAD library as mandatory frontend (deferred; use build123d/PythonSCAD for API inspiration and check licenses before copying code); design all future subsystems up front (rejected in favor of concrete steps).

Acceptance: user reviewed the ownership boundaries, phased requirements, impact analysis and test/documentation strategy. No implementation until a separately approved S0/S1 change. No runtime, package or CI tool decision is final at this stage.
