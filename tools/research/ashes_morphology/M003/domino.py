from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import sys

R = frozenset(product(range(16), range(2)))
WORDS = tuple("".join(w) for w in product("01", repeat=8))

EXPECTED = {
    "source_catalogue": 256,
    "legal_coverage": 256,
    "common_support": 256,
    "distinct_tiling": 256,
    "roundtrip": 256,
    "transition_catalogue": 2048,
    "local_flip": 2048,
    "valid_destination": 2048,
    "support_preserved": 2048,
    "macro_correspondence": 2048,
}

def require(condition, context):
    if not condition:
        raise AssertionError(repr(context))

def fingerprint(value):
    return hashlib.sha256(repr(value).encode()).hexdigest()

def domino(a, b):
    return tuple(sorted((a, b)))

def block(k, bit):
    x = 2 * k
    if bit == "0":
        return frozenset(
            domino((x, y), (x + 1, y))
            for y in range(2)
        )
    require(bit == "1", ("invalid_bit", bit))
    return frozenset(
        domino((x + i, 0), (x + i, 1))
        for i in range(2)
    )

def encode(word):
    require(word in WORDS, ("invalid_word", word))
    return frozenset(
        d for k, bit in enumerate(word)
        for d in block(k, bit)
    )

def validate(tiles):
    require(len(tiles) == 16, ("tile_count", len(tiles)))
    coverage = Counter()

    for a, b in tiles:
        require(a in R and b in R, ("outside", a, b))
        require(
            abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1,
            ("non_unit_domino", a, b)
        )
        coverage.update((a, b))

    require(set(coverage) == R, "incomplete_support")
    require(all(v == 1 for v in coverage.values()), "overlap")
    return frozenset(coverage)

def decode(tiles):
    validate(tiles)
    orientations = {k: [] for k in range(8)}

    for a, b in tiles:
        k = a[0] // 2
        require(b[0] // 2 == k, ("cross_block", a, b))
        orientations[k].append("1" if a[0] == b[0] else "0")

    bits = []
    for k in range(8):
        values = orientations[k]
        require(
            len(values) == 2 and values[0] == values[1],
            ("invalid_block", k, values)
        )
        bits.append(values[0])

    return "".join(bits)

def flip(word, k):
    return word[:k] + str(1 - int(word[k])) + word[k + 1:]

def transition_index(path):
    data = json.loads(path.read_text())
    candidates = [data] if isinstance(data, list) else [
        v for v in data.values() if isinstance(v, list)
    ]

    fields = {"source", "position", "destination"}
    matches = [
        rows for rows in candidates
        if rows and all(
            isinstance(r, dict) and fields <= r.keys()
            for r in rows
        )
    ]

    require(len(matches) == 1, ("transition_schema", str(path)))
    rows = matches[0]
    index = {(r["source"], r["position"]): r for r in rows}
    require(len(index) == len(rows) == 2048, ("transition_count", str(path)))
    return index

def main():
    m002 = Path(sys.argv[1])
    output = Path(sys.argv[2])
    require(not output.exists(), ("output_exists", str(output)))

    old = transition_index(m002 / "E-evidence.json")
    geometric = transition_index(Path(__file__).parent / "E-evidence.json")

    expected_keys = {(w, k) for w in WORDS for k in range(8)}
    require(set(old) == expected_keys, "M002_transition_domain")
    require(set(geometric) == expected_keys, "M003_transition_domain")

    checks = Counter()
    catalogue = {}
    records = []
    transitions = []
    distinct = set()

    support_sha = fingerprint(tuple(sorted(R)))

    for word in WORDS:
        tiles = encode(word)
        checks["source_catalogue"] += 1

        support = validate(tiles)
        checks["legal_coverage"] += 1

        require(support == R, ("support", word))
        checks["common_support"] += 1

        require(tiles not in distinct, ("collision", word))
        distinct.add(tiles)
        checks["distinct_tiling"] += 1

        require(decode(tiles) == word, ("roundtrip", word))
        checks["roundtrip"] += 1

        catalogue[word] = tiles
        records.append({
            "word": word,
            "tiling_sha256": fingerprint(tuple(sorted(tiles))),
            "support_sha256": support_sha,
        })

    for word in WORDS:
        source = catalogue[word]

        for k in range(8):
            key = (word, k)
            destination = flip(word, k)
            checks["transition_catalogue"] += 1

            removed = block(k, word[k])
            inserted = block(k, destination[k])

            require(
                len(removed) == len(inserted) == 2
                and removed <= source
                and removed.isdisjoint(inserted),
                ("local_flip", key)
            )

            result = (source - removed) | inserted

            require(
                source - result == removed
                and result - source == inserted,
                ("exchange", key)
            )
            checks["local_flip"] += 1

            support = validate(result)
            require(
                result == catalogue[destination]
                and decode(result) == destination,
                ("destination", key)
            )
            checks["valid_destination"] += 1

            require(support == R, ("support_preservation", key))
            checks["support_preserved"] += 1

            require(
                old[key]["destination"] == destination
                and geometric[key]["destination"] == destination,
                ("macro_correspondence", key)
            )
            checks["macro_correspondence"] += 1

            transitions.append({
                "source": word,
                "position": k,
                "destination": destination,
                "removed": sorted(removed),
                "inserted": sorted(inserted),
                "result_tiling_sha256": fingerprint(tuple(sorted(result))),
            })

    require(dict(checks) == EXPECTED, ("check_counts", dict(checks)))

    evidence = {
        "protocol": "ASHES-M003-F",
        "verdict": "PASS",
        "checks": dict(checks),
        "support_cells": len(R),
        "distinct_supports": 1,
        "distinct_tilings": len(distinct),
        "dominoes_per_tiling": 16,
        "catalogue": records,
        "transitions": transitions,
        "scope": "Selected 2x16 rectangle tilings; not all rectangle tilings.",
        "theorem_transfer": False,
    }

    with output.open("x") as f:
        json.dump(evidence, f, indent=2, sort_keys=True)
        f.write("\n")

    for name, count in sorted(checks.items()):
        print(f"{name.upper()}={count}")

    print("DOMINO_CONTROL_GATE=PASS")

if __name__ == "__main__":
    main()
