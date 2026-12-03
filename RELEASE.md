# Release History

## v0.3.1 (2026-12-03)
Round-2 red-team security hardening, deterministic test harness isolation, PR `#940` `parse_args` boundary fix, and documentation truthfulness sweep.

### Highlights
- **Stopped Executing LLM-Authored `test_code` & Hardened Deterministic Harness (`tools.py`, `workflow.py`)**: Dynamic builds now store LLM test suggestions strictly as non-executable review text (`llm_suggested_tests.py.txt`) and run `pytest` exclusively on MinionForge's deterministic contract harness (`# MINIONFORGE_TRUSTED_TEST_HARNESS`), supporting `positional-only` (`/`), `positional`, `keyword-only` (`*`), and `async def` (`asyncio.run` with `15s` Stage 3 smoke timeout) tools and asserting a numeric `"p95"`/`"latency"` key on latency plugins. `run_plugin_tests_impl` refuses untrusted `test_*.py` files by default (`allow_untrusted_tests=False` -> `returncode=-2`).
- **Hardened Best-Effort AST Pre-Check (`safety.py`)**: Blocked `__builtins__[...]` dunder names/subscripts (`__file__` allowed in tests only), replaced blanket `typing` / `pytest` imports with exact `typing` symbol allowlists (and exact `asyncio.run` for test harnesses), blocked `typing.get_type_hints`, `pytest.importorskip`, `read_text`/`read_bytes`/`read`/`glob`/`exists`, and test fixtures, restricted `Path(...)` in tests to `Path(__file__)`, and disallowed arbitrary module-level calls on import. Explicitly documented as bypassable static pre-check (not an OS security boundary).
- **Verified Live `--interactive-approve` Gate & Deep Self-Healing Sample (`workflow.py`, `cli.py`)**: Added `attempt` field to both Stage 1 & Stage 2 `approval_events`, clean `EOFError` cancellation (`approval_cancelled_eof`, CLI exit `2`), double-prompt prevention in `echo`, `author_turn_closure` + `verification_note` fields, `"by": "minion-forge-v0.3.1"` manifest provenance, and live sequential verification of both `--interactive-approve` deny (`DENY_FILES_COUNT=0`) and deep allow sample (`forge-bcd90c03c4`, `llm_dynamic`, Attempt 1 caught `NameError: math` -> Attempt 2 repaired & passed `2 passed in 2.04s`, `author_turn_closure: "ok"`, `check_health(latencies)` computing `{"status": "healthy", "p95_ms": 520.0, "sample_count": 4}`, `completed`).
- **Web Studio & CI Robustness (`ui/server.py`, `ui/index.html`, `ci.yml`, `requirements.txt`)**: Added `411` missing `Content-Length`, `400` non-object JSON & `goal > 2000` checks, `500` structured `/api/audit` read error, `master` branch trigger in `ci.yml`, and `openminion>=0.1.25,<0.2.0` parity in `requirements.txt`.
- **Hardened Upstream PR `#940` (`patches/openminion_pr_940.patch`)**: Moved `_process_terminal_output_boundary` to also cover `parser.parse_args(argv)` and `--add-dir` errors via `_argv_requests_machine_output(argv)`, handled `utf8` codec alias alongside `utf-*`, caught `AttributeError` on `.reconfigure`, expanded `test_terminal_output_encoding.py` (`8 passed` total, `git apply --check` clean).
- **Audit & Truthfulness Alignment (`scripts/audit_building_blocks.py`, docs)**: Dynamically computed `OBS-LLM-CALL-AMPLIFICATION` measured wall times (`27.3s hybrid / 29.0s native`), corrected `checksum-stamped`, `ToolRegistry lookup + direct handler smoke invocation`, `no partial writes on standard io.TextIOWrapper streams`, safe `git archive` submission steps, and `11 passed` MinionForge unit tests (`19 passed` combined).

---

## v0.3.0 (2026-12-03)
Pre-submission hardening introducing pre-write approval gating, real Stage 2 verifier execution, stripped-env pytest, CSRF guards, path redaction, and CI config.

---

## v0.2.0 (2026-12-03)
Feature release introducing dynamic LLM code authoring, self-healing loop, live runtime plugin activation, and initial upstream `#940` patch.

---

## v0.1.0 (2026-12-03)
Initial release implementing the 4-stage OpenMinion `0.1.25` scaffolding pipeline, 10-block Windows 11 audit, and zero-dependency Web Studio.
