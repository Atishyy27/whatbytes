import http from 'k6/http';
import { check, sleep } from 'k6';

// --- Test Configuration ---
export const options = {
  // 100 Virtual Users hitting the DB concurrently
  vus: 100,
  
  // Sustain the stress for 1 minute
  duration: '1m',
  
  // No strict success thresholds. Our goal here is to explicitly trigger 
  // constraint errors and measure server/database stability under write contention.
};

const BASE_URL = 'http://localhost:8000';

// The setup function runs once before the main load test starts
// We use this to authenticate and fetch a JWT token for the VUs.
export function setup() {
  // IMPORTANT: Replace with valid user credentials from your database.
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
  
  // Return the token so VUs can use it in the default function
  return { token: loginRes.json('access') };
}

// Main execution for each Virtual User
export default function (data) {
  // If we couldn't get a token, abort.
  if (!data || !data.token) {
    return;
  }

  // We randomly pick patient and doctor IDs to simulate mappings.
  // Because 100 VUs are slamming these IDs repeatedly, the DB unique constraint
  // will be heavily exercised. We want to ensure the connection pool holds up
  // and the global exception handler correctly parses IntegrityErrors to 400s.
  const patientId = Math.floor(Math.random() * 500) + 1; // Assuming seed_db generated 500
  const doctorId = Math.floor(Math.random() * 100) + 1;  // Assuming seed_db generated 100

  const payload = JSON.stringify({
    patient: patientId,
    doctor: doctorId,
  });

  const params = {
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${data.token}`,
    },
  };

  // POST to create mapping
  const res = http.post(`${BASE_URL}/api/mappings/`, payload, params);

  // We expect either 201 Created (success) or 400 Bad Request (IntegrityError constraint hit)
  // If the server or connection pool crashes, it will return a 500 (or time out).
  check(res, {
    'is status 201 or 400 (Handled)': (r) => r.status === 201 || r.status === 400,
    'is NOT 500 Server Error': (r) => r.status !== 500,
  });

  // Extremely short sleep to maintain intense DB pressure
  sleep(0.1);
}
