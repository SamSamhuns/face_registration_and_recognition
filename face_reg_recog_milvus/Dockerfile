# FastAPI service. Triton runs in its own container, from the stock image.
#
# The build needs a second context, `project`: the repository root, which holds
# pyproject.toml and poetry.lock. docker-compose.yaml sets it.
FROM python:3.12-slim AS base

LABEL maintainer="fname.lname@domain.com"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    VIRTUAL_ENV=/opt/venv \
    PATH=/opt/venv/bin:$PATH

# opencv-python-headless still links against glib even without the GUI backends
RUN apt-get update \
    && apt-get install -y --no-install-recommends libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# `app` must sit *inside* WORKDIR so that `uvicorn app.server:app` (which puts the
# cwd on sys.path) can import it as a package.
WORKDIR /srv

# The exact versions from poetry.lock. Poetry has its own venv, so its packages do not
# mix with the project packages, and the api image does not contain it.
FROM base AS packages
RUN python -m venv /opt/poetry \
    && /opt/poetry/bin/pip install poetry==2.4.1 \
    && python -m venv /opt/venv
COPY --from=project pyproject.toml poetry.lock ./
RUN /opt/poetry/bin/poetry install --only main --no-root --compile

# The pytest service: the api packages, plus the test packages.
FROM packages AS test
RUN /opt/poetry/bin/poetry install --only main,test --no-root --compile

FROM base AS api

# The user is created before the copy, and the copy sets ownership itself. A later
# `chown -R` would rewrite every file, and so add a second full-size layer.
RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /data/cache /data/person_images /data/logs \
    && chown -R appuser:appuser /srv /data

COPY --from=packages /opt/venv /opt/venv
COPY --chown=appuser:appuser app ./app

USER appuser

EXPOSE 8080
CMD ["uvicorn", "app.server:app", "--host", "0.0.0.0", "--port", "8080"]
