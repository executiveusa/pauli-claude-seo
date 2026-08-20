#!/usr/bin/env python3
"""Portable any-agent entry point for Pauli SEO.

This wrapper intentionally does not depend on Claude Code. It orchestrates the
existing managed runtime and emits one canonical JSON envelope. Missing or
credential-gated measurements are recorded as failures/unknowns rather than
invented.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
RUNTIME = ROOT / "scripts" / "runtime.py"
REPO = "executiveusa/pauli-claude-seo"
SPECIALISTS = [
    "technical", "content", "schema", "geo", "local", "sxo", "images",
    "sitemap", "performance", "backlinks", "competitors", "google"
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def domain_of(url: str) -> str:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("url must be a public http/https URL")
    return parsed.netloc.lower()


def run_runtime(args: list[str]) -> tuple[int, str, str]:
    proc = subprocess.run(
        [sys.executable, str(RUNTIME), *args],
        cwd=str(ROOT),
        text=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def parse_json_or_text(text: str):
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"raw_output": text}


def execute_step(name: str, script: str, args: list[str], commands: list[str]):
    cmd = ["run", script, *args]
    commands.append("python scripts/runtime.py " + " ".join(cmd))
    code, out, err = run_runtime(cmd)
    if code != 0:
        return None, {
            "tool": name,
            "status": "FAILED",
            "reason": err or out or f"exit code {code}",
        }
    return parse_json_or_text(out), None


def doctor() -> int:
    code, out, err = run_runtime(["doctor", "--json"])
    if out:
        print(out)
    if err:
        print(err, file=sys.stderr)
    return code


def plan(url: str) -> int:
    domain = domain_of(url)
    payload = {
        "url": url,
        "domain": domain,
        "repo": REPO,
        "universal_baseline": [
            "doctor", "render", "on_page", "sitemap", "pagespeed_mobile",
            "pagespeed_desktop", "drift_baseline"
        ],
        "recommended_specialists": SPECIALISTS,
        "rule": "SEO is an evidence generator; business diagnosis decides prescription.",
    }
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


def audit(url: str, out_path: str | None) -> int:
    domain = domain_of(url)
    started = now()
    commands: list[str] = []
    failures: list[dict] = []
    measured: dict = {}

    code, doctor_out, doctor_err = run_runtime(["doctor", "--json"])
    commands.append("python scripts/runtime.py doctor --json")
    doctor_payload = parse_json_or_text(doctor_out)
    measured["runtime"] = doctor_payload
    if code != 0:
        failures.append({
            "tool": "runtime_doctor",
            "status": "UNAVAILABLE",
            "reason": doctor_err or "runtime setup required",
        })

    # Keep these calls aligned with the existing scripts' real CLI contracts.
    # Each structured-capable script is explicitly asked for JSON so agent
    # callers never have to scrape human terminal output.
    steps = [
        ("render", "render_page.py", [url, "--mode", "auto", "--json"]),
        ("on_page", "parse_html.py", [url, "--json"]),
        ("sitemap", "sitemap_discovery.py", [url, "--json"]),
        ("pagespeed_mobile", "pagespeed_check.py", [url, "--strategy", "mobile", "--json"]),
        ("pagespeed_desktop", "pagespeed_check.py", [url, "--strategy", "desktop", "--json"]),
        ("drift_baseline", "drift_baseline.py", [url]),
    ]

    if code == 0:
        for name, script, args in steps:
            result, failure = execute_step(name, script, args, commands)
            if failure:
                failures.append(failure)
                measured[name] = None
            else:
                measured[name] = result
    else:
        for name, _, _ in steps:
            measured[name] = None

    unavailable = [
        "Google Search Console metrics require authorized credentials",
        "GA4 metrics require authorized credentials",
        "GBP/Maps intelligence may require configured provider access",
        "Ahrefs/DataForSEO/SE Ranking/Profound enrichments require their own configured accounts",
    ]

    status = "PASS" if not failures else ("PARTIAL" if any(v is not None for v in measured.values()) else "BLOCK")
    finished = now()
    payload = {
        "schema_version": "1.0.0",
        "run_id": "seo_" + uuid.uuid4().hex[:12],
        "domain": domain,
        "url": url,
        "status": status,
        "profile": "auto",
        "generated_at": finished,
        "measured": measured,
        "findings": [],
        "evidence": [
            {
                "source": url,
                "status": "VERIFIED" if status != "BLOCK" else "UNKNOWN",
                "retrieved_at": finished,
                "details": "Deterministic baseline audit envelope; specialist synthesis is a separate agent layer.",
            }
        ],
        "unknowns": unavailable,
        "tool_failures": failures,
        "credential_requirements": ["google", "maps", "backlinks", "analytics"],
        "artifacts": [],
        "recommended_specialists": SPECIALISTS,
        "receipt": {
            "repo": REPO,
            "repo_commit": None,
            "commands": commands,
            "credential_classes": [],
            "started_at": started,
            "finished_at": finished,
        },
    }

    rendered = json.dumps(payload, indent=2, sort_keys=True)
    if out_path:
        destination = Path(out_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
        print(str(destination))
    else:
        print(rendered)
    return 0 if status in {"PASS", "PARTIAL"} else 3


def main() -> int:
    parser = argparse.ArgumentParser(prog="pauli-seo", description="Portable Pauli SEO any-agent interface")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    p_plan = sub.add_parser("plan")
    p_plan.add_argument("url")
    p_audit = sub.add_parser("audit")
    p_audit.add_argument("url")
    p_audit.add_argument("--out")
    args = parser.parse_args()

    try:
        if args.command == "doctor":
            return doctor()
        if args.command == "plan":
            return plan(args.url)
        if args.command == "audit":
            return audit(args.url, args.out)
    except ValueError as exc:
        print(f"pauli-seo: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
