# ==========================================
# STAGE 1: BUILDER
# ==========================================
FROM python:3.12-slim as builder

WORKDIR /app

# Set environment variables for Python
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install system dependencies required for building Python packages (like psycopg2)
RUN apt-get update && \
    apt-get install -y --no-install-recommends gcc libpq-dev && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements and build wheels
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt


# ==========================================
# STAGE 2: RUNNER
# ==========================================
FROM python:3.12-slim

WORKDIR /app

# Create a non-root system user and group
RUN addgroup --system appgroup && adduser --system --group appuser

# Install runtime dependencies (like libpq5 for PostgreSQL client)
RUN apt-get update && \
    apt-get install -y --no-install-recommends libpq5 && \
    rm -rf /var/lib/apt/lists/*

# Copy wheels from builder stage and install them
COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .
RUN pip install --no-cache /wheels/*

# Copy the actual project code
COPY . .

# Change ownership of the app directory to the non-root user
RUN chown -R appuser:appgroup /app

# Switch to the non-root user
USER appuser

# Expose the Gunicorn port
EXPOSE 8000

# Run Gunicorn using our optimized conf
CMD ["gunicorn", "-c", "gunicorn.conf.py", "healthcare_backend.wsgi:application"]
