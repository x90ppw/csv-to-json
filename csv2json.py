#!/usr/bin/env python3
"""csv-to-json: convert CSV files to JSON from the command line.

Zero dependencies, standard library only.

Usage:
    python csv2json.py input.csv                    # print JSON array to stdout
    python csv2json.py input.csv -o output.json     # write to a file
    python csv2json.py input.csv --ndjson           # one JSON object per line
    python csv2json.py input.csv --key id           # object keyed by the `id` column
    python csv2json.py input.csv --no-header        # rows become JSON arrays
    cat input.csv | python csv2json.py -            # read from stdin

Type guessing is on by default: integers, floats, booleans ("true"/"false")
and null (""/"null"/"none") are converted; use --strings to keep everything
as strings. Use --delimiter to pick a separator other than a comma.
"""

import argparse
import csv
import json
import sys


def guess_type(value):
    """Convert a cell to int/float/bool/None when it looks like one."""
    if value == "":
        return None
    lowered = value.lower()
    if lowered in ("true", "false"):
        return lowered == "true"
    if lowered in ("null", "none"):
        return None
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        pass
    return value


def convert(reader, key=None, no_header=False, strings=False, ndjson=False):
    """Read CSV rows from *reader* and return the JSON-ready structure."""
    transform = (lambda v: v) if strings else guess_type

    if no_header:
        rows = [[transform(cell) for cell in row] for row in reader if row]
        return rows

    fieldnames = next(reader, None)
    if fieldnames is None:
        return [] if not ndjson else []
    rows = []
    seen_keys = set()
    for row in reader:
        if not row:
            continue
        record = {}
        for name, cell in zip(fieldnames, row):
            record[name] = transform(cell)
        # Fill missing trailing columns with null instead of dropping them.
        for name in fieldnames[len(row):]:
            record[name] = None
        if key is not None:
            if key not in record:
                raise ValueError(f"key column '{key}' not found in header")
            if record[key] in seen_keys:
                raise ValueError(f"duplicate key value: {record[key]!r}")
            seen_keys.add(record[key])
            rows.append((record[key], record))
        else:
            rows.append(record)
    if key is not None:
        return dict(rows)
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="csv2json",
        description="Convert CSV to JSON. Zero dependencies, stdlib only.",
    )
    parser.add_argument("input", help="CSV file path, or '-' to read stdin")
    parser.add_argument("-o", "--output", help="write JSON to this file "
                        "(default: stdout)")
    parser.add_argument("--delimiter", default=",",
                        help="field separator (default: ',')")
    parser.add_argument("--ndjson", action="store_true",
                        help="emit newline-delimited JSON, one object per line")
    parser.add_argument("--key", metavar="COLUMN",
                        help="emit a JSON object keyed by this column")
    parser.add_argument("--no-header", action="store_true",
                        help="treat the first row as data, emit arrays")
    parser.add_argument("--strings", action="store_true",
                        help="keep all values as strings (no type guessing)")
    parser.add_argument("--indent", type=int, default=2,
                        help="indent spaces for pretty output (default: 2)")
    args = parser.parse_args(argv)

    if args.key and args.no_header:
        parser.error("--key cannot be combined with --no-header")
    if args.key and args.ndjson:
        parser.error("--key cannot be combined with --ndjson")

    stream = sys.stdin if args.input == "-" else open(args.input, newline="", encoding="utf-8")
    try:
        reader = csv.reader(stream, delimiter=args.delimiter)
        try:
            data = convert(reader, key=args.key, no_header=args.no_header,
                           strings=args.strings, ndjson=args.ndjson)
        except ValueError as exc:
            parser.error(str(exc))
    finally:
        if args.input != "-":
            stream.close()

    if args.ndjson:
        text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in data)
    else:
        text = json.dumps(data, ensure_ascii=False, indent=args.indent) + "\n"

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
