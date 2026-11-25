"""The generator reproduces the published problem sets byte for byte."""

import hashlib
import json

from symarith import data

SHA256 = {
    "io.jsonl": "7125e69ba7eb00913bab26c9e8e2d9b3b1471248fce9779f089ce9345bee5d15",
    "io_flipped.jsonl": "d64e3555ff32858541dd8c7624b3b3a4cb0deaa130adf67bdecf853919c73f46",
    "main.jsonl": "3b28bf1167fe26efc6da09097e1fef2c72a1bb202e69d6581150eec1f57f454f",
    "probing.jsonl": "2f2c3d3267890e276093356cea7909a1dfd0c04b5093d7b4fac043e822faec03",
    "screening.jsonl": "8ed80a2f68adc36080265e2fb49f2c13a1fcc90c0a30f9efb4199f75efef0ea9",
    "stress.jsonl": "95c0b08edf7678beb51a7f1e6a4a19e4a7ada5545f74f56b903ac4838afff884",
}


def test_problem_sets_are_unchanged():
    for name, rows in data.all_sets().items():
        text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
        assert hashlib.sha256(text.encode()).hexdigest() == SHA256[f"{name}.jsonl"], name


def test_main_set_design():
    rows = data.main_set()
    assert len(rows) == 1200
    for row in rows:
        mapping = row["digit_mapping"]
        if row["condition"] in ("digit", "both"):
            assert all(v != k and mapping[v] != k for k, v in mapping.items())
        if row["condition"] in ("operator", "both"):
            assert row["operator_mapping"] in data.FOUR_CYCLES
