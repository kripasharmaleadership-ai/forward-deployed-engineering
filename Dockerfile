# The application, for practice on one computer. It contains no password and no database.
FROM docker.io/library/python:3.13.18-slim@sha256:493c6c74ffc9a9c235ac232846b1fef2820e08dcdf3ac3218b31a9ca074ff66d

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/src ASTERIA_RUNTIME=container

WORKDIR /app
COPY requirements-app.lock .
RUN python -m pip install --no-cache-dir --require-hashes --only-binary :all: -r requirements-app.lock
COPY src src
COPY sample-data sample-data

ARG REVISION=unknown
LABEL org.opencontainers.image.revision=$REVISION

# Not root: a fault in the application should not own the container.
USER 10001:10001
ENTRYPOINT ["python", "-m", "asteria.cli"]
CMD ["web"]
