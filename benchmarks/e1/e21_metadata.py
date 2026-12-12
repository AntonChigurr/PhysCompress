"""Matched fixed-record ablation using actual literal-scale files."""
import argparse
from collections import defaultdict
from pathlib import Path

from e21_run import csv_write
from physcompress.codec import EVENT, F64, HEADER, Reader, seal, zstd_wrap
from physcompress.codec_e2 import COUNT, ESC, RAW, TREE, _bytes, _widths_decode, decode_file


def compact_literal(body):
    reader = Reader(body)
    _, version, _, count, _, *_ = reader.fields(HEADER)
    if version != 3:
        raise ValueError("expected v3")
    result = bytearray(body[:HEADER.size])
    changed = defaultdict(int)
    for _ in range(count):
        start = reader.pos
        kind, particles = reader.fields(EVENT)
        if kind == RAW:
            reader.take(particles * F64.size)
            result.extend(body[start:reader.pos])
            continue
        flags_at = reader.pos
        flags, = reader.take(1)
        if flags & ~3:
            raise ValueError("expected literal scales")
        groups = particles
        if flags & 2:
            groups, = reader.fields(COUNT)
            reader.take((particles * (groups-1).bit_length()+7)//8)
        if kind == TREE:
            reader.take((max(0, groups-1) * max(0, (groups-1).bit_length())+7)//8)
        changes = []
        for axis, n in enumerate((particles, groups, groups)):
            widths = _widths_decode(reader, n)
            quant = [w for w in widths if w != ESC]
            if axis and flags & 1:
                lo = reader.pos
                scales = reader.take(len(quant))
                if len(scales) >= 2 and len(set(scales)) == 1:
                    flags |= 1 << (axis+1)
                    changed[axis] += len(scales)-1
                    changes.append((lo+1, reader.pos))
            reader.take(_bytes(quant)+(n-len(quant))*8)
        result.extend(body[start:flags_at])
        result.append(flags)
        begin = flags_at+1
        for lo, hi in changes:
            result.extend(body[begin:lo])
            begin = hi
        result.extend(body[begin:reader.pos])
    if reader.pos != len(body):
        raise ValueError("inconsistent literal record length")
    return seal(result), changed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results/e2_1"))
    out = parser.parse_args().out
    rows = []
    for directory in sorted((out / "work").iterdir()):
        if not directory.is_dir() or not directory.name[0].isdigit():
            continue
        for file in sorted(directory.glob("*-literal.pc")):
            literal = file.read_bytes()
            optimized, change = compact_literal(literal[:-4])
            if decode_file(optimized) != decode_file(literal):
                raise ValueError("metadata-only rewrite changed decoded output")
            saved = sum(change.values())
            if len(literal)-len(optimized) != saved:
                raise ValueError("metadata-only accounting failed")
            wrapped_literal = zstd_wrap(literal)
            wrapped_optimized = zstd_wrap(optimized)
            rows.append(dict(tolerance=directory.name.replace("_", "/"),
                             method=file.stem.removesuffix("-literal"),
                             x_scale_bytes_saved=change[1], y_scale_bytes_saved=change[2],
                             inner_bytes_saved=saved,
                             wrapped_bytes_saved=len(wrapped_literal)-len(wrapped_optimized)))
    csv_write(out / "fixed_record_metadata.csv", rows)


if __name__ == "__main__":
    main()
