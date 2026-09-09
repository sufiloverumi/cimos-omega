from __future__ import annotations

import argparse
import json
import os
import secrets
import subprocess
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer

from .youtube_direct import authorization_url, exchange_authorization_code, _json_request, YOUTUBE_API


def _authorized_identity(access_token: str) -> tuple[str, str]:
    params = urllib.parse.urlencode({"part": "id,snippet", "mine": "true"})
    payload = _json_request(f"{YOUTUBE_API}/channels?{params}", access_token=access_token)
    items = payload.get("items") or []
    if len(items) != 1:
        raise RuntimeError("unable to resolve exactly one authorized YouTube channel")
    item = items[0]
    return str(item["id"]), str((item.get("snippet") or {}).get("title", ""))


def main() -> int:
    parser = argparse.ArgumentParser(description="One-time CIMOS YouTube OAuth bootstrap")
    parser.add_argument("--channel-key", required=True)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--set-github", action="store_true", help="Store refresh token + channel id using gh CLI")
    args = parser.parse_args()

    client_id = os.environ.get("YT_CLIENT_ID", "")
    client_secret = os.environ.get("YT_CLIENT_SECRET", "")
    if not client_id or not client_secret:
        raise RuntimeError("set YT_CLIENT_ID and YT_CLIENT_SECRET first")

    redirect_uri = f"http://localhost:{args.port}/callback"
    state = f"{args.channel_key}:{secrets.token_urlsafe(18)}"
    captured: dict[str, str] = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            captured["code"] = (query.get("code") or [""])[0]
            captured["state"] = (query.get("state") or [""])[0]
            body = b"CIMOS YouTube authorization received. You can close this tab."
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            return

    url = authorization_url(client_id, redirect_uri, state=state)
    print(f"Authorize {args.channel_key}: {url}")
    webbrowser.open(url)
    server = HTTPServer(("127.0.0.1", args.port), Handler)
    server.handle_request()
    server.server_close()

    if captured.get("state") != state or not captured.get("code"):
        raise RuntimeError("OAuth callback state/code validation failed")

    token_payload = exchange_authorization_code(
        client_id=client_id,
        client_secret=client_secret,
        code=captured["code"],
        redirect_uri=redirect_uri,
    )
    refresh_token = str(token_payload["refresh_token"])
    access_token = str(token_payload["access_token"])
    channel_id, channel_title = _authorized_identity(access_token)

    suffix = args.channel_key.replace("-", "_")
    refresh_secret = f"YT_REFRESH_{suffix}"
    channel_var = f"YT_CHANNEL_{suffix}"
    result = {
        "channel_key": args.channel_key,
        "channel_id": channel_id,
        "channel_title": channel_title,
        "refresh_secret_name": refresh_secret,
        "channel_variable_name": channel_var,
    }

    if args.set_github:
        subprocess.run(["gh", "secret", "set", refresh_secret, "--body", refresh_token], check=True)
        subprocess.run(["gh", "variable", "set", channel_var, "--body", channel_id], check=True)
        result["github_configured"] = True
    else:
        result["refresh_token"] = refresh_token
        result["github_configured"] = False

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
