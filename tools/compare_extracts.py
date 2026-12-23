"""Compare two explicitly scoped extracts. No file access, spreadsheet execution or networking."""
import json
import sys

SCOPE_FIELDS = {"entity", "period", "population", "basis", "unit"}
MAX_AMOUNT = 10**30 - 1
MAX_BYTES = 2 * 1024 * 1024


def require_fields(value, expected):
    if not isinstance(value, dict) or set(value) != expected:
        raise ValueError("Unexpected or missing fields")


def text_label(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip() or not value.isprintable():
        raise ValueError("Expected a nonempty printable text label")
    return value


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate JSON member")
    return fields


def read_extract(extract):
    require_fields(extract, {"scope", "source", "rows"})
    require_fields(extract["scope"], SCOPE_FIELDS)
    for field in extract["scope"].values():
        text_label(field)
    text_label(extract["source"])
    if not isinstance(extract["rows"], list):
        raise ValueError("Expected a row list")
    index = {}
    for row in extract["rows"]:
        require_fields(row, {"key", "locator", "amount"})
        key = text_label(row["key"])
        text_label(row["locator"])
        if key in index:
            raise ValueError("Duplicate row key within an extract")
        if row["amount"] is not None and type(row["amount"]) is not int:
            raise ValueError("Use integer units or null")
        if row["amount"] is not None and abs(row["amount"]) > MAX_AMOUNT:
            raise ValueError("Use at most 30 integer digits")
        index[key] = row
    return index


def totals(index):
    known = [row["amount"] for row in index.values() if row["amount"] is not None]
    subtotal = sum(known) if known else None
    return {"rows": len(index), "measured": len(known), "observed_subtotal": subtotal,
            "full_extract_total": subtotal if len(known) == len(index) else None}


def compare(data):
    require_fields(data, {"left", "right"})
    left = read_extract(data["left"])
    right = read_extract(data["right"])
    if data["left"]["scope"] != data["right"]["scope"]:
        raise ValueError("Scopes differ; reconcile definitions before calculating")
    counts = dict(equal=0, different=0, unmeasured=0, left_only=0, right_only=0)
    rows = []
    differences = []
    for key in sorted(left.keys() | right.keys()):
        a, b = left.get(key), right.get(key)
        delta = None
        if a is None:
            state = "right_only"
        elif b is None:
            state = "left_only"
        elif a["amount"] is None or b["amount"] is None:
            state = "unmeasured"
        else:
            delta = a["amount"] - b["amount"]
            differences.append(delta)
            state = "equal" if delta == 0 else "different"
        counts[state] += 1
        rows.append({"key": key, "state": state, "left": a, "right": b, "difference": delta})
    return {"scope": data["left"]["scope"], "sources": [data["left"]["source"], data["right"]["source"]],
            "left": totals(left), "right": totals(right), "counts": counts, "rows": rows,
            "matched_net_difference": sum(differences) if differences else None,
            "matched_absolute_difference": sum(map(abs, differences)) if differences else None}


def main():
    payload = sys.stdin.buffer.read(MAX_BYTES + 1)
    try:
        if len(payload) > MAX_BYTES:
            raise ValueError("Input exceeds worksheet limit")
        data = json.loads(payload.decode("utf-8"), object_pairs_hook=unique_fields)
        result = compare(data)
    except (ValueError, RecursionError):
        print("Invalid worksheet. Check shape, scope, integer units, size and unique keys.", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
