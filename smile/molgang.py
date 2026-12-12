"""Offline loader. Keep original envelopes alongside the Web."""
import json
from copy import deepcopy
from pathlib import Path
from knitweb.fabric.web import Web
from knitweb.fabric.attest import Attestation


def load(folder):
    web = Web()
    envelopes = {}

    def version():
        return [
            (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)
            for name in ("records.jsonl", "edges.jsonl")
            for st in [(Path(folder) / name).stat()]
        ]

    initial = version()

    def rows(name):
        with (Path(folder) / name).open(encoding="utf8") as stream:
            yield from map(json.loads, stream)

    for row in rows("records.jsonl"):
        record = row["record"]
        key = web.weave(record)
        if key != row.get("cid", key) or key in envelopes:
            raise ValueError("invalid or duplicate CID")
        if row.get("sig") is not None or row.get("author_pub") is not None:
            if (
                not row.get("sig")
                or not row.get("author_pub")
                or not Attestation(record, row["author_pub"], row["sig"]).verify()
            ):
                raise ValueError("invalid signature")
        envelopes[key] = row
    for edge in rows("edges.jsonl"):
        a, b = edge["src"], edge["dst"]
        if a not in envelopes or b not in envelopes:
            raise ValueError("dangling edge")
        metadata = dict(edge.get("metadata", {}))
        metadata.update(
            {
                k: v
                for k, v in edge.items()
                if k not in {"src", "dst", "rel", "weight", "metadata"}
            }
        )
        web.link(a, b, edge["rel"], weight=edge.get("weight", 1), metadata=metadata)
    if initial != version():
        raise ValueError("export changed during import")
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
        any(
            not isinstance(k, str) or k not in web.nodes
            for k in (spectrum, molecule, source)
        )
        or web.nodes[spectrum].get("kind") != "casmi-spectrum"
        or web.nodes[molecule].get("kind") != "smile-candidate"
        or web.nodes[source].get("kind")
        not in {
            "casmi-jev-rule",
            "ms-rule-evidence",
            "casmi-spectral-signal",
            "smile-model-output",
        }
        or stance not in ("supports", "opposes")
    ):
        raise ValueError("invalid claim")
    # Single writer. Stage adjacency changes until all links succeed.
    staged = deepcopy(web)
    key = staged.weave(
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
        staged.link(key, node, rel)
    web.__dict__ = vars(staged)
    return key
