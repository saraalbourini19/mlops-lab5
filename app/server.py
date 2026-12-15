from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")
        elif self.path == "/metrics":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.end_headers()
            self.wfile.write(b"# HELP app_requests_total Total requests\n# TYPE app_requests_total counter\napp_requests_total 1\n")
        else:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ml-app running")

HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
