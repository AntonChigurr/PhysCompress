"""Verify the environment-backed proof audit and export the M7.3 declarations."""
from argparse import ArgumentParser
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = "1338a517343a0d6eabd7efd2d450d6ebb36728f9"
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
    namespace = re.search(r"^namespace (\S+)", text, re.M)
    for kind, name in re.findall(r"^(theorem|lemma|def|structure|abbrev) ([\w.]+)", text, re.M):
        require(namespace is not None, f"Missing namespace for {name}")
        yield kind, f"{namespace[1]}.{name}"


def main():
    parser = ArgumentParser()
    parser.add_argument("build_log", type=Path)
    parser.add_argument("--export", action="store_true")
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
    require(len(baseline) == 117, "Unexpected M7.2 baseline theorem count")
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

    declarations = {name: kind for path, source in sources.items() if path not in original
                    for kind, name in source_declarations(source)}
    new_claims = {name for name, kind in declarations.items() if kind in {"theorem", "lemma"}}
    require(new_claims <= audited, f"Missing theorem reports: {sorted(new_claims - audited)}")
    if args.export:
        export = ROOT / ".lake" / "M73Statements.lean"
        commands = ["import PhysCompress", "set_option pp.all true", "set_option pp.proofs false"]
        for name, kind in declarations.items():
            commands.append(f"#print {name}")
            if kind in {"theorem", "lemma"}:
                commands.append(f"set_option pp.proofs true in\n#check @{name}")
        export.write_text("\n".join(commands) + "\n", encoding="utf-8", newline="\n")
        result = command("lake", "env", "lean", str(export))
        (ROOT / "docs/M7_3_THEOREM_STATEMENTS.txt").write_text(result, encoding="utf-8", newline="\n")
    print(f"{len(baseline)} baseline theorem statements, {len(new_claims)} new theorem statements, "
          f"{len(entries)} kernel reports including generated declarations.")


if __name__ == "__main__":
    main()
