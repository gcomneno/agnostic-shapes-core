# ADR 0003 — Unified ASHES Project

## Status

Accepted architectural direction, 2026-12-28.

This decision supersedes ADR 0002 only with respect to the organizational
independence of ASHES and PETRA as separate active projects.

ADR 0002 remains preserved as historical architectural evidence.
Its semantic isolation, dependency constraints and applicable extraction
safeguards remain in force.

## Decision

ASHES is one research and software project comprising:

- SHAPES: interpretation-agnostic structural substrate;
- Tensor View and STR: neutral faithful structural representation;
- PETRA: prime/exponent interpretation component, including PIP and LRPE;
- structural research and historical provenance.

PETRA retains its own normative specification, independent package
and versioning requirements. Organizational convergence does not
transfer interpretation semantics into SHAPES or STR.

The existing repository is retained.

## Dependency and distribution boundaries

The active maintained distributions remain:

- `agnostic-shapes-core`, providing `shapes` and `tensor_view`;
- `petra-interpretation`, providing `petra` and depending on the
  compatible structural core.

No reverse dependency from the structural core to PETRA is permitted.

No change to the intrinsic edit algebra, structural equality,
representation interfaces or interpretation policies is implied.

## External and historical boundaries

Resolver remains a structural satellite.
STE remains a separate research consumer.
GODZILLA remains an external consumer.
COLLATZ remains retired.

Historical PET and PETRA terminology, releases, source provenance
and citation records are preserved.

Research results require explicit qualification and promotion.
A successful experiment does not become normative runtime behavior
by virtue of project consolidation.

## Publication direction

Use a coordinated ASHES project release strategy while retaining
independent package identities and compatibility requirements.

Preserve all published release artifacts and historical DOI records.
Continue the ASHES bibliographic lineage without repurposing the
historical PET/PETRA DOI family.

Qualify GitHub artifacts, package distribution and Zenodo metadata
before any new publication.

Do not expose unpublished research material without explicit review
of scope, provenance, reproducibility and disclosure suitability.

## Non-authorization

This decision does not authorize:

- runtime changes or package renames;
- repository relocation or physical extraction;
- version assignment or release tags;
- commits containing unrelated local research;
- PyPI uploads, GitHub releases or Zenodo deposits.

Each publication requires separate explicit authorization.
