import multiprocessing

# Gunicorn configuration optimized for a 4-core machine

# Binding
bind = "0.0.0.0:8000"

# Worker configuration
# Rule of thumb for workers: (2 x $num_cores) + 1
workers = (multiprocessing.cpu_count() * 2) + 1

# If your app is I/O bound (like making DB calls or external API requests), 
# using threads can significantly improve concurrent request handling.
threads = 2

# Worker class
# 'gthread' is standard for threaded synchronous workers. If you use async code, consider 'uvicorn'
worker_class = 'gthread'

# Restart workers periodically to prevent memory leaks
max_requests = 1000
max_requests_jitter = 50

# Timeout (useful for dropping stalled connections)
timeout = 30
keepalive = 2

# Logging
accesslog = "-"
errorlog = "-"
loglevel = "info"
