#!/usr/bin/env bash
set -euo pipefail

# Build the test image and run tests. Useful for CI or local reproducible runs.

docker build -t silver-bullet-calendar:test .
docker run --rm -v $(pwd)/outputs:/app/outputs silver-bullet-calendar:test

echo "Container test run finished."