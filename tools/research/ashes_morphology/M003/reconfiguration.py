
import json
import sys
import traceback
from collections import Counter
from pathlib import Path

import geometry as G


EXPECTED = {
    "source_catalogue": 256,
    "edge_exchange": 2048,
    "unit_tree": 2048,
    "support_preserved": 2048,
    "destination": 2048,
    "profile": 2048,
    "source_unchanged": 2048,
    "intermediate": 2048,
    "m002_reduct": 2048,
    "reinsert": 2048,
    "reverse_intermediate": 1024,
}


def switch_edges(k):
    q = (1,3,k)
    return (
        q,
        G.edge((1,2,k),q),
        G.edge((0,3,k),q),
    )


def decode_edges(edges):
    word = []

    for k in range(8):
        _, zero, one = switch_edges(k)

        if (zero in edges) == (one in edges):
            raise G.Failure("Invalid geometric bit connection")

        word.append("0" if zero in edges else "1")

    return "".join(word)


def flipped(word, k):
    return word[:k] + (
        "1" if word[k] == "0" else "0"
    ) + word[k+1:]


def edge_fingerprint(edges):
    return G.fingerprint(tuple(sorted(edges)))


def run(m002, output):
    counts = Counter()
    catalogue = {}
    records = []
    transitions = {}
    context = "initialization"

    def check(name, condition):
        if not condition:
            raise G.Failure(f"{name}: {context}")
        counts[name] += 1

    report = {
        "phase": "E",
        "expected": EXPECTED,
        "protocol_sha256": G.sha("PROTOCOL.md"),
        "geometry_evidence_sha256": G.sha("BCD-evidence.json"),
        "m002_e_evidence_sha256": G.sha(m002 / "E-evidence.json"),
        "geometry_harness_sha256": G.sha(G.__file__),
        "harness_sha256": G.sha(__file__),
    }

    try:
        prior = json.loads(Path("BCD-evidence.json").read_text())
        previous = json.loads((m002 / "E-evidence.json").read_text())

        for data in (prior, previous):
            if (
                data["verdict"] != "PASS"
                or data["observed"] != data["expected"]
            ):
                raise RuntimeError("Qualified baseline required")

        qualified = {r["word"]: r for r in prior["records"]}

        reducts = {
            (r["source"],r["position"]): r
            for r in previous["records"]
        }

        words = [format(i,"08b") for i in range(256)]

        if set(qualified) != set(words):
            raise RuntimeError("Incomplete geometry catalogue")

        if set(reducts) != {
            (w,k) for w in words for k in range(8)
        }:
            raise RuntimeError("Incomplete M002 transition catalogue")

        for word in words:
            context = f"catalogue={word}"

            V,E,r = G.realize(word)
            V,E = frozenset(V),frozenset(E)

            signature, profile = G.tree_data(V,E,r)
            ref = qualified[word]

            check(
                "source_catalogue",
                G.fingerprint(signature) == ref["signature_sha256"]
                and edge_fingerprint(E) == ref["edges_sha256"]
                and G.fingerprint(tuple(sorted(V))) == ref["support_sha256"]
                and decode_edges(E) == word,
            )

            catalogue[word] = (V,E,r,signature,profile)

        for word in words:
            V,E,r,signature,profile = catalogue[word]

            for k in range(8):
                dest = flipped(word,k)

                context = {
                    "source": word,
                    "position": k,
                    "destination": dest,
                }

                q, zero, one = switch_edges(k)

                old,new = (
                    (zero,one) if word[k] == "0"
                    else (one,zero)
                )

                incident = {e for e in E if q in e}

                if incident != {old} or new in E:
                    raise G.Failure("Invalid switched leaf")

                changed = (E-{old}) | {new}

                check(
                    "edge_exchange",
                    E-changed == {old}
                    and changed-E == {new},
                )

                final_sig,final_profile = G.tree_data(V,changed,r)

                check(
                    "unit_tree",
                    len(V) == 85 and len(changed) == 84,
                )

                V2,E2,r2,sig2,profile2 = catalogue[dest]

                check(
                    "support_preserved",
                    V == V2 == G.expected_support() and r == r2,
                )

                check(
                    "destination",
                    changed == E2
                    and final_sig == sig2
                    and decode_edges(changed) == dest,
                )

                check("profile", final_profile == profile == profile2)

                middle_v = V-{q}
                middle_e = E-{old}

                middle_sig,middle_profile = G.tree_data(
                    middle_v,middle_e,r
                )

                check(
                    "intermediate",
                    len(middle_v) == 84
                    and len(middle_e) == 83
                    and middle_profile != profile,
                )

                middle_hash = G.fingerprint(middle_sig)
                historical = reducts[word,k]

                check(
                    "m002_reduct",
                    middle_hash == historical["intermediate_sha256"]
                    and historical["destination"] == dest
                    and G.fingerprint(final_sig)
                        == historical["result_sha256"],
                )

                check(
                    "reinsert",
                    middle_v | {q} == V
                    and middle_e | {new} == changed,
                )

                check(
                    "source_unchanged",
                    edge_fingerprint(E)
                        == qualified[word]["edges_sha256"]
                    and G.fingerprint(signature)
                        == qualified[word]["signature_sha256"],
                )

                record = {
                    **context,
                    "removed_edge": old,
                    "inserted_edge": new,
                    "reinserted_vertex": q,
                    "intermediate_sha256": middle_hash,
                    "result_signature_sha256": G.fingerprint(final_sig),
                    "result_edges_sha256": edge_fingerprint(changed),
                }

                transitions[word,k] = record
                records.append(record)

        for (word,k),record in transitions.items():
            dest = record["destination"]

            if word < dest:
                context = {
                    "source": word,
                    "position": k,
                    "reverse": dest,
                }

                reverse = transitions[dest,k]

                check(
                    "reverse_intermediate",
                    record["intermediate_sha256"]
                        == reverse["intermediate_sha256"]
                    and record["removed_edge"] == reverse["inserted_edge"]
                    and record["inserted_edge"] == reverse["removed_edge"],
                )

        if dict(counts) != EXPECTED:
            raise G.Failure("Incomplete transition coverage")

        verdict = "PASS"

    except G.Failure as exc:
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
        records=records,
    )

    with output.open("x", encoding="utf-8") as stream:
        json.dump(report,stream,indent=2,sort_keys=True)
        stream.write("\n")

    for key,value in sorted(counts.items()):
        print(f"{key.upper()}={value}")

    print(f"GEOMETRIC_RECONFIGURATION_GATE={verdict}")

    if verdict != "PASS":
        print(report.get("first_failure",report.get("first_error")))
        raise RuntimeError(f"Reconfiguration: {verdict}")


if __name__ == "__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
