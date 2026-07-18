# syntax=docker/dockerfile:1.7

FROM python:3.11-slim AS builder

ENV UV_LINK_MODE=copy
ENV UV_COMPILE_BYTECODE=1

RUN apt-get update && \
    apt-get dist-upgrade -y && \
    apt-get install -y --no-install-recommends curl build-essential && \
    apt-get autoremove -y && \
    apt-get autoclean && \
    rm -rf /var/lib/apt/lists/*

RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.local/bin:${PATH}"

WORKDIR /app
COPY requirements.txt ./
RUN uv venv /app/.venv && \
    uv pip install --python /app/.venv/bin/python --upgrade -r requirements.txt

FROM python:3.11-slim AS runtime

ENV NVM_DIR="/root/.nvm"

RUN apt-get update && \
    apt-get dist-upgrade -y && \
    apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    nodejs \
    npm \
    build-essential \
    git \
    gh \
    curl \
    wget && \
    apt-get autoremove -y && \
    apt-get autoclean && \
    rm -rf /var/lib/apt/lists/*

# Install NVM (Node Version Manager)
RUN curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash

# Install GitHub and Pi CLI tools
RUN npm install -g @github/copilot-cli pi.dev

# Install oh-my-posh
RUN wget https://github.com/JanDeDobbeleer/oh-my-posh/releases/latest/download/posh-linux-arm64 -O /usr/local/bin/oh-my-posh && \
    chmod +x /usr/local/bin/oh-my-posh

# Download M365Princess theme
RUN mkdir -p /etc/oh-my-posh/themes && \
    wget https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/M365Princess.omp.json -O /etc/oh-my-posh/themes/M365Princess.omp.json

# Configure bash to use oh-my-posh with M365Princess theme
RUN echo '' >> /etc/bash.bashrc && \
    echo '# Oh-my-posh configuration' >> /etc/bash.bashrc && \
    echo 'eval "$(oh-my-posh init bash --config /etc/oh-my-posh/themes/M365Princess.omp.json)"' >> /etc/bash.bashrc

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY src ./src
COPY config ./config

ENV PATH="/app/.venv/bin:${PATH}"
ENV PYTHONPATH="/app/src"

ENTRYPOINT ["python", "-m", "edge_vision"]
