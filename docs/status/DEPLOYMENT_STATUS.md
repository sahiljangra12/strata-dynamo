# Deployment status

DEPLOYED and LIVE VERIFIED on 2026-12-29 at https://sahillab.com/strata-dynamo/ (GitHub redirects https://sahiljangra12.github.io/strata-dynamo/ there because of the account's existing domain setting; this repository has no CNAME file and set no domain).

Live checks in a real browser found and fixed: wrong color-key names for nine NASA layers, a Terra temperature layer whose pictures stop on 2 December 2026 (replaced by Aqua), a wrong default month for GRACE, and a slow first globe load.

Roll back: re-run an earlier successful "Test and deploy" run, or revert the commit on `main`.
