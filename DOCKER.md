# ProductPulse Docker environment

This is a development environment, not an application or running web service.
It uses the official Python 3.13 slim image and the pinned Python dependencies
in `requirements.lock`. The base image tag can change over time; pin a digest
if exact image reproducibility becomes a requirement.

From this folder, with Docker Desktop running:

```sh
docker compose build
docker compose run --rm productpulse
docker compose run --rm productpulse python -m pip check
docker compose run --rm productpulse dbt --version
docker compose run --rm productpulse sh
```

The project folder is mounted at `/workspace`. Commands in the container can
read and modify that folder. The container runs as a non-root user and exposes
no network ports. The dbt models and dashboard source are included in this repository.
The image build downloads the Python base image and packages; it can run
without a paid service, subject to the user's Docker and registry terms.
