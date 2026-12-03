#!/usr/bin/env python3
"""Read-only probe of a user-supplied h5-Dooring API host.

The open-source h5-Dooring repo ships no backend, so this script never talks to a default
host: it requires ``--base-url`` and refuses the placeholders that appear in the repo
(``http://localhost:3000/xxx`` and any host containing ``xxx``).

Usage::

    python fetch_dooring_api.py --base-url https://example.com --path /visible/h5/get?id=1

Safety rules (enforced, not advisory):

* GET only, unless ``--confirm-write`` is passed and the path is a write-shaped
  ``/visible/*`` route;
* never ``/vip/*`` — those are license and checkout endpoints;
* no cookies, no ``Authorization`` header, nothing persisted to disk;
* a placeholder host is a hard error (exit 2).

Output is one JSON object on stdout:
``{ok, url, status, content_type, bytes, json, preview, truncated}``.
Exit codes: 0 response received (any status), 1 network error, 2 refused by a rule.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

PLACEHOLDER_MARKERS = ("xxx", "localhost:3000", "127.0.0.1:3000")

ALLOWED_PREFIXES = ("/visible/", "/api/v0/visible/", "/api/v0/tpls/", "/tpls/")

WRITE_SHAPED = ("/visible/h5/save", "/visible/tpl/save", "/visible/h5/del", "/visible/tpl/del")

PREVIEW_BYTES = 2048
TIMEOUT_SECONDS = 15


class Refusal(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def check_base_url(raw: str) -> str:
    if not raw:
        raise Refusal("--base-url is required; this script has no default host")
    lowered = raw.lower()
    for marker in PLACEHOLDER_MARKERS:
        if marker in lowered:
            raise Refusal(
                f"'{raw}' is a placeholder from the repo, not a real host; "
                "point --base-url at the host you own"
            )
    parsed = urllib.parse.urlparse(raw)
    if parsed.scheme not in ("http", "https"):
        raise Refusal("--base-url must start with http:// or https://")
    if not parsed.netloc:
        raise Refusal("--base-url has no host component")
    return raw.rstrip("/")


def check_path(path: str, method: str, confirm_write: bool) -> str:
    if not path.startswith("/"):
        raise Refusal("--path must start with '/'")
    if path.startswith("/vip/"):
        raise Refusal("/vip/* is refused: license and checkout endpoints are out of scope")
    if not path.startswith(ALLOWED_PREFIXES):
        raise Refusal(
            "path is outside the documented /visible/* or /tpls/* surface"
        )
    if method != "GET":
        if not confirm_write:
            raise Refusal(f"{method} needs --confirm-write, and only for write-shaped /visible/* routes")
        path_only = path.split("?", 1)[0].rstrip("/")
        if path_only not in WRITE_SHAPED:
            raise Refusal(f"{method} {path_only} is not a documented write route")
    return path


def build_request(url: str, method: str) -> urllib.request.Request:
    headers = {
        "Accept": "application/json",
        "User-Agent": "dooring-dev-skill/0.1 (read-only probe)",
    }
    return urllib.request.Request(url, method=method, headers=headers)


def preview_payload(raw: bytes, content_type: str) -> tuple[object | None, str, bool]:
    text = raw[:PREVIEW_BYTES].decode("utf-8", errors="replace")
    parsed: object | None = None
    if "json" in content_type.lower() or text.lstrip().startswith(("{", "[")):
        try:
            parsed = json.loads(raw.decode("utf-8", errors="replace"))
        except json.JSONDecodeError:
            parsed = None
    truncated = len(raw) > PREVIEW_BYTES
    return parsed, text, truncated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="fetch_dooring_api.py",
        description="Read-only probe of a user-supplied h5-Dooring API host.",
    )
    parser.add_argument("--base-url", required=True, help="e.g. https://your-host")
    parser.add_argument("--path", required=True, help="e.g. /visible/h5/get?id=1")
    parser.add_argument("--method", default="GET", choices=("GET", "POST"), help="default GET")
    parser.add_argument("--confirm-write", action="store_true", help="allow a write-shaped POST")
    parser.add_argument("--full", action="store_true", help="include the full body up to 64 KB")
    args = parser.parse_args(argv)

    try:
        base = check_base_url(args.base_url)
        path = check_path(args.path, args.method, args.confirm_write)
    except Refusal as refusal:
        sys.stdout.write(
            json.dumps({"ok": False, "refused": refusal.message}, ensure_ascii=False, indent=2) + "\n"
        )
        return 2

    url = base + path
    request = build_request(url, args.method)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            raw = response.read(65536 if args.full else PREVIEW_BYTES * 8)
            status = response.status
            content_type = response.headers.get("Content-Type", "")
    except urllib.error.HTTPError as error:
        raw = error.read(8192)
        status = error.code
        content_type = error.headers.get("Content-Type", "") if error.headers else ""
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        sys.stdout.write(
            json.dumps(
                {"ok": False, "url": url, "error": f"{type(error).__name__}: {error}"},
                ensure_ascii=False,
                indent=2,
            )
            + "\n"
        )
        return 1

    parsed, text, truncated = preview_payload(raw, content_type)
    payload = {
        "ok": status < 400,
        "url": url,
        "method": args.method,
        "status": status,
        "content_type": content_type,
        "bytes": len(raw),
        "json": parsed,
        "preview": text,
        "truncated": truncated,
    }
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())