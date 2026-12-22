#!/usr/bin/env python3
"""Generate pixel art assets via PixelLab API routed through the local kyz HTTP proxy.

This script never reads, stores, or prints the PixelLab API key.
`kyz daemon` injects `Authorization: Bearer <token>` using the configured
`api.pixellab.ai` proxy rule.

Usage:
  python3 scripts/pixellab-generate.py balance
  python3 scripts/pixellab-generate.py generate "cute slime monster" -o slime.png --width 32 --height 32 --no-background
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_PROXY_URL = "http://127.0.0.1:8787"
UPSTREAM_HOST = "api.pixellab.ai"


def resolve_token_path(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit).expanduser()
    env_path = os.environ.get("KYZ_PROXY_TOKEN_FILE")
    if env_path:
        return Path(env_path).expanduser()
    xdg_state = os.environ.get("XDG_STATE_HOME")
    base = Path(xdg_state) if xdg_state else Path.home() / ".local" / "state"
    return base / "kyz" / "daemon" / "proxy.token"


def resolve_audit_log_path() -> Path:
    xdg_state = os.environ.get("XDG_STATE_HOME")
    base = Path(xdg_state) if xdg_state else Path.home() / ".local" / "state"
    return base / "kyz" / "daemon" / "audit.log"


def read_proxy_token(token_path: Path) -> str:
    if not token_path.is_file():
        print(f"Error: kyz proxy token not found: {token_path}", file=sys.stderr)
        print("Next: start the daemon with `kyz daemon start` and verify `kyz daemon status`.", file=sys.stderr)
        sys.exit(1)
    token = token_path.read_text(encoding="utf-8").strip()
    if not token:
        print(f"Error: kyz proxy token file is empty: {token_path}", file=sys.stderr)
        print("Next: restart the daemon with `kyz daemon stop && kyz daemon start`.", file=sys.stderr)
        sys.exit(1)
    return token


def kyz_request(
    *,
    method: str,
    path: str,
    proxy_url: str,
    token: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 120,
    verbose: bool = False,
) -> dict[str, Any]:
    url = proxy_url.rstrip("/") + path
    headers = {
        "Host": UPSTREAM_HOST,
        "X-Kyz-Proxy-Token": token,
        "Accept": "application/json",
    }
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    if verbose:
        print(f"[verbose] {method} {url} (Host: {UPSTREAM_HOST})")
        if payload is not None:
            print(f"[verbose] payload: {json.dumps(payload, ensure_ascii=False)}")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            if verbose:
                preview = body if len(body) <= 800 else body[:800] + f"... ({len(body)} chars)"
                print(f"[verbose] HTTP {resp.status}: {preview}")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        print(f"Error: HTTP {exc.code} from {method} {path}", file=sys.stderr)
        if body:
            print(f"Detail: {body[:500]}", file=sys.stderr)
        audit_log = resolve_audit_log_path()
        print(f"Log: {audit_log}", file=sys.stderr)
        if exc.code == 401:
            print("Next: check `kyz daemon status` and confirm proxy token/rule for api.pixellab.ai.", file=sys.stderr)
        else:
            print("Next: inspect the detail and audit log above, fix the request, then re-run.", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as exc:
        print(f"Error: cannot reach kyz proxy at {proxy_url}: {exc.reason}", file=sys.stderr)
        print("Next: run `kyz daemon start` and verify `kyz daemon status` shows a listener.", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as exc:
        print(f"Error: invalid JSON response from {path}: {exc}", file=sys.stderr)
        print("Next: re-run with --verbose to inspect the response payload.", file=sys.stderr)
        sys.exit(1)


def extract_image_bytes(result: dict[str, Any]) -> bytes:
    image_field = result.get("image")
    b64_data: str | None = None
    if isinstance(image_field, dict):
        b64_data = image_field.get("base64")
    elif isinstance(image_field, str):
        b64_data = image_field
    if not b64_data:
        raise ValueError(f"missing image.base64 in response keys: {sorted(result.keys())}")
    if "," in b64_data and b64_data.startswith("data:"):
        b64_data = b64_data.split(",", 1)[1]
    return base64.b64decode(b64_data)


def cmd_balance(args: argparse.Namespace, token: str) -> int:
    result = kyz_request(
        method="GET",
        path="/v1/balance",
        proxy_url=args.proxy_url,
        token=token,
        timeout=args.timeout,
        verbose=args.verbose,
    )
    sub = result.get("subscription") or {}
    if sub:
        print(
            f"OK: PixelLab balance usd={result.get('usd', 0.0)} "
            f"status={sub.get('status')} generations={sub.get('generations')}/{sub.get('total')}"
        )
    else:
        print(f"OK: PixelLab balance {json.dumps(result, ensure_ascii=False)}")
    return 0


def cmd_generate(args: argparse.Namespace, token: str) -> int:
    if not (16 <= args.width <= 400 and 16 <= args.height <= 400):
        print("Error: --width and --height must be between 16 and 400.", file=sys.stderr)
        print("Next: adjust dimensions (free tier supports up to 200x200) and re-run.", file=sys.stderr)
        return 1

    payload: dict[str, Any] = {
        "description": args.prompt,
        "image_size": {"width": args.width, "height": args.height},
    }
    if args.negative_description:
        payload["negative_description"] = args.negative_description
    if args.no_background:
        payload["no_background"] = True
    if args.outline:
        payload["outline"] = args.outline
    if args.shading:
        payload["shading"] = args.shading
    if args.detail:
        payload["detail"] = args.detail
    if args.seed is not None:
        payload["seed"] = args.seed

    result = kyz_request(
        method="POST",
        path="/v1/generate-image-pixflux",
        proxy_url=args.proxy_url,
        token=token,
        payload=payload,
        timeout=args.timeout,
        verbose=args.verbose,
    )
    try:
        img_bytes = extract_image_bytes(result)
    except ValueError as exc:
        print(f"Error: unexpected PixelLab response: {exc}", file=sys.stderr)
        print("Next: re-run with --verbose to inspect the response payload.", file=sys.stderr)
        return 1

    out_path = Path(args.output).expanduser()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(img_bytes)
    usage = result.get("usage")
    usage_str = f" usage={json.dumps(usage, ensure_ascii=False)}" if usage else ""
    print(f"OK: saved {args.width}x{args.height} PNG ({len(img_bytes)} bytes) -> {out_path}{usage_str}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Call PixelLab API through the local kyz HTTP credential proxy.",
    )
    parser.add_argument(
        "--proxy-url",
        default=os.environ.get("KYZ_PROXY_URL", DEFAULT_PROXY_URL),
        help=f"kyz HTTP proxy URL (default: {DEFAULT_PROXY_URL} or $KYZ_PROXY_URL)",
    )
    parser.add_argument(
        "--token-file",
        default=None,
        help="Path to kyz proxy.token (default: $KYZ_PROXY_TOKEN_FILE or $XDG_STATE_HOME/kyz/daemon/proxy.token)",
    )
    parser.add_argument("--timeout", type=int, default=120, help="HTTP request timeout in seconds")
    parser.add_argument("--verbose", action="store_true", help="Print request/response details (never prints token)")

    sub = parser.add_subparsers(dest="command", required=True)

    p_balance = sub.add_parser("balance", help="Query PixelLab account credits / remaining generations")
    p_balance.set_defaults(func=cmd_balance)

    p_gen = sub.add_parser("generate", help="Generate a pixel art PNG via /v1/generate-image-pixflux")
    p_gen.add_argument("prompt", help="Text description of the sprite/asset")
    p_gen.add_argument("-o", "--output", required=True, help="Output PNG path")
    p_gen.add_argument("--width", type=int, default=32, help="Canvas width in pixels (default: 32)")
    p_gen.add_argument("--height", type=int, default=32, help="Canvas height in pixels (default: 32)")
    p_gen.add_argument("--negative-description", default=None, help="Negative prompt")
    p_gen.add_argument("--no-background", action="store_true", help="Request transparent background")
    p_gen.add_argument(
        "--outline",
        choices=["single color black outline", "single color outline", "selective outline", "lineless"],
        default=None,
        help="Outline style",
    )
    p_gen.add_argument(
        "--shading",
        choices=["flat shading", "basic shading", "medium shading", "detailed shading", "highly detailed shading"],
        default=None,
        help="Shading level",
    )
    p_gen.add_argument(
        "--detail",
        choices=["low detail", "medium detail", "highly detailed"],
        default=None,
        help="Detail level",
    )
    p_gen.add_argument("--seed", type=int, default=None, help="Optional integer seed")
    p_gen.set_defaults(func=cmd_generate)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    token = read_proxy_token(resolve_token_path(args.token_file))
    return args.func(args, token)


if __name__ == "__main__":
    raise SystemExit(main())
