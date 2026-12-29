# StrataDynamo

**Understanding Earth. Anticipating change.** A division of Sahil Lab.

Live: https://sahiljangra12.github.io/strata-dynamo/

A static site for exploring climate, air, land, water and energy with checked public data. It has a 3D globe and flat map with 17 layers, nine downloadable datasets, three reproducible studies, Baltimore heat by neighborhood, country and city profiles, and chart and map studios. Everything runs free on GitHub Pages and GitHub Actions.

It is independent and not endorsed by NASA, NOAA, EPA, USGS or Johns Hopkins University. Checks are automated and internal, not peer review.

## Run it

```bash
npm ci && npm run build && npm run serve      # http://localhost:4321/strata-dynamo/
pip install -r pipeline/requirements.txt -r tests/requirements.txt
python pipeline/refresh.py                    # fetch, check and publish into public/data
python pipeline/verify.py                     # second, separate check
python research/run.py --check                # reproduce the studies
npm test && python -m pytest tests/pipeline && npx playwright test
```

## Where things are

| Path | What |
|---|---|
| `pipeline/` | `refresh.py` fetches and checks, `verify.py` recalculates with the standard library only, `baltimore.py` builds the tract layer |
| `research/run.py` | All three studies |
| `public/data/` | Published data and `manifest.json` with sources, checksums and checks |
| `src/` | Pages, globe, map, charts, search |
| `tests/` | Science, failure drills, browser and accessibility |
| `docs/status/` | What is done, what is not, and why |

Code is MIT. Data keeps its own licenses: see [DATA-LICENSES.md](DATA-LICENSES.md).
