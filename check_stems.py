#!/usr/bin/env python3
"""Check a folder of WAV stems before you send it to a mixing engineer.

Usage:
    python3 check_stems.py "My Song/Stems"
    python3 check_stems.py "My Song/Stems" --csv report.csv

Needs Python 3.8+ and nothing else. Files are only read, never changed or uploaded.
"""
import argparse
import csv
import hashlib
import math
import re
import struct
import sys
from array import array
from collections import Counter
from pathlib import Path

LOSSY = {".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wma"}
OTHER_AUDIO = {".aif", ".aiff", ".flac", ".caf"}
GENERIC_NAME = re.compile(r"^(audio|track|insert|untitled|midi|inst)[ _-]*\d*$", re.I)
SILENCE_DB = -80.0


def read_wav(path):
    """Return (format, channels, sample rate, bits, raw audio bytes)."""
    with open(path, "rb") as f:
        head = f.read(12)
        if len(head) < 12 or head[:4] != b"RIFF" or head[8:] != b"WAVE":
            raise ValueError("not a standard WAV file")
        fmt = data = None
        while True:
            chunk = f.read(8)
            if len(chunk) < 8:
                break
            name, size = struct.unpack("<4sI", chunk)
            if name == b"fmt ":
                raw = f.read(size)
                tag, channels, rate, _, _, bits = struct.unpack("<HHIIHH", raw[:16])
                if tag == 0xFFFE and len(raw) >= 26:
                    tag = struct.unpack("<H", raw[24:26])[0]
                fmt = (tag, channels, rate, bits)
            elif name == b"data":
                data = f.read(size)
            else:
                f.seek(size, 1)
            if size % 2:
                f.seek(1, 1)
    if fmt is None or data is None:
        raise ValueError("incomplete WAV file")
    return (*fmt, data)


def to_samples(tag, bits, data):
    """Return (samples, full-scale value)."""
    if tag == 3 and bits == 32:
        kind, full = "f", 1.0
    elif tag == 1 and bits == 16:
        kind, full = "h", 32768.0
    elif tag == 1 and bits == 32:
        kind, full = "i", 2147483648.0
    elif tag == 1 and bits == 24:
        data = data[: len(data) - len(data) % 3]
        wide = bytearray(len(data) // 3 * 4)
        wide[1::4], wide[2::4], wide[3::4] = data[0::3], data[1::3], data[2::3]
        data, kind, full = bytes(wide), "i", 2147483648.0
    else:
        raise ValueError(f"unsupported WAV type ({bits}-bit, format {tag})")
    samples = array(kind)
    samples.frombytes(data[: len(data) - len(data) % samples.itemsize])
    if sys.byteorder == "big":
        samples.byteswap()
    return samples, full


def inspect(path):
    tag, channels, rate, bits, data = read_wav(path)
    samples, full = to_samples(tag, bits, data)
    top = max(max(samples), -min(samples)) / full if samples else 0.0
    peak = 20 * math.log10(top) if top > 0 else float("-inf")
    notes = []
    if peak < SILENCE_DB:
        notes.append("silent or almost silent")
    elif peak >= -0.01:
        notes.append("reaches 0 dBFS, listen for clipping")
    if bits < 24:
        notes.append(f"{bits}-bit, export 24-bit if you can")
    if channels == 2 and peak >= SILENCE_DB and samples[0::2] == samples[1::2]:
        notes.append("stereo file with identical sides, could be mono")
    if GENERIC_NAME.match(path.stem.strip()):
        notes.append("name does not say what it is")
    return {
        "file": path.name,
        "rate": rate,
        "bits": f"{bits}-bit float" if tag == 3 else f"{bits}-bit",
        "channels": channels,
        "frames": len(samples) // channels,
        "seconds": len(samples) / channels / rate,
        "peak": peak,
        "hash": hashlib.sha1(data).hexdigest(),
        "notes": notes,
    }


def check(folder):
    rows, skipped = [], []
    for path in sorted(p for p in folder.iterdir() if p.is_file() and not p.name.startswith(".")):
        ext = path.suffix.lower()
        if ext in LOSSY:
            skipped.append((path.name, "lossy format, export WAV instead"))
        elif ext in OTHER_AUDIO:
            skipped.append((path.name, "not checked, this script reads WAV only"))
        elif ext == ".wav":
            try:
                rows.append(inspect(path))
            except (ValueError, struct.error) as err:
                skipped.append((path.name, str(err)))
    if rows:
        rate = Counter(r["rate"] for r in rows).most_common(1)[0][0]
        longest = max(r["seconds"] for r in rows)
        first = {}
        for r in rows:
            if r["rate"] != rate:
                r["notes"].append(f"{r['rate']} Hz, most files are {rate} Hz")
            gap = longest - r["seconds"]
            if gap > 0.01:
                r["notes"].append(f"{gap:.2f} s shorter than the longest file")
            if r["peak"] >= SILENCE_DB:
                if r["hash"] in first:
                    r["notes"].append(f"same audio as {first[r['hash']]}")
                first.setdefault(r["hash"], r["file"])
    return rows, skipped


def main():
    ap = argparse.ArgumentParser(description="Check WAV stems before sending them for mixing.")
    ap.add_argument("folder", type=Path)
    ap.add_argument("--csv", type=Path, help="also save the report as a CSV file")
    args = ap.parse_args()
    if not args.folder.is_dir():
        ap.error(f"folder not found: {args.folder}")
    rows, skipped = check(args.folder)
    if not rows and not skipped:
        print("No audio files found in this folder.")
        return 2
    width = max([len(r["file"]) for r in rows] + [len(n) for n, _ in skipped])
    for r in rows:
        mark = "CHECK" if r["notes"] else "ok"
        print(f"{mark:<6}{r['file']:<{width}}  {r['rate']} Hz  {r['bits']:<13}{r['channels']} ch  "
              f"{r['seconds']:8.2f} s  peak {r['peak']:6.1f} dBFS")
        for note in r["notes"]:
            print(f"        - {note}")
    for name, why in skipped:
        print(f"CHECK {name}\n        - {why}")
    bad = sum(bool(r["notes"]) for r in rows) + len(skipped)
    print(f"\n{len(rows) + len(skipped)} files, {bad} to look at.")
    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["file", "sample_rate", "bit_depth", "channels", "seconds", "peak_dbfs", "notes"])
            for r in rows:
                w.writerow([r["file"], r["rate"], r["bits"], r["channels"], f"{r['seconds']:.3f}",
                            f"{r['peak']:.1f}", "; ".join(r["notes"])])
            for name, why in skipped:
                w.writerow([name, "", "", "", "", "", why])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
