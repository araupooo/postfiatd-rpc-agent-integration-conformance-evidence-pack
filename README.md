# Postfiatd RPC agent-integration conformance evidence pack

RPC surface map for postfiatd at a pinned public commit: method inventory,
admin/public separation, parameter-validation boundaries, error-code
taxonomy, and a deterministic offline conformance model.

Latest evidence: `evidence/2026-12-20-rpc-agent-integration/`
(report, index, harness, logs, SHA-256 manifest, clean-clone transcript).
CI runs the harness, verifies the manifest, proves one-byte tamper
detection, and re-runs from a public clean clone at the exact commit.
