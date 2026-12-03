# MinionForge `v0.3.0`

> **Self-Healing OpenMinion `0.1` Dynamic Plugin Forge with AST Allowlist Guard, Pre-Write Approval Gate, Real `subagent()` Verifier Tool Execution, Live `APIRuntime` Activation, Windows 11 Audit, Upstream `#940` PR Patch, and CSRF-Hardened Web Studio**  
> Built for **Cortensor Hackathon #5** (`openminion>=0.1.25,<0.2.0`, MIT License).

## What MinionForge Does

**MinionForge** takes a natural-language Cortensor builder goal (for example, *"Build a Cortensor node health and p95 latency monitor plugin"*) and orchestrates a **5-stage self-healing OpenMinion `0.1.25`** pipeline where the LLM dynamically authors, repairs, verifies, and live-loads a contract-v1 local manifest plugin:

```text
[0. Runtime Intake Stream]      APIRuntime.submit_turn() + RuntimeTurnHandle.stream()
            │
            ▼
[1A. Dynamic Author + Static]   LLM Author drafts <slug>.py + test_<slug>.py in memory
            │                   └─ Strict AST Allowlist Linter checks BOTH files (safety.py)
            ▼
[1B. Pre-Write Approval Gate]   approval_callback ALLOW required BEFORE disk write / pytest
            │   ▲               ├─ commit_staged_plugin_bundle writes signed manifest + code
            │   └───────────────┼─ Post-approval stripped-env pytest + timeout (Repair Loop)
            ▼
[2. Real Verifier Subagent]     subagent() + Handoff calls check_plugin_safety,
            │                   validate_plugin_manifest, run_plugin_tests (zero Stage 1 copy)
            │                   └─ probe_permission_boundary denied by ActionPolicy (DENY)
            ▼
[3. Live Runtime Activation]    Fresh APIRuntime(enabled_plugins=[slug]) + ToolRegistry smoke call
            │                   └─ Sets provenance.verified=true only after live activation passes
            ▼
[4. Memory & Diagnostics]       MemoryBundle(export/save/load/import) + APIRuntime.runtime_posture()
                                └─ Persists secret/path-redacted trace JSON + 4-tab Web Studio
```

## Key Capabilities & Security Model in `v0.3.0`

- **True Dynamic LLM Code Authoring + Self-Healing Loop** (`workflow.py`): In `live` mode, OpenMinion's tool-free `Author Agent` drafts both `<slug>.py` and `test_<slug>.py`. Failures from static linting, manifest discovery, or `pytest` feed back into fresh repair sessions (`max_attempts=3`), falling back to 3 verified Cortensor domain blueprints only if retries exhaust.
  - *Honest Reliability Note*: Small free-tier models such as `glm-4-flash` frequently succeed dynamically on clear single-metric specifications (e.g., `cortensor_node_health` succeeded in 2 attempts), while more complex multi-input specifications can occasionally exhaust retries and fall back to `blueprint_fallback`. Every trace records `authored_by` honestly (`llm_dynamic`, `blueprint_fallback`, or `blueprint_echo`).
- **Defense-in-Depth Static AST Allowlist + Stripped-Env Pytest** (`safety.py`, `tools.py`):
  - **Static pre-check (NOT an OS container sandbox)**: Uses strict AST import/attribute/call allowlists across **both** `<slug>.py` and `test_<slug>.py` before any file reaches disk — blocking `os`, `subprocess`, `shutil`, `socket`, `ctypes`, `pickle`, `pathlib.Path.write_text`/`open` writes, `getattr`/`setattr`/`eval`/`exec`, dunder attribute access, `type(name, bases, dict)`, and any `@tool` name outside `plugin.<slug>.*`. Requires module-level `REGISTRAR = build_registrar(...)` and a top-level `@tool` function.
  - **Stripped-env test runner**: Executes `pytest` with API keys/secret environment variables stripped (`ZHIPU_API_KEY`, `OPENAI_API_KEY`, `CORTENSOR_API_KEY`, `OPENROUTER_API_KEY`, etc.) and explicit `TimeoutExpired` handling. Note that `safety.py` is static linting + contract enforcement, not kernel/container virtualization (`seccomp`/`AppContainer`).
- **Real Pre-Write Approval Gate & Interactive Mode** (`workflow.py`, `cli.py`):
  - Candidate code stays staged in memory until Stage 1B `approval_callback` returns `ALLOW` (`--interactive-approve` prompts on `stdin`; default `policy_auto` runs non-interactive policy confirmation). Rejections (`DENY`) halt **before** disk writes, `pytest`, Stage 2, and Stage 3.
  - Offline `echo` harness approval events are explicitly labeled `"synthetic": true` (`approval_policy: "echo_offline_demo"`).
- **Non-Copied Stage 2 Real Verifier Subagent** (`workflow.py`): Stage 2 invokes `subagent()` + `Handoff` and asserts real tool execution via `tool_audit_sink` (`check_plugin_safety`, `validate_plugin_manifest`, `run_plugin_tests`, plus `DENY` probe on `probe_permission_boundary`) instead of copying Stage 1 state. Stage 3 runs **only** when `verifier_executed == True`.
- **Stage 3 Live `APIRuntime` Activation & Verified Manifest** (`tools.py`): Loads `<slug>.manifest.json` into a clean `APIRuntime(enabled_plugins=[slug])`, invokes `plugin.<slug>.<tool>` via `ToolRegistry`, and stamps `provenance.verified = true` afterward.
- **Zero-Dependency CSRF-Hardened Web Studio** (`ui/server.py`, `ui/index.html`): Binds to `127.0.0.1`, validates local `Origin`/`Host`, requires `X-MinionForge-Token` CSRF tokens + `Content-Type: application/json`, serializes `POST /api/forge` under a concurrency lock (`409 Conflict` if busy), defaults UI launches to safe `echo` mode, and gates `live` runs behind confirmation.
- **Upstream Engineering Contributions (`OpenMinion/openminion#940`)**:
  - Audited all 10 OpenMinion `0.1.25` building blocks on Windows 11 (`10/10 PASS`, `7` clean, `3` blocks with `5` documented findings in `runs/audit_report.json`).
  - Authored [`patches/openminion_pr_940.patch`](./patches/openminion_pr_940.patch) implementing interactive process-owned `cp936`/`cp1252` TTY boundary + atomic lossless `ensure_ascii=True` JSON/JSONL fallback while intentionally leaving redirected non-TTY pipes strict (`5` new tests + `1` existing CLI contract test = **`6 passed`**).

## Verified Live Run (`glm-4-flash`, `forge-66282108c2`)

Recorded in [`runs/sample_trace.json`](./runs/sample_trace.json):
- **Version / Status**: `v0.3.0` / `completed` (`total_duration_ms: 278,939` — ~4m 39s on `glm-4-flash`)
- **Mode / Model**: `live` / `glm-4-flash` via OpenAI-compatible endpoint (`tool_call_strategy="hybrid"`)
- **Authoring Result**: **`authored_by: "llm_dynamic"`**, **`attempts_count: 2`** — Attempt 1 failed post-approval `pytest` with `NameError: name 'math' is not defined`; the self-healing loop added `import math` on Attempt 2 and passed (`2 passed in 2.05s`).
- **Real Approval Events (`synthetic: false`)**:
  - Stage 1 Builder: `ALLOW` on `commit_staged_plugin_bundle` (`approval_id: call_-7023725186411127333`, `call_-7023723846381337636`)
  - Stage 2 Verifier Subagent: `DENY` on `probe_permission_boundary` (`approval_id: call_-7023728347507059191`, reply `"default: Confirmation denied. The action was not run."`)
- **Stage 2 Real Verifier Tool Execution**: `verification_source: "live_subagent_tool_calls"`, `verifier_executed: true`, `stats.tool_calls: 3` (`check_plugin_safety`, `validate_plugin_manifest`, `run_plugin_tests` -> `2 passed in 2.04s`).
- **Stage 3 Live `APIRuntime` Activation**: Registered `plugin.cortensor_node_health.check_latency`; smoke call `{"latencies": [120.0, 260.0, 410.0, 520.0]}` -> `{"status": "healthy", "p95": 520.0}`; manifest stamped `"verified": true`.
- **Stage 4 Memory & Posture**: `MemoryBundle` `memory_bundle.v1` roundtrip (`item_count=1`), `runtime_mode="brain"`, `106` built-in tools.

## Quickstart (Windows / Linux / macOS)

### 1. Create Environment & Install

**Windows PowerShell:**
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

**Linux / macOS (POSIX):**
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

**Linux / macOS:**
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

# Live LLM self-healing run (uses .env)
.\.venv\Scripts\python.exe -m minion_forge forge --mode live --slug cortensor_node_health --goal "Build a Cortensor node health and p95 latency monitor plugin" --save-sample

# View 10-block audit & sample replay
.\.venv\Scripts\python.exe -m minion_forge audit
.\.venv\Scripts\python.exe -m minion_forge replay
```

**Linux / macOS:**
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

**Linux / macOS:**
```bash
.venv/bin/python -m minion_forge ui
```

Open `http://127.0.0.1:8765` to explore all 4 tabs:
1. **Trace & Self-Healing** (5-stage SVG workflow, attempt history, `ALLOW`/`DENY` audit log with `[SYNTHETIC]` markers for `echo` runs)
2. **Forged Plugin & Live Activation** (fresh `APIRuntime` smoke output, `pytest` output, AST safety status, generated files)
3. **10-Block Windows Audit** (`10/10 PASS` summary + 5 reproducible engineering findings)
4. **Upstream PR (#940)** (patch guide + live unified diff from `patches/openminion_pr_940.patch`)

## Documentation & Audit Reports

- [`BUILDING_BLOCKS_TESTED.md`](./BUILDING_BLOCKS_TESTED.md) — 10-building-block verification matrix (`runs/audit_report.json`)
- [`WHAT_WE_LEARNED.md`](./WHAT_WE_LEARNED.md) — Windows 11 & OpenMinion `0.1.25` engineering findings (`BUG-INDENT-STRIP-0125`, `openminiond` lock, `#940`, `#949`, latency amplification)
- [`patches/OPENMINION_PR_940_GUIDE.md`](./patches/OPENMINION_PR_940_GUIDE.md) — Scope & Non-Goals matrix and PR steps for `OpenMinion/openminion#940`
- [`STATUS.md`](./STATUS.md) — Current capabilities, test coverage, and known limitations (`v0.3.0`)
- [`RELEASE.md`](./RELEASE.md) — `v0.3.0`, `v0.2.0`, and `v0.1.0` changelog
- [`DORAHACKS_SUBMISSION.md`](./DORAHACKS_SUBMISSION.md) — DoraHacks copy, GitHub/PR placement checklist, & demo guide
