# csv-to-json

Convert CSV files to JSON from the command line. Zero dependencies — Python 3 standard library only.

## Usage

```bash
# Print a JSON array to stdout
python csv2json.py input.csv

# Write to a file
python csv2json.py input.csv -o output.json

# One JSON object per line (NDJSON)
python csv2json.py input.csv --ndjson

# Emit an object keyed by a column
python csv2json.py input.csv --key id

# Treat the first row as data (rows become JSON arrays)
python csv2json.py input.csv --no-header

# Read from stdin
cat input.csv | python csv2json.py -
```

## Options

| Flag | Description |
| --- | --- |
| `-o, --output FILE` | Write JSON to a file instead of stdout |
| `--delimiter CHAR` | Field separator (default: `,`) |
| `--ndjson` | Newline-delimited JSON, one object per line |
| `--key COLUMN` | Emit a JSON object keyed by this column |
| `--no-header` | First row is data, not a header |
| `--strings` | Keep all values as strings (disable type guessing) |
| `--indent N` | Indent spaces for pretty output (default: 2) |

## Type guessing

By default, cells are converted when they look like a value:

- `30` → `30` (int), `9.5` → `9.5` (float)
- `true` / `false` → booleans
- empty cell, `null`, `none` → `null`

Use `--strings` to keep everything as a string.

## Example

Input (`example.csv`):

```csv
name,age,score,active
Alice,30,9.5,true
Bob,25,8.0,false
Carol,28,,true
```

```bash
python csv2json.py example.csv
```

```json
[
  {
    "name": "Alice",
    "age": 30,
    "score": 9.5,
    "active": true
  },
  {
    "name": "Bob",
    "age": 25,
    "score": 8.0,
    "active": false
  },
  {
    "name": "Carol",
    "age": 28,
    "score": null,
    "active": true
  }
]
```

## License

MIT
