import http from 'k6/http';
import { check, sleep } from 'k6';

// Load test for ml-app. Drives CPU high enough for the HPA (target 70% of a
// 100m CPU request) to scale the Deployment from 1 to up to 5 replicas.
//
// Usage (from repo root):
//   k6 run loadtest/k6-load-test.js
//   k6 run -e BASE_URL=http://127.0.0.1:8000 loadtest/k6-load-test.js
//   kubectl port-forward svc/ml-app 8000:8000
//
// Optional: watch scaling in another terminal:
//   kubectl get hpa ml-app-hpa -w

const BASE_URL = __ENV.BASE_URL || 'http://127.0.0.1:8000';

export const options = {
  scenarios: {
    hpa_scale_up: {
      executor: 'ramping-vus',
      startVUs: 0,
      stages: [
        { duration: '30s', target: 10 }, // warm up
        { duration: '2m', target: 40 }, // sustained load: HPA should scale out
        { duration: '2m', target: 40 }, // hold to observe replicas > 1
        { duration: '30s', target: 0 },  // ramp down
      ],
      gracefulRampDown: '10s',
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    checks: ['rate>0.99'],
  },
};

export default function () {
  const res = http.get(`${BASE_URL}/predict`);
  check(res, {
    'status is 200': (r) => r.status === 200,
    'has prediction': (r) => {
      try {
        const body = r.json();
        return body.prediction === 'positive' || body.prediction === 'negative';
      } catch (e) {
        return false;
      }
    },
  });
  sleep(0.1);
}
