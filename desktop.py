from __future__ import annotations

import os
import socket
import sys
import threading
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

import uvicorn

from muqi_config import load_app_env, user_config_dir


APP_TITLE = "幕启 Script Studio"
HOST = "127.0.0.1"


def resource_root() -> Path:
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((HOST, 0))
        return int(sock.getsockname()[1])


def wait_for_server(url: str, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urlopen(url, timeout=1):
                return
        except URLError:
            time.sleep(0.2)
    raise RuntimeError(f"server did not start within {timeout:.0f}s: {url}")


def start_server(port: int) -> uvicorn.Server:
    config = uvicorn.Config(
        "server:app",
        host=HOST,
        port=port,
        log_level="info",
        access_log=False,
    )
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    return server


def main() -> None:
    os.chdir(resource_root())
    os.environ.setdefault("ATTACHMENT_STORAGE", "local")
    os.environ.setdefault("UPLOAD_DIR", str(user_config_dir() / "uploads"))
    load_app_env()

    port = find_free_port()
    server = start_server(port)
    url = f"http://{HOST}:{port}/"
    wait_for_server(url)

    try:
        import webview
    except ImportError as exc:
        server.should_exit = True
        raise RuntimeError("pywebview is required for desktop mode. Run: pip install pywebview") from exc

    try:
        webview.create_window(APP_TITLE, url, width=1280, height=820, min_size=(1180, 720))
        webview.start()
    finally:
        server.should_exit = True


if __name__ == "__main__":
    main()
