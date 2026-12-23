# Compare two extracts privately

Use the [review cycle](../review-cycle.md) first. The optional Python 3 utility reads one UTF-8 JSON document on standard input and writes a private diagnostic to standard output. It does not open referenced files, connect to a service or authorize a claim. Use opaque, printable labels only; non-printable characters (including invisible directional controls) are rejected. Exact keys are not automatically normalized. Resolve alias, case or Unicode-equivalence questions with a documented crosswalk rather than silently merging rows. Keep populated inputs and output outside Git.

```sh
python tools/compare_extracts.py < examples/credit-comparison.json
```

The JSON has two members, left and right. Each has a scope, a source label and rows. The scopes must agree exactly on entity, period, population, basis and unit. Use one declared integer unit per comparison, such as USD cents. A row contains a unique opaque key, a private locator label and an integer amount of up to 30 digits or null for unmeasured. A missing row means the key was absent from that extract. A present zero is measured. Never collapse split keys without retaining the original-to-aggregate mapping. An empty extract needs separate evidence of why it is empty. JSON duplicate fields, extra fields, duplicate keys on one side, fractional numbers and incompatible scopes are rejected.

Outputs give signed left-minus-right and absolute differences on paired measured keys, coverage counts, side-specific reported subtotals and totals when available. Each exception retains its two references. Equal full totals can coexist with mismatched rows. A single measured pair or matching two derivatives cannot establish an independent or complete population. Treat the JSON output as data, not an executable spreadsheet. The tool prints no readiness score, disclosure decision or proposed permission. Invalid input returns exit code 2 and no result. Input limit is 2 MiB for this small offline worksheet.
