"""Check local proof/audit coverage and export independently reviewable sources and types."""
from argparse import ArgumentParser
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = "feaeaf6bd468c40950644a48225b623587c30827"
EXPECTED_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}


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


def declarations(text):
    namespace = re.search(r"^namespace (\S+)", text, re.M)
    for kind, name in re.findall(r"^(theorem|lemma|def|structure) (\w+)", text, re.M):
        require(namespace is not None, f"Missing namespace for {name}")
        yield kind, f"{namespace[1]}.{name}"


def review_files(files):
    parts = []
    for path, content in sorted(files.items()):
        parts.append(f"===== {path} =====\n{content.rstrip()}\n")
    return "\n".join(parts)


def main():
    parser = ArgumentParser()
    parser.add_argument("build_log", type=Path)
    parser.add_argument("--export", action="store_true")
    args = parser.parse_args()
    paths = git("ls-files", "--cached", "--others", "--exclude-standard", "--", "*.lean").splitlines()
    sources = {path: (ROOT / path).read_text(encoding="utf-8") for path in paths}
    baseline_paths = git("ls-tree", "-r", "--name-only", BASE).splitlines()
    original = {path: git("show", f"{BASE}:{path}") for path in baseline_paths if path.endswith(".lean")}
    for path, content in sources.items():
        if path == "PhysCompress/Audit.lean":
            content = re.sub(r"(?m)^#print axioms [\w.]+$", "", content)
        forbidden = re.search(r"\b(sorry|admit|sorryAx|axiom|axioms|unsafe|extern|native_decide|ofReduceBool)\b", content)
        require(forbidden is None, f"Forbidden proof construct in {path}: {forbidden}")
    baseline_claims = {name for source in original.values() for kind, name in declarations(source)
                       if kind in {"theorem", "lemma"}}
    require(len(baseline_claims) == 21, "Baseline inventory did not match the expected 21 theorems")
    inventory = dict((name, kind) for source in sources.values() for kind, name in declarations(source))
    theorems = {name for name, kind in inventory.items() if kind in {"theorem", "lemma"}}
    require(baseline_claims <= theorems, "A baseline theorem is missing")
    directives = re.findall(r"^#print axioms ([\w.]+)$", sources["PhysCompress/Audit.lean"], re.M)
    require(set(directives) == theorems and len(directives) == len(theorems),
            "Lean axiom commands must cover every theorem exactly once")
    output = args.build_log.read_text(encoding="utf-8")
    require("Build completed successfully" in output and "error:" not in output and "warning:" not in output,
            "Expected a successful, warning-free Lake build")
    require(re.search(r"(Built|Replayed) PhysCompress\.NonVacuity\b", output),
            "The Lake target did not report the witness module")
    actual = re.findall(r"'([\w.]+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", output)
    require(len(actual) == len(theorems) and {name for name, _ in actual} == theorems,
            "Missing or repeated kernel axiom results")
    for name, dependencies in actual:
        require(set(dependencies.split(", ") if dependencies else []) <= EXPECTED_AXIOMS,
                f"Unexpected axiom for {name}: {dependencies}")
    if args.export:
        docs = ROOT / "docs"
        for label, files in (("ORIGINAL", original), ("UPDATED", sources)):
            (docs / f"LEAN_PROOFS_{label}.txt").write_text(review_files(files), encoding="utf-8", newline="\n")
        export = ROOT / ".lake" / "M71AStatements.lean"
        commands = ["import PhysCompress", "set_option pp.all true", "set_option pp.proofs false"]
        for name, kind in inventory.items():
            commands.append(f"#print {name}")
            if kind in {"theorem", "lemma"}:
                commands.append(f"#check @{name}")
        export.write_text("\n".join(commands) + "\n", encoding="utf-8", newline="\n")
        result = command("lake", "env", "lean", str(export))
        (docs / "THEOREM_STATEMENTS.txt").write_text(result, encoding="utf-8", newline="\n")
    print(f"{len(baseline_claims)} baseline, {len(theorems - baseline_claims)} new, "
          f"{len(actual)} kernel axiom reports.")


if __name__ == "__main__":
    main()
