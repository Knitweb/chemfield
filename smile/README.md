# Offline SMILE Lens bridge
With Pulse installed, run from this directory. Install rdkit for candidate generation
and pytest for tests. Supply a trusted local directory with records.jsonl
(cid, record, optional author_pub and sig) and edges.jsonl (src, rel, dst).
Keep the original files for audit. Edge provenance is external to record signatures.

```python
from molgang import load, candidate, claim
from knitweb.fabric.snapshot import web_snapshot
from knitweb.lens.smile import SMILELens
web, envelopes = load("export")
a = candidate(web, "CO")
b = candidate(web, "CCO")
# Supply actual spectrum and rule CIDs from the export before adding evidence.
# claim(web, spectrum, a, rule, "supports")
lens = SMILELens()
print(lens("explain_molecule", web_snapshot(web), {"node": a}))
```

Canonical isomeric SMILES retain specified stereo. Missing stereo stays unspecified.
Use explicit claims for each spectrum and candidate with a casmi-jev-rule,
ms-rule-evidence, casmi-spectral-signal or smile-model-output source CID.
Record model version and inference reference in model outputs. Never derive claims
from evaluation labels, proximity, code mentions or vBank reviews.
Existing reviews retain subject_cid, choices and status. No votes are sent.
