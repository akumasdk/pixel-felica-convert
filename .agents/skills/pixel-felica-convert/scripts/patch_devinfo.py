#!/usr/bin/env python3
"""Safely patches the 5-character hardware SKU inside a Pixel devinfo partition dump."""

import argparse
import hashlib
import os
import sys


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Binary patch Pixel devinfo SKU.")
    parser.add_argument("--input", required=True, help="Path to stock devinfo.img")
    parser.add_argument("--output", required=True, help="Path to write patched devinfo.img")
    parser.add_argument("--old-sku", required=True, help="Current 5-char SKU (e.g. GZC4K)")
    parser.add_argument("--new-sku", required=True, help="Target 5-char JP SKU (e.g. GQ57S)")
    args = parser.parse_args()

    old_bytes = args.old_sku.strip().encode("ascii")
    new_bytes = args.new_sku.strip().encode("ascii")

    if len(old_bytes) != 5 or len(new_bytes) != 5:
        print(f"FATAL: SKUs must be exactly 5 ASCII bytes ({args.old_sku} -> {args.new_sku})", file=sys.stderr)
        sys.exit(1)

    with open(args.input, "rb") as f:
        data = f.read()

    original_len = len(data)
    occurrences = data.count(old_bytes)

    if occurrences == 0:
        print(f"FATAL: Old SKU '{args.old_sku}' not found in {args.input}", file=sys.stderr)
        sys.exit(1)

    patched = data.replace(old_bytes, new_bytes)

    if len(patched) != original_len:
        print("FATAL: Patched image size mismatch!", file=sys.stderr)
        sys.exit(1)

    with open(args.output, "wb") as f:
        f.write(patched)

    print(f"SUCCESS: Replaced {occurrences} occurrence(s) of {args.old_sku} -> {args.new_sku}")
    print(f"Original SHA-256: {sha256_file(args.input)}")
    print(f"Patched  SHA-256: {sha256_file(args.output)}")
    print(f"Verified size:    {os.path.getsize(args.output)} bytes")


if __name__ == "__main__":
    main()
