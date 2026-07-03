#!/usr/bin/env python3
"""
JSON -> TOON converter.

Preferred path: shell out to the official `@toon-format/cli` via `npx`,
which is the spec-correct, actively-maintained encoder.

Fallback path (used only if npx/network is unavailable): a small
pure-Python encoder covering the common cases that show up in coding-agent
prompts -- flat objects, nested objects, primitive arrays, and uniform
arrays of objects (the tabular case that produces the real token savings).
It is NOT a full implementation of the TOON spec (delimiter options,
exhaustive quoting/escaping edge cases, etc.) -- treat it as "good enough
for typical prompt data", and prefer the CLI whenever it's reachable.

Usage:
    python3 to_toon.py input.json                # print TOON to stdout
    python3 to_toon.py input.json -o output.toon  # write to file
    python3 to_toon.py input.json --stats         # print token estimate too
    echo '{"a":1}' | python3 to_toon.py            # read from stdin
    python3 to_toon.py input.json --delimiter tab # tab-delimited rows (CLI only)
"""

import argparse
import json
import shutil
import subprocess
import sys


def try_cli(json_text: str, delimiter: str | None, stats: bool) -> str | None:
    """Attempt conversion via the official npx CLI. Returns None on failure."""
    if shutil.which("npx") is None:
        return None
    cmd = ["npx", "-y", "@toon-format/cli"]
    if delimiter:
        cmd += ["--delimiter", delimiter]
    if stats:
        cmd += ["--stats"]
    try:
        result = subprocess.run(
            cmd, input=json_text, capture_output=True, text=True, timeout=60
        )
    except Exception:
        return None
    if result.returncode != 0:
        return None
    # Strip npm's own noise lines if present.
    lines = [
        l for l in result.stdout.splitlines() if not l.startswith("npm notice")
    ]
    return "\n".join(lines).rstrip("\n") + "\n"


# ---------------------------------------------------------------------------
# Fallback pure-Python encoder
# ---------------------------------------------------------------------------

def is_scalar(v) -> bool:
    return v is None or isinstance(v, (str, int, float, bool))


def format_scalar(v) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    s = str(v)
    if needs_quote(s):
        return '"' + s.replace('"', '\\"') + '"'
    return s


def needs_quote(s: str) -> bool:
    if s == "":
        return True
    if s != s.strip():
        return True
    for ch in (",", ":", "{", "}", "[", "]", '"', "\n"):
        if ch in s:
            return True
    return False


def is_uniform_object_array(arr) -> bool:
    if not arr or not all(isinstance(x, dict) for x in arr):
        return False
    keys = list(arr[0].keys())
    for x in arr:
        if list(x.keys()) != keys:
            return False
        if not all(is_scalar(v) for v in x.values()):
            return False
    return True


def encode_obj(obj: dict, indent: int = 0) -> list[str]:
    lines = []
    pad = "  " * indent
    for key, value in obj.items():
        if is_scalar(value):
            lines.append(f"{pad}{key}: {format_scalar(value)}")
        elif isinstance(value, dict):
            if not value:
                lines.append(f"{pad}{key}:")
            else:
                lines.append(f"{pad}{key}:")
                lines.extend(encode_obj(value, indent + 1))
        elif isinstance(value, list):
            lines.extend(encode_array(key, value, indent))
        else:
            lines.append(f"{pad}{key}: {format_scalar(value)}")
    return lines


def encode_array(key: str, value: list, indent: int) -> list[str]:
    pad = "  " * indent
    if not value:
        return [f"{pad}{key}[0]:"]
    if all(is_scalar(x) for x in value):
        vals = ",".join(format_scalar(x) for x in value)
        return [f"{pad}{key}[{len(value)}]: {vals}"]
    if is_uniform_object_array(value):
        fields = list(value[0].keys())
        header = f"{pad}{key}[{len(value)}]{{{','.join(fields)}}}:"
        rows = [
            f"{pad}  " + ",".join(format_scalar(item[f]) for f in fields)
            for item in value
        ]
        return [header] + rows
    # Non-uniform / nested array fallback: YAML-like dash list.
    lines = [f"{pad}{key}[{len(value)}]:"]
    for item in value:
        if isinstance(item, dict):
            sub = encode_obj(item, indent + 1)
            if sub:
                lines.append(f"{pad}  - " + sub[0].strip())
                lines.extend(f"{pad}    " + l.strip() for l in sub[1:])
        elif isinstance(item, list):
            lines.append(f"{pad}  - [nested array]")
        else:
            lines.append(f"{pad}  - {format_scalar(item)}")
    return lines


def fallback_encode(data) -> str:
    if isinstance(data, dict):
        return "\n".join(encode_obj(data)) + "\n"
    if isinstance(data, list):
        return "\n".join(encode_array("items", data, 0)) + "\n"
    return format_scalar(data) + "\n"


def rough_token_estimate(text: str) -> int:
    # Coarse proxy (~4 chars/token). Good enough for a ballpark, not exact.
    return max(1, len(text) // 4)


def main():
    parser = argparse.ArgumentParser(description="Convert JSON to TOON.")
    parser.add_argument("input", nargs="?", help="Path to JSON file (omit to read stdin)")
    parser.add_argument("-o", "--output", help="Write TOON to this file instead of stdout")
    parser.add_argument("--stats", action="store_true", help="Print a rough token estimate")
    parser.add_argument("--delimiter", choices=["comma", "tab"], help="Row delimiter (CLI only)")
    args = parser.parse_args()

    raw = open(args.input, "r", encoding="utf-8").read() if args.input else sys.stdin.read()
    data = json.loads(raw)
    json_text = json.dumps(data)

    toon_text = try_cli(json_text, args.delimiter, args.stats)
    used_fallback = toon_text is None
    if toon_text is None:
        toon_text = fallback_encode(data)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(toon_text)
    else:
        sys.stdout.write(toon_text)

    if used_fallback and args.stats:
        pretty_json = json.dumps(data, indent=2)
        before = rough_token_estimate(pretty_json)
        after = rough_token_estimate(toon_text)
        pct = 100 * (before - after) / before if before else 0
        sys.stderr.write(
            f"[fallback encoder -- rough estimate] ~{before} (JSON) -> ~{after} (TOON), "
            f"~{pct:.1f}% fewer tokens\n"
        )
    if used_fallback:
        sys.stderr.write(
            "[note] npx/@toon-format/cli was not reachable -- used the bundled fallback "
            "encoder. Double check output for deeply nested or non-uniform data.\n"
        )


if __name__ == "__main__":
    main()
