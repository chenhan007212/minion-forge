"""CLI entrypoint for MinionForge."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any, Sequence

from minion_forge.config import (
    DEFAULT_AUDIT_REPORT_PATH,
    DEFAULT_RUNS_DIR,
    DEFAULT_SAMPLE_TRACE_PATH,
    redact_paths,
)
from minion_forge.exporter import ExportError, export_plugin_bundle
from minion_forge.ui.server import serve_studio
from minion_forge.workflow import list_saved_traces, run_forge_workflow


def _format_cli_path(raw_path: str) -> str:
    """Display workspace-relative paths cleanly and redact host prefixes otherwise."""
    try:
        rel = Path(raw_path).resolve().relative_to(Path.cwd().resolve())
        return "." if rel == Path(".") else f"./{rel.as_posix()}"
    except (OSError, ValueError):
        return redact_paths(raw_path)


def _sanitize_cli_export_summary(summary: dict[str, Any]) -> dict[str, Any]:
    """Strip host-specific absolute paths from CLI export stdout summaries."""
    sanitized = dict(summary)
    if "output_path" in sanitized:
        sanitized["output_path"] = _format_cli_path(str(sanitized["output_path"]))
    if "bundle_dir" in sanitized:
        sanitized["bundle_dir"] = _format_cli_path(str(sanitized["bundle_dir"]))
    if isinstance(sanitized.get("files"), list):
        slug = str(sanitized.get("plugin_slug") or "").strip("/")
        sanitized["files"] = [
            f"{slug}/{Path(str(item)).name}" if slug else Path(str(item)).name
            for item in sanitized["files"]
        ]
    return sanitized


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="minion-forge",
        description="MinionForge — OpenMinion 0.1 plugin forge, Windows audit & verification studio",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    forge_p = sub.add_parser("forge", help="Run the 5-stage self-healing MinionForge OpenMinion workflow")
    forge_p.add_argument("--goal", required=True, help="Builder goal for the forged plugin")
    forge_p.add_argument("--slug", default=None, help="Optional snake_case plugin slug")
    forge_p.add_argument("--mode", choices=["auto", "live", "echo"], default="auto")
    forge_p.add_argument("--model", default=None, help="Override model name")
    forge_p.add_argument("--base-url", default=None, help="Override OpenAI-compatible base URL")
    forge_p.add_argument("--runs-dir", default=str(DEFAULT_RUNS_DIR))
    forge_p.add_argument("--save-sample", action="store_true", help="Also write runs/sample_trace.json on completion")
    forge_p.add_argument(
        "--interactive-approve",
        action="store_true",
        help="Prompt on stdin for explicit human ALLOW/DENY before writing & verifying forged code",
    )

    audit_p = sub.add_parser("audit", help="Display the 10-block OpenMinion Windows audit summary")
    audit_p.add_argument("--report-path", default=str(DEFAULT_AUDIT_REPORT_PATH))

    ui_p = sub.add_parser("ui", help="Launch the zero-dependency MinionForge Web Studio")
    ui_p.add_argument("--host", default="127.0.0.1")
    ui_p.add_argument("--port", type=int, default=8765)
    ui_p.add_argument("--runs-dir", default=str(DEFAULT_RUNS_DIR))

    replay_p = sub.add_parser("replay", help="Print a saved sanitized MinionForge trace summary")
    replay_p.add_argument("--trace", default=str(DEFAULT_SAMPLE_TRACE_PATH))
    replay_p.add_argument("--runs-dir", default=str(DEFAULT_RUNS_DIR))

    export_p = sub.add_parser("export", help="Export a verified OpenMinion plugin bundle to a directory or .zip archive")
    export_p.add_argument("--run-id", required=True, help="Completed MinionForge run_id to export")
    export_p.add_argument("--out", required=True, help="Destination plugin root directory or .zip file path")
    export_p.add_argument("--runs-dir", default=str(DEFAULT_RUNS_DIR))

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "forge":
        approval_mode = "interactive" if args.interactive_approve else "policy_auto"
        try:
            artifacts = run_forge_workflow(
                goal=args.goal,
                mode=args.mode,
                plugin_slug=args.slug,
                model_override=args.model,
                base_url_override=args.base_url,
                runs_dir=Path(args.runs_dir),
                save_as_sample=args.save_sample,
                approval_mode=approval_mode,
            )
        except Exception as exc:
            print(f"minion-forge: forge failed: {exc}", file=sys.stderr)
            return 1

        if artifacts.trace.get("status") == "approval_cancelled_eof":
            print("minion-forge: approval cancelled (EOF)", file=sys.stderr)
            return 2

        print(
            json.dumps(
                {
                    "run_id": artifacts.run_id,
                    "version": artifacts.trace.get("version", "0.3.1"),
                    "status": artifacts.trace.get("status"),
                    "mode": artifacts.trace["settings"]["mode"],
                    "model": artifacts.trace["settings"]["model"],
                    "plugin_slug": artifacts.trace["plugin_slug"],
                    "authored_by": artifacts.trace.get("authored_by"),
                    "approved": artifacts.trace.get("approved"),
                    "approval_policy": artifacts.trace.get("approval_policy"),
                    "attempts_count": len(artifacts.trace.get("attempts", [])),
                    "verification": artifacts.trace["verification"],
                    "live_activation": artifacts.trace.get("live_activation"),
                    "trace_path": artifacts.trace["memory_bundle_path"].replace("_memory_bundle.json", "_trace.json"),
                },
                indent=2,
                ensure_ascii=True,
            )
        )
        ver = artifacts.trace["verification"]
        ok = (
            artifacts.trace.get("status") == "completed"
            and ver["manifest_ok"]
            and ver["pytest_ok"]
            and ver.get("live_plugin_loaded", False)
        )
        return 0 if ok else 1

    if args.command == "audit":
        report_path = Path(args.report_path)
        if not report_path.exists():
            print(
                f"Audit report not found at {report_path}. Run scripts/audit_building_blocks.py first.",
                file=sys.stderr,
            )
            return 1
        data = json.loads(report_path.read_text(encoding="utf-8"))
        print(
            f"OpenMinion {data.get('openminion_version')} on {data.get('platform')} "
            f"(Python {data.get('python_version')})"
        )
        for block in data.get("blocks", []):
            print(f"  [{block['status']}] {block['block']}")
        print(f"Findings ({len(data.get('findings', []))}):")
        for finding in data.get("findings", []):
            print(f"  - {finding['id']} ({finding['severity']}): {finding['title']}")
        return 0

    if args.command == "ui":
        serve_studio(host=args.host, port=args.port, runs_dir=Path(args.runs_dir))
        return 0

    if args.command == "replay":
        trace_path = Path(args.trace)
        if trace_path.exists():
            data = json.loads(trace_path.read_text(encoding="utf-8"))
            print(
                json.dumps(
                    {
                        "run_id": data.get("run_id"),
                        "version": data.get("version"),
                        "status": data.get("status"),
                        "authored_by": data.get("authored_by"),
                        "approval_policy": data.get("approval_policy"),
                        "goal": data.get("goal"),
                        "settings": data.get("settings"),
                        "verification": data.get("verification"),
                        "stages": [s.get("stage") for s in data.get("timeline", [])],
                    },
                    indent=2,
                    ensure_ascii=True,
                )
            )
            return 0
        traces = list_saved_traces(Path(args.runs_dir))
        print(f"Found {len(traces)} saved traces.")
        return 0

    if args.command == "export":
        try:
            summary = export_plugin_bundle(
                runs_dir=Path(args.runs_dir),
                run_id=args.run_id,
                out_path=Path(args.out),
            )
        except (ExportError, OSError) as exc:
            print(f"minion-forge: export failed: {redact_paths(str(exc))}", file=sys.stderr)
            return 1
        print(json.dumps(_sanitize_cli_export_summary(summary), indent=2, ensure_ascii=True))
        return 0

    return 1
