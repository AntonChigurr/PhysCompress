"""Freeze and generate the independent E2.2 validation corpora."""
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

BASE = "ae23503e5c89b3d1d37b869a7f63d02c59a14a2e"
THREADS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS")
for variable in THREADS:
    os.environ[variable] = "1"

from generate import KINDS, generate
from physcompress.codec import raw_encode, zstd_wrap


def sha(data):
    return hashlib.sha256(data).hexdigest()


def git(*args):
    return subprocess.check_output(["git", "-c", f"safe.directory={Path.cwd().as_posix()}", *args])


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def freeze(out):
    names = git("ls-tree", "-r", "--name-only", BASE).decode().splitlines()
    inputs = [name for name in names if name.startswith(("python/physcompress/", "configs/"))
              or name.endswith(".lean") or name in {
                  "benchmarks/e1/generate.py", "benchmarks/e1/e2_run.py", "benchmarks/e1/e21_run.py",
                  "docs/E2_VALIDATION_PROTOCOL.md", "requirements-e1.txt", "results/e1/profiles.json",
                  "lean-toolchain", "lakefile.toml", "lake-manifest.json"}]
    diff = git("diff", "--name-only", BASE, "--", *inputs).decode()
    if diff or not set(inputs) <= set(git("ls-files").decode().splitlines()):
        raise RuntimeError(f"Frozen files differ from {BASE}: {diff}")
    pins = {}
    for line in Path("requirements-e1.txt").read_text().splitlines():
        pin, _, marker = line.partition(";")
        if marker and sys.platform != "win32":
            continue
        name, expected = pin.strip().split("==")
        installed = metadata.version(name)
        if installed != expected:
            raise RuntimeError(f"{name} {installed} differs from pin {expected}")
        pins[name] = installed
    host = {}
    if os.name == "nt":
        host = json.loads(subprocess.check_output([
            "powershell", "-NoProfile", "-Command",
            "Get-CimInstance Win32_ComputerSystem | Select-Object "
            "Name,NumberOfLogicalProcessors,TotalPhysicalMemory | ConvertTo-Json -Compress"
        ]).decode())
    write_json(out / "freeze.json", {
        "accepted_commit": BASE, "local_commit": git("rev-parse", "HEAD").decode().strip(),
        "sha256": {name: sha(Path(name).read_bytes()) for name in inputs},
        "python": sys.version, "dependencies": pins, "platform": platform.platform(),
        "processor": platform.processor(), "logical_cpus": os.cpu_count(), "host": host,
        "blas_environment": {key: os.environ[key] for key in THREADS}
    })


def corpus(name, config, manifests):
    seeds = [3701] if name == "heldout" else list(range(67021, 67025))
    multiplicities = config["multiplicities"] if name == "heldout" else [4, 8, 16, 32, 64, 128]
    examples, identities = [], []
    for seed in seeds:
        # Use the authorized seed through the archived generator's existing split argument.
        group = generate(dict(config, seeds={"validation": seed}, multiplicities=multiplicities), "validation")
        for ordinal, example in enumerate(group):
            n, kind = len(example.event), example.category
            if (n, kind) != (multiplicities[ordinal // len(KINDS)], KINDS[ordinal % len(KINDS)]):
                raise RuntimeError("Unexpected generator ordering")
            identities.append(dict(seed=seed, group_ordinal=ordinal, event=len(examples), n=n, category=kind))
            examples.append(example)
    original = tuple(example.event for example in examples)
    counts = len(original), sum(map(len, original))
    if counts != ((42, 882) if name == "heldout" else (168, 7056)):
        raise RuntimeError(f"Unexpected corpus counts: {counts}")
    raw, _ = raw_encode(original)
    wrapped = zstd_wrap(raw)
    write_json(manifests / f"{name}.json", dict(
        seeds=seeds, multiplicities=multiplicities, categories=KINDS, config=config,
        events=counts[0], particles=counts[1], identities=identities,
        canonical_format="PhysCompress PCRW binary64 complete raw file",
        raw_bytes=len(raw), raw_zstd_bytes=len(wrapped), sha256=sha(raw), wrapped_sha256=sha(wrapped)))
    return examples, identities, raw, wrapped
