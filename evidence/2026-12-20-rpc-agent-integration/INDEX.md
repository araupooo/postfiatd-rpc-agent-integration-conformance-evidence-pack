# Index — 2026-12-20 RPC agent-integration conformance

- [REPORT.md](REPORT.md) — RPC surface map, negative cases,
  "What this does not prove".
- [harness/model.py](harness/model.py) — deterministic offline model:
  inventory counts, unknown methods, missing command/parameters,
  unauthenticated admin calls, malformed parameter types, error taxonomy.
- [logs/harness.json](logs/harness.json) — expected vs actual, pass/fail.
- [logs/harness.log](logs/harness.log) — unedited harness output.
- [MANIFEST.sha256](MANIFEST.sha256) — SHA-256 manifest.
- [clean-clone-transcript.txt](clean-clone-transcript.txt) — clean-clone
  re-run transcript.
- CI: `.github/workflows/ci.yml` — harness, manifest, tamper, clean clone.

Run: `python3 harness/model.py && sha256sum -c MANIFEST.sha256`
