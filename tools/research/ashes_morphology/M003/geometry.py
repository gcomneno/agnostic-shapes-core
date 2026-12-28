
import hashlib
import itertools
import json
import sys
import traceback
from collections import Counter
from pathlib import Path


class Failure(Exception):
    pass


class InvalidGeometry(Failure):
    pass


POINTS = {
    "r": (0,0),
    "a": (1,0),
    "b": (0,1),
    "c": (2,0),
    "d": (1,1),
    "e": (0,2),
    "f": (-1,1),
    "p": (3,0),
    "q": (1,2),
}

BASE = [
    ("r","a"), ("r","b"), ("a","c"), ("a","d"),
    ("b","e"), ("b","f"), ("c","p"),
]

EXPECTED = {
    "local_valid": 2,
    "local_m002": 2,
    "local_distinct": 1,
    "local_common_profile": 1,
    "negative_rejection": 6,
    "realization": 256,
    "common_support": 256,
    "m002_signature": 256,
    "native_reconstruction": 256,
    "profile": 256,
    "str_signature": 256,
    "str_fingerprint": 256,
    "edge_distinct": 256,
    "signature_distinct": 256,
    "str_distinct": 256,
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fingerprint(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()


def edge(a, b):
    return tuple(sorted((a,b)))


def gadget(bit):
    names = BASE + [
        ("d","q") if bit == "0" else ("e","q")
    ]

    return (
        tuple(POINTS.values()),
        tuple(edge(POINTS[a], POINTS[b]) for a,b in names),
        POINTS["r"],
    )


def tree_data(vertices, edges, root):
    vertices = tuple(vertices)
    V = set(vertices)

    if not V or len(V) != len(vertices):
        raise InvalidGeometry("Missing or duplicate vertices")

    if root not in V:
        raise InvalidGeometry("Root outside support")

    dim = len(root)

    if any(
        len(p) != dim or any(type(x) is not int for x in p)
        for p in V
    ):
        raise InvalidGeometry("Invalid coordinates")

    adj = {v: [] for v in V}
    used = set()

    for a,b in edges:
        if a not in V or b not in V:
            raise InvalidGeometry("Edge outside support")

        if sum(abs(x-y) for x,y in zip(a,b)) != 1:
            raise InvalidGeometry("Nonunit edge")

        key = edge(a,b)

        if key in used:
            raise InvalidGeometry("Duplicate edge")

        used.add(key)
        adj[a].append(b)
        adj[b].append(a)

    if len(used) != len(V)-1:
        raise InvalidGeometry("Incorrect tree edge count")

    parent = {root: None}
    levels = {root: 0}
    order = [root]
    children = {v: [] for v in V}

    for u in order:
        for v in adj[u]:
            if v == parent[u]:
                continue

            if v in parent:
                raise InvalidGeometry("Cycle")

            parent[v] = u
            levels[v] = levels[u]+1
            children[u].append(v)
            order.append(v)

    if len(order) != len(V):
        raise InvalidGeometry("Disconnected support")

    signatures = {}
    profile = Counter()

    for u in reversed(order):
        signatures[u] = tuple(sorted(
            signatures[v] for v in children[u]
        ))
        profile[levels[u], len(children[u])] += 1

    return signatures[root], profile


def lift(p, k):
    return p[0], p[1]+1, k


def expected_support():
    return frozenset(
        [(0,0,k) for k in range(13)] +
        [
            lift(p,k)
            for k in range(8)
            for p in POINTS.values()
        ]
    )


def realize(word):
    vertices = [(0,0,k) for k in range(13)]

    edges = [
        edge((0,0,k),(0,0,k+1))
        for k in range(12)
    ]

    for k, bit in enumerate(word):
        points, local_edges, local_root = gadget(bit)

        vertices.extend(lift(p,k) for p in points)

        edges.extend(
            edge(lift(a,k),lift(b,k))
            for a,b in local_edges
        )

        edges.append(edge((0,0,k),lift(local_root,k)))

    return tuple(vertices), tuple(edges), (0,0,0)


def negative_cases():
    V,E,r = gadget("0")

    def replace(old, new):
        old = edge(*(POINTS[x] for x in old))
        return tuple(e for e in E if e != old) + (new,)

    return [
        (V+(r,), E, r),
        (V, replace(("r","a"), edge(r,(0,-1))), r),
        (V, replace(("r","a"), edge(r,POINTS["c"])), r),
        (V, replace(("d","q"), edge(r,POINTS["a"])), r),
        (V, replace(
            ("c","p"),
            edge(POINTS["b"],POINTS["d"])
        ), r),
        (V, E, (0,-1)),
    ]


def shape_from_signature(D, signature):
    return D.node(*(
        shape_from_signature(D, child)
        for child in signature
    ))


def run(core, m002, output):
    counts = Counter()
    records = []
    locals_record = []
    context = "initialization"

    def check(name, condition):
        if not condition:
            raise Failure(f"{name}: {context}")
        counts[name] += 1

    report = {
        "phase": "BCD",
        "expected": EXPECTED,
        "protocol_sha256": sha("PROTOCOL.md"),
        "dependency_manifest_sha256": sha("DEPENDENCIES.sha256"),
        "m002_d_evidence_sha256": sha(m002 / "D-evidence.json"),
        "harness_sha256": sha(__file__),
    }

    try:
        sys.path.insert(0, str(m002))
        import phase_d as D

        if Path(D.__file__).resolve() != (m002 / "phase_d.py").resolve():
            raise RuntimeError("Incorrect M002 harness import")

        D.load_runtime(core)

        prior = json.loads((m002 / "D-evidence.json").read_text())

        if (
            prior["verdict"] != "PASS"
            or prior["observed"] != prior["expected"]
        ):
            raise RuntimeError("M002 D qualification required")

        qualified = {r["word"]: r for r in prior["records"]}

        if set(qualified) != {format(i,"08b") for i in range(256)}:
            raise RuntimeError("Incomplete M002 catalogue")

        local_signatures = []
        local_profiles = []

        for bit in "01":
            context = f"local_gadget={bit}"
            V,E,r = gadget(bit)
            signature, profile = tree_data(V,E,r)

            check("local_valid", len(V) == 9 and len(E) == 8)

            marker = D.G0 if bit == "0" else D.G1
            native_sig, native_profile = D.native_data(marker)

            check(
                "local_m002",
                signature == native_sig and profile == native_profile,
            )

            local_signatures.append(signature)
            local_profiles.append(profile)

            locals_record.append({
                "bit": bit,
                "vertices": sorted(V),
                "edges": sorted(E),
                "root": r,
                "signature_sha256": fingerprint(signature),
            })

        check("local_distinct", local_signatures[0] != local_signatures[1])
        check("local_common_profile", local_profiles[0] == local_profiles[1])

        for i, fixture in enumerate(negative_cases(),1):
            context = f"negative_fixture={i}"

            try:
                tree_data(*fixture)
            except InvalidGeometry:
                check("negative_rejection", True)
            else:
                raise Failure(f"Accepted {context}")

        supports = set()
        edge_keys = set()
        signatures = set()
        str_keys = set()

        for i in range(256):
            word = format(i,"08b")
            context = f"word={word}"

            V,E,r = realize(word)
            signature, profile = tree_data(V,E,r)

            check(
                "realization",
                len(V) == 85 and len(E) == 84,
            )

            support = frozenset(V)

            check(
                "common_support",
                support == expected_support() and r == (0,0,0),
            )

            check(
                "m002_signature",
                fingerprint(signature) == qualified[word]["signature_sha256"],
            )

            native = shape_from_signature(D,signature)
            native_sig, native_profile = D.native_data(native)

            check(
                "native_reconstruction",
                native == D.encode(word)
                and native_sig == signature
                and D.validate(native) is not False,
            )

            check(
                "profile",
                profile == native_profile == D.PROFILE,
            )

            str_sig, str_profile, str_key = D.str_data(
                D.materialize(native)
            )

            check(
                "str_signature",
                str_sig == signature and str_profile == profile,
            )

            check(
                "str_fingerprint",
                fingerprint(str_key) == qualified[word]["str_sha256"],
            )

            edge_key = frozenset(E)

            check("edge_distinct", edge_key not in edge_keys)
            check("signature_distinct", signature not in signatures)
            check("str_distinct", str_key not in str_keys)

            supports.add(support)
            edge_keys.add(edge_key)
            signatures.add(signature)
            str_keys.add(str_key)

            records.append({
                "word": word,
                "support_sha256": fingerprint(tuple(sorted(V))),
                "edges_sha256": fingerprint(tuple(sorted(E))),
                "signature_sha256": fingerprint(signature),
                "str_sha256": fingerprint(str_key),
            })

        if dict(counts) != EXPECTED or len(supports) != 1:
            raise Failure("Incomplete geometric qualification")

        report.update(
            occupied_support_count=len(supports),
            distinct_edge_configurations=len(edge_keys),
            distinct_signatures=len(signatures),
            distinct_str_values=len(str_keys),
            support=sorted(expected_support()),
        )

        verdict = "PASS"

    except Failure as exc:
        verdict = "FAIL"
        report["first_failure"] = {
            "context": context,
            "message": str(exc),
        }

    except Exception as exc:
        verdict = "BLOCKED"
        report["first_error"] = {
            "context": context,
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(),
        }

    report.update(
        verdict=verdict,
        observed=dict(counts),
        local_records=locals_record,
        records=records,
    )

    with output.open("x", encoding="utf-8") as stream:
        json.dump(report,stream,indent=2,sort_keys=True)
        stream.write("\n")

    for key,value in sorted(counts.items()):
        print(f"{key.upper()}={value}")

    if verdict == "PASS":
        print(f"OCCUPIED_SUPPORT_COUNT={report['occupied_support_count']}")
        print(f"DISTINCT_EDGE_CONFIGURATIONS={report['distinct_edge_configurations']}")

    print(f"GEOMETRY_GATE={verdict}")

    if verdict != "PASS":
        print(report.get("first_failure",report.get("first_error")))
        raise RuntimeError(f"Geometry: {verdict}")


if __name__ == "__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
