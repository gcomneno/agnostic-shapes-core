# ASHES-M002 — Morphological Equivalence and Internal Organization

Date: 2026-12-28
Protocol status: FROZEN BEFORE IMPLEMENTATION
Baseline: ASHES-M001 CLOSED/PASS
Core HEAD: 19f1b6a3fb93320336d45b9febd0406dc02af67c

## 1. Scope

Qualify an interpretation-agnostic binary representation
inside the existing SHAPES carrier.

The morphological observation is the joint level/out-degree profile:

    pi(S)[l,d] = number of occurrences at level l of out-degree d.

Equality of profiles does not imply equality of SHAPES forms.
It is not a claim about literal geometrical silhouettes.

No compression, performance superiority, normative carrier change,
production qualification or mathematical novelty claim is in scope.

## 2. Frozen construction

    Z = N({})
    U = N({Z})

    G0 = N({N({U,U}), N({Z,Z})})
    G1 = N({N({U,Z}), N({U,Z})})

    B = rooted chain of five occurrences

    E(empty) = B
    E(bw) = N({G_b, E(w)})

The input domain contains all 256 ordered eight-bit words,
including leading zeroes.

The decoder accepts exactly the image E({0,1}^8).

The gadget has height three; the continuation has height
at least four. Their roles are structurally identifiable.

No labels, intrinsic sibling order or persistent identities
may participate in the encoding or decoding.

## 3. Analytical oracle

Each gadget has nine occurrences.

For a word of length n:

    size(E(w)) = 10n + 5
    depth(E(w)) = n + 4

For n=8, the expected common invariants are:

    size = 85
    edge depth = 12
    leaves = 33
    width = 10
    maximum out-degree = 2

Exact expected profile:

| Level | Degree 0 | Degree 1 | Degree 2 |
|---:|---:|---:|---:|
| 0  | 0 | 0 | 1 |
| 1  | 0 | 0 | 2 |
| 2  | 0 | 0 | 4 |
| 3  | 2 | 2 | 4 |
| 4  | 4 | 2 | 4 |
| 5  | 4 | 2 | 4 |
| 6  | 4 | 2 | 4 |
| 7  | 4 | 2 | 4 |
| 8  | 4 | 3 | 3 |
| 9  | 4 | 3 | 2 |
| 10 | 4 | 3 | 0 |
| 11 | 2 | 1 | 0 |
| 12 | 1 | 0 | 0 |

All unlisted coordinates are zero.

Construct a second representation independently of Shape
using explicit parent-child incidences.

The reference graph consists of a thirteen-node spine
and eight attached nine-node gadgets.

Reference gadget local vertices: 0 through 8, root 0.

    G0 edges:
    0->1, 0->2, 1->3, 1->4, 2->5, 2->6, 3->7, 4->8

    G1 edges:
    0->1, 0->2, 1->3, 1->4, 2->5, 2->6, 3->7, 5->8

Use independent incidence-based structural signatures:
recursively sorted multisets of child signatures.

Do not access the private Shape._key.

## 4. Phase D — Structural qualification

Exhaustively enumerate the 256 words.

Require:

- 256 legal SHAPES constructions;
- 256 exact word reconstruction roundtrips;
- 32640 unordered pairwise inequality checks;
- 256 exact comparisons against the independent incidence oracle;
- 256 matches to the frozen joint profile;
- 256 matches to expected aggregate invariants;
- 256 faithful STR reconstruction/signature comparisons;
- 256 direct STR profile comparisons;
- 256 distinct canonical STR values.

Compute STR profiles by propagating occurrence multiplicities
from the root type across levels. Do not unfold the entire Shape
to answer the STR profile query.

Compare the STR-derived profile against the analytical oracle
and the native occurrence traversal.

No assumption about the public height convention is required:
edge depth is the maximum root distance in the incidence model.

### Negative decoder cases

Require rejection of ten structurally valid but out-of-image forms:

1. Z.
2. B.
3. Undecorated chain of 85 occurrences.
4. E of seven zero bits.
5. E of nine zero bits.
6. N({G0,G1}).
7. N({B,B}).
8. An eight-bit all-zero encoding with an extra root child Z.
9. An eight-bit candidate with its first gadget replaced by
   H = N({N({U,U}),N({Z})}).
10. Eight G0 gadgets with a six-occurrence chain terminal.

The seven- and nine-bit constructions are negative fixtures only,
not extensions of the acceptance domain.

## 5. Phase E — Profile-preserving macro transitions

For each of 256 forms and each of eight bit positions,
execute one directed gadget toggle.

A toggle consists of exactly one legal REMOVE followed by
one legal ADD.

After REMOVE, recalculate all occurrence selectors against
the new immutable canonical state. Do not reuse stale paths.

Require:

- 2048 directed transitions;
- 2048 legal REMOVE operations;
- 2048 legal ADD operations;
- 2048 intermediate forms of size 84;
- an intermediate profile different from the source;
- 2048 final forms of size 85 and the original joint profile;
- exact equality with the expected one-bit-flipped encoding;
- exact reconstruction of the expected destination word;
- source forms unchanged.

The destination table must contain the reverse directed
transition for every source transition.

Using the recorded transition table, verify:

    toggle_i(toggle_i(S)) = S

for 2048 state/operator cases, and

    toggle_i(toggle_j(S)) = toggle_j(toggle_i(S))

for 7168 state/distinct-unordered-operator-pair cases.

These derived checks do not execute additional native edits.

No claim is made that every geodesic preserves the profile
or that these macros exhaust all transformations between
forms in the same profile fiber.

## 6. Falsification and evidence

PASS requires complete coverage and exact expected results.

FAIL: concrete mathematical, structural, decoding, profile,
STR, edit or oracle disagreement.

BLOCKED: dependency, environment, resource limit,
source-integrity or harness failure.

Do not reinterpret operational errors as mathematical counterexamples.
No sampling or reduced success domain is permitted.

Record expected and observed counts, phase verdicts, source
and harness hashes, and reproducible first failure evidence.

Freeze the protocol first, then the harness.
Do not start Phase E unless Phase D passes.

Use the actual pinned SHAPES and Tensor View public APIs.
Verify runtime import provenance. Disable Python bytecode writes.

Standard library only. No installation, network access,
external compressor, public repository mutation or publication.

Maximum execution time: 180 seconds per experimental phase.
This is a resource ceiling, not a performance benchmark.

## 7. Conclusion boundary

The analytical construction applies to finite words in general.
The proposed experiment qualifies only the frozen eight-bit domain.

Morphological equivalence means equality under the defined
joint level/out-degree observation, not geometrical identity.

An experimental PASS does not establish practical advantage
or novelty relative to established rooted-tree theory.
