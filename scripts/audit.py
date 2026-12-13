"""Verify the environment-backed proof audit and export the M7.4 declarations."""
from argparse import ArgumentParser
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = "3e43d65b70d10e38e088366adf0989ef35f06061"
E231_BASE = "088a5386f35fcebb0f87c2a5432738a74f7baf27"
E21_BASE = "94163ec5cfdbfa56c701b159a7d09b82674c51f0"
EXPECTED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
AUDIT = "PhysCompress/Audit.lean"
ROOT_MODULE = "PhysCompress.lean"


def command(*args):
    result = subprocess.run(args, cwd=ROOT, stdout=subprocess.PIPE, check=False)
    output = result.stdout.decode("utf-8").replace("\r\n", "\n")
    if result.returncode:
        raise SystemExit(f"{args[0]} exited with status {result.returncode}\n{output}")
    return output


def git(*args):
    return command("git", "-c", f"safe.directory={ROOT.as_posix()}", *args)


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def source_declarations(text):
    namespaces = []
    for line in text.splitlines():
        if match := re.fullmatch(r"namespace (\S+)", line):
            namespaces.append(match[1])
        elif namespaces and line == f"end {namespaces[-1]}":
            namespaces.pop()
        elif match := re.match(r"^(?:noncomputable )?(theorem|lemma|def|structure|abbrev) ([\w.]+)", line):
            require(namespaces, f"Missing namespace for {match[2]}")
            yield match[1], ".".join([*namespaces, match[2]])


def main():
    parser = ArgumentParser()
    parser.add_argument("build_log", type=Path)
    parser.add_argument("--export", action="store_true")
    parser.add_argument("--export-e21", action="store_true")
    parser.add_argument("--export-e231", action="store_true")
    args = parser.parse_args()
    paths = git("ls-files", "--cached", "--others", "--exclude-standard", "--", "*.lean").splitlines()
    sources = {path: (ROOT / path).read_text(encoding="utf-8") for path in paths}
    original = {path: git("show", f"{BASE}:{path}") for path in
                git("ls-tree", "-r", "--name-only", BASE).splitlines() if path.endswith(".lean")}
    for path, content in sources.items():
        if path == AUDIT:
            content = re.sub(r"(?m)^#print axioms [\w.]+$", "", content)
        forbidden = re.search(r"\b(sorry|admit|sorryAx|axiom|axioms|unsafe|extern|native_decide|ofReduceBool)\b", content)
        require(forbidden is None, f"Forbidden proof construct in {path}: {forbidden}")
    require(sources[ROOT_MODULE].split() == ["module", "public", "import", "PhysCompress.Audit"],
            "The root module must only import the audited library")
    modules = {path.removesuffix(".lean").replace("/", ".")
               for path in sources if path not in {ROOT_MODULE, AUDIT}}
    private_imports = set(re.findall(r"(?m)^import all ([\w.]+)$", sources[AUDIT]))
    require(private_imports == modules, "Audit must import every proof module with private access")
    baseline = {name for source in original.values() for kind, name in source_declarations(source)
                if kind in {"theorem", "lemma"}}
    require(len(baseline) == 198, "Unexpected M7.3 baseline theorem count")
    for path, text in original.items():
        if path != AUDIT:
            require(sources.get(path) == text, f"Baseline proof file changed: {path}")

    output = args.build_log.read_text(encoding="utf-8")
    require("Build completed successfully" in output and "error:" not in output and "warning:" not in output,
            "Expected a successful, warning-free Lake build")
    reported_modules = set(re.findall(r"PHYS-MODULE ([\w.]+)", output))
    require(reported_modules == modules, "The Lean audit did not load exactly the project proof modules")
    entries = re.findall(r"PHYS-THEOREM ([\w.]+) (\S+) \[([^\]]*)\]", output)
    require(entries, "No theorem reports from the Lean environment")
    require(len(entries) == len({name for _, name, _ in entries}), "Duplicate kernel reports")
    for owner, name, deps in entries:
        require(owner in modules | {"PhysCompress.Audit"}, f"Unexpected module for {name}: {owner}")
        require(set(deps.split(", ") if deps else []) <= EXPECTED_AXIOMS,
                f"Unexpected axiom for {name}: {deps}")
    audited = {name for _, name, _ in entries}
    require(baseline <= audited, "Missing baseline theorem from environment audit")
    e21_base = {path: git("show", f"{E21_BASE}:{path}") for path in
                git("ls-tree", "-r", "--name-only", E21_BASE).splitlines() if path.endswith(".lean")}
    old_names = {name for source in e21_base.values() for kind, name in source_declarations(source)
                 if kind in {"theorem", "lemma"}}
    require(len(old_names) == 271 and old_names <= audited, "Expected all 271 E2.0 baseline theorems")
    for path, content in e21_base.items():
        if path != AUDIT:
            require(sources.get(path) == content, f"E2.0 proof file changed: {path}")

    declarations = {name: kind for path, source in sources.items() if path not in original
                    for kind, name in source_declarations(source)}
    new_claims = {name for name, kind in declarations.items() if kind in {"theorem", "lemma"}}
    require(new_claims <= audited, f"Missing theorem reports: {sorted(new_claims - audited)}")
    previous = {path: git("show", f"{E231_BASE}:{path}") for path in
                git("ls-tree", "-r", "--name-only", E231_BASE).splitlines() if path.endswith(".lean")}
    prior = {name for source in previous.values() for kind, name in source_declarations(source)
             if kind in {"theorem", "lemma"}}
    require(len(prior) == 331 and prior <= audited, "Expected all 331 E2.2 baseline theorems")
    for path, content in previous.items():
        if path != AUDIT:
            require(sources.get(path) == content, f"E2.2 proof file changed: {path}")
    accepted = "d6aecdf65b0d43ed8f29daccf27e94c57915bc54"
    frozen = {path: git("show", f"{accepted}:{path}") for path in
              git("ls-tree", "-r", "--name-only", accepted).splitlines() if path.endswith(".lean")}
    for path, content in frozen.items():
        if path != AUDIT:
            require(sources.get(path) == content, f"E2.3.3 proof file changed: {path}")
    added = {name: kind for path, source in frozen.items() if path not in previous
             for kind, name in source_declarations(source)}
    claims231 = {n for n, k in added.items() if k in {"theorem", "lemma"}}
    direct = {line.split("PHYS-DIRECT ", 1)[1].split()[0]: line.split("PHYS-DIRECT ", 1)[1]
              for line in output.splitlines() if line.startswith("info:") and "PHYS-DIRECT " in line}
    require(claims231 <= audited & direct.keys(), "Missing E2.3.1 theorem or direct dependencies")
    latest = {name for path, source in sources.items() if path not in frozen
              for kind, name in source_declarations(source) if kind in {"theorem", "lemma"}}
    require(len(prior | claims231) == 391 and latest <= audited & direct.keys(),
            "Missing baseline or E2.3.4 declarations")
    accel = {name for name in latest if name.startswith("PhysCompress.Acceleration.")}
    signed = {name for name in latest if name.startswith("PhysCompress.Signed.")}
    require(len(latest - accel - signed) == 8 and len(accel) == 5 and len(signed) >= 20, "Missing refinement or acceleration proofs")
    print(f"{len(latest-accel-signed)} E2.3.4, {len(accel)} E3.2-A and {len(signed)} E3.2-B named theorems, {len(prior | claims231 | latest)} total.")
    print(f"{len(prior)} baseline and {len(claims231)} new E2.3.1 named theorems.")
    if args.export_e231:
        script = ROOT / ".lake" / "E231Statements.lean"
        prints = ["import PhysCompress", "set_option pp.all true", "set_option pp.proofs false"]
        for name in sorted(added):
            prints.append(f"#print {name}")
            if name in claims231:
                prints.append(f"#print axioms {name}")
        script.write_text("\n".join(prints) + "\n", encoding="utf-8", newline="\n")
        result = command("lake", "env", "lean", str(script))
        (ROOT / "docs/E2_3_1_THEOREM_STATEMENTS.txt").write_text(result, encoding="utf-8", newline="\n")
        lines = ["# E2.3.1 direct theorem dependencies", "",
                 "Kernel declarations referenced directly by each proof, including generated helpers.",
                 "The full transitive axiom check runs separately for every project theorem.", "", "```text"]
        lines.extend(direct[n] for n in sorted(claims231))
        (ROOT / "docs/E2_3_1_PROOF_DEPENDENCIES.md").write_text(
            "\n".join(lines + ["```", ""]), encoding="utf-8", newline="\n")
    if args.export_e21:
        current = {name: kind for path, source in sources.items() if path not in e21_base and path in previous
                   for kind, name in source_declarations(source)}
        script = ROOT / ".lake" / "E21Statements.lean"
        prints = ["import PhysCompress", "set_option pp.all true", "set_option pp.proofs false"]
        for name, kind in current.items():
            prints.append(f"#print {name}")
            if kind in {"theorem", "lemma"}:
                prints.append(f"#print axioms {name}")
        script.write_text("\n".join(prints) + "\n", encoding="utf-8", newline="\n")
        result = command("lake", "env", "lean", str(script))
        (ROOT / "docs/E2_1_THEOREM_STATEMENTS.txt").write_text(result, encoding="utf-8", newline="\n")
        deps = [line for line in output.splitlines() if line.startswith("info:") and "PHYS-DIRECT " in line
                and line.split("PHYS-DIRECT ", 1)[1].startswith("PhysCompress.")
                and line.split("PHYS-DIRECT ", 1)[1].split()[0] in current]
        claims = {name for name, kind in current.items() if kind in {"theorem", "lemma"}}
        require(claims <= {line.split("PHYS-DIRECT ", 1)[1].split()[0] for line in deps},
                "Missing direct proof dependency reports")
        (ROOT / "docs/E2_1_PROOF_DEPENDENCIES.txt").write_text(
            "\n".join(line.split("PHYS-DIRECT ", 1)[1] for line in deps) + "\n", encoding="utf-8", newline="\n")
        print(f"{len(old_names)} E2.0 baseline named theorems, {len(claims)} E2.1 named theorems.")
    if args.export:
        export = ROOT / ".lake" / "M74Statements.lean"
        commands = ["import PhysCompress", "set_option pp.all true", "set_option pp.proofs false"]
        historical = {name for source in e21_base.values() for _, name in source_declarations(source)}
        for name, kind in declarations.items():
            if name not in historical:
                continue
            commands.append(f"#print {name}")
            if kind in {"theorem", "lemma"}:
                commands.append(f"set_option pp.proofs true in\n#check @{name}")
        export.write_text("\n".join(commands) + "\n", encoding="utf-8", newline="\n")
        result = command("lake", "env", "lean", str(export))
        (ROOT / "docs/M7_4_THEOREM_STATEMENTS.txt").write_text(result, encoding="utf-8", newline="\n")
    print(f"{len(baseline)} baseline theorem statements, {len(new_claims)} new theorem statements, "
          f"{len(entries)} kernel reports including generated declarations.")


if __name__ == "__main__":
    main()
