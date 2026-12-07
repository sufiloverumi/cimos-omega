# daaslivemediagroup.com: YouTube API compliance amendments (drafted 2026-12-07)

Required by YouTube API Developer Policies III.A for the read-only analytics app on the OAuth consent screen.
A daily check (`site_compliance`, omega-analytics workflow → omega-ledger/site_compliance.json) reads the live pages and
lists exactly which items are missing. Paste only the sections it reports as missing. Plain-language drafts, not legal
advice; adjust the retention numbers if the system's practice changes.

## A. Privacy policy: add a section "YouTube data"

> **YouTube API Services.** DAAS Live Media Group uses YouTube API Services to read analytics for YouTube channels that
> we own and operate. By authorizing our application you also agree to the Google Privacy Policy:
> https://policies.google.com/privacy.
>
> **What we access.** With your authorization we read, but never change, channel and video analytics (views, watch time,
> average view duration, audience retention, subscribers gained and lost, likes and comments counts) and public channel
> and video details. We also read public comments on our own videos with an API key. We do not access private
> messages, payment data or any account other than our own channels.
>
> **How we use it.** Only to measure and improve our own content and publishing schedule. We do not sell this data,
> use it for advertising, or share it with third parties, except service providers that store our own operational
> records (GitHub) under confidentiality.
>
> **Retention.** Authorized analytics are refreshed daily and kept while our authorization is active; if access is
> revoked, we delete the stored analytics within 7 days. Public comment data is deleted after 30 days unless it is
> refreshed from YouTube.
>
> **Revoking access.** You can revoke our application's access at any time at
> https://security.google.com/settings/security/permissions.
>
> **Contact.** Questions or deletion requests: [owner email].

## B. Terms of service: add a section "YouTube"

> This application uses YouTube API Services. By using it you agree to be bound by the YouTube Terms of Service
> (https://www.youtube.com/t/terms). Use of YouTube data is also governed by the Google Privacy Policy
> (https://policies.google.com/privacy) and by our Privacy Policy (https://daaslivemediagroup.com/privacy).

## Who can apply it
Editing the website needs the site's admin login, which the automation does not hold (and should not). If a site
builder (Wix, Squarespace, WordPress, GitHub Pages) hosts the pages and later grants an authorized publishing route,
this becomes automatic; until then it is a one-time paste of the missing sections.
