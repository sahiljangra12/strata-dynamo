# Deployment status

DEPLOYED and LIVE VERIFIED on 2026-12-29 at https://sahillab.com/strata-dynamo/ (GitHub redirects https://sahiljangra12.github.io/strata-dynamo/ there because of the account's existing domain setting; this repository has no CNAME file and set no domain).

Live checks in a real browser found and fixed: wrong color-key names for nine NASA layers, a Terra temperature layer whose pictures stop on 2 December 2026 (replaced by Aqua), a wrong default month for GRACE, and a slow first globe load.

Roll back: re-run an earlier successful "Test and deploy" run, or revert the commit on `main`.

## Isolation

The HEAD commits of 14 other public repositories were noted before work and compared at 20:04 UTC. Eleven were identical, including `sahiljangra12.github.io`. Three had moved through other work going on the same day: `asankh-orbit`, `proof-gravity` and `stats-you-can-see`. This work pushed only to `strata-dynamo`. It made no DNS or Netlify change; no before-and-after copy of those settings was taken.
