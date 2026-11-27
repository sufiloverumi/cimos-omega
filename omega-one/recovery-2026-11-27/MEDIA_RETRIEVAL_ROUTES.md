# Alternative authorized retrieval routes for the 7 assets (no repeat of the failing hostname)

Observed: ChatGPT's curl to the `r2.dev` public host exited with code 6 (DNS resolution failure). My sandbox cannot reach the host either (allowlist refusal), so neither result says whether the object exists. Do not retest that hostname from either AI environment.
Hypotheses (UNKNOWN): H1 the AI sandboxes' DNS/egress is restricted; H2 the public r2.dev access for the bucket was changed. A browser on your own computer separates them (one visit, below).

Route order (all use your own accounts; none spends money):
1. **Buffer's own copy (preferred).** Each of the 8 posts holds its media. Open the post in Buffer and download the attached video, or give me the post IDs and I read them with the repo's `GetPost` query (it does not return a media URL field, so the download itself is manual or needs the Buffer API docs: UNKNOWN).
2. **Cloudflare dashboard.** R2 > bucket `daas-tiktok-media` > search each filename > Download. Different hostname from r2.dev; also tells you the real object prefix, which I need for the manifest.
3. **R2 S3 endpoint from a GitHub runner** (`<R2_ACCOUNT_ID>.r2.cloudflarestorage.com`, repo secrets already exist). Needs a workflow run (about 1 minute of free-tier Actions) and a workflow to be enabled or added: NOT authorized yet; needs your explicit yes.
4. **Google Drive** exact-filename search, if the files were ever mirrored there.
5. **Your computer** (original render outputs), via the desktop app folder bridge or an upload to this chat.
6. Regenerate only if 1-5 fail.

After any retrieval, put the files in one folder and run, offline:
`python3 -m cimos_control.media_verify *.mp4` (needs ffprobe, which is available). It checks H.264 + AAC, 1080x1920, 30 fps, SAR 1:1, nonzero size, real media (not an HTML error page), sha256, and flags duplicate content. Exit 0 only if every file passes.
Then compare each sha256 with the other Buffer entry; this settles the LLC vs S Corp duplicate.

## Post-ID reconciliation: BLOCKED
The message said eight Buffer post IDs were supplied. None arrived in the text or as an attachment. Send them as plain text (post ID, channel, filename if known). I will not infer them. Expected result: 8 posts map to 7 unique files (LLC vs S Corp twice).
