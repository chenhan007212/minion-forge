# MinionForge `v0.3.1`

> **Self-Healing OpenMinion `0.1` Dynamic Plugin Forge with Best-Effort AST Pre-Check, Non-Executed LLM Test Artifacts + Deterministic Pytest Harness, Pre-Write Approval Gate, Real `subagent()` Verifier Execution, Live `APIRuntime` Activation, Windows 11 Audit, Upstream `#940` PR Mitigation, and CSRF-Hardened Web Studio**  
> Built for **Cortensor Hackathon #5** (`openminion>=0.1.25,<0.2.0`, MIT License).

## What MinionForge Does

**MinionForge** takes a natural-language Cortensor builder goal (for example, *"Build a Cortensor node health and p95 latency monitor plugin"*) and orchestrates a **5-stage self-healing OpenMinion `0.1.25`** pipeline where the LLM dynamically authors, repairs, verifies, and live-loads a contract-v1 local manifest plugin:

```text
[0. Runtime Intake Stream]      APIRuntime.submit_turn() + RuntimeTurnHandle.stream()
            │
            ▼
[1A. Dynamic Author + Pre-Check] LLM Author drafts <slug>.py + test_code in memory
            │                    └─ Best-effort AST static pre-check (bypassable in CPython;
            │                       not an OS security boundary) checks both modules
            ▼
[1B. Pre-Write Approval Gate]    approval_callback ALLOW required BEFORE disk write / pytest
            │   ▲                ├─ Writes checksum-stamped manifest, plugin, deterministic test
            │   │                │  harness (# MINIONFORGE_TRUSTED_TEST_HARNESS) + review-only
            │   │                │  llm_suggested_tests.py.txt (LLM test_code NEVER executed)
            │   └────────────────┼─ Post-approval stripped-env pytest + timeout (Repair Loop)
            ▼
[2. Real Verifier Subagent]      subagent() + Handoff executes check_plugin_safety,
            │                    validate_plugin_manifest, run_plugin_tests (zero Stage 1 copy)
            │                    └─ probe_permission_boundary denied by ActionPolicy (DENY)
            ▼
[3. Live Runtime Activation]     Fresh APIRuntime(enabled_plugins=[slug])
            │                    └─ ToolRegistry lookup + direct handler smoke invocation
            │                    └─ Stamps provenance.verified=true only after activation passes
            ▼
[4. Memory & Diagnostics]        MemoryBundle(export/save/load/import) + APIRuntime.runtime_posture()
                                 └─ Persists secret/path-redacted trace JSON + 4-tab Web Studio
```

## Key Capabilities & Security Model in `v0.3.1`

- **Dynamic LLM Code Authoring + Self-Healing Loop** (`workflow.py`): In `live` mode, OpenMinion's tool-free `Author Agent` drafts both `<slug>.py` and suggested test code. Failures from static linting, manifest discovery, or `pytest` feed back into fresh repair sessions (`max_attempts=3`), falling back to 3 Cortensor domain blueprints only if retries exhaust.
  - *Honest Reliability Note*: The saved [`runs/sample_trace.json`](./runs/sample_trace.json) (`forge-0e09bf989e`) represents **1/1 live sample trace; not a statistical success-rate claim**. Small free-tier models such as `glm-4-flash` frequently succeed dynamically on single-metric goals, while complex multi-input prompts can require repairs or exhaust retries and fall back to `blueprint_fallback`. Every trace records `authored_by` honestly (`llm_dynamic`, `blueprint_fallback`, or `blueprint_echo`).
- **Deterministic Test Harness + Non-Executed LLM Tests** (`tools.py`):
  - LLM-authored test bodies are **never executed** by `pytest`. For dynamic runs (`trusted_blueprint_tests=False`), MinionForge stores the LLM test draft as a non-executable review artifact (`llm_suggested_tests.py.txt`) and writes MinionForge's deterministic contract harness (`# MINIONFORGE_TRUSTED_TEST_HARNESS`) to `test_<slug>.py` — supporting `positional-only` (`/`), `positional`, `keyword-only` (`*`), and `async def` (`test harness uses asyncio.run`) tools, enforcing a numeric `"p95"`/`"latency"` key on non-empty latency runs, and validating empty-list (`[]` -> `status="no_data"`, `p95_ms=None`) plus single-element (`[120.0]` -> `120.0`) boundary contracts (`4 passed` per latency plugin). `tool_audit` explicitly separates `deterministic_test_safety` from `llm_suggested_test_safety`.
  - `run_plugin_tests_impl` refuses to run any `test_*.py` file missing the harness header or failing AST validation (`allow_untrusted_tests=False` default), strips API keys/secret environment variables before spawning `pytest`, and enforces `TimeoutExpired`.
- **Best-Effort Static AST Pre-Check (`safety.py`)**:
  - Uses import/attribute/call allowlists and top-level structure checks across both plugin and test code before writing to disk (`typing` exact symbol allowlist without `get_type_hints`, no `asyncio` imports in generated plugins while pure `async def` tools remain supported, no `pytest` import in generated tests, dunder names/subscripts forbidden except `__file__` in tests, coroutine/generator/frame introspection attributes like `cr_frame`/`gi_frame`/`ag_frame`/`f_builtins` forbidden, re-exported stdlib module leaks like `statistics.sys`/`dataclasses.inspect` blocked, `.format`/`.format_map` traversal blocked while standard f-strings remain allowed, `Path(...)` restricted to `Path(__file__)`, and no fixture arguments or arbitrary top-level calls).
  - **Explicit Scope**: `safety.py` + stripped-env `pytest` is a **best-effort static pre-check (bypassable in CPython; not an OS or container security boundary)** — see [`docs/THREAT_MODEL.md`](./docs/THREAT_MODEL.md).
- **Pre-Write Approval Gate & Interactive Human Sign-Off** (`workflow.py`, `cli.py`):
  - Candidate code stays in memory until Stage 1B `approval_callback` returns `ALLOW` (`--interactive-approve` prompts on `stdin` for real human `ALLOW`/`DENY`; default `policy_auto` runs non-interactive policy confirmation — only `--interactive-approve` constitutes human review).
  - Rejections (`DENY`) and `stdin` `EOF` (`approval_cancelled_eof`, CLI exit code `2`) halt **before** disk writes, `pytest`, Stage 2, and Stage 3 (`test_approval_deny_and_interactive_eof_halt_cleanly`). Offline `echo` synthetic approval events carry `"synthetic": true`.
- **Non-Copied Stage 2 Real Verifier Subagent** (`workflow.py`): Stage 2 invokes `subagent()` + `Handoff` and enforces real tool calls in `tool_audit_sink` (`check_plugin_safety`, `validate_plugin_manifest`, `run_plugin_tests`, plus `DENY` probe on `probe_permission_boundary`), never copying Stage 1 results. Every trace also records `author_turn_closure` (`"ok"` or `"unavailable"`) and `verification_note` so intermittent OpenMinion `[act] closure judgment unavailable` prose messages are not confused with verified artifact failure.
- **Stage 3 Live `APIRuntime` Activation & Verified Manifest** (`tools.py`): Loads the checksum-stamped `<slug>.manifest.json` into a clean `APIRuntime(enabled_plugins=[slug])`, performs a `ToolRegistry lookup + direct handler smoke invocation` (`rt.tools.get(...)` -> `spec.handler(...)`, with structured `activation_failed` timeout handling for async smoke calls), and stamps `provenance.verified = true` only afterward.
- **CSRF-Hardened Zero-Dependency Web Studio** (`ui/server.py`, `ui/index.html`): Binds to `127.0.0.1`, validates local `Origin`/`Host`, requires `X-MinionForge-Token` CSRF headers + `Content-Type: application/json` (`415`) + `Content-Length` (`411`) + JSON object validation (`400`, `goal <= 2000` chars), wraps `/api/audit` parsing cleanly (`500` JSON on corrupt audit), serializes `POST /api/forge` under `forge_lock` (`409 Conflict`), defaults UI runs to safe `echo`, and gates `live` runs behind confirmation. *(Note: `/api/health` exposes the CSRF token only to local same-origin browser/local requests — designed to block cross-origin browser CSRF, not local OS processes.)*
- **Upstream Engineering Contributions (`OpenMinion/openminion#940`)**:
  - Audited all 10 OpenMinion `0.1.25` building blocks on Windows 11 (`10/10 PASS`, `7` clean, `3` blocks with `5` documented findings in `runs/audit_report.json`).
  - Authored [`patches/openminion_pr_940.patch`](./patches/openminion_pr_940.patch) implementing a **partial mitigation** for process-owned non-UTF-8 interactive TTYs (covering `parse_args`, `_run_no_handler`, handlers, and error exits) plus lossless `ensure_ascii=True` JSON/JSONL fallback while intentionally keeping piped non-TTY streams strict (`8 passed` across `test_terminal_output_encoding.py` + `test_cli_main_signature_contract.py`; `git apply --check` clean).

## Verified Live Interactive Run (`glm-4-flash`, `forge-0e09bf989e`)

Recorded in [`runs/sample_trace.json`](./runs/sample_trace.json) *(1/1 live sample trace; not a statistical success-rate claim)*:
- **Version / Status**: `v0.3.1` / `completed` (`total_duration_ms: 348,392` — ~5m 48s on `glm-4-flash`; `author_turn_closure: "unavailable"` on the builder commit tool-turn; completed after one self-healing retry while Stage 2 and Stage 3 independently verified the final bundle — see `verification_note`)
- **Mode / Policy**: `live` / `glm-4-flash` / `approval_policy: "interactive"` (`--interactive-approve`, human `y` confirmed before disk write)
- **Authoring & Self-Healing Result**: **`authored_by: "llm_dynamic"`**, **`timeline[1].attempts_count: 2`** — Attempt 1 dynamically wrote `cortensor_node_health.py` (`check_health(latencies: list[float], threshold_ms: float = 1000.0)`) with the `no_data` empty-list guard (`2 failed, 2 passed in 2.60s`: `NameError: name 'math' is not defined` on `math.ceil`); the self-healing loop automatically added `import math` on Attempt 2 and passed (**`4 passed in 2.08s`** across manifest discovery, p95 smoke, `[] -> no_data`, and `[120.0] -> 120.0`).
- **Real Approval Events (`synthetic: false`, with `attempt` field on both Stage 1 and Stage 2)**:
  - Stage 1 Builder: `ALLOW` Attempt #1 (`call_4ad9fe61443e431aa960efff9d9ec1a4_1`) and `ALLOW` Attempt #2 (`call_-7017706597199636623`) on `commit_staged_plugin_bundle`
  - Stage 2 Verifier Subagent: `DENY` Attempt #2 (`call_-7017710136252686765`) on `probe_permission_boundary` (`"default: Confirmation denied. The action was not run."`)
- **Stage 2 Real Verifier Tool Execution**: `verification_source: "live_subagent_tool_calls"`, `verifier_executed: true`, `stats.tool_calls: 3` (`check_plugin_safety`, `validate_plugin_manifest`, `run_plugin_tests` -> **`4 passed in 1.99s`**). LLM suggested tests were saved solely as non-executable `llm_suggested_tests.py.txt`. *(Note: Stage 2 `manifest_validation` reads pre-stamp `provenance_verified: false`; Stage 3 stamps `"verified": true` only after live activation succeeds.)*
- **Stage 3 Live `APIRuntime` Activation**: Registered `plugin.cortensor_node_health.check_health`; `ToolRegistry lookup + direct handler smoke call` with `{"latencies": [120.0, 260.0, 410.0, 520.0]}` -> **`{"status": "healthy", "p95_ms": 520.0, "sample_count": 4}`** (sorted `latencies`, computed `p95` internally); manifest stamped `"verified": true` (`"by": "minion-forge-v0.3.1"`).
- **Stage 4 Memory & Posture**: `MemoryBundle` `memory_bundle.v1` roundtrip (`item_count=1`), `runtime_mode="brain"`, `106` built-in tools.

## Platform Support & Quickstart

- **Platform Support**: **Windows 11** (`Python 3.13.12`, verified locally); **Linux & Python `3.11`/`3.13`** configured in `.github/workflows/ci.yml` (will run on GitHub Actions push); **macOS untested**.

### 1. Create Environment & Install

**Windows PowerShell:**
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

**Linux (POSIX):**
```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
```

*(Optional for `live` mode)* Copy `.env.example` to `.env` and set `ZHIPU_API_KEY` or `OPENAI_API_KEY`. Offline `echo` mode needs **no API key**.

### 2. Run Automated Tests

**Windows PowerShell:**
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

**Linux (POSIX):**
```bash
.venv/bin/python -m pytest -v
```

### 3. Run MinionForge CLI (`echo` takes ~2–3s; `live` takes ~1–5 min)

**Windows PowerShell:**
```powershell
# Fast offline demo (no API key required)
.\.venv\Scripts\python.exe -m minion_forge forge --mode echo --goal "Build a Cortensor router SLA check plugin"

# Human-in-the-loop approval prompt on stdin
.\.venv\Scripts\python.exe -m minion_forge forge --mode echo --interactive-approve --goal "Build a Cortensor router SLA check plugin"

# Live LLM self-healing run with interactive approval (uses .env)
.\.venv\Scripts\python.exe -m minion_forge forge --mode live --interactive-approve --slug cortensor_node_health --goal "Build a Cortensor node health and p95 latency monitor plugin" --save-sample

# View 10-block audit & sample replay
.\.venv\Scripts\python.exe -m minion_forge audit
.\.venv\Scripts\python.exe -m minion_forge replay
```

**Linux (POSIX):**
```bash
.venv/bin/python -m minion_forge forge --mode echo --goal "Build a Cortensor router SLA check plugin"
.venv/bin/python -m minion_forge forge --mode echo --interactive-approve --goal "Build a Cortensor router SLA check plugin"
.venv/bin/python -m minion_forge audit
.venv/bin/python -m minion_forge replay
```

### 4. Launch the Web Studio

**Windows PowerShell:**
```powershell
.\.venv\Scripts\python.exe -m minion_forge ui
```

**Linux (POSIX):**
```bash
.venv/bin/python -m minion_forge ui
```

Open `http://127.0.0.1:8765` to explore all 4 tabs:
1. **Trace & Self-Healing** (5-stage SVG workflow, attempt history, `ALLOW`/`DENY` audit log with `[SYNTHETIC]` markers for `echo` runs)
2. **Forged Plugin & Live Activation** (fresh `APIRuntime` smoke output, `pytest` output, AST safety status, generated files including review-only `llm_suggested_tests.py.txt`)
3. **10-Block Windows Audit** (`10/10 PASS` summary + 5 reproducible engineering findings)
4. **Upstream PR (#940)** (patch guide + live unified diff from `patches/openminion_pr_940.patch`)

## Documentation & Audit Reports

- [`BUILDING_BLOCKS_TESTED.md`](./BUILDING_BLOCKS_TESTED.md) — 10-building-block verification matrix (`runs/audit_report.json`)
- [`WHAT_WE_LEARNED.md`](./WHAT_WE_LEARNED.md) — Windows 11 & OpenMinion `0.1.25` engineering findings (`BUG-INDENT-STRIP-0125`, `openminiond` lock, `#940`, `#949`, latency amplification)
- [`patches/OPENMINION_PR_940_GUIDE.md`](./patches/OPENMINION_PR_940_GUIDE.md) — Scope & Non-Goals matrix and PR steps for `OpenMinion/openminion#940`
- [`docs/THREAT_MODEL.md`](./docs/THREAT_MODEL.md) — Explicit security controls, CPython AST boundary non-goals, and production isolation guidance
- [`STATUS.md`](./STATUS.md) — Current capabilities, test coverage, and known limitations (`v0.3.1`)
- [`RELEASE.md`](./RELEASE.md) — `v0.3.1`, `v0.3.0`, `v0.2.0`, and `v0.1.0` changelog
- [`DORAHACKS_SUBMISSION.md`](./DORAHACKS_SUBMISSION.md) — DoraHacks copy, safe `git archive` PR checklist, & demo guide
