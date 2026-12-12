#!/usr/bin/env python3
"""Run the first five Showcase prompts at low/high/xhigh reasoning levels.

Results are kept outside site/static; each run is copied per level so the
normal model result directory can be overwritten by the runner.
"""
from __future__ import annotations

import csv
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "showcase_run.py"
OUT = ROOT / "showcase-runs" / "reasoning-sweep"
RESULTS = ROOT / "showcase-runs" / "results"
DB = Path(r"C:/Users/agent/AppData/Local/hermes/profiles/showcase/state.db")
MODEL = "qwen4-35b-a3b"
PROVIDER = "strata"
PROMPTS = {"P1": "fluid", "P2": "lighthouse", "P3": "sand", "P4": "orbit", "P5": "clock"}
LEVELS = ("low", "high", "xhigh")
TIMEOUT = 21600


def query_session(run_start: float):
    try:
        con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True, timeout=10)
        row = con.execute(
            """select id, reasoning_tokens, output_tokens, tool_call_count, api_call_count,
                      started_at, last_activity_at, end_reason
               from sessions
               where model=? and cwd like ? and started_at >= ?
               order by started_at desc limit 1""",
            (MODEL, "%showcase-runs\\active\\%", run_start - 90),
        ).fetchone()
        con.close()
        if not row:
            return {}
        keys = ("session_id", "reasoning_tokens", "output_tokens", "tool_call_count",
                "api_call_count", "started_at", "last_activity_at", "end_reason")
        return dict(zip(keys, row))
    except Exception as exc:
        return {"db_error": str(exc)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    baseline = OUT / "baseline-results"
    if RESULTS.exists() and not baseline.exists():
        shutil.copytree(RESULTS, baseline, dirs_exist_ok=True)
    env = os.environ.copy()
    env["HERMES_MAX_ITERATIONS"] = "none"
    rows = []
    csv_path = OUT / "summary.csv"
    json_path = OUT / "summary.jsonl"
    for code, slug in PROMPTS.items():
        for level in LEVELS:
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            log_path = OUT / f"{level}-{code}-{stamp}.log"
            src = RESULTS / MODEL / slug
            shutil.rmtree(src, ignore_errors=True)
            start = time.time()
            print(f"[start] {code} {slug} {level} {stamp}", flush=True)
            with log_path.open("w", encoding="utf-8", errors="replace") as log:
                proc = subprocess.run(
                    [sys.executable, str(RUNNER), "--prompt", code, "--model", MODEL,
                     "--provider", PROVIDER, "--parallel", "1", "--timeout", str(TIMEOUT),
                     "--reasoning", level],
                    cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT, env=env,
                )
            elapsed = time.time() - start
            dst = OUT / level / code
            if dst.exists():
                shutil.rmtree(dst)
            dst.parent.mkdir(parents=True, exist_ok=True)
            if src.exists():
                shutil.copytree(src, dst)
            meta = query_session(start)
            row = {"code": code, "slug": slug, "level": level,
                   "wall_seconds": round(elapsed, 2),
                   "exit_code": proc.returncode,
                   "result_dir": str(dst.relative_to(ROOT)),
                   "log": str(log_path.relative_to(ROOT)),
                   **meta}
            rows.append(row)
            with csv_path.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader(); w.writerows(rows)
            with json_path.open("w", encoding="utf-8") as f:
                for r in rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(f"[done] {code} {level} {elapsed:.1f}s exit={proc.returncode} "
                  f"reasoning={meta.get('reasoning_tokens')}", flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
