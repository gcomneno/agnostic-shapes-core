# ASHES v4.0.1 — Coordinated Release Contract

Status: CANDIDATE. Publication not authorized.

## Identity

The release implements ADR 0003's unified project direction while
preserving independent distribution and semantic boundaries.

| Distribution | Previous release | Candidate |
|---|---|---|
| agnostic-shapes-core | 4.0.0 | 4.0.1 |
| petra-interpretation | 0.1.0 | 0.1.1 |

The proposed coordinated GitHub release tag is `v4.0.1`.

Both distribution versions advance for documentation, metadata and
project-identity consolidation. No runtime or API change has been
identified against the published baseline.

PETRA retains its dependency:
`agnostic-shapes-core>=4.0.0,<5.0.0`.

## Candidate release assets

- agnostic_shapes_core-4.0.1-py3-none-any.whl
- agnostic_shapes_core-4.0.1.tar.gz
- petra_interpretation-0.1.1-py3-none-any.whl
- petra_interpretation-0.1.1.tar.gz
- SHA256 manifest covering all admitted release assets

Research artifacts require separate disclosure and reproducibility
qualification before inclusion.

## Qualification gates

1. Preserve the normative SHAPES and PETRA contracts.
2. Validate consistent distribution and citation metadata.
3. Build both wheels and source distributions in isolation.
4. Verify package contents, licenses and dependency boundaries.
5. Install and exercise the actual built artifacts.
6. Verify source regressions and release-commit CI.
7. Review research material, claims and provenance before disclosure.
8. Verify PyPI identities and upload authorization.
9. Reconcile Zenodo metadata and publication automation.

PASS at one gate does not imply publication authorization.

## Publication strategy

Publish the two independently packaged distributions under the
coordinated ASHES release.

For PyPI, publish and verify the structural core before PETRA.

Verify whether GitHub release creation can trigger automatic Zenodo
deposition before authorizing that release.

No release is created until its publication checklist is approved.

## Bibliographic continuity

ASHES concept DOI: 10.5281/zenodo.23161215

Preserved ASHES-family version records:

- v3.0.0: 10.5281/zenodo.23161216
- v4.0.0: 10.5281/zenodo.23449677
- petra-v0.1.0: 10.5281/zenodo.23449849
- collatz-v0.1.0: 10.5281/zenodo.23450159

Historical PET/PETRA concept DOI: 10.5281/zenodo.22741778

Preserved historical version records:

- v1.0.3: 10.5281/zenodo.22741779
- v2.0.0: 10.5281/zenodo.22804836
- v2.1.0: 10.5281/zenodo.23123734

The new coordinated release is intended to continue the ASHES
concept family. No new version DOI has been assigned.

Do not rewrite historical records or reuse their version identifiers.
