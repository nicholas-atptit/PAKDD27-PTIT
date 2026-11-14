# syntax=docker/dockerfile:1.7
#
# PAKDD 2027 — event-data validity audit
# Individually reproducible research environment.
#
# Base image is pinned by digest: `python:3.13.5-slim-bookworm`
#   tag    python:3.13.5-slim-bookworm
#   digest sha256:4c2cf9917bd1cbacc5e9b07320025bdb7cdf2df7b0ceaccb55e9dd7e30987419
# The digest is what makes the build independent of registry tag movement. The Python
# version must match ENVIRONMENT_MANIFEST.json exactly: pandas 3.0.1 / numpy 2.2.6 were
# resolved against CPython 3.13.5 and the estimators are only guaranteed at that pin.
FROM python:3.13.5-slim-bookworm@sha256:4c2cf9917bd1cbacc5e9b07320025bdb7cdf2df7b0ceaccb55e9dd7e30987419

LABEL org.opencontainers.image.title="PAKDD27-PTIT reproducibility environment" \
      org.opencontainers.image.description="Event-data validity audit: B0/Final cohorts, MRL, Kaplan-Meier recovery, RMST, gate ablations, robustness" \
      org.opencontainers.image.source="https://github.com/nicholas-atptit/PAKDD27-PTIT" \
      org.opencontainers.image.licenses="MIT" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.revision="publication/clean"

# --------------------------------------------------------------------------- #
# Deterministic runtime environment
# --------------------------------------------------------------------------- #
# PYTHONHASHSEED=0 removes hash randomisation from set/dict iteration order, which
#   several report writers depend on for stable row order.
# PYTHONDONTWRITEBYTECODE=1 is required by the frozen release (it asserts no .pyc is
#   written into the sealed tree).
# TZ=UTC: every timestamp the pipeline writes is explicit UTC; a local TZ would only
#   affect incidental datetime.now() values in receipts.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONHASHSEED=0 \
    PYTHONFAULTHANDLER=1 \
    PYTHONIOENCODING=UTF-8 \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    TZ=UTC \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/home/research/.cache/matplotlib \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app/src:/app/src/release:/app/src/experiments

WORKDIR /app

# curl is only present for the container healthcheck; nothing else needs the network.
RUN apt-get update \
 && apt-get install -y --no-install-recommends tzdata curl \
 && rm -rf /var/lib/apt/lists/*

# --------------------------------------------------------------------------- #
# Dependencies: exact pins, hash-verified wheels, no build toolchain
# --------------------------------------------------------------------------- #
# --only-binary=:all: guarantees no compiler runs inside the image, so the image
# cannot silently diverge from the lockfile through a local source build.
# --no-deps + --require-hashes installs exactly the resolved set.
COPY environments/requirements.lock environments/requirements.in /app/environments/
RUN python -m pip install --no-cache-dir --no-deps --require-hashes --only-binary=:all: \
        -r /app/environments/requirements.lock \
 && python -m pip check

# --------------------------------------------------------------------------- #
# Non-root runtime user
# --------------------------------------------------------------------------- #
RUN groupadd --gid 10001 research \
 && useradd --uid 10001 --gid 10001 --create-home --shell /bin/bash research

# --------------------------------------------------------------------------- #
# Code and public assets only. No data, no results, no local mounts.
# --------------------------------------------------------------------------- #
COPY --chown=root:root src/ /app/src/
COPY --chown=root:root scripts/ /app/scripts/
COPY --chown=root:root configs/ /app/configs/
COPY --chown=root:root data/ /app/data/
COPY --chown=root:root reproducibility/ /app/reproducibility/
COPY --chown=root:root tests/ /app/tests/
COPY --chown=root:root environments/ /app/environments/
COPY --chown=root:root docker/ /app/docker/
COPY --chown=root:root docker/entrypoint.sh /usr/local/bin/research

RUN chmod 0755 /usr/local/bin/research \
 && mkdir -p /research/work /research/outputs /research/data/restricted /research/logs \
 && chown -R research:research /research /home/research \
 && find /app/src -name '__pycache__' -type d -prune -exec rm -rf {} +

# Mount points. The restricted bundle is mounted read-only at run time; it is never
# copied into a layer.
VOLUME ["/research/work", "/research/outputs"]
WORKDIR /research

USER research

# Healthcheck: the CLI must import and the pins must match the lockfile. This runs
# without restricted data, so it also proves MODE A is intact.
HEALTHCHECK --interval=60s --timeout=120s --start-period=10s --retries=2 \
    CMD research selfcheck || exit 1

ENTRYPOINT ["/usr/local/bin/research"]
CMD ["help"]
