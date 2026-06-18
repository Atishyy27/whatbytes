import http from 'k6/http';
import { check, sleep } from 'k6';

// --- Test Configuration ---
export const options = {
  // A soak test simulates a steady, normal load over an extended period.
  // 20 VUs running continuously for 5 minutes.
  vus: 20,
  duration: '5m',
  
  // Basic thresholds to ensure sustained performance
  thresholds: {
    // 95% of reads should be blazingly fast due to our db_index on specialization
    http_req_duration: ['p(95)<150'],
    http_req_failed: ['rate<0.01'], 
  },
};

const BASE_URL = 'http://localhost:8000';

// Setup phase to acquire the authentication token once
export function setup() {
  const payload = JSON.stringify({
    email: 'test@example.com',
    password: 'password123',
  });

  const params = {
    headers: { 'Content-Type': 'application/json' },
  };

  const loginRes = http.post(`${BASE_URL}/api/auth/login/`, payload, params);
  
  if (loginRes.status !== 200) {
    console.error("Login failed in setup phase! Ensure test user exists.");
  }
  
  return { token: loginRes.json('access') };
}

// Main execution for each Virtual User
export default function (data) {
  if (!data || !data.token) {
    return;
  }

  const params = {
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${data.token}`,
    },
  };

  // Perform the read-heavy GET request
  // This exercises the `db_index=True` we placed on the specialization field,
  // verifying that continuous indexed lookups don't degrade over time.
  const res = http.get(`${BASE_URL}/api/doctors/?specialization=Cardiology`, params);

  // Validate the response
  check(res, {
    'is status 200': (r) => r.status === 200,
    // The response body should contain the paginated results array
    'has results array': (r) => r.body && JSON.parse(r.body).results !== undefined,
  });

  // 1-second sleep models realistic API polling or user navigation behavior
  sleep(1);
}
