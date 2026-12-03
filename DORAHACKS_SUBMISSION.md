# Cortensor Hackathon #5 — DoraHacks Submission & Demo Guide (`v0.3.0`)

## 1. DoraHacks Submission Copy (Ready to Paste)

### Project Name
`MinionForge`

### One-Line Tagline
A self-healing OpenMinion `0.1` dynamic plugin forge with strict AST allowlist guards (for both plugin and test code), pre-write approval gates, real `subagent()` verifier execution, live `APIRuntime` activation, 10-block Windows 11 audit, upstream `#940` PR mitigation, and CSRF-hardened Web Studio.

### Summary & OpenMinion `0.1.25` SDK Integration
**MinionForge (`v0.3.0`)** turns a natural-language Cortensor builder goal into a verified, live-tested OpenMinion local manifest plugin (`<slug>.manifest.json`, `<slug>.py` with `REGISTRAR = build_registrar(...)`, `SKILL.md`, and `test_<slug>.py`) through a **5-stage self-healing OpenMinion `0.1.25` workflow**:

1. **Stage 0 — Streamed Runtime Intake (`APIRuntime.submit_turn` + `RuntimeTurnHandle.stream`)**: Streams `openminion.turn-stream.v1` `TurnChunk` events and extracts a concise plugin intent summary.
2. **Stage 1A / 1B — Dynamic LLM Authoring, AST Allowlist Pre-Check & Pre-Write Approval Gate**:
   - In `live` mode, OpenMinion's `Author Agent` drafts original `<slug>.py` and `test_<slug>.py` code in memory.
   - `safety.py` runs strict static AST allowlist and `plugin.<slug>.*` contract checks across **both** files **before** touching disk (defense-in-depth static pre-check, not an OS container sandbox).
   - Stage 1B requires `approval_callback` `ALLOW` (`--interactive-approve` prompts stdin; `policy_auto` runs policy confirmation; `DENY` halts before disk write or `pytest`).
   - Post-approval `pytest` executes with API-key env vars stripped and timeout enforcement; failures trigger fresh self-healing repair sessions (verified live in `runs/sample_trace.json`: `forge-66282108c2` caught `NameError: name 'math' is not defined` on Attempt 1 and repaired + passed `2 passed in 2.05s` on Attempt 2).
3. **Stage 2 — Real `subagent()` Verifier + Permission Boundary Probe**: Invokes `subagent()` + `Handoff` with allowlisted tools (`check_plugin_safety`, `validate_plugin_manifest`, `run_plugin_tests`, `probe_permission_boundary`), records real verifier tool execution in `tool_audit_sink` (no Stage 1 state copying), and verifies unauthorized dangerous tool calls are blocked (`DENY` -> `"default: Confirmation denied. The action was not run."`).
4. **Stage 3 — Live `APIRuntime` Plugin Activation & Manifest Verification Stamp**: Loads the bundle into a fresh `APIRuntime(enabled_plugins=[slug])`, calls `plugin.cortensor_node_health.check_latency` via `ToolRegistry` (`{"latencies": [120.0, 260.0, 410.0, 520.0]}` -> `{"status": "healthy", "p95": 520.0}`), and stamps `provenance.verified = true`.
5. **Stage 4 — Memory Portability, Redaction & Web Studio (`MemoryBundle` + `runtime_posture`)**: Roundtrips run state via `MemoryBundle` (`memory_bundle.v1`), snapshots posture (`106` built-in tools), scrubs secrets and local paths (`redact_secrets` + `redact_paths`), and renders everything in a CSRF-hardened 4-tab Web Studio.

### Building Blocks Tested & Key Upstream Contributions
- **10/10 Building Blocks Audited on Windows 11** (`scripts/audit_building_blocks.py` -> `runs/audit_report.json`): `10/10 PASS` (`7` clean, `3` blocks with `5` documented findings).
- **Upstream PR Mitigation for `OpenMinion/openminion#940`**: Included in [`patches/openminion_pr_940.patch`](./patches/openminion_pr_940.patch) ([`patches/OPENMINION_PR_940_GUIDE.md`](./patches/OPENMINION_PR_940_GUIDE.md)), implementing `@wireindevice`'s interactive process-owned `cp936`/`cp1252` TTY boundary (covering bare `_run_no_handler` and `--jsonl` error exits) + atomic `ensure_ascii=True` JSON fallback while intentionally keeping piped streams strict (`6 passed`).
- **Actionable Upstream Findings** (documented in `WHAT_WE_LEARNED.md`):
  1. `BUG-INDENT-STRIP-0125`: `_sanitize_visible_assistant_text()` (`message_payloads.py:93`) strips leading indentation on primary assistant text replies (affecting `message_payloads.py:210` and `ollama/adapter.py:307`).
  2. `FINDING-WIN32-ONESHOT-DAEMON`: Proved `APIRuntime.close()` closes `artifact/index.db` cleanly; Windows `WinError 32` comes from `openminion --no-interactive run` leaving daemon `openminiond` alive unless `--runtime-source inproc` is passed.
  3. `OBS-LLM-CALL-AMPLIFICATION` (`7–8` completions per 1-tool turn) & intermittent `[act] closure judgment unavailable` prose replies.
  4. Reproduced `#949` (`subagent()` drops `parent.agent_id`).

---

## 2. Demo Video Recording Script (~2 Minutes, 1–5 min requirement)

Record at 1080p or 720p (`demo.mp4` or unlisted YouTube/Loom). **NEVER open `.env` on camera.**

### Scene 1 (0:00 – 0:25): Automated Tests, Audit & Live Sample Replay
```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m minion_forge audit
.\.venv\Scripts\python.exe -m minion_forge replay
```
Highlight `10 passed`, `10/10 [PASS]` blocks (`5` findings), and `forge-66282108c2` (`authored_by: "llm_dynamic"`, `verifier_executed: true`).

### Scene 2 (0:25 – 1:35): Walk Through the 4-Tab Web Studio
```powershell
.\.venv\Scripts\python.exe -m minion_forge ui
```
Open `http://127.0.0.1:8765` in Chrome:
1. **Tab 1 — Trace & Self-Healing**: Select `forge-66282108c2 [live · llm_dynamic]` and show Attempt #1 failing `NameError` -> Attempt #2 self-healing + `PASS`, plus real provider `ALLOW` (`commit_staged_plugin_bundle`) and `DENY` (`probe_permission_boundary`).
2. **Tab 2 — Forged Plugin & Live Activation**: Show `Stage 2 Verifier Tools` (`check_plugin_safety`, `validate_plugin_manifest`, `run_plugin_tests` -> `2 passed in 2.04s`), `Live APIRuntime Activation` (`{"status": "healthy", "p95": 520.0}`), `"verified": true` in `manifest.json`, and the LLM-authored code.
3. **Tab 3 — 10-Block Windows Audit**: Show all 10 `PASS` blocks + `5` engineering findings.
4. **Tab 4 — Upstream PR (#940)**: Show the Scope & Non-Goals notes + unified diff patch.

### Scene 3 (1:35 – 2:00): Quick Interactive Demo & Timing Note
- Run preset **`Proof-of-Inference Consensus Checker`** in fast offline **`echo` mode** (~2–3s) to demonstrate instant workflow + `[SYNTHETIC]` approval-label transparency without waiting 3–5 minutes for a multi-attempt `live` LLM call on camera (or mention that live `glm-4-flash` authoring + real subagent verification runs in ~4.5 min as captured in `forge-66282108c2`).

---

## 3. GitHub & Hackathon Submission Steps

1. **Repo 1 (`chenhan007212/minion-forge`)**: Create an empty public repo on GitHub and push `minion-forge/` (`git status` confirms `.env`, `.venv/`, and `runs/forge-*.json` are excluded).
2. **PR 1 (`cortensor/community-projects`)**: Fork `https://github.com/cortensor/community-projects`, create a working branch per its `CONTRIBUTING.md`, copy `minion-forge/` to **`apps/minion-forge/`** (note `apps/minion-forge/LICENSE.md` is already included; merge the project metadata block from `PROJECTS.yml` into the fork's root `PROJECTS.yml`), and open the PR:
   `[Hackathon #5] feat(apps): add minion-forge (v0.3.0, MIT, openminion==0.1.25)`
3. **PR 2 Bonus (`OpenMinion/openminion#940`)**: Follow [`patches/OPENMINION_PR_940_GUIDE.md`](./patches/OPENMINION_PR_940_GUIDE.md) — **check whether upstream's active PR base branch on GitHub is `dev` or `main` before opening the PR** — then push `fix/windows-console-encoding-940` from `../openminion-upstream`.
4. **DoraHacks Form (`https://dorahacks.io/hackathon/2418/detail`)**: Submit project link, PR links, 2-minute demo video link, and your **OKX Web3 EVM `0x...` wallet address** (never a CEX deposit address).
