# Docker layer

Three files, and each one has a single job.

| File | Job |
|---|---|
| `../Dockerfile` | Builds the pinned environment. Base image by digest, hash-locked wheels, non-root user, no data. |
| `../compose.yaml` | Declares the three mounts (restricted read-only, outputs, scratch) and the resource envelope. |
| `entrypoint.sh` | Installed as `/usr/local/bin/research`. Guards the runtime contract, then hands control to `pakdd27.cli`. |

## Why the entrypoint is thin

It performs no science. It checks that the control plane exists, exports the module path,
sets `PYTHONHASHSEED` and `PYTHONDONTWRITEBYTECODE`, and `exec`s the CLI. Every decision
about inputs, validation and verification lives in `src/pakdd27/`, where it is testable and
reviewable. A shell script that inspected data would be untestable and invisible to code
review.

## Why the restricted data is a mount and not a layer

A Docker layer is a redistribution act. The bundle contains a licensed exchange price
series and third-party disclosure documents, so it is:

1. excluded from the build context by `../.dockerignore`;
2. mounted read-only at run time (`/research/data/restricted`);
3. re-checked in CI by hashing the built image, not by trusting `.dockerignore`.

Point 3 matters: `.dockerignore` is a denylist, and a denylist that is wrong once is wrong
silently. The CI job computes the SHA-256 of the two licence-restricted price files and
fails if either hash appears anywhere in the image.

## Command surface

```bash
docker compose run --rm research validate
docker compose run --rm research smoke-test
docker compose run --rm research reproduce-baseline
docker compose run --rm research reproduce-robustness
docker compose run --rm research reproduce-ablations
docker compose run --rm research reproduce
docker compose run --rm research verify
docker compose run --rm research report
```

Unix-like terminals and PowerShell take the same arguments; only quoting differs. Examples
for both are in `../README.md`.

## Healthcheck

`research selfcheck` runs every 60 s inside a running container. It verifies the interpreter
version, all 13 direct pins, and that the control plane and frozen modules import against a
throwaway workspace. It needs no restricted data, so it also proves MODE A is intact.
