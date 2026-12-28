#!/usr/bin/env python3
"""AI-flavor check for drafted docs on two free sites (t-doc step 6, gate: protocols/doc-ai-flavor-gate.md).

Stable contract: filename, CLI args, JSON fields, exit codes (0 pass, 1 fail, 2 error).
Sites: zerogpt (unofficial web API, word-level hits) and hf (HuggingFace Space
yuchuantian/AIGC_text_detector, ICLR'24 Chinese detector, overall label+prob).
Zhuque (matrix.tencent.com) is the optional manual authority check — see gate.
On site failure use its browser UI manually and record the result.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ZERO_GPT = {
    "endpoint": "https://api.zerogpt.com/api/detect/detectText",
    "min_human": 80,
    "min_chars": 200,
    "headers": {
        "Content-Type": "application/json",
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Origin": "https://www.zerogpt.com",
        "Referer": "https://www.zerogpt.com/",
    },
}
HF = {
    "base": "https://yuchuantian-aigc-text-detector.hf.space/gradio_api/call/predict_zh",
    "min_prob": 0.85,
    "min_chars": 50,
    "human_label": "人类",
}


def http_json(url: str, payload: bytes | None, headers: dict, timeout: float) -> dict:
    request = urllib.request.Request(url, data=payload, headers=headers, method="POST" if payload else "GET")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8", errors="replace"))


def http_stream(url: str, timeout: float) -> str:
    request = urllib.request.Request(url)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


def check_zerogpt(text: str, timeout: float) -> tuple[bool, dict]:
    body = http_json(
        ZERO_GPT["endpoint"],
        json.dumps({"input_text": text}).encode(),
        ZERO_GPT["headers"],
        timeout,
    )
    if not body.get("success"):
        raise RuntimeError(f"zerogpt rejected request: {body.get('message', body)}")
    data = body.get("data") or {}
    record = {
        "isHuman": data.get("isHuman"),
        "aiWords": data.get("aiWords"),
        "textWords": data.get("textWords"),
        "fakePercentage": data.get("fakePercentage"),
        "feedback": data.get("feedback"),
    }
    passed = (
        isinstance(record["isHuman"], int)
        and record["isHuman"] >= ZERO_GPT["min_human"]
        and record["aiWords"] == 0
    )
    return passed, record


def check_hf(text: str, timeout: float) -> tuple[bool, dict]:
    event = http_json(
        HF["base"],
        json.dumps({"data": [text]}).encode(),
        {"Content-Type": "application/json"},
        timeout,
    ).get("event_id")
    if not event:
        raise RuntimeError("hf space returned no event_id")
    import time

    for _ in range(30):
        time.sleep(2)
        stream = http_stream(f"{HF['base']}/{event}", timeout)
        for line in stream.splitlines():
            if line.startswith("data:") and "event_id" not in line:
                try:
                    payload = json.loads(line[5:])
                except json.JSONDecodeError:
                    continue
                if isinstance(payload, list) and len(payload) >= 2:
                    label, prob = str(payload[0]), float(payload[1])
                    record = {"label": label, "prob": round(prob, 4)}
                    return label == HF["human_label"] and prob >= HF["min_prob"], record
    raise RuntimeError("hf space result timeout")


SITES = {"zerogpt": check_zerogpt, "hf": check_hf}
MIN_CHARS = {"zerogpt": ZERO_GPT["min_chars"], "hf": HF["min_chars"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path, help="markdown/text files to check")
    parser.add_argument("--site", choices=["both", "zerogpt", "hf"], default="both",
                        help="which free site(s) to run (default both)")
    parser.add_argument("--timeout", type=float, default=60.0, help="per-request timeout in seconds")
    parser.add_argument("--json", action="store_true", help="print records as JSON")
    args = parser.parse_args(argv)

    sites = list(SITES) if args.site == "both" else [args.site]
    records, failures, mixed = [], [], []
    for path in args.files:
        if not path.is_file():
            print(f"MISSING {path}")
            return 2
        text = path.read_text(encoding="utf-8").strip()
        record: dict = {"file": str(path), "chars": len(text)}
        outcomes: list[tuple[str, bool]] = []
        for site in sites:
            if len(text) < MIN_CHARS[site]:
                print(f"SKIP {path} [{site}]: only {len(text)} chars, needs {MIN_CHARS[site]}+")
                record[site] = {"error": "too short"}
                continue
            try:
                passed, result = SITES[site](text, args.timeout)
            except (urllib.error.URLError, TimeoutError, RuntimeError, json.JSONDecodeError, ValueError) as error:
                print(f"ERROR {path} [{site}]: {error}")
                print(f"Next: retry or use the site's browser UI manually; gate allows skipping a "
                      "down site but the delivery note must say so.")
                return 2
            record[site] = result
            outcomes.append((site, passed))
            verdict = "PASS" if passed else "FAIL"
            if site == "zerogpt":
                summary = (f"isHuman={result['isHuman']} aiWords={result['aiWords']}/{result['textWords']} "
                           f"| {result['feedback']}")
            else:
                summary = f"label={result['label']} prob={result['prob']}"
            print(f"{verdict} {path} [{site}]: {summary}")
        records.append(record)
        if outcomes and all(not passed for _, passed in outcomes):
            failures.append(str(path))  # 一致未过 → 强制回修
        elif any(not passed for _, passed in outcomes):
            mixed.append(str(path))     # 检测器分歧 → 提示，不强制

    if args.json:
        print(json.dumps(records, ensure_ascii=False, indent=2))
    if failures:
        print(f"AI flavor remains in {len(failures)} file(s): {', '.join(failures)}; "
              "revise flagged prose per writing-style.md and rerun.")
        return 1
    if mixed:
        print(f"Detector disagreement (not forced): {', '.join(mixed)}; "
              "optionally revise the parts the failing site flagged.")
    print(f"All files pass the {args.site} AI-flavor gate (uniform-fail rule).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
