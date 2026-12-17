from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import random
import time

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

# Number of arithmetic iterations per /predict call. This gives each prediction
# a small, predictable CPU cost so load testing exercises the HPA (70% of a
# 100m CPU request). Override with PREDICT_WORK_ITERATIONS if needed.
PREDICT_WORK_ITERATIONS = int(os.environ.get("PREDICT_WORK_ITERATIONS", "40000"))


def _cpu_work(iterations: int) -> None:
    acc = 0.0
    for i in range(iterations):
        acc = (acc * 1.000001 + (i % 97)) % 1000003.0

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
)
ML_PREDICTIONS_TOTAL = Counter(
    "ml_predictions_total",
    "Total ML predictions by predicted class",
    ["prediction"],
)


class Handler(BaseHTTPRequestHandler):
    def _send(self, status_code: int, body: bytes, content_type: str = "text/plain; charset=utf-8") -> None:
        self.send_response(status_code)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        self.wfile.write(body)

    def _handle_request(self, method: str) -> None:
        start = time.perf_counter()
        path = self.path.split("?", 1)[0]
        status_code = 500

        try:
            if path == "/health":
                status_code = 200
                self._send(status_code, b"ok")
            elif path == "/metrics":
                status_code = 200
                body = generate_latest()
                self.send_response(status_code)
                self.send_header("Content-Type", CONTENT_TYPE_LATEST)
                self.end_headers()
                self.wfile.write(body)
            elif path == "/predict":
                _cpu_work(PREDICT_WORK_ITERATIONS)
                prediction = random.choice(["positive", "negative"])
                ML_PREDICTIONS_TOTAL.labels(prediction=prediction).inc()
                status_code = 200
                self._send(
                    status_code,
                    f'{{"prediction":"{prediction}"}}'.encode(),
                    content_type="application/json",
                )
            else:
                status_code = 200
                self._send(status_code, b"ml-app running")
        except Exception:
            status_code = 500
            try:
                self._send(status_code, b"internal error")
            except Exception:
                pass
        finally:
            duration = time.perf_counter() - start
            HTTP_REQUESTS_TOTAL.labels(method=method, path=path, status=str(status_code)).inc()
            HTTP_REQUEST_DURATION_SECONDS.labels(method=method, path=path).observe(duration)

    def do_GET(self) -> None:
        self._handle_request("GET")

    def do_POST(self) -> None:
        self._handle_request("POST")

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
