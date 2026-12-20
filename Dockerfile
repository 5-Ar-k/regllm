# syntax=docker/dockerfile:1
#
# regllm container image. Build it yourself and push it to your own registry;
# the project does not publish an image. See docs/architects/install-offline.md.
#
#   docker build -t regllm:0.1.0 .
#   docker run --rm --network none -v "$PWD:/work" regllm:0.1.0 build corpus -o out
#
# Base images are pinned by digest. To move to a newer base, look up the new
# digest (docker buildx imagetools inspect <image:tag>) and change it here, or
# override at build time with --build-arg PYTHON_IMAGE=... / UV_IMAGE=...
# pointing at your internal registry mirror.
#
# Dependencies are installed from the hash-pinned requirements exported from
# uv.lock, so an internal package mirror works: pass
#   --build-arg UV_DEFAULT_INDEX=https://<your-mirror>/simple
# and, if your proxy re-signs TLS, mount your CA bundle as a build secret:
#   --secret id=ca,src=/path/to/corp-ca.pem

ARG PYTHON_IMAGE=python:3.12-slim-trixie@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14
ARG UV_IMAGE=ghcr.io/astral-sh/uv:0.12.5@sha256:e85be844203885286c60ffad8a858d48afb6c5a5c237ca0e67f12e74b8f174b1

FROM ${UV_IMAGE} AS uv

# ---------------------------------------------------------------- build stage
FROM ${PYTHON_IMAGE} AS build
COPY --from=uv /uv /usr/local/bin/uv

# Optional extras, space separated: "llm". Empty installs the core only.
ARG REGLLM_EXTRAS=""
# Your package mirror. Empty means the public PyPI.
ARG UV_DEFAULT_INDEX=""

ENV UV_PYTHON_DOWNLOADS=never \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_CACHE=1

WORKDIR /src
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY regllm ./regllm

RUN --mount=type=secret,id=ca,required=false \
    set -eu; \
    if [ -s /run/secrets/ca ]; then export SSL_CERT_FILE=/run/secrets/ca; fi; \
    if [ -z "${UV_DEFAULT_INDEX}" ]; then unset UV_DEFAULT_INDEX; fi; \
    extras=""; for e in ${REGLLM_EXTRAS}; do extras="$extras --extra $e"; done; \
    uv export --frozen --no-dev --no-emit-project --format requirements.txt $extras \
        -o /tmp/requirements.txt; \
    uv venv /opt/regllm; \
    uv pip install --python /opt/regllm/bin/python --require-hashes -r /tmp/requirements.txt; \
    uv build --wheel --out-dir /tmp/dist; \
    uv pip install --python /opt/regllm/bin/python --no-deps /tmp/dist/*.whl

# -------------------------------------------------------------- runtime stage
FROM ${PYTHON_IMAGE}

LABEL org.opencontainers.image.title="regllm" \
      org.opencontainers.image.description="Turn regulation into training and evaluation data for fine-tuning" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.source="https://github.com/esploro-group/regllm"

RUN groupadd --system --gid 10001 regllm \
 && useradd --system --uid 10001 --gid regllm --home-dir /work --no-create-home \
        --shell /usr/sbin/nologin regllm \
 && mkdir /work && chown regllm:regllm /work

COPY --from=build /opt/regllm /opt/regllm
COPY examples /opt/regllm-examples

ENV PATH=/opt/regllm/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

USER 10001:10001
WORKDIR /work
ENTRYPOINT ["regllm"]
CMD ["--help"]
