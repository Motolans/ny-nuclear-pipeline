# NY Nuclear Backbone: Appendix D data

Tidy tables and checks behind a series on New York's proposed 5 GW nuclear buildout (PSC Case 26-E-0335), built from the NYSERDA/DPS _Advanced Nuclear Policy Options Paper_ (June 12, 2026), Appendix D.

**Status (2026-11-30):** installment 1 (financing mechanisms, Vogtle/Shoreham) shipped Oct 2026. Installment 2 (price at COD and required revenue by support tier, state support per GW) drafted. Installment 3 (pipelines) in progress.

## Rebuild

```
pip install -r requirements.txt
python scripts/build.py
```

Reads `data/raw/`, writes `data/clean/`, and stops with a message if any check fails.

## Layout

- `data/raw/`: tables as transcribed from the paper (see `data/raw/README.md`)
- `data/clean/`: tidy tables with per-GW values
- `scripts/build.py`: cleaning plus checks
- `docs/`: sources, data dictionary and decisions, work log, claims ledger
- `charts/`: Datawrapper chart registry

## Caveats

Transcribed by hand. Per-GW figures are my arithmetic, not the paper's. "Public support" means state-funded support (PV of grants and ANZECs) and excludes the federal ITC and federal debt.
