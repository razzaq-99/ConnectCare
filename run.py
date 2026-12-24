# Shared starter code | Reviewer: Abdul Razzaq. Coordinate interface changes before editing.
"""Start the private API and Streamlit test console. No Docker or node runtime needed."""

import os
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen


def main():
    os.chdir(Path(__file__).resolve().parent)
    if not Path(".env").exists():
        print("Run python -m scripts.setup or python -m scripts.setup --quick first.")
        return 1
    from cc.config import cfg

    uri = urlsplit(cfg.api_url)
    if uri.hostname not in ("localhost", "127.0.0.1"):
        raise SystemExit("For remote API_URL start Streamlit separately. See README.")
    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "cc.api:app",
            "--port",
            str(uri.port or 8000),
            "--host",
            "127.0.0.1",
            "--no-access-log",
        ]
    )
    try:
        for _ in range(100):
            if proc.poll() is not None:
                raise SystemExit("API failed to start.")
            try:
                with urlopen(cfg.api_url.rstrip("/") + "/health", timeout=2) as r:
                    if r.status == 200:
                        break
            except OSError:
                time.sleep(0.3)
        else:
            raise SystemExit("API unavailable. Check PostgreSQL and run setup.")
        print("Open http://127.0.0.1:8501", flush=True)
        return subprocess.call(
            [
                sys.executable,
                "-m",
                "streamlit",
                "run",
                "streamlit_app.py",
                "--server.port=8501",
            ]
        )
    except KeyboardInterrupt:
        return 0
    finally:
        proc.terminate()
        proc.wait(timeout=12)


if __name__ == "__main__":
    sys.exit(main())
