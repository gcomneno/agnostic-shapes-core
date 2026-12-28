
import itertools
import json
import sys
import traceback
from collections import Counter
from pathlib import Path

import phase_d as D


EXPECTED = {
    "source_catalogue": 256,
    "remove": 2048,
    "add": 2048,
    "intermediate": 2048,
    "final_profile": 2048,
    "destination": 2048,
    "roundtrip": 2048,
    "source_unchanged": 2048,
    "reverse_involution": 2048,
    "commutation": 7168,
}


def at(shape, path):
    value = shape
    for i in path:
        value = value.children[i]
    return value


def gadget_path(shape, position):
    value = shape
    path = ()

    for level in range(position+1):
        if len(value.children) != 2:
            raise D.Failure("Invalid spine arity")

        tall = [
            i for i, child in enumerate(value.children)
            if D.depth(child) >= 4
        ]

        if len(tall) != 1:
            raise D.Failure("Ambiguous continuation")

        continuation = tall[0]

        if level == position:
            return path + (1-continuation,)

        path += (continuation,)
        value = value.children[continuation]

    raise D.Failure("Unreachable gadget")


def find_child(shape, target):
    for i, child in enumerate(shape.children):
        if child == target:
            return i

    raise D.Failure("Required child form unavailable")


def removal_selector(shape, position, bit):
    path = gadget_path(shape, position)
    marker = at(shape, path)

    expected = D.G0 if bit == "0" else D.G1

    if marker != expected:
        raise D.Failure("Incorrect source marker")

    branch_type = (
        D.node(D.U,D.U) if bit == "0"
        else D.node(D.U,D.Z)
    )

    branch_index = find_child(marker, branch_type)
    branch = marker.children[branch_index]
    unary_index = find_child(branch, D.U)

    return path + (branch_index, unary_index, 0)


def addition_selector(middle, position, bit):
    # Derive the marker and all path coordinates again.
    path = gadget_path(middle, position)
    marker = at(middle, path)

    branch_type = (
        D.node(D.Z,D.Z) if bit == "0"
        else D.node(D.U,D.Z)
    )

    branch_index = find_child(marker, branch_type)
    branch = marker.children[branch_index]
    leaf_index = find_child(branch, D.Z)

    return path + (branch_index, leaf_index)


def flipped(word, position):
    bit = "1" if word[position] == "0" else "0"
    return word[:position] + bit + word[position+1:]


def run(core, output):
    counts = Counter()
    catalogue = {}
    signatures = {}
    transitions = {}
    records = []
    common_reduct_matches = 0
    context = {"stage": "initialization"}

    def check(name, condition):
        if not condition:
            raise D.Failure(f"{name}: {context}")
        counts[name] += 1

    report = {
        "phase": "E",
        "expected": EXPECTED,
        "protocol_sha256": D.sha("PROTOCOL.md"),
        "source_manifest_sha256": D.sha("SOURCE_BASELINE.sha256"),
        "d_evidence_sha256": D.sha("D-evidence.json"),
        "d_harness_sha256": D.sha(D.__file__),
        "harness_sha256": D.sha(__file__),
    }

    try:
        prior = json.loads(Path("D-evidence.json").read_text())

        if (
            prior["verdict"] != "PASS"
            or prior["observed"] != prior["expected"]
        ):
            raise RuntimeError("Phase D acceptance required")

        qualified = {
            r["word"]: r["signature_sha256"]
            for r in prior["records"]
        }

        if len(qualified) != 256:
            raise RuntimeError("Incomplete D catalogue")

        D.load_runtime(core)

        from shapes import add, remove

        common = D.node(
            D.node(D.U,D.Z),
            D.node(D.Z,D.Z),
        )

        for i in range(256):
            word = format(i, "08b")
            context = {"stage": "catalogue", "word": word}
            shape = D.encode(word)
            signature, profile = D.native_data(shape)

            check(
                "source_catalogue",
                D.fingerprint(signature) == qualified[word]
                and profile == D.PROFILE,
            )

            catalogue[word] = shape
            signatures[word] = signature

        for word, shape in catalogue.items():
            for position in range(8):
                dest = flipped(word, position)
                context = {
                    "source": word,
                    "position": position,
                    "expected_destination": dest,
                }

                remove_path = removal_selector(
                    shape, position, word[position]
                )
                context["remove_path"] = remove_path

                if not remove_path or at(shape, remove_path).children:
                    raise D.Failure("Illegal REMOVE selector")

                middle = remove(shape, remove_path)

                check("remove", D.validate(middle) is not False)

                middle_sig, middle_profile = D.native_data(middle)

                check(
                    "intermediate",
                    D.size(middle) == 84
                    and middle_profile != D.PROFILE,
                )

                if at(middle, gadget_path(middle, position)) == common:
                    common_reduct_matches += 1

                add_path = addition_selector(
                    middle, position, word[position]
                )
                context["add_path"] = add_path

                if at(middle, add_path) != D.Z:
                    raise D.Failure("Incorrect ADD selector")

                result = add(middle, add_path)

                check("add", D.validate(result) is not False)

                result_sig, result_profile = D.native_data(result)

                check(
                    "final_profile",
                    D.size(result) == 85
                    and result_profile == D.PROFILE,
                )

                check(
                    "destination",
                    result == catalogue[dest]
                    and result_sig == signatures[dest],
                )

                check("roundtrip", D.decode(result) == dest)

                source_sig, source_profile = D.native_data(shape)

                check(
                    "source_unchanged",
                    source_sig == signatures[word]
                    and source_profile == D.PROFILE,
                )

                transitions[word,position] = dest

                records.append({
                    **context,
                    "destination": dest,
                    "intermediate_sha256": D.fingerprint(middle_sig),
                    "result_sha256": D.fingerprint(result_sig),
                })

        for (word, position), dest in transitions.items():
            context = {"stage": "involution", "word": word,
                       "position": position}

            check(
                "reverse_involution",
                transitions[dest,position] == word,
            )

        for word in catalogue:
            for i,j in itertools.combinations(range(8), 2):
                context = {
                    "stage": "commutation",
                    "word": word,
                    "operators": (i,j),
                }

                check(
                    "commutation",
                    transitions[transitions[word,i],j]
                    == transitions[transitions[word,j],i],
                )

        if dict(counts) != EXPECTED:
            raise D.Failure("Incomplete coverage")

        verdict = "PASS"

    except D.Failure as exc:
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
        common_reduct_matches=common_reduct_matches,
        records=records,
    )

    with output.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")

    for key, value in sorted(counts.items()):
        print(f"{key.upper()}={value}")

    print(f"COMMON_REDUCT_MATCHES={common_reduct_matches}")
    print(f"PHASE_E_GATE={verdict}")

    if verdict != "PASS":
        print(report.get("first_failure", report.get("first_error")))
        raise RuntimeError(f"Phase E: {verdict}")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
