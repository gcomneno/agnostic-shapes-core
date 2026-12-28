
import hashlib
import itertools
import json
import sys
import traceback
from collections import Counter
from pathlib import Path


class Failure(Exception):
    pass


class OutOfImage(Exception):
    pass


EXPECTED = {
    "construction": 256,
    "roundtrip": 256,
    "pairwise_distinct": 32640,
    "incidence_oracle": 256,
    "profile": 256,
    "aggregate": 256,
    "str_signature": 256,
    "str_profile": 256,
    "str_distinct": 256,
    "negative_rejection": 10,
}

ROWS = [
    (0,0,1), (0,0,2), (0,0,4), (2,2,4),
    (4,2,4), (4,2,4), (4,2,4), (4,2,4),
    (4,3,3), (4,3,2), (4,3,0), (2,1,0),
    (1,0,0),
]

PROFILE = Counter({
    (level, degree): count
    for level, row in enumerate(ROWS)
    for degree, count in enumerate(row)
    if count
})

METRICS = (85, 12, 33, 10, 2)

EDGES = {
    "0": [(0,1),(0,2),(1,3),(1,4),
          (2,5),(2,6),(3,7),(4,8)],
    "1": [(0,1),(0,2),(1,3),(1,4),
          (2,5),(2,6),(3,7),(5,8)],
}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_runtime(core):
    global Shape, size, leaf_count, validate
    global iter_occurrences, materialize, Z, U, G0, G1, B

    from shapes import (
        Shape, size, leaf_count, validate, iter_occurrences
    )
    from tensor_view import materialize

    for name in (
        "shapes", "shapes.core",
        "tensor_view", "tensor_view.core",
    ):
        module = sys.modules[name]
        parts = name.split(".")
        relative = (
            Path(parts[0]) / "__init__.py"
            if len(parts) == 1
            else Path(parts[0]) / "core.py"
        )
        expected = (core / "src" / relative).resolve()

        if Path(module.__file__).resolve() != expected:
            raise RuntimeError(f"Unexpected runtime origin: {name}")

    Z = node()
    U = node(Z)
    G0 = node(node(U,U), node(Z,Z))
    G1 = node(node(U,Z), node(U,Z))
    B = chain(5)


def node(*children):
    return Shape(children=tuple(children))


def chain(n):
    value = node()
    for _ in range(n-1):
        value = node(value)
    return value


def encode(word, terminal=None):
    value = B if terminal is None else terminal
    for bit in reversed(word):
        value = node(G0 if bit == "0" else G1, value)
    return value


def depth(shape):
    return max(len(path) for path, _ in iter_occurrences(shape))


def decode(shape):
    value = shape
    bits = []

    for _ in range(8):
        if len(value.children) != 2:
            raise OutOfImage("arity")

        gadgets = [
            (i, "0" if child == G0 else "1")
            for i, child in enumerate(value.children)
            if child == G0 or child == G1
        ]

        if len(gadgets) != 1:
            raise OutOfImage("gadget")

        i, bit = gadgets[0]
        continuation = value.children[1-i]

        if depth(continuation) < 4:
            raise OutOfImage("continuation")

        bits.append(bit)
        value = continuation

    if value != B:
        raise OutOfImage("terminal")

    return "".join(bits)


def incidence_data(adj, root):
    seen = set()
    profile = Counter()

    def walk(v, level):
        if v in seen or v not in adj:
            raise Failure(f"Illegal incidence at {v!r}")
        seen.add(v)
        children = adj[v]
        profile[level, len(children)] += 1
        return tuple(sorted(walk(c, level+1) for c in children))

    signature = walk(root, 0)

    if seen != set(adj):
        raise Failure("Unreachable occurrences")

    return signature, profile


def reference_data(word):
    adj = {i: [] for i in range(13)}

    for i in range(12):
        adj[i].append(i+1)

    for i, bit in enumerate(word):
        offset = 13 + 9*i

        for j in range(9):
            adj[offset+j] = []

        adj[i].append(offset)

        for parent, child in EDGES[bit]:
            adj[offset+parent].append(offset+child)

    return incidence_data(adj, 0)


def native_data(shape):
    entries = list(iter_occurrences(shape))
    adj = {path: [] for path, _ in entries}

    if len(adj) != len(entries) or () not in adj:
        raise Failure("Invalid occurrence traversal")

    for path, _ in entries:
        if path:
            if path[:-1] not in adj:
                raise Failure("Missing parent occurrence")
            adj[path[:-1]].append(path)

    for path, value in entries:
        if len(adj[path]) != len(value.children):
            raise Failure("Occurrence multiplicity mismatch")

    return incidence_data(adj, ())


def metrics(profile):
    levels = Counter()

    for (level, degree), count in profile.items():
        levels[level] += count

    return (
        sum(profile.values()),
        max(levels),
        sum(count for (_, d), count in profile.items() if d == 0),
        max(levels.values()),
        max(d for (_, d) in profile),
    )


def str_data(value):
    root, matrix = value.root, value.multiplicities
    n = len(matrix)

    if (
        type(root) is not int
        or not 0 <= root < n
        or any(len(row) != n for row in matrix)
        or any(type(x) is not int or x < 0
               for row in matrix for x in row)
    ):
        raise Failure("Invalid STR structure")

    memo, active = {}, set()

    def signature(i):
        if i in active:
            raise Failure("STR cycle")

        if i not in memo:
            active.add(i)
            children = [
                signature(j)
                for j, count in enumerate(matrix[i])
                for _ in range(count)
            ]
            memo[i] = tuple(sorted(children))
            active.remove(i)

        return memo[i]

    sig = signature(root)

    if len(memo) != n:
        raise Failure("Unreachable STR types")

    profile = Counter()
    population = Counter({root: 1})

    for level in range(13):
        following = Counter()

        for i, mass in population.items():
            row = matrix[i]
            profile[level, sum(row)] += mass

            for j, count in enumerate(row):
                if count:
                    following[j] += mass * count

        population = following

    if population:
        raise Failure("STR depth exceeds oracle")

    key = root, tuple(tuple(row) for row in matrix)
    return sig, profile, key


def negative_fixtures():
    zero = "0"*8
    encoded = encode(zero)
    H = node(node(U,U), node(Z))

    return [
        Z,
        B,
        chain(85),
        encode("0"*7),
        encode("0"*9),
        node(G0,G1),
        node(B,B),
        node(*encoded.children, Z),
        node(H, encode("0"*7)),
        encode(zero, chain(6)),
    ]


def fingerprint(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()


def run(core, output):
    counts = Counter()
    records = []
    catalogue = {}
    str_keys = {}
    context = "initialization"

    def check(name, condition):
        if not condition:
            raise Failure(f"{name}: {context}")
        counts[name] += 1

    report = {
        "phase": "D",
        "protocol_sha256": sha(Path(__file__).parent / "PROTOCOL.md"),
        "source_manifest_sha256": sha(
            Path(__file__).parent / "SOURCE_BASELINE.sha256"
        ),
        "harness_sha256": sha(__file__),
        "expected": EXPECTED,
    }

    try:
        load_runtime(core)

        for i in range(256):
            word = format(i, "08b")
            context = f"word={word}"

            shape = encode(word)
            check("construction", validate(shape) is not False)
            check("roundtrip", decode(shape) == word)

            native_sig, native_profile = native_data(shape)
            reference_sig, reference_profile = reference_data(word)

            check("incidence_oracle", native_sig == reference_sig)
            check(
                "profile",
                native_profile == reference_profile == PROFILE,
            )
            check(
                "aggregate",
                metrics(native_profile) == METRICS
                and size(shape) == 85
                and leaf_count(shape) == 33,
            )

            sig, profile, key = str_data(materialize(shape))

            check("str_signature", sig == native_sig)
            check("str_profile", profile == PROFILE)
            check("str_distinct", key not in str_keys)

            str_keys[key] = word
            catalogue[word] = shape

            records.append({
                "word": word,
                "signature_sha256": fingerprint(native_sig),
                "str_sha256": fingerprint(key),
            })

        for (wa, a), (wb, b) in itertools.combinations(
            catalogue.items(), 2
        ):
            context = f"words={wa},{wb}"
            check("pairwise_distinct", a != b)

        for i, shape in enumerate(negative_fixtures(), 1):
            context = f"negative_fixture={i}"
            try:
                decode(shape)
            except OutOfImage:
                check("negative_rejection", True)
            else:
                raise Failure(f"Accepted {context}")

        if dict(counts) != EXPECTED:
            raise Failure("Incomplete coverage")

        verdict = "PASS"

    except Failure as exc:
        verdict = "FAIL"
        report["first_failure"] = str(exc)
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
        records=records,
    )

    with output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")

    for key, value in sorted(counts.items()):
        print(f"{key.upper()}={value}")

    print(f"PHASE_D_GATE={verdict}")

    if verdict != "PASS":
        print(report.get("first_failure", report.get("first_error")))
        raise RuntimeError(f"Phase D: {verdict}")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
