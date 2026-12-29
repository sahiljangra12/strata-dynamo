# Scientific validation

- `pipeline/refresh.py`: 32 named checks over eight datasets. A failed check holds that dataset at its last verified version.
- `pipeline/verify.py`: 24 comparisons, standard library only. It includes its own netCDF reader and uses exact cell areas where the first program uses cosine weights. Result on 2026-12-29: 24 of 24 passed, tolerances fixed in the file.
- Rebuilt global mean against NASA's published value, 1951 to 2025: largest yearly gap 0.016 °C, limit 0.05 °C.
- `research/run.py --check`: all three studies reproduce exactly.
- Failure drills: unavailable provider, renamed column, impossible value, missing month, shortened record, HTML in place of data, and recovery. All keep or restore verified data.
- References: five of the seven were matched to a library, agency, repository or journal page by search. Tucker (1979) and Robinson (1950) were not looked up again. No retraction search was done.
