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

Phext support lives in this tree as a clearly separated band: the package
`src/phext_onex/`, ported **verbatim** from the standalone extension package
`phext-onex` 0.1.0 (`~/workspace/phext-onex`, where it was built and validated
2026-12-21/22: 51 tests, `onex validate`, live SQ roundtrip). It registers
`phext_read` / `phext_write` through the `onex.nodes` entry-point group —
the mechanism upstream designed for external Effect nodes, and the shape
Jonah Gray's adapter walkthrough teaches.

History: FORK-PLAN.md Option B originally kept phext support external
(P0, PATCHES.md only). Will directed otherwise on 2026-12-22 ("fork onex
and add phext support", then the plain go-ahead "Go — process the fork
tree, add phext support, and push to exo"), so the band is carried in-tree
as patch P1. The standalone phext-onex package remains the port's source;
no file in the band is modified from it.

## Patches carried

| # | File(s) | Change | Why | Re-apply |
|---|---------|--------|-----|----------|
| P0 | `PATCHES.md` (this file) | Added | Fork attribution + divergence record; upstream has no such file | Copy file onto fresh upstream checkout |
| P1 | `pyproject.toml` | Modified: 2 lines added to `[project.entry-points."onex.nodes"]` (`phext_read`, `phext_write`); `packages` gains `"src/phext_onex"`; wheel `artifacts` gains `"src/phext_onex/**/*.yaml"` | Register the phext band's nodes + ship the band (incl. contract YAML) in the wheel | Apply the 3 edits to the same anchors |
| P1 | `src/phext_onex/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/adapters/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/adapters/adapter_scroll_sink_http.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/adapters/adapter_scroll_sink_memory.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/adapters/adapter_scroll_source_http.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/adapters/adapter_scroll_source_memory.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/local_sq_stub.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/models/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/models/enum_scroll_write_mode.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/models/model_scroll.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/models/model_scroll_write.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_read/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_read/contract.yaml` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_read/handlers/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_read/handlers/handler_phext_read.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_read/models/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_read/models/model_phext_read_input.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_read/models/model_phext_read_output.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_write/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_write/contract.yaml` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_write/handlers/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_write/handlers/handler_phext_write.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_write/models/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_write/models/model_phext_write_input.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/nodes/phext_write/models/model_phext_write_output.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/protocols/__init__.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/protocols/protocol_scroll_sink.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `src/phext_onex/protocols/protocol_scroll_source.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `tests/phext_onex/test_phext_read_handler.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `tests/phext_onex/test_phext_write_handler.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `tests/phext_onex/test_scroll_sink_adapters.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |
| P1 | `tests/phext_onex/test_scroll_source_adapters.py` | Added (ported verbatim from phext-onex 0.1.0) | Phext band: phext_read/phext_write Effect nodes | Copy file from phext-onex `src/`/`tests/` |

## Candidate future patches (not carried; each needs its own entry + Will's word)

- C1: MCP contract block work, if a phext MCP server must be declared in a
  contract and upstream's block cannot express it.
- C2: UUID↔phext-coordinate correlation mapping, if it must live in core
  rather than in the phext-onex handler layer.

## Sync log

| Date | Upstream base | Action | Result |
|------|---------------|--------|--------|
| 2026-12-22 (EE 6238) | v0.47.90 / 2c741fd4b | Fork scaffold created locally; exo branched from tag | PATCHES.md added (P0) only |
| 2026-12-22 | v0.47.90 / 2c741fd4b | P1 phext band added on exo (Will's direction + go-ahead, 2026-12-22) | src/phext_onex + tests ported verbatim; pyproject registered; see FORK-PLAN.md §9 |
