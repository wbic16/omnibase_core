# PATCHES.md — wbic16/omnibase_core fork divergence record

Fork of OmniNode-ai/omnibase_core. This file is the complete per-file record
of divergence from upstream (fork-patch discipline, Will 2026-11-04/05):
**if it isn't in PATCHES.md, it isn't a fork change.**

- Upstream: `git@github.com:OmniNode-ai/omnibase_core.git` (SSH only)
- Fork base: tag `v0.47.90`, commit `2c741fd4bdc5856efda988ed03b38ed6661354b3`
  ("chore: release omnibase_core 0.47.90 (OMN-18595) (#2430)")
- Operative branch: `exo` (never upstream `dev`, never main/master)
- License: MIT (upstream, retained unchanged)

## Patch band: phext

Phext support itself does **not** live in this tree. It ships as the separate
extension package `phext-onex` (`~/workspace/phext-onex`), which registers
`phext_read` / `phext_write` through the `onex.nodes` entry-point group —
the mechanism upstream designed for external Effect nodes, and the shape
Jonah Gray's adapter walkthrough teaches. See `../FORK-PLAN.md` (Option B).

## Patches carried

| # | File(s) | Change | Why | Re-apply |
|---|---------|--------|-----|----------|
| P0 | `PATCHES.md` (this file) | Added | Fork attribution + divergence record; upstream has no such file | Copy file onto fresh upstream checkout |
| — | *(none yet)* | No upstream source file is modified | Phext support is entry-point external by design | — |

## Candidate future patches (not carried; each needs its own entry + Will's word)

- C1: MCP contract block work, if a phext MCP server must be declared in a
  contract and upstream's block cannot express it.
- C2: UUID↔phext-coordinate correlation mapping, if it must live in core
  rather than in the phext-onex handler layer.

## Sync log

| Date | Upstream base | Action | Result |
|------|---------------|--------|--------|
| 2026-12-22 (EE 6238) | v0.47.90 / 2c741fd4b | Fork scaffold created locally; exo branched from tag | PATCHES.md added (P0) only |
