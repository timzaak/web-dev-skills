#!/usr/bin/env python3
"""Check t-doc prose locally and optionally online (protocols/doc-ai-flavor-gate.md)."""

from __future__ import annotations

import argparse
import json
import subprocess
import re
import sys
from http.client import HTTPConnection, HTTPException
import urllib.request
from pathlib import Path

from lib.kyz import kyz_proxy_token

ZERO_GPT = {
    "endpoint": "https://api.zerogpt.com/api/detect/detectText",
    "min_human": 80,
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
    "base": "https://yuchuantian-aigc-text-detector.hf.space/gradio_api/call",
    "min_prob": 0.85,
    "human_label": {"zh": "人类", "en": "Human"},
}


def http_json(url: str, payload: bytes | None, headers: dict, timeout: float) -> dict:
    request = urllib.request.Request(url, data=payload, headers=headers, method="POST" if payload else "GET")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode("utf-8", errors="replace"))
        if not isinstance(body, dict):
            raise RuntimeError("expected JSON object")
        return body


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
        raise RuntimeError("zerogpt rejected request")
    data = body.get("data")
    if (not isinstance(data, dict) or type(data.get("isHuman")) not in (int, float)
            or type(data.get("aiWords")) is not int):
        raise RuntimeError("unexpected zerogpt scores")
    record = {
        "isHuman": data.get("isHuman"),
        "aiWords": data.get("aiWords"),
        "textWords": data.get("textWords"),
        "fakePercentage": data.get("fakePercentage"),
        "feedback": data.get("feedback"),
    }
    passed = record["isHuman"] >= ZERO_GPT["min_human"] and record["aiWords"] == 0
    return passed, record


def check_hf(text: str, timeout: float, lang: str) -> tuple[bool, dict]:
    endpoint = f"{HF['base']}/predict_{lang}"
    human = HF["human_label"][lang]
    event = http_json(
        endpoint,
        json.dumps({"data": [text]}).encode(),
        {"Content-Type": "application/json"},
        timeout,
    ).get("event_id")
    if not isinstance(event, str) or not event:
        raise RuntimeError("hf space returned no event_id")
    import time

    for _ in range(30):
        time.sleep(2)
        stream = http_stream(f"{endpoint}/{event}", timeout)
        if "event: error" in stream:
            raise RuntimeError("HF inference failed")
        for line in stream.splitlines():
            if line.startswith("data:") and "event_id" not in line:
                try:
                    payload = json.loads(line[5:])
                except json.JSONDecodeError:
                    continue
                if isinstance(payload, list) and len(payload) >= 2:
                    label = payload[0]
                    if label not in (human, "AI") or type(payload[1]) not in (int, float, str):
                        raise RuntimeError(f"unexpected HF response for {lang}")
                    prob = float(payload[1])
                    if not 0 <= prob <= 1:
                        raise RuntimeError("invalid HF probability")
                    record = {"label": label, "prob": prob}
                    return label == human and prob >= HF["min_prob"], record
    raise RuntimeError("hf space result timeout")



# Deterministic subset of writing-style.md and humanizer.md. Review, never replace.
RULES = {
    "zh": {
        "staging": r"本文将|让我们(?:一起)?(?:看看|来看看|深入|探讨)|先说重点|接下来我们将|有个坑要注意",
        "filler": r"值得(?:注意|一提)的是|需要(?:特别)?(?:指出|注意)的是|为了实现这个目标",
        "authority": r"业界普遍认为|众所周知|专家指出",
        "chat": r"希望这篇文档对你有帮助|如果想了解更多[，,]请告诉我",
        "hype": r"(?:强大的|无缝集成|赋能|助力|一站式|革命性).{0,30}?(?:无缝集成|赋能|助力|一站式|革命性|行业标杆)",
    },
    "en": {
        "staging": r"\b(?:in this (?:article|guide|tutorial),? we(?: will|['’]ll)|let['’]s (?:dive|delve) into)\b",
        "filler": r"\b(?:it['’]s|it is) (?:important|worth) (?:to note|noting) that\b",
        "authority": r"\b(?:experts (?:agree|say)|it is widely believed) that\b",
        "chat": r"\b(?:I hope this helps|let me know if you|as an AI language model)\b",
        "hype": r"\b(?:powerful|seamless|cutting-edge|revolutionary)\b.{0,35}?\b(?:robust|seamless|cutting-edge|solution|game-changer)\b",
    },
}
SKIP = re.compile(
    r"^(?:#{1,6}\s|(?:[-*_]\s*){3,}$|[│├└─]|[|]|.*\|.*\||\[\S+\]:\s|"
    r"(?:import|export)\s.*(?:from\s|default\s|=\s*|['\x22])|"
    r"(?:[$>]\s+|(?:npm|pnpm|yarn|npx|pip3?|python3?|git|docker|curl|kubectl|cargo|node|sudo|cd)\s+))"
)
INLINE = re.compile(r"(\x60+).*?\1|!\[[^\]]*\]\([^)]*\)|<[^>]+>|https?://\S+|\{[^{}]*\}")


def prose(source: str) -> list[tuple[int, str]]:
    """Extract common Markdown/MDX prose, retaining original line numbers."""
    rows = []
    fence = front = block = ""
    lines = source.splitlines()
    table = False
    for n, raw in enumerate(lines, 1):
        line = raw.strip()
        if n == 1 and line in ("---", "+++"):
            front = line
            continue
        if front:
            if line == front or (front == "---" and line == "..."):
                front = ""
            continue
        line = re.sub(r"^(?:>\s*)+", "", line)
        if fence:
            if re.fullmatch(fence[0] + "{" + str(len(fence)) + ",}", line):
                fence = ""
            continue
        if block:
            if block not in line:
                continue
            line = line.split(block, 1)[1]
            block = ""
        for opener, closer in (("<!--", "-->"), ("{/*", "*/}"), ("<pre", "</pre>"),
                               ("<script", "</script>"), ("<style", "</style>"), ("<code", "</code>")):
            while opener in line:
                before, _, after = line.partition(opener)
                if closer not in after:
                    block = closer
                    line = before
                    break
                line = before + " " + after.split(closer, 1)[1]
        line = line.strip()
        line = re.sub(r"^(?:[-+*]|\d+[.)])\s+", "", line)
        marker = re.match(r"\x60{3,}|~{3,}", line)
        if marker:
            fence = marker[0]
            continue
        if "|" not in line:
            table = False
        elif n < len(lines) and re.fullmatch(r"\s*\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)+\|?\s*", lines[n]):
            table = True
        if table or not line or raw.startswith(("    ", "\t")) or SKIP.match(line):
            continue
        line = re.sub(r"(?<!!)\[([^\]]+)\]\([^)]*\)", r"\1", line)
        line = " ".join(INLINE.sub(" ", line).replace("**", "").split())
        if re.search(r"[a-zA-Z\u3400-\u9fff]", line):
            rows.append((n, line))
    return rows


def lint(rows, lang):
    findings = []
    for number, line in rows:
        visible = re.sub(r'“[^”]*”|"[^"]*"|「[^」]*」', " ", line)
        for rule, pattern in RULES[lang].items():
            match = re.search(pattern, visible, re.I)
            if match:
                findings.append({"line": number, "rule": rule, "match": match[0]})
    return findings


def chunks(rows, limit=420):
    """Prefer paragraph and sentence boundaries, leaving room for a usable tail."""
    text = "\n".join(line for _, line in rows).rstrip()
    start = 0
    index = 0
    while start < len(text):
        end = min(start + limit, len(text))
        if end < len(text):
            end = min(end, len(text) - 201)
            # A separator can consume one character on either side of the split.
            for pattern in (r"\n", r"[。！？]|[.!?]\s", r"\s"):
                cuts = list(re.finditer(pattern, text[start + 200:end]))
                if cuts:
                    end = start + 200 + cuts[-1].end()
                    break
        piece = text[start:end]
        last = index + piece.rstrip().count("\n")
        yield rows[index][0], rows[last][0], piece.strip()
        index += piece.count("\n")
        start = end
        while start < len(text) and text[start].isspace():
            index += int(text[start] == "\n")
            start += 1


ZHUQUE_HOST = "ai-gateway.edgeone.link"
ZHUQUE_PATH = "/v1/providers/zhuque-text/classify"


def kyz_info(*command):
    try:
        result = subprocess.run(["kyz", "--no-input", "--json", *command], timeout=5,
                                stdin=subprocess.DEVNULL, capture_output=True, check=True)
        data = json.loads(result.stdout)
        if isinstance(data, dict):
            return data
    except FileNotFoundError:
        return {}
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    raise RuntimeError("check kyz " + " ".join(command) + " and retry")


def zhuque_configured():
    config = kyz_info("config", "show")
    return any(rule.get("host") == ZHUQUE_HOST and rule.get("path_prefix") == ZHUQUE_PATH
               for rule in config.get("proxy", {}).get("rules", []))


def zhuque_request(text, timeout):
    status = kyz_info("daemon", "status")
    address = status.get("proxy_listen") or (status.get("snapshot") or {}).get("listen", "")
    if not status.get("unlocked") or not address:
        raise RuntimeError("start the kyz daemon with `kyz daemon start` and check the zhuque rule")
    host, _, port = address.rpartition(":")
    if host != "127.0.0.1" or not port.isdecimal() or not 0 < int(port) <= 65535:
        raise RuntimeError("expected a kyz loopback listener on 127.0.0.1")
    headers = {"Host": ZHUQUE_HOST, "Content-Type": "application/json"}
    token = kyz_proxy_token()
    if token:
        headers["x-kyz-proxy-token"] = token
    # Direct loopback only. Never follow redirects or pass the token to a system proxy.
    conn = HTTPConnection(host, int(port), timeout=timeout)
    try:
        body = json.dumps({"text": text, "is_merge": False}).encode()
        conn.request("POST", ZHUQUE_PATH, body, headers)
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Zhuque via kyz HTTP {response.status}: check rule, credential and quota")
        data = json.loads(response.read())
        if not isinstance(data, dict):
            raise RuntimeError("invalid Zhuque response")
        return data
    finally:
        conn.close()


def check_zhuque(text, timeout):
    data = zhuque_request(text, timeout)
    segments = data.get("segment_labels")
    if data.get("status") != "success" or not isinstance(segments, list) or not segments:
        raise RuntimeError("missing Zhuque segments")
    labels = []
    for segment in segments:
        if not isinstance(segment, dict) or type(segment.get("label")) is not int or segment["label"] not in (0, 1, 2):
            raise RuntimeError("invalid Zhuque segment")
        labels.append({k: segment.get(k) for k in ("label", "conf", "position")})
    return all(item["label"] != 1 for item in labels), {"segments": labels}


def select_sites(site, lang):
    if site == "local":
        return []
    if site == "both" or (site == "auto" and lang == "en"):
        return ["zerogpt", "hf"]
    if site == "auto":
        return ["hf", "zhuque"] if zhuque_configured() else ["hf"]
    return [site]


def detect(site, text, args):
    if len(text) < (200 if site == "zerogpt" else 50):
        return {"error": "too short"}
    if site == "hf":
        passed, result = check_hf(text, args.timeout, args.lang)
    elif site == "zhuque":
        passed, result = check_zhuque(text, args.timeout)
    else:
        passed, result = check_zerogpt(text, args.timeout)
        if type(result["textWords"]) is not int or result["textWords"] <= 0:
            return {**result, "error": "no valid word count"}
    return {**result, "passed": passed}


def inspect_file(path, args, sites):
    record = {"file": str(path), "lang": args.lang, "sites": sites, "chunks": []}
    try:
        source = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        return {**record, "status": "incomplete", "error": str(exc)}
    rows = prose(source)
    record.update(chars=len(source.strip()), prose_chars=sum(len(line) for _, line in rows),
                  local=lint(rows, args.lang))
    if not rows:
        return {**record, "status": "incomplete", "error": "no prose found"}
    if not sites:
        return {**record, "status": "local"}
    unavailable = {"zhuque": {"error": args.kyz_error}} if getattr(args, "kyz_error", None) else {}
    for number, (first, last, text) in enumerate(chunks(rows), 1):
        part = {"number": number, "start": first, "end": last, "chars": len(text)}
        votes = []
        for site in sites:
            try:
                result = unavailable.get(site) or detect(site, text, args)
            except (OSError, HTTPException, RuntimeError, ValueError) as exc:
                result = unavailable[site] = {"error": str(exc)}
            part[site] = result
            if "passed" in result:
                votes.append(result["passed"])
        if len(votes) != len(sites):
            status = "incomplete"
        elif args.site == "auto" and len(sites) == 1:
            status = "advisory"
        elif not any(votes):
            status = "revise"
        elif not all(votes):
            status = "mixed"
        elif any(seg["label"] == 2 for seg in part.get("zhuque", {}).get("segments", [])):
            status = "advisory"
        else:
            status = "pass"
        record["chunks"].append({**part, "status": status})
    if len(record["chunks"]) == 1:
        for site in sites:
            record[site] = record["chunks"][0][site]
    statuses = {part["status"] for part in record["chunks"]}
    record["status"] = next(s for s in ("incomplete", "revise", "mixed", "advisory", "pass") if s in statuses)
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--lang", choices=HF["human_label"], default="zh")
    parser.add_argument("--site", choices=["auto", "local", "both", "zerogpt", "hf", "zhuque"],
                        default="auto", help="auto: zh HF + optional Zhuque, en ZeroGPT + HF. local: offline")
    parser.add_argument("--timeout", type=float, default=60.0, help="per-request timeout in seconds")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.site == "zhuque" and args.lang != "zh":
        parser.error("Zhuque is configured for Chinese only")
    if not 0 < args.timeout < float("inf"):
        parser.error("--timeout must be positive")
    try:
        sites = select_sites(args.site, args.lang)
    except RuntimeError as exc:
        # Keep local findings and HF results even if kyz cannot read its configuration.
        sites = ["hf", "zhuque"]
        args.kyz_error = str(exc)
    records = []
    log = sys.stderr if args.json else sys.stdout
    for path in args.files:
        record = inspect_file(path, args, sites)
        records.append(record)
        print(f"{record['status'].upper()} {path} [{args.lang} {','.join(sites) or 'offline'}] "
              f"local={len(record.get('local', []))} chunks={len(record['chunks'])}", file=log)
        if "error" in record:
            print(record["error"], file=log)
        if not args.json:
            for hit in record.get("local", []):
                print(f"  L{hit['line']} {hit['rule']}  {hit['match']}")
            for part in record["chunks"]:
                if part["status"] != "pass":
                    details = {site: part[site] for site in sites}
                    print(f"  #{part['number']} L{part['start']}-{part['end']} {part['status']} {json.dumps(details, ensure_ascii=False)}")
    if args.json:
        print(json.dumps(records, ensure_ascii=False, indent=2))
    if any(r["status"] == "incomplete" for r in records):
        print("Check the file or site errors above, retry or report missing coverage.", file=log)
        return 2
    if any(r["status"] == "revise" for r in records):
        print("Review flagged prose and rerun after editing.", file=log)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
