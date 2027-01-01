"""See README for Fun and Playwright paths."""
import asyncio
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import uvicorn

ROOT = Path(__file__).resolve().parents[1]

from app.main import app, games


def check():

    with tempfile.TemporaryDirectory() as tmp, socket.socket() as sock:
        games.games_dir = shutil.copytree(ROOT / "games", Path(tmp) / "games")
        sock.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(app, log_level="warning", access_log=False))

        def serve():
            # Avoid Windows Proactor pipe shutdown races on simultaneous browser disconnects.
            if sys.platform == "win32" and sys.version_info >= (3, 12):
                asyncio.run(server.serve(sockets=[sock]), loop_factory=asyncio.SelectorEventLoop)
            else:
                server.run(sockets=[sock])

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        try:
            until = time.monotonic() + 6
            while not server.started:
                if not thread.is_alive() or time.monotonic() > until:
                    raise RuntimeError("Server did not start")
                time.sleep(0.01)
            assert set(games.plugins) == {"fuse","spy","punchline","relayink","crown","fun_dice","wheel","teams","decoy","fork","never","whosaid","describe","reflex","dare","shelter","poker","durak"}, games.plugins.keys()
            subprocess.run(["node", "browser.cjs", url], cwd=ROOT / "tests", check=True, timeout=200)

        finally:
            server.should_exit = True
            thread.join(5)


if __name__ == "__main__":
    check()
