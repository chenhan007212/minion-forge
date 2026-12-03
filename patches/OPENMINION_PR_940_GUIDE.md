# Upstream PR Guide — `OpenMinion/openminion#940`

## Recommended PR Title
`fix(cli): add interactive TTY encoding boundary and lossless JSON fallback (refs #940)`

*(Note: This is a targeted partial mitigation for process-owned interactive TTYs and machine JSON/JSONL output following `@wireindevice`'s triage guidance on [#940](https://github.com/OpenMinion/openminion/issues/940). It intentionally leaves redirected pipes and explicit operator encoding settings strict.)*

## Summary of Changes (`patches/openminion_pr_940.patch`)

1. **Process-owned interactive TTY boundary (`src/openminion/cli/main.py`)**:
   - Adds `_has_explicit_operator_encoding()` (`PYTHONIOENCODING` non-empty, or `PYTHONUTF8` non-empty and not `"0"`) and `_argv_requests_machine_output()` (pre-scans tokens before `"--"` for `--json`/`--jsonl`).
   - Wraps argument parsing (`parser.parse_args(argv)` + `--add-dir` validation), the bare `handler is None` interactive path (`_run_no_handler`), AND normal handler dispatch + error-exit reporting (`parser.exit`, `KeyboardInterrupt`, `_unexpected_error_exit`) inside `_process_terminal_output_boundary(owns_process=..., machine_output=...)`.
   - Only sets temporary `errors="replace"` on `stdout`/`stderr` when `owns_process=True`, `machine_output=False` (`--json` and `--jsonl` unset), no explicit operator encoding is configured, `stream.isatty()` is `True`, `encoding` is non-UTF-8 (e.g. `cp936` / `cp1252`; both `utf-*` and `utf8` aliases are treated as UTF-8), and `errors == "strict"`. Degrades gracefully if `.reconfigure` is missing or raises `AttributeError`, and restores `errors="strict"` in `finally`.
   - Updates `_unexpected_error_exit` so `--jsonl` failures emit valid single-line JSON without falling back to human prose.
2. **Pre-encoded lossless JSON fallback (`src/openminion/cli/presentation/json_output.py`)**:
   - In `print_json_payload`, encodes the rendered JSON string against `target.encoding` in memory first when `ensure_ascii=False`. On `UnicodeEncodeError`, re-renders with `ensure_ascii=True` **before** writing any bytes to `target`, preventing partial-write JSON corruption on standard `io.TextIOWrapper` streams (custom stream implementations that write mid-flush are outside standard wrapper scope).
3. **Changelog & Focused Tests (`CHANGELOG.md`, `tests/cli/test_terminal_output_encoding.py`)**:
   - Adds an `Unreleased` changelog bullet (`Refs #940`).
   - Adds **7 unit + integration tests** (+1 existing CLI contract test = **`8 passed`**) covering: `cp936`/`cp1252` TTY replacement on `stdout` + `stderr`, strict preservation on non-TTY pipes and `owns_process=False` embedded calls, mixed streams (`stdout` TTY + `stderr` pipe), `PYTHONIOENCODING` / `PYTHONUTF8=1` / `PYTHONUTF8=0`, `parse_args` invalid-choice emoji + bare `_run_no_handler` + error-exit + `--jsonl` error output, missing/`AttributeError` `.reconfigure` streams, lossless `cp936` JSON fallback, and real `subprocess` `python -m openminion --no-interactive version --json` invocation.

## Scope & Non-Goals Matrix

| Scenario | Behavior | Reason |
| --- | --- | --- |
| Process-owned interactive `cp936` / `cp1252` TTY (`main(..., owns_process=True)`) | Protected (`errors="replace"` during CLI turn, restored to `"strict"`) | Prevents crashes on console symbols/emoji without mutating persisted data |
| `--json` / `--jsonl` output (including `--jsonl` internal error) | Lossless `ensure_ascii=True` JSON fallback | Preserves valid machine-readable RFC 8259 output without partial writes |
| Non-TTY redirected/piped stream (`isatty() == False`) | **Stays strict** (raises `UnicodeEncodeError` if unencodable) | Intentional non-goal per maintainer triage; set `PYTHONUTF8=1` for UTF-8 pipes |
| Embedded caller (`main(..., owns_process=False)`) | **Stays strict** | Avoids mutating host process stdio |
| Explicit `PYTHONIOENCODING` or `PYTHONUTF8=1` | **Stays strict** | Respects operator configuration (`PYTHONUTF8=0` still enables TTY boundary) |

## How to Submit the PR
1. Fork `https://github.com/OpenMinion/openminion` on GitHub (uncheck *"Copy the `main` branch only"* so `dev` is also copied to your fork; target base branch is **`dev`**, verified across active upstream PRs `#970`–`#981`).
2. Push local branch `fix/windows-console-encoding-940` (rebased onto `origin/dev` `f0b2fa2`) from `../openminion-upstream` to your fork:
   ```powershell
   cd C:\Users\<USER>\.gemini\antigravity\scratch\cortensor-hackathon-5\openminion-upstream
   git remote add fork https://github.com/chenhan007212/openminion.git
   git push -u fork fix/windows-console-encoding-940
   ```
3. Open the PR on GitHub targeting **`base: dev`** <- **`compare: chenhan007212:fix/windows-console-encoding-940`**, include the **Scope & Non-Goals** table above, and paste the test output (`8 passed` across `test_terminal_output_encoding.py` and `test_cli_main_signature_contract.py`).
