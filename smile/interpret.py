"""Local JSON request runner for the Pulse gateway. No network listener."""
import argparse
import json
import sys
from knitweb.gateway import App
from knitweb.lens.smile import SMILELens
from molgang import load


def interpret(web, request, *, trusted_claims=()):
    """Use a fresh, nonpersistent host. Trust comes only from the caller."""
    if (
        not isinstance(request, dict)
        or not isinstance(request.get("query"), str)
        or not isinstance(request.get("params", {}), dict)
    ):
        raise ValueError("expected query string and optional params object")
    app = App("smile")
    app.web = web
    app.set_lens(SMILELens(trusted_claims=trusted_claims))
    return app.interpret(request["query"], request.get("params", {}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export")
    parser.add_argument("--trusted-claim", action="append", default=[])
    args = parser.parse_args()
    request = json.load(sys.stdin)
    web, _ = load(args.export)
    out = interpret(web, request, trusted_claims=args.trusted_claim)
    print(json.dumps(out, sort_keys=True))
    return 0 if out.get("ok") and out["result"]["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
