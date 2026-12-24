"""Simple HTTP server that sends no-cache headers so the browser always
fetches fresh files (avoids stale pages during development)."""
import http.server
import socketserver

PORT = 5501
DIRECTORY = "."


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()


if __name__ == "__main__":
    with socketserver.TCPServer(("", PORT), NoCacheHandler) as httpd:
        print(f"Serving on http://127.0.0.1:{PORT} (no-cache)")
        httpd.serve_forever()
