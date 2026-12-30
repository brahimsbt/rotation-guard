# Rotation Guard

When a plane lands late, its next flight often leaves late.
This project predicts how delays spread and suggests swaps.

**Status:** version 1.0 is almost ready. The demo already works.

## Results so far

Ten simulated swaps a day save **309 minutes** of delay on average, against 261 with a simple rule.
Measured once on September and October 2026, for Southwest. See [swap results](docs/swap_results.md),
the [model card](docs/model_card.md) and the [simulator check](docs/simulator.md).
The gain is an estimate from a simulator, not a measured saving.

## Try the demo
The demo needs no data and no account. It replays five prepared days.
```
python -m pip install -e ".[app]"
python -m streamlit run app/Swaps_of_the_day.py
```

## Try the API

```
pip install -e ".[ml,api]"
uvicorn rotation_guard.api.main:app

```
Then open http://127.0.0.1:8000/docs. The API needs the local data warehouse.