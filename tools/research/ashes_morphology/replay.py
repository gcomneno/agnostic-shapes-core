"""Portable replay of the frozen ASHES M002/M003 experiments."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


BUNDLE = Path(__file__).resolve().parent
CORE = BUNDLE.parents[2]


def require(condition, context):
    if not condition:
        raise RuntimeError(str(context))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(manifest, base, expected_count):
    seen = set()

    for line in manifest.read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        relative = Path(name.strip())

        require(
            not relative.is_absolute() and ".." not in relative.parts,
            ("unsafe_manifest_path", name)
        )
        require(relative not in seen, ("duplicate_manifest_entry", name))

        seen.add(relative)
        path = base / relative

        require(
            path.resolve().is_relative_to(base.resolve()),
            ("outside_manifest_root", name)
        )
        require(sha(path) == digest, ("integrity", name))

    require(len(seen) == expected_count, ("manifest_count", manifest.name))
    return seen


def compare(original, reproduced, rebased):
    reference = json.loads(original.read_text())
    actual = json.loads(reproduced.read_text())

    require(reference["verdict"] == actual["verdict"] == "PASS", original.name)
    require(set(reference) == set(actual), ("schema", original.name))

    # Only the listed provenance fields may change.
    # Their new values must match actual replay artifacts.
    for field, (new_path, old_path) in rebased.items():
        require(actual[field] == sha(new_path), ("replay_provenance", field))

        if old_path is not None:
            require(
                reference[field] == sha(old_path),
                ("historical_provenance", field)
            )

        actual[field] = reference[field]

    for field in reference:
        if actual[field] != reference[field]:
            if isinstance(reference[field], list) and isinstance(actual[field], list):
                for i, (old, new) in enumerate(zip(reference[field], actual[field])):
                    if old != new:
                        raise RuntimeError(
                            f"{original.name}: {field}[{i}] differs"
                        )
            raise RuntimeError(f"{original.name}: {field} differs")

    print(f"EXACT_SCIENTIFIC_MATCH={original.parent.name}/{original.name}")
    print(f"REBASED_PROVENANCE_FIELDS={','.join(sorted(rebased)) or 'NONE'}")


def execute(directory, script, args):
    env = os.environ.copy()
    env["PYTHONPATH"] = str(CORE / "src")
    env["PYTHONNOUSERSITE"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"

    subprocess.run(
        [sys.executable, "-B", str(directory / script), *map(str, args)],
        cwd=directory,
        env=env,
        timeout=180,
        check=True,
    )


def main():
    admitted = verify_manifest(
        BUNDLE / "ORIGINAL_ARTIFACTS.sha256", BUNDLE, 14
    )
    verify_manifest(BUNDLE / "CORE_SOURCES.sha256", CORE, 5)

    workspace = Path(tempfile.mkdtemp(prefix="ashes-morphology-replay-"))
    m002 = workspace / "M002"
    m003 = workspace / "M003"
    m002.mkdir()
    m003.mkdir()

    try:
        # Never seed a replay with historical output catalogues.
        for relative in admitted:
            if relative.suffix in {".py", ".md"}:
                shutil.copyfile(BUNDLE / relative, workspace / relative)

        source_manifest = m002 / "SOURCE_BASELINE.sha256"
        shutil.copyfile(BUNDLE / "CORE_SOURCES.sha256", source_manifest)

        d = m002 / "D-evidence.json"
        e = m002 / "E-evidence.json"
        bcd = m003 / "BCD-evidence.json"
        geo_e = m003 / "E-evidence.json"
        f = m003 / "F-evidence.json"

        old_d = BUNDLE / "M002/D-evidence.json"
        old_e = BUNDLE / "M002/E-evidence.json"
        old_bcd = BUNDLE / "M003/BCD-evidence.json"
        old_geo_e = BUNDLE / "M003/E-evidence.json"

        execute(m002, "phase_d.py", [CORE, d])
        compare(old_d, d, {
            "source_manifest_sha256": (source_manifest, None),
        })

        execute(m002, "phase_e.py", [CORE, e])
        compare(old_e, e, {
            "source_manifest_sha256": (source_manifest, None),
            "d_evidence_sha256": (d, old_d),
        })

        dependencies = m003 / "DEPENDENCIES.sha256"

        with dependencies.open("x") as output:
            for name in (
                "PROTOCOL.md", "SOURCE_BASELINE.sha256",
                "phase_d.py", "phase_e.py",
                "D-evidence.json", "E-evidence.json",
            ):
                output.write(f"{sha(m002 / name)}  ../M002/{name}\n")

        execute(m003, "geometry.py", [CORE, m002, bcd])
        compare(old_bcd, bcd, {
            "dependency_manifest_sha256": (dependencies, None),
            "m002_d_evidence_sha256": (d, old_d),
        })

        execute(m003, "reconfiguration.py", [m002, geo_e])
        compare(old_geo_e, geo_e, {
            "geometry_evidence_sha256": (bcd, old_bcd),
            "m002_e_evidence_sha256": (e, old_e),
        })

        execute(m003, "domino.py", [m002, f])
        compare(BUNDLE / "M003/F-evidence.json", f, {})

        verify_manifest(
            BUNDLE / "ORIGINAL_ARTIFACTS.sha256", BUNDLE, 14
        )
        verify_manifest(BUNDLE / "CORE_SOURCES.sha256", CORE, 5)

    except BaseException:
        print(f"FAILED_REPLAY_WORKSPACE_RETAINED={workspace}")
        raise

    shutil.rmtree(workspace)

    print("REPRODUCED_PHASES=5")
    print("ORIGINAL_ARTIFACTS_PRESERVED=14")
    print("PORTABLE_REPLAY_GATE=PASS")


if __name__ == "__main__":
    main()
