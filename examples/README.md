# Runnable Examples

These examples use local files; do not upload private receipts or documents.
The VLM example needs a model download and optional GPU; the eval runs offline
with Python's standard library. Follow your organization's model-use policy.

| File | Approach | What it shows |
|------|----------|---------------|
| [vlm_extract.py](vlm_extract.py) | Vision-language model | Local image -> generated receipt fields with SmolVLM |
| [docling_extract.py](docling_extract.py) | Document AI | PDF -> clean Markdown/JSON for downstream extraction |
| [receipt_eval.py](receipt_eval.py) | Evaluation | JSONL predictions -> exact-match and per-field accuracy |

### Run the offline evaluation

From the repository root, without installing anything:

```sh
python3 examples/receipt_eval.py examples/sample_predictions.jsonl
python3 -m unittest discover -s examples -p 'test_*.py'
```

The two **synthetic** sample rows produce 50% exact match. This measures
agreement between supplied fields. It does not measure OCR, layout, provenance,
or real-world model quality.

### How receipt scores are calculated

Use one JSON object per nonblank UTF-8 line. Include an `id` for your own
records if useful. The scorer counts rows independently, even with repeated IDs.
Both `expected` and `predicted` must be objects. A missing expected field, an
invalid row or an empty input stops evaluation. A missing prediction scores
zero for that field, even if the expected value is `null`. Explicit `null`
matches only `null`.

| Field | Comparison |
| --- | --- |
| `vendor` | Case-fold the text and collapse whitespace, including at the ends. |
| `date` | Trim surrounding whitespace and compare the text. Use ISO dates consistently. No date parsing takes place. |
| `total` | Compare decimal values, so `"12.50"` matches `12.5`. If conversion fails, compare trimmed text. Currency symbols remain significant. |

Each field accuracy divides its match count by the number of rows. Exact match
counts rows where all three fields match, divided by the same denominator.
Extra fields are ignored. For repeated keys in one object, the CLI's JSON
decoder keeps the last value.

Validate types before scoring. Field values other than `null` are converted
to text first, so an unexpected number can match a string and an array can
match its string representation. A high score does not establish schema validity.
Use synthetic or consented, non-sensitive data and keep private receipts out
of the repository.

For the full catalog of models, tools, and datasets, see the
[main list](../README.md).
