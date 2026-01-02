# Makefile targets for convenience
.PHONY: docker-test

docker-test:
	# Build the container image (uses Playwright base with browsers installed)
	docker build -t silver-bullet-calendar:test .
	# Run tests inside the container; mount outputs for artifacts
	docker run --rm -v $(shell pwd)/outputs:/app/outputs silver-bullet-calendar:test

# Build a developer image and run an interactive container (mounts repo for live editing)
docker-dev:
	docker build -f Dockerfile.dev -t sb-dev:latest .

docker-run-dev:
	# Runs an interactive shell with the repo mounted so you can edit and run tests
	docker run --rm -it -v $(shell pwd):/workspace -w /workspace -p 8888:8888 sb-dev:latest
