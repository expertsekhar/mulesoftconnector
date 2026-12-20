"""Start a temporary loopback fixture, run Python and Java consumer assertions."""
from threading import Thread
import subprocess
import sys
from http_test import make_server, check_fixture

if __name__ == "__main__":
    with make_server() as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            check_fixture(base)
            subprocess.run(["java", "-cp", sys.argv[1],
                            "com.example.customer360.Chapter12Test", base],
                           check=True, timeout=30)
        finally:
            server.shutdown()
            worker.join(timeout=5)
