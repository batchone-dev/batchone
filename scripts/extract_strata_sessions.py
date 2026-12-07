#!/usr/bin/env python3
"""Extract long Strata serving sessions from server logs.

A "step" is one completed request recorded by Strata. A session starts when the
prompt length drops sharply and cache reuse is low; this is a heuristic because
the logs do not contain explicit conversation IDs. Keep sessions with at least
MIN_STEPS completed requests.
"""
import argparse
import csv
import re
import statistics
from pathlib import Path

REQ = re.compile(
    r"prompt (\d+) tokens = (\d+) reused \+ (\d+) read in (\d+) ms \(([\d.]+) tok/s\), "
    r"(\d+) generated in (\d+) ms \(([\d.]+) tok/s\), drafts accepted (\d+) of (\d+), "
    r"(\d+) checkpoints"
)
ENGINE = re.compile(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) engine started: (.+)")


def parse_log(path: Path):
    text = path.read_text(encoding="utf-8", errors="replace")
    em = ENGINE.search(text)
    if not em:
        raise ValueError(f"no engine start line: {path}")
    started, command = em.groups()
    build = re.search(r"\\llama\\([^\\]+)\\([^\\]+)\\Release\\strata\.exe", command)
    engine_dir = build.group(1) if build else ""
    engine_build = build.group(2) if build else ""
    max_context = re.search(r"--max-context\s+(\d+)", command)
    kv_resident = re.search(r"--kv-resident\s+(\d+)", command)
    quant = "UD-Q4_K_XL" if "UD-Q4_K_XL" in command else ("GSQ-RCO IQ3_S" if "GSQ-RCO" in command else "")
    rows = []
    for index, m in enumerate(REQ.finditer(text), 1):
        v = m.groups()
        prompt, reused, read, pms, ptps, gen, dms, dtps, da, dt, ck = v
        rows.append({
            "request_index": index,
            "prompt_tokens": int(prompt),
            "reused_tokens": int(reused),
            "read_tokens": int(read),
            "prefill_ms": int(pms),
            "prefill_tps": float(ptps),
            "generated_tokens": int(gen),
            "decode_ms": int(dms),
            "decode_tps": float(dtps),
            "drafts_accepted": int(da),
            "drafts_total": int(dt),
            "checkpoints": int(ck),
        })
    return {
        "run_id": path.stem,
        "log_name": path.name,
        "engine_start": started,
        "engine_dir": engine_dir,
        "engine_build": engine_build,
        "quant": quant,
        "max_context": int(max_context.group(1)) if max_context else "",
        "kv_resident": int(kv_resident.group(1)) if kv_resident else "",
    }, rows


def split_sessions(rows):
    if not rows:
        return []
    starts = [0]
    peak = rows[0]["prompt_tokens"]
    for i, row in enumerate(rows[1:], 1):
        prompt = row["prompt_tokens"]
        reused = row["reused_tokens"]
        if prompt < peak * 0.5 and reused < peak * 0.05:
            starts.append(i)
            peak = prompt
        else:
            peak = max(peak, prompt)
    bounds = starts + [len(rows)]
    return [(a, b) for a, b in zip(bounds, bounds[1:])]


def session_row(meta, rows, a, b, number):
    part = rows[a:b]
    steps = len(part)
    return {
        "session_id": f"{meta['run_id']}-s{number:04d}",
        "run_id": meta["run_id"],
        "log_name": meta["log_name"],
        "engine_start": meta["engine_start"],
        "engine_dir": meta["engine_dir"],
        "engine_build": meta["engine_build"],
        "quant": meta["quant"],
        "max_context": meta["max_context"],
        "kv_resident": meta["kv_resident"],
        "steps": steps,
        "start_request": a + 1,
        "end_request": b,
        "start_prompt_tokens": part[0]["prompt_tokens"],
        "end_prompt_tokens": part[-1]["prompt_tokens"],
        "max_prompt_tokens": max(r["prompt_tokens"] for r in part),
        "max_request_total_tokens": max(r["prompt_tokens"] + r["generated_tokens"] for r in part),
        "total_generated_tokens": sum(r["generated_tokens"] for r in part),
        "total_decode_ms": sum(r["decode_ms"] for r in part),
        "median_decode_tps": round(statistics.median(r["decode_tps"] for r in part), 2),
        "max_decode_tps": round(max(r["decode_tps"] for r in part), 2),
        "median_prefill_tps": round(statistics.median(r["prefill_tps"] for r in part), 2),
        "max_prefill_tps": round(max(r["prefill_tps"] for r in part), 2),
        "median_reuse_pct": round(statistics.median((r["reused_tokens"] / r["prompt_tokens"] * 100) for r in part), 2),
        "max_checkpoints": max(r["checkpoints"] for r in part),
    }


def request_row(meta, session_id, step, row):
    total = row["prompt_tokens"] + row["generated_tokens"]
    return {
        "run_id": meta["run_id"],
        "session_id": session_id,
        "step_index": step,
        "request_index": row["request_index"],
        "engine_start": meta["engine_start"],
        "engine_dir": meta["engine_dir"],
        "engine_build": meta["engine_build"],
        "quant": meta["quant"],
        "max_context": meta["max_context"],
        "kv_resident": meta["kv_resident"],
        "prompt_tokens": row["prompt_tokens"],
        "reused_tokens": row["reused_tokens"],
        "read_tokens": row["read_tokens"],
        "reuse_pct": round(row["reused_tokens"] / row["prompt_tokens"] * 100, 2),
        "prefill_ms": row["prefill_ms"],
        "prefill_tps": row["prefill_tps"],
        "generated_tokens": row["generated_tokens"],
        "decode_ms": row["decode_ms"],
        "decode_tps": row["decode_tps"],
        "request_total_tokens": total,
        "drafts_accepted": row["drafts_accepted"],
        "drafts_total": row["drafts_total"],
        "draft_acceptance_pct": round(row["drafts_accepted"] / row["drafts_total"] * 100, 2) if row["drafts_total"] else "",
        "checkpoints": row["checkpoints"],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("logs", nargs="+", type=Path)
    ap.add_argument("--min-steps", type=int, default=10)
    ap.add_argument("--sessions", type=Path, default=Path("strata_sessions.csv"))
    ap.add_argument("--requests", type=Path, default=Path("strata_requests_long.csv"))
    args = ap.parse_args()

    sessions, requests = [], []
    for path in args.logs:
        meta, rows = parse_log(path)
        for number, (a, b) in enumerate(split_sessions(rows), 1):
            if b - a < args.min_steps:
                continue
            s = session_row(meta, rows, a, b, number)
            sessions.append(s)
            for step, row in enumerate(rows[a:b], 1):
                requests.append(request_row(meta, s["session_id"], step, row))
        print(f"{path.name}: {len(rows)} requests")

    with args.sessions.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(sessions[0].keys()))
        w.writeheader(); w.writerows(sessions)
    with args.requests.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(requests[0].keys()))
        w.writeheader(); w.writerows(requests)
    print(f"kept {len(sessions)} sessions / {len(requests)} steps (min {args.min_steps})")


if __name__ == "__main__":
    main()
