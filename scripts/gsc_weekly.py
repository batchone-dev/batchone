#!/usr/bin/env python3
"""Weekly BatchOne Search Console audit via the logged-in Chrome profile.

Reads the GSC Pages report through Chrome DevTools (port 9222), checks the
public sitemap, and writes docs/gsc-weekly.md. Intended for a Hermes cron job.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "gsc-weekly.md"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PROFILE = r"C:\Users\agent\AppData\Local\hermes\chrome-gsc"
CDP = "http://127.0.0.1:9222"
GSC_INDEX = "https://search.google.com/search-console/index?resource_id=sc-domain%3Abatchone.dev"
CATS = [
    "Не найдено (404)",
    "Страница с переадресацией",
    "Индексирование страницы запрещено тегом noindex",
    "Обнаружена, не проиндексирована",
    "Страница просканирована, но пока не проиндексирована",
    "Страница является копией. Канонические версии страницы, выбранные Google и пользователем, не совпадают.",
]


def cdp_up() -> bool:
    try:
        with urllib.request.urlopen(CDP + "/json/version", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def ensure_chrome() -> None:
    if cdp_up():
        return
    subprocess.Popen(
        [
            CHROME,
            "--remote-debugging-port=9222",
            "--remote-allow-origins=*",
            f"--user-data-dir={PROFILE}",
            "--no-first-run",
            "--no-default-browser-check",
            GSC_INDEX,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "DETACHED_PROCESS", 0),
    )
    for _ in range(60):
        if cdp_up():
            return
        time.sleep(1)
    raise RuntimeError("Chrome CDP did not come up on port 9222")


def cdp_eval(url: str) -> str:
    from websockets.sync.client import connect

    pages = json.loads(urllib.request.urlopen(CDP + "/json/list", timeout=5).read())
    page = next((p for p in pages if p.get("type") == "page" and "search.google.com" in p.get("url", "")), None)
    if page is None:
        page = next((p for p in pages if p.get("type") == "page"), None)
    if page is None:
        req = urllib.request.Request(CDP + "/json/new?" + urllib.parse.quote(url, safe=":/?=&%"), method="PUT")
        page = json.loads(urllib.request.urlopen(req, timeout=5).read())
    ws = connect(page["webSocketDebuggerUrl"], max_size=60 * 1024 * 1024)
    seq = 0

    def call(method, params=None):
        nonlocal seq
        seq += 1
        i = seq
        ws.send(json.dumps({"id": i, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == i:
                return msg

    try:
        call("Page.navigate", {"url": url})
        deadline = time.time() + 25
        text = ""
        while time.time() < deadline:
            time.sleep(1.5)
            r = call("Runtime.evaluate", {"expression": "document.body.innerText", "returnByValue": True})
            text = r.get("result", {}).get("result", {}).get("value", "")
            if "Индексирование страниц" in text or "Вход" in text or "Не удалось войти" in text:
                if "Проиндексированные" in text or "Вход" in text or "Не удалось войти" in text:
                    break
        return text
    finally:
        ws.close()


def parse_gsc(text: str) -> dict:
    out = {"raw_ok": "Индексирование страниц" in text, "reasons": {}}
    if "Вход" in text or "Не удалось войти" in text:
        out["error"] = "GSC session not available (login required)"
        return out
    m = re.search(r"Не проиндексировано\s+(\d+)\s+(\d+)\s+причин", text)
    if m:
        out["not_indexed"] = int(m.group(1))
        out["reason_count"] = int(m.group(2))
    m = re.search(r"Проиндексированные\s+(\d+)", text)
    if m:
        out["indexed"] = int(m.group(1))
    for cat in CATS:
        i = text.find(cat)
        if i < 0:
            continue
        seg = text[i:i + 500]
        nums = [int(x) for x in re.findall(r"(?m)^\s*(\d+)\s*$", seg)]
        # first standalone number after the reason label/status is the page count
        if nums:
            out["reasons"][cat] = nums[0]
    return out


def sitemap_stats() -> dict:
    base = "https://batchone.dev"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/159.0 Safari/537.36"}
    try:
        req = urllib.request.Request(base + "/sitemap.xml", headers=headers)
        xml = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace")
        children = re.findall(r"<loc>([^<]+)</loc>", xml)
        counts = {}
        for child in children:
            try:
                req = urllib.request.Request(child, headers=headers)
                c = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace")
                counts[child.replace(base, "")] = len(re.findall(r"<loc>", c))
            except Exception as e:
                counts[child.replace(base, "")] = f"error: {e}"
        return counts
    except Exception as e:
        return {"error": str(e)}


def main() -> int:
    ensure_chrome()
    text = cdp_eval(GSC_INDEX)
    gsc = parse_gsc(text)
    sm = sitemap_stats()
    now = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
    lines = [f"# BatchOne — GSC weekly ({now})", ""]
    if gsc.get("error"):
        lines += [f"**{gsc['error']}**", ""]
    else:
        lines += [
            f"- Проиндексировано: **{gsc.get('indexed', '?')}**",
            f"- Не проиндексировано: **{gsc.get('not_indexed', '?')}**",
            "",
            "| Причина | Страниц |",
            "|---|---:|",
        ]
        for cat in CATS:
            if cat in gsc["reasons"]:
                lines.append(f"| {cat} | {gsc['reasons'][cat]} |")
    lines += ["", "## Sitemap", ""]
    for k, v in sm.items():
        lines.append(f"- `{k}`: {v}")
    lines += ["", "Источник: Google Search Console → Индексирование → Страницы.", ""]
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
