# Rotation Guard

**Ten aircraft swaps a day: which ones save the most delay?**

[Live demo](https://rotation-guard.streamlit.app) ·
[Two-minute video](VIDEO_URL) ·
[Project page](https://brahimsbt.github.io/rotation-guard.html)

![tests](https://github.com/brahimsbt/rotation-guard/actions/workflows/tests.yml/badge.svg)

![The app with ten recommended swaps](docs/images/app.png)

## The problem

When an aircraft lands late, its next flight often leaves late too. In US airline reports, late
aircraft are the first cause of delay: 40% of delay minutes from November 2025 to October 2026.

## The result

I replayed 61 days that the model never saw (September and October 2026, Southwest).
| Strategy | Simulated minutes saved per day |
| --- | --- |
| Ten random swaps | -177 |
| Simple rule | 261 |
| **Rotation Guard** | **309** |
| Perfect information | 577 |

It beat the simple rule on 42 of 61 days. The gain is about 6% of the simulated delay of these
aircraft. It comes from a simulator: nobody really made these swaps.

## How it works

See [architecture](docs/architecture.md). In five steps:

1. Python downloads and checks 7 million public flights.
2. dbt and DuckDB rebuild the route of each aircraft, in UTC.
3. LightGBM predicts the delay with only what is known two hours before departure.
4. A simulator follows the delay from flight to flight.
5. OR-Tools chooses at most ten swaps, one per aircraft.

## The limits

- The simulator is too optimistic. [Its error is published](docs/simulator.md).
- The tool does not know seats, crews, night maintenance or future weather.
- Public data shows the aircraft that really flew. Swaps already made are invisible.

More details: [model card](docs/model_card.md), [swap results](docs/swap_results.md),
[data quality](docs/data_quality.md).

## Run the demo*

It needs no data and no account.

```
python -m pip install -e ".[app]"
python -m streamlit run app/Swaps_of_the_day.py
```
## Rebuild everything

It needs Python 3.12, about 4 GB of disk space and time for the download.

```
python -m pip install -e ".[dev,warehouse,ml,api,app]"
python -m rotation_guard.ingest.download
python -m rotation_guard.ingest.convert
python -m rotation_guard.ingest.quality
python -m rotation_guard.ingest.utc
cd warehouse
dbt build
cd ..
python -m rotation_guard.model.train
python -m rotation_guard.simulate.compare validation
python -m uvicorn rotation_guard.api.main:app
```

## About

Built by Brahim Sabity, data and AI engineering student at ECE Paris.
I used an AI assistant to learn, to prepare code and to review it.
Data: US Bureau of Transportation Statistics. Code: MIT licence.