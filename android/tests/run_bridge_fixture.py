"""Run a localhost-only integration test against the actual desktop bridge."""
import os
from pathlib import Path
import secrets
import subprocess
import sys
import threading

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from jarvis_remote import make_server


def answer(message, history, *, allow_actions):
    if allow_actions is not False:
        raise AssertionError('Remote chat must never permit desktop actions.')
    return 'fixture: ' + message


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Pass the compiled test classpath.')
    token = secrets.token_urlsafe(32)
    with make_server(answer, token) as server:
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            return subprocess.run(
                ['java', '-cp', sys.argv[1], 'org.jarvis.companion.BridgeClientTest'],
                env={**os.environ, 'JARVIS_FIXTURE_TOKEN': token}, timeout=20,
            ).returncode
        finally:
            server.shutdown()
            worker.join(timeout=3)


if __name__ == '__main__':
    raise SystemExit(main())
