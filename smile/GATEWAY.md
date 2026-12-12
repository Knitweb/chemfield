# Local gateway
Requires the Pulse SMILE Lens with trusted_claims and the ChemField importer.
Run from smile with Pulse installed. Send one /interpret body on stdin.

    echo '{"query":"inspect_review","params":{"lens":"smile","node":"REPLACE_WITH_CID"}}' | python interpret.py /path/to/export

Use repeated --trusted-claim CID arguments for independently verified claims.
Keep the trust list outside the request. The runner opens no ports and does
not save the Web. Exit code 1 indicates an unsuccessful gateway or lens status.
