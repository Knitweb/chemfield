from interpret import interpret
from molgang import candidate, claim
from knitweb.fabric.web import Web
from knitweb.fabric.snapshot import web_snapshot


def test_gateway():
    web = Web()
    s = web.weave(dict(kind="casmi-spectrum"))
    rule = web.weave(dict(kind="casmi-jev-rule"))
    a, b = candidate(web, "CO"), candidate(web, "CCO")
    key = claim(web, s, a, rule, "supports")
    before = web_snapshot(web)
    req = dict(
        query="compare_candidates",
        params=dict(
            lens="smile", spectrum=s, candidate_a=a, candidate_b=b, trusted_claims=[key]
        ),
    )
    assert not interpret(web, req)["result"]["comparison"][0]["supports"]
    out = interpret(web, req, trusted_claims=[key])
    assert out["result"]["comparison"][0]["supports"][0]["source"] == rule
    assert web_snapshot(web) == before
