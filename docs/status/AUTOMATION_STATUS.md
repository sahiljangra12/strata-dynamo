# Automation

| Workflow | When | What |
|---|---|---|
| `refresh.yml` | Daily, 03:23 New York | Fetch, check, recompute studies, second check, commit only if values changed, then deploy |
| `deploy.yml` | On push, or after a refresh | All tests, then GitHub Pages |
| `weekly.yml` | Sunday 11:40 UTC | Reproduce studies, test the live site, notice missed refreshes |

Pause everything: set the repository variable `AUTOMATION_PAUSED` to `true`. Problems open one GitHub issue. GitHub may delay scheduled runs, and it switches schedules off after 60 days without repository activity.

The brief listed 18 workflow files and ten daily time slots. They are combined into these three to save minutes. Literature discovery and written daily summaries are not automated.
