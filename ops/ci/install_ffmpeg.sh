#!/usr/bin/env bash
# Install ffmpeg on a GitHub runner within one overall deadline (default 14 min), never silently hanging the job.
# Evidence 2026-12-01: the runner image has no ffmpeg; apt normally takes ~10 s, but run 46732445229 needed 7.5 min
# (slow mirror) and run 46727097411 (FAC-20261120-002) exceeded the old 12-min job timeout inside unbounded apt.
# Each apt call gets the time left before the deadline, waits at most 60 s for the dpkg lock, and one retry is made
# only if time remains. On failure it prints FFMPEG_INSTALL_FAILED.
set -uo pipefail
command -v ffmpeg >/dev/null && { echo "ffmpeg present"; exit 0; }
deadline=$(( SECONDS + ${FFMPEG_INSTALL_DEADLINE_S:-840} ))
opts=(-o DPkg::Lock::Timeout=60 -o Acquire::Retries=3 -o Acquire::http::Timeout=60)
for attempt in 1 2; do
  left=$(( deadline - SECONDS )); [ "$left" -gt 60 ] || break
  if timeout "$left" sudo apt-get "${opts[@]}" update -qq; then
    left=$(( deadline - SECONDS )); [ "$left" -gt 30 ] || break
    timeout "$left" sudo DEBIAN_FRONTEND=noninteractive apt-get "${opts[@]}" install -y -qq --no-install-recommends ffmpeg \
      && command -v ffmpeg >/dev/null && { echo "ffmpeg installed (attempt $attempt, ${SECONDS}s)"; exit 0; }
  fi
  echo "ffmpeg install attempt $attempt failed or timed out after ${SECONDS}s" >&2
  sleep 5
done
echo "::error::FFMPEG_INSTALL_FAILED within ${FFMPEG_INSTALL_DEADLINE_S:-840}s" >&2
exit 1
