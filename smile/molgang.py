"""Offline loader. Keep original envelopes alongside the Web."""
import json
from pathlib import Path
from knitweb.fabric.web import Web
from knitweb.fabric.attest import Attestation


def load(folder):
    web = Web()
    envelopes = {}

    def rows(name):
        with (Path(folder) / name).open(encoding="utf8") as stream:
            yield from map(json.loads, stream)

    for row in rows("records.jsonl"):
        record = row["record"]
        key = web.weave(record)
        if key != row["cid"] or key in envelopes:
            raise ValueError("invalid or duplicate CID")
        if row.get("sig") is not None or row.get("author_pub") is not None:
            if not Attestation(record, row["author_pub"], row["sig"]).verify():
                raise ValueError("invalid signature")
        envelopes[key] = row
    for edge in rows("edges.jsonl"):
        a, b = edge["src"], edge["dst"]
        if a not in envelopes or b not in envelopes:
            raise ValueError("dangling edge")
        web.link(a, b, edge["rel"])
    return web, envelopes


def candidate(web, smiles):
    from rdkit import Chem

    mol = Chem.MolFromSmiles(smiles)
    if not mol or not mol.GetNumAtoms():
        raise ValueError("invalid SMILES")
    return web.weave(
        {
            "kind": "smile-candidate",
            "smiles": Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True),
        }
    )


def claim(web, spectrum, molecule, source, stance):
    if (
        web.nodes[spectrum]["kind"] != "casmi-spectrum"
        or web.nodes[molecule]["kind"] != "smile-candidate"
        or web.nodes[source]["kind"]
        not in {
            "casmi-jev-rule",
            "ms-rule-evidence",
            "casmi-spectral-signal",
            "smile-model-output",
        }
        or stance not in ("supports", "opposes")
    ):
        raise ValueError("invalid claim")
    key = web.weave(
        dict(
            kind="smile-claim",
            spectrum=spectrum,
            candidate=molecule,
            source=source,
            stance=stance,
        )
    )
    for rel, node in [
        ("forSpectrum", spectrum),
        ("aboutCandidate", molecule),
        ("derivedFrom", source),
    ]:
        web.link(key, node, rel)
    return key
