#!/usr/bin/env python3
"""Isolated one-prompt-per-run showcase runner.

Each run gets a fresh directory containing only its own prompt. The agent is
started with that directory as its working directory and is told not to read
anything outside it. Results are archived under showcase-runs/results/ and the
active run directory is removed.

Usage:
  python scripts/showcase_run.py --prompt P1 --model deepseek-v4.1-flash:1017 --provider ollama-cloud
  python scripts/showcase_run.py --all --model deepseek-v4.1-flash:1017 --provider ollama-cloud --parallel 3
  python scripts/showcase_run.py --prompt P1 --dry-run
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROMPTS = ROOT / "docs" / "showcase-prompts.json"
RUNS = ROOT / "showcase-runs"
ACTIVE = RUNS / "active"
RESULTS = RUNS / "results"
LOGS = RUNS / "logs"
LOCKS = RUNS / ".locks"


def provider_limit(provider: str | None) -> int:
    value = (provider or "").lower()
    if value in {"strata", "unsloth"} or value.startswith("strata") or value.startswith("local"):
        return 1
    if value.startswith("ollama"):
        return 3
    return 3


@contextmanager
def provider_slot(provider: str | None):
    """Cross-process slot lock: local models 1, Ollama 3."""
    limit = provider_limit(provider)
    LOCKS.mkdir(parents=True, exist_ok=True)
    prefix = slug(provider or "default")
    while True:
        for i in range(limit):
            path = LOCKS / f"{prefix}-{i}.lock"
            try:
                fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, str(os.getpid()).encode())
                os.close(fd)
                break
            except FileExistsError:
                continue
        else:
            print(f"[wait] no free {provider or 'default'} slot (limit {limit})", flush=True)
            time.sleep(2)
            continue
        try:
            yield
        finally:
            path.unlink(missing_ok=True)
        return


def slug(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-")
    return value or "default"


def load_prompts(path: Path) -> dict[str, dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return {p["id"]: p for p in data["prompts"]}


def run_one(prompt: dict, model: str | None, provider: str | None, port: int, timeout: int, reasoning: str | None, dry_run: bool) -> str:
    run_id = f"{datetime.now():%Y%m%d-%H%M%S}-{prompt['id']}-{uuid.uuid4().hex[:6]}"
    run_dir = ACTIVE / run_id
    input_dir = run_dir / "input"
    output_dir = run_dir / "output"
    input_dir.mkdir(parents=True)
    output_dir.mkdir()
    (input_dir / "prompt.txt").write_text(prompt["prompt"].rstrip() + "\n", encoding="utf-8")

    task = f"""You are in an isolated showcase run.

The only input is ./input/prompt.txt. Read that file and nothing else outside this directory. Do not inspect the project, other runs, previous results, or any path outside this directory. There is no repository to explore.

Build one complete self-contained HTML result for the prompt. Write it to ./output/index.html. Also write ./output/verify.md and one screenshot at ./output/index.png.

Verify in a visible browser tab (Page.bringToFront), with a local server on 127.0.0.1:{port}: nonblank canvas via getImageData/toDataURL, zero JavaScript errors, zero external resources, animation and the main interactions. Iterate until it works.

Reasoning: use the highest documented reasoning level available for this model (xhigh, max or ultra). If you are not sure which level is the maximum, check the model/provider documentation before starting; do not silently use a lower level.

Do not edit site content. Stop when ./output/index.html and ./output/verify.md are complete.
"""
    task_path = run_dir / "TASK.txt"
    task_path.write_text(task, encoding="utf-8")
    log_path = LOGS / f"{run_id}.log"

    cmd = ["hermes", "-p", "showcase", "--in", str(run_dir), "--cli", "--yolo",
           "-t", "file,terminal,browser,vision", "-z", task]
    if model:
        cmd += ["-m", model]
    if provider:
        cmd += ["--provider", provider]
    if reasoning:
        cmd += ["--reasoning", reasoning]

    print(f"[{prompt['id']}] run {run_id} model={model or 'profile-default'} provider={provider or 'profile-default'} reasoning={reasoning or 'profile-default'}", flush=True)
    if dry_run:
        print(f"[dry-run] {run_dir}", flush=True)
        shutil.rmtree(run_dir)
        return f"{prompt['id']}: dry-run"

    LOGS.mkdir(parents=True, exist_ok=True)
    with provider_slot(provider):
        with log_path.open("w", encoding="utf-8", errors="replace") as log:
            try:
                proc = subprocess.Popen(cmd, cwd=str(run_dir), stdout=log, stderr=subprocess.STDOUT, text=True)
                try:
                    if timeout > 0:
                        code = proc.wait(timeout=timeout)
                    else:
                        code = proc.wait()
                except subprocess.TimeoutExpired:
                    proc.kill()
                    code = -999
                    print(f"[{prompt['id']}] TIMEOUT after {timeout}s", flush=True)
            except Exception as exc:
                code = -998
                log.write(f"\nRUNNER ERROR: {exc}\n")
            log.flush()

    result_dir = RESULTS / slug(model or "profile-default") / prompt["id"]
    result_dir.mkdir(parents=True, exist_ok=True)
    html = output_dir / "index.html"
    if html.exists():
        for src in output_dir.iterdir():
            if src.is_file():
                shutil.copy2(src, result_dir / src.name)
        status = f"{prompt['id']}: exit {code}, output {result_dir}"
    else:
        status = f"{prompt['id']}: exit {code}, NO output; log {log_path}"
    shutil.rmtree(run_dir, ignore_errors=True)
    print(status, flush=True)
    return status


def main() -> int:
    ap = argparse.ArgumentParser(description="Isolated showcase prompt runner")
    ap.add_argument("--prompt", action="append", help="prompt id, e.g. P1 (repeatable)")
    ap.add_argument("--all", action="store_true", help="run all prompts")
    ap.add_argument("--prompts-file", type=Path, default=DEFAULT_PROMPTS)
    ap.add_argument("--model", help="model name; omit for profile default")
    ap.add_argument("--provider", help="provider name; omit for profile default")
    ap.add_argument("--parallel", type=int, default=None, help="parallel runs; default 3 for ollama-cloud, 1 otherwise")
    ap.add_argument("--port-base", type=int, default=8840)
    ap.add_argument("--timeout", type=int, default=21600, help="seconds per prompt; 0 = no timeout (default 21600 = 6h)")
    ap.add_argument("--reasoning", default="max", help="reasoning level for this run; first read the official model card and pass the exact name of the maximum level (xhigh/max/ultra/other); default max is not universal")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    prompts = load_prompts(args.prompts_file)
    def resolve(value: str) -> str | None:
        if value in prompts:
            return value
        for pid, p in prompts.items():
            if p.get("code", "").upper() == value.upper():
                return pid
        return None
    requested = list(prompts) if args.all else (args.prompt or [])
    ids: list[str] = []
    for value in requested:
        resolved = resolve(value)
        if resolved:
            ids.append(resolved)
    if not ids:
        ap.error("use --prompt P1 (repeatable) or --all")
    unknown = [i for i in (args.prompt or []) if resolve(i) is None]
    if unknown:
        ap.error(f"unknown prompt id(s): {unknown}; available: P1-P5 or {list(prompts)}")

    provider = (args.provider or "").lower()
    local = provider in {"strata", "unsloth"}
    cloud_ollama = provider.startswith("ollama")
    parallel = args.parallel if args.parallel is not None else (1 if local else 3)
    if local:
        parallel = 1
    elif cloud_ollama:
        parallel = min(parallel, 3)
    parallel = max(1, min(parallel, len(ids)))

    RUNS.mkdir(exist_ok=True)
    ACTIVE.mkdir(exist_ok=True)
    RESULTS.mkdir(exist_ok=True)
    LOGS.mkdir(exist_ok=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=parallel) as pool:
        futures = [
            pool.submit(run_one, prompts[i], args.model, args.provider,
                        args.port_base + n, args.timeout, args.reasoning, args.dry_run)
            for n, i in enumerate(ids)
        ]
        for f in concurrent.futures.as_completed(futures):
            print(f.result(), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
