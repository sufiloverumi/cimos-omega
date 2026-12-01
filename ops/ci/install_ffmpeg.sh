#!/usr/bin/env bash
# Install ffmpeg on a GitHub runner without depending on the Ubuntu mirror for every job.
#  1. If $FFMPEG_DEB_DIR holds the .deb files saved by an earlier job on the same runner image (restored by
#     actions/cache), install them offline with dpkg: seconds, no network, identical ffmpeg build.
#  2. Otherwise apt within one overall deadline (default 14 min), saving the downloaded .debs into $FFMPEG_DEB_DIR
#     so the workflow's cache step stores them for the next job.
# Evidence 2026-12-01: apt took 10-24 s on most runners, 7.5 min in CI run 46732445229, and stalled >12-14 min in
# runs 46727097411 (FAC-20261120-002) and 46749697905 (BIZ-20261120-003).
set -uo pipefail
read -r -a PKGS <<< "${FFMPEG_PKGS:-ffmpeg}"          # e.g. FFMPEG_PKGS="ffmpeg fonts-dejavu-core" for the test runner
have() { command -v ffmpeg >/dev/null && dpkg -s "${PKGS[@]}" >/dev/null 2>&1; }
have && { echo "packages present: ${PKGS[*]}"; exit 0; }
DEB_DIR="${FFMPEG_DEB_DIR:-$HOME/ffmpeg-debs}"
mkdir -p "$DEB_DIR/partial"
if compgen -G "$DEB_DIR/*.deb" >/dev/null; then
  if timeout 300 sudo DEBIAN_FRONTEND=noninteractive dpkg -i "$DEB_DIR"/*.deb >/dev/null 2>&1 && have; then
    echo "ffmpeg installed from cached debs (${SECONDS}s)"; exit 0
  fi
  echo "cached debs did not install cleanly; falling back to apt" >&2
fi
deadline=$(( SECONDS + ${FFMPEG_INSTALL_DEADLINE_S:-840} ))
opts=(-o DPkg::Lock::Timeout=60 -o Acquire::Retries=3 -o Acquire::http::Timeout=60
      -o APT::Keep-Downloaded-Packages=true -o "Dir::Cache::Archives=$DEB_DIR")
for attempt in 1 2; do
  left=$(( deadline - SECONDS )); [ "$left" -gt 60 ] || break
  if timeout "$left" sudo apt-get "${opts[@]}" update -qq; then
    left=$(( deadline - SECONDS )); [ "$left" -gt 30 ] || break
    if timeout "$left" sudo DEBIAN_FRONTEND=noninteractive apt-get "${opts[@]}" install -y -qq --no-install-recommends "${PKGS[@]}" \
       && have; then
      sudo chown -R "$(id -u):$(id -g)" "$DEB_DIR"; rm -rf "$DEB_DIR/partial" "$DEB_DIR/lock"
      echo "ffmpeg installed via apt (attempt $attempt, ${SECONDS}s); $(ls "$DEB_DIR"/*.deb 2>/dev/null | wc -l) debs kept for the cache"
      exit 0
    fi
  fi
  echo "ffmpeg install attempt $attempt failed or timed out after ${SECONDS}s" >&2
  sleep 5
done
echo "::error::FFMPEG_INSTALL_FAILED within ${FFMPEG_INSTALL_DEADLINE_S:-840}s" >&2
exit 1
