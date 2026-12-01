#!/usr/bin/env bash
# Install ffmpeg on a GitHub runner without ever hanging the job: each apt call is time-boxed, waits at most 60 s for
# the dpkg lock (the runner's own apt/unattended jobs can hold it), and the whole attempt is retried once.
# Live incident 2026-12-01 run 46727097411 (FAC-20261120-002): an unbounded apt call hung 12 min until the job timeout.
set -uo pipefail
command -v ffmpeg >/dev/null && { echo "ffmpeg present"; exit 0; }
for attempt in 1 2; do
  if timeout 150 sudo apt-get -o DPkg::Lock::Timeout=60 -o Acquire::Retries=2 -o Acquire::http::Timeout=30 update -qq \
     && timeout 240 sudo DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=60 -o Acquire::Retries=2 \
          -o Acquire::http::Timeout=30 install -y -qq --no-install-recommends ffmpeg; then
    command -v ffmpeg >/dev/null && { echo "ffmpeg installed (attempt $attempt)"; exit 0; }
  fi
  echo "ffmpeg install attempt $attempt failed or timed out" >&2
  sleep 10
done
echo "::error::FFMPEG_INSTALL_FAILED after 2 bounded attempts" >&2
exit 1
