"""to_edit(t): original narration time -> edited timeline (after scripts/narracao.py)."""
import json, os
_M = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "transcripts", "timemap.json")))["segments"]
def to_edit(x):
    for s in _M:
        if x < s["orig"][0]: return s["edit"][0]
        if x <= s["orig"][1]: return s["edit"][0] + x - s["orig"][0]
    return _M[-1]["edit"][1]
