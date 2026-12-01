"""Fails CI if a credential-shaped string is committed. The repository is public (2026-12-01): a webhook or key in any
tracked file is exposed immediately. Values belong in GitHub secrets (${{ secrets.NAME }}), never in files."""
import re
import subprocess
from pathlib import Path

PATTERNS = {
    "make_webhook": r"https://hook\.[a-z0-9]+\.make\.com/[A-Za-z0-9]{16,}",
    "zapier_hook": r"https://hooks\.zapier\.com/hooks/catch/\d+/[A-Za-z0-9]+",
    "aws_key_id": r"\bAKIA[0-9A-Z]{16}\b",
    "github_token": r"\b(?:ghp|gho|ghs|ghu|ghr)_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b",
    "openai_or_anthropic_key": r"\bsk-(?:ant-)?[A-Za-z0-9_-]{32,}\b",
    "slack_token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b",
    "google_api_key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "google_oauth_token": r"\bya29\.[0-9A-Za-z_-]{20,}\b|\b1//0[0-9A-Za-z_-]{30,}\b",
    "private_key": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |)PRIVATE KEY-----",
    "bearer_literal": r"Bearer\s+[A-Za-z0-9._-]{30,}",
}
SKIP = {"tests/test_secret_scan.py"}


def tracked_files():
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=False).stdout.split()
    return out or [str(p) for p in Path(".").rglob("*") if p.is_file() and ".git" not in p.parts]


def test_no_credentials_in_tracked_files():
    hits = []
    for f in tracked_files():
        if f in SKIP or f.endswith((".mp4", ".png", ".jpg", ".wav", ".onnx", ".bin", ".zip")):
            continue
        try:
            text = Path(f).read_text(encoding="utf-8", errors="ignore")
        except (OSError, IsADirectoryError):
            continue
        for name, rx in PATTERNS.items():
            for m in re.finditer(rx, text):
                hits.append(f"{f}: {name}: {m.group(0)[:24]}…")
    assert not hits, "credential-shaped strings committed:\n" + "\n".join(hits)


def test_scanner_catches_the_kinds_that_leaked_before():
    samples = {"make_webhook": "https://hook.us2.make.com/" + "a" * 32, "aws_key_id": "AKIA" + "B" * 16,
               "private_key": "-----BEGIN PRIVATE KEY-----"}
    for name, s in samples.items():
        assert re.search(PATTERNS[name], s), name
