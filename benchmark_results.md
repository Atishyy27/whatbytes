# Benchmark Results

## Configuration
- **VUs**: 50
- **Duration**: 15s
- **Target**: `http://localhost:8080/api/auth/login/`
- **Environment**: Docker (Nginx, Gunicorn, PostgreSQL 15)

## Metrics
- **Median (p50)**: 1.86s
- **p90**: 4.48s
- **p95**: 4.60s
- **Max**: 4.80s
- **Throughput**: ~13.13 req/s
- **Error Rate**: 0.00% (0 out of 268)

## Conclusion
The application successfully handled 50 concurrent virtual users without errors. The throughput achieved was approximately 13 requests per second with a median latency of 1.86s. The p95 latency was 4.60s.
