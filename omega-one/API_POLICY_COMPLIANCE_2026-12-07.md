# YouTube API Developer Policies: OMEGA compliance check (2026-12-07)

Source: developers.google.com/youtube/terms/developer-policies (fetched 2026-12-07).

| Policy | OMEGA today | Status |
|---|---|---|
| III.D.2.1.b Request only the scopes in use | Analytics: `yt-analytics.readonly` + `youtube.readonly`; write scopes are refused by code (`oauth_diagnostics`) | OK |
| III.D.1.d Credentials never shared or in open source | GitHub secrets only; the repo secret scan (test) blocks credential-shaped literals; diagnostics never print values | OK |
| III.D.1.d.3 Exactly one API project per client | One Google Cloud project for the read-only collector. Uploads go through Buffer's own project | OK (owner to confirm no second project is used for the same client) |
| III.E.4.a/b Authorized Data (analytics) stored as needed, re-confirm authorization every 30 days | Refreshed daily by the read-only collector; a failed refresh is reported per channel | OK |
| III.E.4.c/d Non-Authorized Data (public comments via API key) kept at most 30 days unless refreshed | **Fixed today:** `engagement.expire` deletes comments not re-retrieved within 30 days, on every run | FIXED (PR below) |
| III.E.4.h Derived metrics need a clear disclosure | **Fixed today:** the dashboard and growth report state that percentages, gaps, ratios, labels and verdicts are OMEGA calculations, not YouTube metrics | FIXED |
| III.E.4.h Never substitute a different number for a YouTube metric | Raw YouTube values are shown as retrieved; unknowns stay UNKNOWN | OK |
| III.E.1.a No stored copies of YouTube audiovisual content | We store only our own renders (R2, Drive, artifacts), never media downloaded from YouTube | OK |
| III.E.6 No scraping of YouTube applications | Public view counts come from YouTube's official RSS feed (documented feed, not an API Services call, not HTML scraping). Community and Studio are never automated | OK (low risk; Analytics now supplies authoritative views) |
| III.F.3.c / III.I No incentives for engagement, no spam or deception | `classify_cta` blocks incentives, sub4sub and giveaways; clickbait and advertiser-suitability screens | OK |
| III.I.2 / III.E.3.d Automated actions only with the user's prior consent | Publishing is scheduled for the owner's own channels by the owner-authorized system | OK |
| III.A Privacy policy + terms (YouTube API Services named, Google Privacy Policy link, YouTube ToS binding) | The OAuth consent screen links daaslivemediagroup.com/privacy and /terms. Their content could not be fetched from here | **OWNER CHECK** |
| III.E.4.g / III.D.2.3 Delete within 7 days on a deletion request or revocation | A revoked channel is reported (`TOKEN_REVOKED_OR_EXPIRED`); its stored analytics must be deleted within 7 days | Rule recorded for the operations run |

## Owner check (about 5 minutes)
Confirm that daaslivemediagroup.com/privacy and /terms contain all of the following. Add any that are missing:
- that the app uses **YouTube API Services**;
- a link to the **Google Privacy Policy** (https://policies.google.com/privacy);
- the statement that users are bound by the **YouTube Terms of Service** (https://www.youtube.com/t/terms);
- what data is stored and for how long;
- how to revoke access (https://security.google.com/settings/security/permissions).
