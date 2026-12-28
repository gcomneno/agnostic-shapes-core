# ASHES-M002 — Scientific Closure

Date: 2026-12-28
Status: CLOSED / PASS
Scope: Interpretation-agnostic structural research.

## 1. Baseline

ASHES-M001 preserved.
SHAPES HEAD: 19f1b6a3fb93320336d45b9febd0406dc02af67c

The normative carrier and public runtime remain unchanged.
All frozen protocol, source, harness and evidence manifests passed.

## 2. Structural qualification

256 distinct representations of eight-bit words were qualified.

Each representation has:

- 85 occurrences;
- edge depth 12;
- 33 leaves;
- width 10;
- maximum out-degree 2;
- identical joint level/out-degree profile.

256 exact binary roundtrips passed.
32640 pairwise structural inequality checks passed.
256 independent incidence comparisons passed.
256 STR signature and profile comparisons passed.
256 distinct canonical STR values were obtained.
10 out-of-image decoder fixtures were rejected.

The construction uses no intrinsic sibling order, persistent
occurrence identity, labels or prime/exponent interpretation.

## 3. Transformation qualification

2048 directed bit-toggle macro transitions passed.

Each transition executed one intrinsic REMOVE and one intrinsic ADD.

All 4096 elementary edits were legal.
All 2048 intermediate forms had size 84 and changed profile.
All 2048 final forms had size 85 and the original profile.
All 2048 target words were reconstructed exactly.
All 2048 source forms were preserved.

All 2048 reverse/involution cases passed.
All 7168 commutation cases passed.

The common-reduct diagnostic matched in all 2048 transitions.
A post-run catalogue audit also matched the recorded intermediate
signature hashes of all 1024 unordered reverse-transition pairs.

This audit did not execute new edits.

## 4. Mathematical interpretation

Let F = E({0,1}^8).

Define T_i(E(w)) = E(w XOR e_i), for i=0,...,7.

Injectivity of E makes each T_i a well-defined permutation of F.

Each T_i is involutive, and distinct T_i commute.
The eight generators are independent because E is injective.

Their selected macro action on F is free and transitive.

The generated group is isomorphic to (Z/2Z)^8.

The macro-transition graph is the eight-dimensional hypercube Q8:

- 256 vertices;
- 1024 undirected edges;
- 2048 directed edges;
- degree eight;
- macro-graph diameter eight.

Each neighboring pair has intrinsic ADD/REMOVE distance exactly two:
the shapes are distinct and have equal size, and a legal two-edit
path was demonstrated.

The general intrinsic distance between encoded forms is bounded
above by twice their Hamming distance.

No equality between general intrinsic distance and this upper bound
is established by the current qualification.

## 5. Boundaries

The group and hypercube refer to the selected macro operations
on the encoded family, not to the full intrinsic SHAPES edit graph.

Profile conservation holds at macro endpoints. It does not hold
at the intermediate elementary state.

The shared observation is the joint level/out-degree profile.
No common lattice embedding, geometric silhouette or direct
application of the Keevash-Lim tiling theorem has been established.

No performance superiority, compression advantage, mathematical
novelty claim, normative promotion or production readiness
is asserted.

Qualification is exhaustive for the frozen eight-bit domain.
The general analytical construction remains distinct from this
finite experimental evidence.

## 6. Disposition

M002: CLOSED / PASS.

Candidate future direction:
geometric realizations and stronger morphological equivalence,
including the study of common supports and alternative internal
decompositions.

No future mission is activated by this closure.
No public repository mutation or publication.
