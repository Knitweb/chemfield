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


def test_envelopes(tmp_path, monkeypatch):
    a, b = dict(kind="casmi-spectrum"), dict(kind="casmi-jev-rule")
    f = tmp_path / "records.jsonl"
    f.write_text("\n".join(json.dumps(dict(record=r)) for r in (a, b)))
    (tmp_path / "edges.jsonl").write_text(
        json.dumps(dict(src=cid(a), dst=cid(b), rel="tests", weight=4, count=3))
    )
    w, _ = load(tmp_path)
    edge = w.outgoing_edges(cid(a))[0]
    assert edge.weight == 4 and w.edge_metadata(edge)["count"] == 3
    c = candidate(w, "CO")
    with pytest.raises(ValueError):
        claim(w, cid(a), c, "unknown", "supports")
    size = w.size

    def fail(*args):
        raise RuntimeError

    monkeypatch.setattr(type(w), "link", fail)
    with pytest.raises(RuntimeError):
        claim(w, cid(a), c, cid(b), "supports")
    assert w.size == size
    f.write_text(json.dumps(dict(record=a, sig="x")))
    with pytest.raises(ValueError):
        load(tmp_path)
