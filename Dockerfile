# ── Railway-deployable DeepSeek Telegram Bot ───────────────────────────────
# Uses a slim Python image for minimal footprint (~120MB)
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY main.py .

# ── Run ────────────────────────────────────────────────────────────────────
# Railway provides PORT env var for the health check endpoint
CMD ["python", "main.py"]
