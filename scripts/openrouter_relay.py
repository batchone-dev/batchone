#!/usr/bin/env python3
"""Small local OpenRouter reverse proxy for hosts where direct egress is blocked.

Hermes' provider client does not consistently inherit HTTPS_PROXY from the
gateway process, so the provider base_url points here. Requests are forwarded
to OpenRouter through the existing local HTTP proxy (xray on 127.0.0.1:10809).
"""
import argparse
import http.server
import socketserver
import sys
from urllib.parse import urlsplit

import requests

UPSTREAM = "https://openrouter.ai"


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "OpenRouterRelay/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))
        sys.stderr.flush()

    def _handle(self, method):
        path = urlsplit(self.path).path
        if path == "/healthz":
            body = b"ok\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path.startswith("/v1/"):
            upstream_path = "/api" + path
        elif path.startswith("/api/v1/"):
            upstream_path = path
        else:
            self.send_error(404, "only /v1/* and /api/v1/* are proxied")
            return
        length = int(self.headers.get("Content-Length", "0") or 0)
        body = self.rfile.read(length) if length else b""
        headers = {k: v for k, v in self.headers.items() if k.lower() not in {"host", "content-length", "connection"}}
        headers["Host"] = "openrouter.ai"
        url = UPSTREAM + upstream_path
        proxies = {"http": self.server.proxy, "https": self.server.proxy}
        try:
            upstream = requests.request(
                method, url, headers=headers, data=body, stream=True,
                proxies=proxies, timeout=(15, 3600),
            )
        except Exception as exc:
            self.send_error(502, "upstream request failed: %s" % exc)
            return
        try:
            self.send_response(upstream.status_code)
            for key, value in upstream.headers.items():
                if key.lower() in {"content-length", "transfer-encoding", "connection", "content-encoding"}:
                    continue
                self.send_header(key, value)
            self.send_header("Connection", "close")
            self.end_headers()
            for chunk in upstream.iter_content(chunk_size=8192):
                if chunk:
                    self.wfile.write(chunk)
                    self.wfile.flush()
        finally:
            upstream.close()

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=10910)
    ap.add_argument("--proxy", default="http://127.0.0.1:10809")
    args = ap.parse_args()
    srv = Server((args.host, args.port), Handler)
    srv.proxy = args.proxy
    print(f"OpenRouter relay on http://{args.host}:{args.port} -> {UPSTREAM} via {args.proxy}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
