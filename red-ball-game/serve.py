"""Development server for Rollaway: python3 serve.py [port]

Serves this folder to every device on your network and prints the address to
open on a phone. Only the standard library is used.
"""
import functools
import http.server
import pathlib
import socket
import sys

ROOT = pathlib.Path(__file__).resolve().parent


class Handler(http.server.SimpleHTTPRequestHandler):
    # Set explicitly: some Windows machines report .js as text/plain, and
    # browsers then refuse to run it.
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".css": "text/css",
        ".woff2": "font/woff2",
    }

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")  # always the latest edit
        super().end_headers()

    def log_message(self, fmt, *args):
        if len(args) > 1 and str(args[1])[:1] in "45":
            super().log_message(fmt, *args)


def lan_address():
    """This computer's address on the local network (no data is sent)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))
            return s.getsockname()[0]
        except OSError:
            return None


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    handler = functools.partial(Handler, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("0.0.0.0", port), handler) as server:
        ip = lan_address()
        print("Rollaway is running")
        print(f"  This computer:   http://localhost:{port}")
        if ip:
            print(f"  Phone, same Wi-Fi: http://{ip}:{port}")
        print("Press Ctrl+C to stop.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
