# ASHES-M003 — Common Geometric Realizations

Date: 2026-12-28
Status: FROZEN BEFORE IMPLEMENTATION
Baseline: ASHES-M002 CLOSED/PASS

## 1. Research question

Can all 256 previously qualified SHAPES share one exact
occupied lattice support while remaining structurally distinct?

A geometric realization consists of:

- a finite set V of distinct integer-coordinate vertices;
- a distinguished root r in V;
- a selected set E of undirected unit lattice edges;
- a connected acyclic graph (V,E).

Only the selected edges describe structural incidence.
Other geometric adjacencies do not become structural edges.

Coordinates and vertex names are realization metadata,
not intrinsic SHAPES labels.

The occupied geometric support is V, or equivalently the
union of identical unit cells centered at its coordinates.

## 2. Phase B — Planar common-support gadget

Freeze the following nine points in Z^2:

    r = ( 0,0)
    a = ( 1,0)
    b = ( 0,1)
    c = ( 2,0)
    d = ( 1,1)
    e = ( 0,2)
    f = (-1,1)
    p = ( 3,0)
    q = ( 1,2)

Shared edges:

    r-a, r-b, a-c, a-d, b-e, b-f, c-p

G0 adds d-q.
G1 adds e-q.

Both realizations have exactly nine vertices, eight unit edges
and the same root and occupied support.

Their rooted SHAPES forms must correspond exactly to the
G0 and G1 gadgets defined in M002.

The local transformation replaces one selected edge while
preserving the set of occupied positions.

Require two valid, structurally distinct realizations.

### Negative validator controls

Reject the following six malformed realizations based on G0:

1. Duplicate vertex in the input vertex list.
2. Replace r-a with r-(0,-1), using an absent endpoint.
3. Replace r-a with r-c, a nonunit edge.
4. Replace d-q with a duplicate of r-a.
5. Replace c-p with b-d, creating a cycle and isolating p.
6. Use absent root (0,-1).

These controls test the validator, not new carrier semantics.

## 3. Phase C — Common three-dimensional support

For every k from 0 through 12 define a spine vertex:

    s_k = (0,0,k)

Connect consecutive spine vertices by unit edges.

For each bit position k from 0 through 7, place the planar
gadget in the plane z=k using translation:

    (x,y) -> (x,y+1,k)

Connect s_k to the translated gadget root (0,1,k).

The common support contains:

    13 spine vertices
    8 * 9 gadget vertices
    85 total vertices

There are exactly 84 selected edges in every realization.

The common root is s_0 = (0,0,0).

All gadget vertices have y>=1, while spine vertices have y=0.
Gadgets on different z planes are disjoint.

All selected edges are unit Manhattan-distance edges.

Each gadget uses its G0 or G1 edge according to the specified
eight-bit word.

The structural decomposition is exactly the M002 construction:
eight recursively attached gadgets and a terminal chain of five nodes.

A unit-lattice embedding of the entire family in Z^2 is not
claimed by this construction.

## 4. Phase D — Exhaustive realization qualification

Enumerate all 256 eight-bit words.

For every realization require:

- 85 distinct integer-coordinate vertices;
- 84 distinct legal unit edges;
- connectivity and acyclicity;
- identical occupied support and fixed root;
- exact rooted structural signature;
- exact correspondence with the M002 frozen D catalogue;
- reconstruction using the actual public Shape constructor;
- equality with the M002 encoded form;
- exact joint level/out-degree profile;
- corresponding faithful STR signature and fingerprint.

The geometric graph oracle must derive rooted incidence
independently from selected edges, not from the source word.

The native runtime may subsequently verify the resulting form.

Require 256 success cases and 256 distinct edge configurations,
structural signatures and canonical STR values.

Require exactly one occupied support.

Coordinates must not participate in intrinsic equality.

Verify source hashes and runtime import provenance.
Do not rerun the previous M002 experimental campaign.

## 5. Phase E — Geometric reconfiguration

Enumerate every source word and every bit position:

    256 * 8 = 2048 directed transitions.

For position k, the switched leaf is the translated q:

    Q_k = (1,3,k)

Its two possible parent positions are:

    D_k = (1,2,k)
    E_k = (0,3,k)

The endpoint operation removes one selected incident edge
and inserts the alternative selected incident edge.

Require:

- identical source and destination occupied support;
- exactly one edge removed and one edge inserted;
- all resulting edges legal and unit-length;
- exact destination word and M002 structural signature;
- identical final joint level/out-degree profile;
- source realization unchanged.

Also realize each transition as a two-stage leaf operation:

1. Remove Q_k and its selected incident edge.
2. Reintroduce Q_k at the same coordinate, attached to
   the alternative parent.

Require a valid intermediate tree of 84 vertices and 83 edges.

Compare its structural signature fingerprint with the frozen
M002 E-evidence record for the same source word and bit position.

This comparison qualifies the structural common reduct.
It does not assert identical historical occurrence paths.

Require all 2048 intermediate signature matches, all 2048
final destinations and 1024 unordered reverse-intermediate pairs.

The final macro support is conserved, but the intermediate
occupied support is not.

A simultaneous edge exchange is a geometric macro-operation,
not a new primitive SHAPES edit.

## 6. Phase F — Genuine domino control

Use the planar rectangle:

    R = {0,...,15} x {0,1}

Partition R into eight disjoint 2x2 blocks.

For block k:

    bit 0: two horizontal dominoes
    bit 1: two vertical dominoes

For each of 256 words construct the corresponding tiling.

Require:

- exactly 16 legal unit dominoes per configuration;
- no overlaps or omissions;
- identical 32-cell support;
- 256 distinct selected tilings;
- exact decoding of the word from the block tilings;
- 2048 directed local block flips;
- each flip removes two dominoes and inserts two;
- identical final support;
- exact correspondence with the M002 macro endpoint catalogue.

This is a selected subfamily of rectangle tilings, not a
claim that these are all possible tilings of R.

The tiling-family bijection is induced by the binary word.
It does not identify domino pairings with rooted-tree incidence.

The 85-vertex realization cannot itself be partitioned into
two-element dominoes because its cardinality is odd.

## 7. Relationship to Keevash and Lim

Peter Keevash and Jeck Lim,
Dominoes tiling a common figure,
arXiv:2611.33154v1, 24 November 2026.
https://arxiv.org/abs/2611.33154

Reference: Theorem 1.2, common finite lattice figures
tileable by each member of a finite family of arithmetic
progressions.

The theorem concerns disjoint translated tile partitions.

M003 investigates a different structure: selected rooted-tree
edges on a common occupied support, plus an elementary genuine
domino control.

No direct application of the general theorem, transfer of the
absorption mechanism, or original tiling theorem is claimed.

The full paper proof has not been independently reviewed.

## 8. Falsification and evidence

PASS requires complete frozen-domain coverage.

FAIL: structural, geometric, signature, profile, transition
or tiling disagreement.

BLOCKED: integrity, dependency, harness, environment or
resource failure.

Retain the first reproducible failure and observed counts.

Freeze the protocol before implementation and the harness
before execution.

Maximum 180 seconds per experimental phase.
No reduction of the domain, external dependencies, installation,
network access or unaccounted mutation.

No benchmark, compression, mathematical novelty claim,
production integration or publication.

M002 and the public SHAPES repository remain unchanged.
