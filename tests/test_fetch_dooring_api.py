"""Tests for fetch_dooring_api.py.

Nothing here touches the public internet: refusals are checked locally and the one
successful request goes to a loopback HTTP server started by the test itself.
"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from conftest import run_script


def fetch(*args: str):
    return run_script("fetch_dooring_api.py", *args)


def test_refuses_placeholder_host() -> None:
    result = fetch("--base-url", "http://localhost:3000/xxx", "--path", "/visible/h5/get")
    assert result.returncode == 2
    assert "placeholder" in json.loads(result.stdout)["refused"]


def test_refuses_vip_routes() -> None:
    result = fetch("--base-url", "https://example.com", "--path", "/vip/h5/list")
    assert result.returncode == 2
    assert "/vip/" in json.loads(result.stdout)["refused"]


def test_refuses_undocumented_prefix() -> None:
    result = fetch("--base-url", "https://example.com", "--path", "/admin/users")
    assert result.returncode == 2


def test_refuses_path_without_leading_slash() -> None:
    result = fetch("--base-url", "https://example.com", "--path", "visible/h5/get")
    assert result.returncode == 2


def test_refuses_post_without_confirm_write() -> None:
    result = fetch("--base-url", "https://example.com", "--path", "/visible/h5/save", "--method", "POST")
    assert result.returncode == 2
    assert "confirm-write" in json.loads(result.stdout)["refused"]


def test_refuses_unknown_post_route_even_with_confirm() -> None:
    result = fetch(
        "--base-url", "https://example.com", "--path", "/visible/h5/delete-all", "--method", "POST", "--confirm-write"
    )
    assert result.returncode == 2


def test_missing_base_url_is_usage_error() -> None:
    result = fetch("--path", "/visible/h5/get")
    assert result.returncode == 2


def test_network_error_exit_code() -> None:
    result = fetch("--base-url", "http://127.0.0.1:1", "--path", "/visible/h5/get")
    assert result.returncode == 1
    assert json.loads(result.stdout)["ok"] is False


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 - stdlib naming
        body = json.dumps({"code": 0, "data": {"id": "1"}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:
        return


@pytest.fixture()
def loopback():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_successful_get_is_parsed(loopback: str) -> None:
    result = fetch("--base-url", loopback, "--path", "/visible/h5/get?id=1")
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads(result.stdout)
    assert payload["ok"] is True
    assert payload["status"] == 200
    assert payload["json"]["data"]["id"] == "1"
    assert "url" in payload and payload["url"].endswith("/visible/h5/get?id=1")