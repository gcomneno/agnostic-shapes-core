# Morphological Equivalence and Common Geometric Realizations in ASHES

Author: Giancarlo Cicellyn Comneno

Date: 2026-12-28

Status: qualified exploratory research; non-normative.

## Abstract

This study constructs a family of distinct finite rooted non-plane
tree forms with identical joint level/out-degree profiles.

All 256 eight-bit forms admit realizations on one common occupied
three-dimensional lattice support. Their selected bit transitions
correspond to geometric edge exchanges and to an independently
constructed family of genuine planar domino tilings.

The three selected macro transformation graphs are isomorphic to
the eight-dimensional hypercube Q_8.

## 1. Structural construction

Write N(M) for a node with finite child multiset M.

    Z = N({})
    U = N({Z})

    G0 = N({N({U,U}), N({Z,Z})})
    G1 = N({N({U,Z}), N({U,Z})})

Both gadgets contain nine occurrences.

They have the same joint level/out-degree profile but are not
structurally isomorphic: the sizes of their root-child subforms
are respectively {5,3} and {4,4}.

Let B be a rooted chain of five occurrences.

    E(empty) = B
    E(bw) = N({G_b, E(w)})

The gadget has height three; the continuation has height at least
four. Consequently their roles are identifiable without intrinsic
sibling order or labels. Recursive decoding establishes injectivity.

For a fixed word length n:

    size(E(w)) = 10n + 5
    depth(E(w)) = n + 4

The joint level/out-degree profile is independent of the word.

Here morphological equivalence means equality under that specified
observation, not structural equality or literal visual identity.

## 2. Transformation organization

Changing one bit amounts to removing one leaf and inserting a
leaf at the alternative parent within the corresponding gadget.

The two endpoint forms have the same morphological profile.
The elementary intermediate has one fewer occurrence and a
different profile.

The selected bit toggles are involutions and commute at distinct
positions. For eight bits, the resulting selected macro graph is Q_8.

Adjacent distinct endpoints have intrinsic edit distance two:
one REMOVE and one ADD suffice, while a single elementary edit
cannot preserve size.

No claim is made about all geodesics or the full ambient edit graph.

## 3. Common lattice realization

For a single gadget, use the common planar positions:

    r=(0,0), a=(1,0), b=(0,1), c=(2,0), d=(1,1),
    e=(0,2), f=(-1,1), p=(3,0), q=(1,2)

Shared edges:

    r-a, r-b, a-c, a-d, b-e, b-f, c-p

G0 adds d-q and G1 adds e-q.

To realize an entire eight-bit word, use the thirteen-point spine:

    s_k = (0,0,k), k=0,...,12

Attach the translated gadget in plane z=k to s_k, for k=0,...,7.

Every realization occupies the same 85 positions and selects
84 unit lattice edges.

Swapping the selected connection of q changes the internal
structural organization without changing the macro endpoint
support.

Geometric adjacency alone is not structural incidence.

## 4. Genuine domino control

Divide a 2-by-16 rectangle into eight 2-by-2 blocks.

Encode zero with two horizontal dominoes and one with two
vertical dominoes inside each block.

This gives 256 selected tilings of one common 32-cell region,
each containing 16 disjoint dominoes.

A local block flip corresponds to one bit toggle.

The correspondence between the domino, geometric tree and SHAPES
families is induced by their shared binary word index. Domino
pairings are not identified with rooted-tree incidences.

## 5. Experimental qualification

The frozen experimental domain contains all 256 eight-bit words.

| Qualification | Observed |
|---|---:|
| Distinct SHAPES forms | 256 |
| Pairwise structural inequality checks | 32,640 |
| Exact binary reconstruction roundtrips | 256 |
| Distinct faithful STR values | 256 |
| Directed SHAPES macro transitions | 2,048 |
| Distinct common-support geometric configurations | 256 |
| Geometric occupied supports | 1 |
| Matching geometric common reducts | 2,048 |
| Distinct selected domino tilings | 256 |
| Directed local domino flips | 2,048 |
| Unordered macro edges in each selected graph | 1,024 |

The original campaign passed every prescribed phase.

A subsequent portable replay against the pinned source files
reproduced all five scientific evidence objects exactly, except
for explicitly verified provenance fingerprints associated with
the portable manifests and regenerated upstream evidence.

This is reproducibility of the same frozen experiment, not an
independent external replication.

## 6. Prior-art and conclusion boundaries

The construction is motivated by structural research and by:

Peter Keevash and Jeck Lim, *Dominoes tiling a common figure*,
arXiv:2611.33154v1, 2026.
https://arxiv.org/abs/2611.33154

Their general result concerns disjoint translated tile partitions.
No transfer of that theorem or its absorption mechanism is claimed.
The full proof has not been independently reviewed here.

The 85-position tree support is odd and is not itself a
domino tiling. A common planar realization of the entire
tree family has not been established by this study.

The domino catalogue is a selected subfamily, not the set of all
rectangle tilings.

No compression advantage, performance superiority, application
benefit, general classification theorem or mathematical novelty
is established.

The mathematical construction and experimental evidence remain
separate from the normative SHAPES specification.

## 7. Reproducibility

See the [portable research laboratory](../../../tools/research/ashes_morphology/README.md)
for the original protocols, runners, evidence and replay instructions.
