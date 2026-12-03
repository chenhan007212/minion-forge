# MinionForge Project Status

## Current Status
- **Version**: `v0.3.0` (`openminion>=0.1.25,<0.2.0`)
- **Target Ecosystem**: Cortensor Hackathon #5
- **Verified Environment**: Windows 11 (`win32`), Python `3.13.12`, OpenMinion `0.1.25`
- **Local Verification**: `10 passed` in `tests/test_minion_forge.py`; `6 passed` in `openminion-upstream` tests (`test_terminal_output_encoding.py` + `test_cli_main_signature_contract.py`); live `glm-4-flash` run (`forge-66282108c2`) completed cleanly.
- **Submission Status**: Code, redacted trace/audit artifacts, `.github/workflows/ci.yml`, `LICENSE.md`, `PROJECTS.yml`, and PR patch committed locally; **GitHub push, `cortensor/community-projects` PR, upstream PR `#940`, demo video recording, and DoraHacks submission are pending final user execution**.

## Implemented & Verified in `v0.3.0`
- **True Pre-Write Security & Execution Pipeline (`workflow.py`)**:
  - Candidate `<slug>.py` + `test_<slug>.py` pass static AST allowlist inspection **before** any file write or approval prompt.
  - Stage 1B `approval_callback` (`--interactive-approve` stdin prompt or `policy_auto`) gates `commit_staged_plugin_bundle`: `DENY` halts before disk write, `pytest`, Stage 2, and Stage 3 (`test_approval_deny_halts_before_write_pytest_and_stage3`).
  - Stripped-env `pytest` strips LLM API keys and catches `TimeoutExpired` (`test_pytest_subprocess_strips_secrets_and_handles_timeout`).
  - Offline `echo` harness synthetic approval events explicitly carry `"synthetic": true`.
- **Non-Copied Stage 2 Verifier Subagent (`workflow.py`)**: Invokes `subagent()` + `Handoff` to run `check_plugin_safety`, `validate_plugin_manifest`, and `run_plugin_tests` against `tool_audit_sink`, plus real `DENY` enforcement on `probe_permission_boundary`. Stage 3 only executes when `verifier_executed == True`.
- **Strict AST Allowlist Linter (`safety.py`)**: Defense-in-depth static allowlist checking both plugin and test files (blocks alias/from-import OS bypasses, `getattr`/`eval`/`exec`, dunder attributes, `Path.write_text`/`open` writes, and invalid plugin/REGISTRAR contracts). Explicitly scoped as static linting, not an OS container sandbox.
- **Live Fresh `APIRuntime` Activation (`tools.py`)**: Loads forged bundles into `APIRuntime(enabled_plugins=[slug])`, invokes `plugin.<slug>.<tool>`, and stamps `provenance.verified = true` only after live activation passes (`forge-66282108c2` -> `plugin.cortensor_node_health.check_latency`).
- **Privacy & Secret Redaction (`config.py`)**: `redact_secrets()` + longest-prefix `redact_paths()` scrub API keys and local workspace/temp/home paths (`C:\Users\<USER>\`) from saved traces and audit reports (`runs/forge-*.json` gitignored).
- **CSRF-Hardened 4-Tab Web Studio (`ui/server.py`, `ui/index.html`)**: Localhost binding, `Origin`/`Host` validation, `X-MinionForge-Token` CSRF token, `Content-Type: application/json` enforcement (`415`), single-flight concurrency lock (`409`), safe `echo` default, and confirmation before `live` mode.
- **Maintainer-Aligned Upstream Patch (`patches/openminion_pr_940.patch`)**: Interactive process-owned non-UTF-8 TTY boundary (including `_run_no_handler` and `--jsonl` error exits) + atomic `ensure_ascii=True` JSON fallback while keeping piped streams strict (`6 passed`).

## Known Limitations
- **Static AST vs Container Isolation**: `safety.py` + stripped-env `pytest` provide static allowlisting and env sanitization rather than OS kernel sandboxing (`seccomp`/`AppContainer`).
- **Small Free-Tier Model Variance**: `glm-4-flash` succeeded dynamically (`llm_dynamic`) on `cortensor_node_health`, though more complex prompts can require retries or fall back to verified blueprints (`blueprint_fallback`).
- **Upstream Runtime Constraints**: `BUG-INDENT-STRIP-0125` (worked around locally via `_preserve_code_indentation_workaround()`), 7–8 LLM call amplification per tool turn, intermittent `[act] closure judgment unavailable` prose replies, and Windows one-shot `openminiond` lock without `--runtime-source inproc`.
