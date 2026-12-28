# ASHES Morphology and Geometry Research Laboratory

This laboratory preserves the qualified ASHES-M002 and ASHES-M003
experiments as a portable research bundle.

The [scientific dossier](../../../docs/research/experiments/ashes-common-geometric-realizations.md)
summarizes the construction, results and limitations.

## Original artifacts

The M002 and M003 directories contain 14 byte-identical admitted
artifacts: two protocols, two result reports, five runners and
five complete evidence catalogues.

`ORIGINAL_ARTIFACTS.sha256` verifies these historical artifacts.

Original closure manifest fingerprints:

- M002: 21fb47f3eb49e02e56dac866e6df80386ed81582acad9e46425d709aa03cd817
- M003: df31f90ff4fe932b7b56157b23894378099983e0d12540c628d5a63538de86c0

The original private source/dependency manifests and M001
documentation are intentionally not distributed.

Their original fingerprints remain historical provenance in the
unchanged evidence files.

## Reproduce

From the repository root, with Python 3.10 or later:

```bash
python3 -B tools/research/ashes_morphology/replay.py
```

The orchestrator uses the repository source runtime, not an
installed package. `CORE_SOURCES.sha256` pins the five required
specification and runtime source files.

Each original runner executes in a temporary laboratory with
a maximum of 180 seconds per phase.

No historical output catalogue is used as an input to a fresh
execution. Every downstream phase consumes newly regenerated
upstream evidence.

The replay compares complete scientific JSON objects after
validating and rebasing only these provenance fields:

| Phase | Rebased fields |
|---|---|
| M002-D | source_manifest_sha256 |
| M002-E | source_manifest_sha256, d_evidence_sha256 |
| M003-BCD | dependency_manifest_sha256, m002_d_evidence_sha256 |
| M003-E | geometry_evidence_sha256, m002_e_evidence_sha256 |
| M003-F | None |

All other fields, including records, checks, signatures, verdicts,
original harness fingerprints and protocol fingerprints, must agree.

A failed replay retains its temporary workspace for diagnosis.
A successful replay removes its temporary workspace.

## Portable qualification

On 2026-12-28, the M004-D5 portable replay reported:

- Five complete phases reproduced.
- Five exact scientific evidence comparisons.
- Four phases with accounted provenance rebasing.
- All 14 original artifacts preserved.
- All five pinned core source files unchanged.

Replay manifest fingerprint:

`b081af9e0b9155e44b960ed383e4a224fcf15e3257b470f03b64629b397d0fb0`

The successful observation is recorded from the operator's
reported terminal output. This bundle provides executable
reproduction, not an assertion of independent third-party review.

## Scope

Exploratory research only. No normative runtime promotion,
production readiness, compression or novelty claim.
