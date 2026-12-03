# Cortensor Hackathon #5 — DoraHacks Submission & Demo Guide (`v0.3.1`)

## 1. DoraHacks Submission Copy (Ready to Paste)

### Project Name
`MinionForge`

### One-Line Tagline
A self-healing OpenMinion `0.1` dynamic plugin forge with deterministic contract test harness isolation, best-effort AST static pre-checks, pre-write human approval gates, real `subagent()` verifier execution, live `APIRuntime` activation, 10-block Windows 11 audit, upstream `#940` PR mitigation, and CSRF-hardened Web Studio.

### Summary & OpenMinion `0.1.25` SDK Integration
**MinionForge (`v0.3.1`)** turns a natural-language Cortensor builder goal into a verified, live-tested OpenMinion local manifest plugin (`<slug>.manifest.json`, `<slug>.py` with `REGISTRAR = build_registrar(...)`, `SKILL.md`, deterministic `test_<slug>.py`, and non-executable `llm_suggested_tests.py.txt`) through a **5-stage self-healing OpenMinion `0.1.25` workflow**:

1. **Stage 0 — Streamed Runtime Intake (`APIRuntime.submit_turn` + `RuntimeTurnHandle.stream`)**: Streams `openminion.turn-stream.v1` `TurnChunk` events and extracts a concise plugin intent summary.
2. **Stage 1A / 1B — Dynamic LLM Authoring, Best-Effort AST Pre-Check, Pre-Write Approval Gate & Deterministic Test Harness**:
   - In `live` mode, OpenMinion's `Author Agent` drafts original `<slug>.py` and suggested test code in memory.
   - `safety.py` performs a best-effort static AST pre-check across **both** files **before** touching disk *(explicitly scoped as a bypassable static pre-check in CPython, not an OS security boundary)*.
   - Stage 1B requires `approval_callback` `ALLOW` (`--interactive-approve` prompts on `stdin` for human sign-off; default `policy_auto` runs non-interactive policy confirmation; `DENY` or `stdin` `EOF` halts before disk write or `pytest`).
   - LLM-authored `test_code` is **never auto-executed** — it is written only as non-executable review text (`llm_suggested_tests.py.txt`), while `pytest` runs MinionForge's deterministic `# MINIONFORGE_TRUSTED_TEST_HARNESS` contract harness in an API-key-stripped subprocess with timeout protection (supporting positional, keyword-only, and `async def` tools, and enforcing numeric metric output on latency/p95 plugins; verified live in `runs/sample_trace.json`: `forge-8b74960ab6` passed `2 passed in 2.08s`).
3. **Stage 2 — Real `subagent()` Verifier + Permission Boundary Probe**: Invokes `subagent()` + `Handoff` with allowlisted tools (`check_plugin_safety`, `validate_plugin_manifest`, `run_plugin_tests`, `probe_permission_boundary`), records real verifier tool execution in `tool_audit_sink` (no Stage 1 copying), and confirms dangerous tool calls are blocked (`DENY` -> `"default: Confirmation denied. The action was not run."`).
4. **Stage 3 — Live `APIRuntime` Plugin Activation & Manifest Verification Stamp**: Loads the checksum-stamped bundle into a fresh `APIRuntime(enabled_plugins=[slug])`, performs a `ToolRegistry` lookup (`rt.tools.get(...)`) + direct handler smoke invocation (`plugin.cortensor_node_health.check_health` with `{"p95": 0.67}` -> `{"status": "healthy", "p95_ms": 0.67}`), and stamps `provenance.verified = true` (`"by": "minion-forge-v0.3.1"`).
5. **Stage 4 — Memory Portability, Redaction & Web Studio (`MemoryBundle` + `runtime_posture`)**: Roundtrips run state via `MemoryBundle` (`memory_bundle.v1`), snapshots posture (`106` built-in tools), scrubs secrets and local paths (`redact_secrets` + `redact_paths`), and renders everything in a CSRF-hardened 4-tab Web Studio.

### Building Blocks Tested & Key Upstream Contributions
- **10/10 Building Blocks Audited on Windows 11** (`scripts/audit_building_blocks.py` -> `runs/audit_report.json`): `10/10 PASS` (`7` clean, `3` blocks with `5` documented findings).
- **Upstream PR Mitigation for `OpenMinion/openminion#940`**: Included in [`patches/openminion_pr_940.patch`](./patches/openminion_pr_940.patch) ([`patches/OPENMINION_PR_940_GUIDE.md`](./patches/OPENMINION_PR_940_GUIDE.md)), implementing `@wireindevice`'s interactive process-owned `cp936`/`cp1252` TTY boundary (covering `parse_args`, bare `_run_no_handler`, handlers, and error exits) + lossless `ensure_ascii=True` JSON fallback on standard `io.TextIOWrapper` streams while intentionally keeping piped streams strict (`8 passed`, `git apply --check` clean).
- **Actionable Upstream Findings** (documented in `WHAT_WE_LEARNED.md`):
  1. `BUG-INDENT-STRIP-0125`: `_sanitize_visible_assistant_text()` (`message_payloads.py:93`) strips leading indentation on primary assistant text replies (affecting `message_payloads.py:210` and `ollama/adapter.py:307`).
  2. `FINDING-WIN32-ONESHOT-DAEMON`: Proved `APIRuntime.close()` closes `artifact/index.db` cleanly; Windows `WinError 32` comes from `openminion --no-interactive run` leaving daemon `openminiond` alive unless `--runtime-source inproc` is passed.
  3. `OBS-LLM-CALL-AMPLIFICATION` (`8` completions / `27.3s hybrid`, `29.0s native`) & intermittent `[act] closure judgment unavailable` prose replies.
  4. Reproduced `#949` (`subagent()` drops `parent.agent_id`).

---

## 2. Demo Video Recording Script (~2 Minutes, 1–5 min requirement)

Record at 1080p or 720p (`demo.mp4` or unlisted YouTube/Loom). **NEVER open `.env` on camera.**

### Scene 1 (0:00 – 0:25): Automated Tests, Audit & Live Interactive Sample Replay
```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m minion_forge audit
.\.venv\Scripts\python.exe -m minion_forge replay
```
Highlight `11 passed`, `10/10 [PASS]` blocks (`5` findings), and `forge-8b74960ab6` (`authored_by: "llm_dynamic"`, `approval_policy: "interactive"`, `verifier_executed: true`, `smoke_output: {"status": "healthy", "p95_ms": 0.67}`).

### Scene 2 (0:25 – 1:35): Walk Through the 4-Tab Web Studio
```powershell
.\.venv\Scripts\python.exe -m minion_forge ui
```
Open `http://127.0.0.1:8765` in Chrome:
1. **Tab 1 — Trace & Self-Healing**: Select `forge-8b74960ab6 [live · llm_dynamic]` and show Stage 0 -> Stage 4 timeline, Attempt #1 `ALLOW`, Stage 2 `DENY` (`probe_permission_boundary`), and transparent `author_turn_closure: "unavailable"` + `verification_note`.
2. **Tab 2 — Forged Plugin & Live Activation**: Show `Stage 2 Verifier Tools` (`check_plugin_safety`, `validate_plugin_manifest`, `run_plugin_tests` -> `2 passed in 2.08s`), `Live APIRuntime Activation` (`{"status": "healthy", "p95_ms": 0.67}`), `"verified": true` in `manifest.json`, deterministic `test_cortensor_node_health.py` (`# MINIONFORGE_TRUSTED_TEST_HARNESS`), and review-only `llm_suggested_tests.py.txt`.
3. **Tab 3 — 10-Block Windows Audit**: Show all 10 `PASS` blocks + `5` engineering findings (`27.3s hybrid / 29.0s native`).
4. **Tab 4 — Upstream PR (#940)**: Show the Scope & Non-Goals notes + unified diff patch (`8 passed`).

### Scene 3 (1:35 – 2:00): Quick Interactive Gate & Offline Run Demo
- In terminal, run `--mode echo --interactive-approve` answering `n` to demonstrate zero residual files on deny, then click preset **`Proof-of-Inference Consensus Checker`** in fast offline **`echo` mode** (~2–3s) in Studio to demonstrate instant workflow + `[SYNTHETIC]` label transparency.

---

## 3. GitHub & Hackathon Submission Steps (Safe `git archive` Flow)

1. **Repo 1 (`chenhan007212/minion-forge`)**: Create an empty public repo on GitHub and push `minion-forge/` (`git status` confirms `.env`, `.venv/`, and `runs/forge-*.json` are untracked).
2. **PR 1 (`cortensor/community-projects`) — NEVER use `cp -r` (which risks copying `.env`/`.venv`!)**:
   - Fork `https://github.com/cortensor/community-projects` on GitHub.
   - Follow its branch flow: create developer branch `dev-chenhan007212` from `main`, create a feature branch, export **tracked files only** via `git archive` (run from inside your local `minion-forge` repository directory), merge back into `dev-chenhan007212`, and open the PR from `dev-chenhan007212` -> `cortensor/community-projects:main`:
     ```powershell
     $FORK_DIR = (Resolve-Path "..\community-projects").Path
     mkdir "$FORK_DIR\apps\minion-forge"
     git archive HEAD | tar -x -C "$FORK_DIR\apps\minion-forge"
     ```
   - Keep `apps/minion-forge/PROJECTS.yml` and `apps/minion-forge/LICENSE.md` matching the `apps/hello-world-bot/` template inside `cortensor/community-projects` (`main` currently has no root `PROJECTS.yml`); verify `.env` is absent with `git status --short`, and ask maintainers in the PR description whether a root `PROJECTS.yml` entry is needed before adding one.
   - Suggested PR title: `[Hackathon #5] feat(apps): add minion-forge (v0.3.1, MIT, openminion==0.1.25)`
3. **PR 2 Bonus (`OpenMinion/openminion#940`)**: Follow [`patches/OPENMINION_PR_940_GUIDE.md`](./patches/OPENMINION_PR_940_GUIDE.md) — **check whether upstream's active PR base branch on GitHub is `dev` or `main` before opening the PR** — then push `fix/windows-console-encoding-940` (`bc4b0fb`) from `../openminion-upstream`.
4. **DoraHacks Form (`https://dorahacks.io/hackathon/2418/detail`)**: Submit project link, PR links, 2-minute demo video link, and your **OKX Web3 EVM `0x...` wallet address** (never a CEX deposit address).
