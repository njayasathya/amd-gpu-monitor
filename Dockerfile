# AMD GPU Monitor - Dockerfile
# Lightweight Python container for monitoring AMD GPUs on Linux

FROM python:3.11-slim

LABEL maintainer="AMD GPU Monitor"
LABEL description="Real-time web dashboard for AMD GPU monitoring"
LABEL version="1.0.0"

# Set working directory
WORKDIR /app

# Copy application files
COPY src/gpu_monitor.py .
COPY src/templates/ templates/

# Create a non-root user for security (optional, but recommended)
RUN useradd -m -u 1000 gpumonitor && \
    chown -R gpumonitor:gpumonitor /app

# Switch to non-root user
USER gpumonitor

# Expose port 5555 for web dashboard
EXPOSE 5555

# Health check to ensure service is running
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python3 -c "import urllib.request; urllib.request.urlopen('http://localhost:5555/api/metrics')" || exit 1

# Run the GPU monitor
CMD ["python3", "gpu_monitor.py"]
