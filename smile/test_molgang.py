import json
import pytest
from knitweb.core.canonical import cid
from molgang import load, candidate, claim


def test_import(tmp_path):
    r = dict(kind="casmi-spectrum")
    f = tmp_path / "records.jsonl"
    f.write_text(json.dumps(dict(cid=cid(r), record=r)))
    (tmp_path / "edges.jsonl").write_text("")
    w, e = load(tmp_path)
    a = candidate(w, "F[C@H](Cl)Br")
    assert a != candidate(w, "F[C@@H](Cl)Br")
    assert candidate(w, "CO") == candidate(w, "OC")
    with pytest.raises(ValueError):
        claim(w, cid(r), a, w.weave(dict(kind="chemfield-vbank-review")), "supports")
    f.write_text(json.dumps(dict(cid="wrong", record=r)))
    with pytest.raises(ValueError):
        load(tmp_path)
