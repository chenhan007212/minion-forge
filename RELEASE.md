# Release History

## v0.3.0 (2026-12-03)
Security, truthfulness, verification integrity, and privacy hardening release prior to Hackathon submission.

### Highlights
- **Strict AST Allowlist Guard for Both Plugin & Test Code (`safety.py`)**: Replaced blacklist checks with explicit import/call/attribute allowlists (`inspect_generated_plugin_source` and `inspect_generated_test_source`), blocking `from os import system`, alias imports (`import os as o`), `getattr`/`eval`/`exec`, dunder attributes, `Path.write_text`/`open` writes, and non-compliant `Plugin`/`REGISTRAR` wiring. Explicitly documented as a static pre-check (not an OS container sandbox).
- **True Pre-Write Approval Gate & Interactive CLI Approval (`workflow.py`, `cli.py`)**: Candidate bundles stage in memory after static AST pass and require Stage 1B `ALLOW` **before** disk writes, `pytest`, Stage 2, or Stage 3 run (`--interactive-approve` added for terminal human sign-off; `deny_all` halts immediately). Offline `echo` events are explicitly marked `"synthetic": true`.
- **Stripped-Env & Timeout-Safe Pytest (`tools.py`)**: `run_plugin_tests_impl` strips API keys/sensitive environment variables before spawning `pytest` and returns structured `timed_out: true` failures on `subprocess.TimeoutExpired`.
- **Real Stage 2 Verifier Subagent Tool Execution (`workflow.py`)**: Stage 2 runs `check_plugin_safety`, `validate_plugin_manifest`, `run_plugin_tests`, and `probe_permission_boundary` (`DENY`) directly through `subagent()` + `tool_audit_sink`, never copying Stage 1 verification state; Stage 3 now stamps `provenance.verified = true` only after live activation passes.
- **Re-Verified Live `v0.3.0` End-to-End Trace (`runs/sample_trace.json`)**: `forge-66282108c2` (`live` / `glm-4-flash`) authored `cortensor_node_health` (`llm_dynamic`), self-healed missing `import math` on Attempt 2 (`2 passed in 2.05s`), ran all 3 real Stage 2 verifier tools + real `DENY` on `probe_permission_boundary`, and live-activated `plugin.cortensor_node_health.check_latency` (`{"status": "healthy", "p95": 520.0}`).
- **Path & Secret Redaction (`config.py`)**: Added `redact_paths()` (`<WORKSPACE>`, `<TEMP>`, `<HOME>`, `<RUN_DIR>`) alongside `redact_secrets()` across all traces and refreshed `runs/audit_report.json` (`10/10 PASS`, `summary` metrics added); gitignored per-run `runs/forge-*.json` artifacts.
- **CSRF-Hardened Web Studio (`ui/server.py`, `ui/index.html`)**: Added local `Origin`/`Host` validation, `X-MinionForge-Token` CSRF protection, `Content-Type: application/json` checks (`415`), single-flight `forge_lock` (`409 Conflict`), safe `echo` default, and `live` confirmation modal.
- **Submission & CI Readiness**: Added `.github/workflows/ci.yml` (`ubuntu-latest` + `windows-latest`, Python `3.11` & `3.13`), `LICENSE.md`, updated `PROJECTS.yml` with `tags`, pinned `openminion>=0.1.25,<0.2.0` in `pyproject.toml`, and expanded tests (`10 passed` in `tests/test_minion_forge.py`).
- **Hardened Upstream PR `#940` (`patches/openminion_pr_940.patch`)**: Extended terminal boundary to wrap bare `_run_no_handler` and `--jsonl` error exits, honored `PYTHONUTF8=0`, made `ensure_ascii=True` JSON fallback atomic before stream writes, updated `CHANGELOG.md`, and expanded upstream tests (`6 passed`).

---

## v0.2.0 (2026-12-03)
Feature release introducing dynamic LLM code authoring, self-healing loop, live runtime plugin activation, and initial upstream `#940` patch.

---

## v0.1.0 (2026-12-03)
Initial release implementing the 4-stage OpenMinion `0.1.25` scaffolding pipeline, 10-block Windows 11 audit, and zero-dependency Web Studio.
