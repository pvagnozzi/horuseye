# syntax=docker/dockerfile:1.7

FROM python:3.11-slim AS builder

ENV UV_LINK_MODE=copy
ENV UV_COMPILE_BYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends curl build-essential && rm -rf /var/lib/apt/lists/*
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin:${PATH}"

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN uv sync --extra ai --extra remote --no-dev

FROM python:3.11-slim AS runtime

RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY src ./src
COPY config ./config

ENV PATH="/app/.venv/bin:${PATH}"
ENV PYTHONPATH="/app/src"

ENTRYPOINT ["python", "-m", "edge_vision"]
