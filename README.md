# Random Technical Library: synthetic occupancy dataset

A notebook that generates a two-year (2024-2025) dataset of visitor occupancy in a fictional university
library, the **Random Technical Library (RTL)**, at 15-minute resolution. It is built for Kaggle, as
practice data for cleaning, exploratory analysis, pattern detection, anomaly detection and forecasting.

**The data is fully synthetic.** No real visitor data is used. The library's layout and opening hours
are inspired by the publicly published opening hours of the National Library of Technology (NTK) in
Prague. The project is not affiliated with or endorsed by NTK, and the data says nothing about its
real visitors.

Kaggle dataset: _link coming soon_

## What the generator models

- Three counted zones: the main building (1,286 seats), a floor 3 night extension (320) and a small
  after hours room (80), each with its own opening hours, holiday rules and summer schedule
- Czech public holidays and two academic calendars (technical and medical students), all derived from
  the year, so they move correctly when `YEARS` changes
- A synthetic daily weather series that quietly drives demand
- Intraday curves, a soft capacity cap that produces "library is full" plateaus, separate occupancy and
  turnstile systems, and real daylight saving changes in local time
- One-off events (fire alarms, outages, a hackathon, ...) and realistic data quality problems in the
  published copy

## How to run

```bash
pip install -r requirements.txt
jupyter notebook rtl_dataset_generator.ipynb
```

Run all cells. It takes well under a minute. `SEED` and `YEARS` at the top control everything: the same
seed reproduces the files exactly, and a different seed gives a different library.

## What it writes

```
output/
  kaggle/                          # the published dataset
    rtl_occupancy_15min.csv        # ~210,000 rows, ~9.5 MB
    rtl_weather_daily.csv
    README.md                      # the Kaggle data card
  answer_key/                      # not published
    rtl_calendar_truth.csv         # opening regime, holidays, academic periods, true demand per day
    rtl_events_and_issues.csv      # every injected event and data problem with timestamps
    rtl_occupancy_clean.csv.gz     # the data before any problems were injected
```

The generated CSVs are not committed: they are large and reproducible from the notebook. Only the data
card (`output/kaggle/README.md`) is tracked. The answer key stays out of the published dataset, so the
tasks in the data card can be checked against it.

## Licence

[CC0 1.0](LICENSE), matching the Kaggle dataset licence.
