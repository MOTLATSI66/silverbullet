# Dockerfile for running tests and demos in a container
# Uses Playwright's Python image which includes browsers and common dependencies

FROM mcr.microsoft.com/playwright/python:1.35

# Set a working directory
WORKDIR /app

# Copy dependency files first for caching
COPY requirements.txt ./

# Install Python dependencies
RUN python -m pip install --upgrade pip && pip install -r requirements.txt

# Copy project files
COPY . /app

# Ensure Playwright browsers are installed (no-op if already present)
RUN python -m playwright install --with-deps || true

# Default command runs the full test suite
CMD ["bash", "-lc", "python -m pytest -q"]
