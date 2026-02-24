###############################################################################
# LocalCode — multi-stage Docker image
#
# Build:
#   docker build -t localcode:latest .
#
# Run (interactive chat, mounting current directory as /work):
#   docker run --rm -it \
#     -e ANTHROPIC_API_KEY -e GOOGLE_API_KEY \
#     -v "$(pwd)":/work \
#     localcode:latest
#
# Specify a command:
#   docker run --rm -it -v "$(pwd)":/work localcode:latest chat --llm gemini
###############################################################################

# ---- stage 1: build wheel ------------------------------------------------
FROM python:3.11-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

COPY pyproject.toml MANIFEST.in setup.py README.md LICENSE ./
COPY src ./src

RUN pip install --no-cache-dir build \
 && python -m build --wheel --outdir /dist

# ---- stage 2: runtime ----------------------------------------------------
FROM python:3.11-slim AS runtime

LABEL maintainer="LocalCode contributors" \
      description="LocalCode — the only agentic coding CLI you'll ever need." \
      org.opencontainers.image.source="https://github.com/zamalali/localcode"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    LOCALCODE_EDITOR=nano

# System packages: git (for git-agent), node (for MCP servers), editors
RUN apt-get update && apt-get install -y --no-install-recommends \
        git curl ca-certificates vim nano less \
 && curl -fsSL https://deb.nodesource.com/setup_20.x | bash - \
 && apt-get update && apt-get install -y --no-install-recommends nodejs \
 && apt-get purge -y --auto-remove -o APT::AutoRemove::RecommendsImportant=false \
 && rm -rf /var/lib/apt/lists/*

# Install the wheel built in the builder stage (+ optional persistence extra)
COPY --from=builder /dist /dist
RUN pip install --no-cache-dir /dist/*.whl \
 && pip install --no-cache-dir "localcode[persistence]" || true \
 && rm -rf /dist

# Non-root user
RUN useradd -ms /bin/bash app \
 && mkdir -p /work \
 && chown -R app:app /work

USER app
WORKDIR /work

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD localcode --help > /dev/null 2>&1 || exit 1

ENTRYPOINT ["localcode"]
CMD []
