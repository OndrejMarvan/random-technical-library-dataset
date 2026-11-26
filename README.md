# Random Technical Library: synthetic occupancy dataset

A notebook that generates a two-year (2024-2025) dataset of visitor occupancy in a fictional university
library, the **Random Technical Library (RTL)**, at 15-minute resolution. It is built for Kaggle, as
practice data for cleaning, exploratory analysis, pattern detection, anomaly detection and forecasting.

**The data is fully synthetic.** No real visitor data is used. The library's layout and opening hours
are inspired by the publicly published opening hours of the National Library of Technology (NTK) in
Prague. The project is not affiliated with or endorsed by NTK, and the data says nothing about its
real visitors.

Kaggle dataset: _link coming soon_

> **Spoiler warning.** `rtl_dataset_generator.ipynb` contains the answers to the dataset tasks. If you
> want to solve them, start from the Kaggle files and [`rtl_starter.ipynb`](rtl_starter.ipynb).

## What the generator models

- Three counted zones: the main building (1,286 seats), a floor 3 night extension (320) and a small
  after hours room (80), each with its own opening hours, holiday rules and summer schedule
- Czech public holidays and two academic calendars (technical and medical students), all derived from
  the year, so they move correctly when `YEARS` changes
- A synthetic daily weather series that quietly drives demand
- Intraday curves, gradual closing, a soft capacity cap that produces "library is full" plateaus, and
  visitors who walk in, find no seat and leave
- Three independent measuring systems: occupancy sensors, turnstiles and hourly Wi-Fi device counts
- Real daylight saving changes in local time
- One-off events (fire alarms, outages, a hackathon, ...) and realistic data quality problems in the
  published copy

## How to run

```bash
pip install -r requirements.txt
jupyter notebook rtl_dataset_generator.ipynb
```

Run all cells. It takes well under a minute. `SEED` and `YEARS` at the top control everything: the same
seed reproduces the files exactly, and a different seed gives a different library.

## What is in the repo

| file | what it is |
|---|---|
| `rtl_dataset_generator.ipynb` | the generator, saved with its outputs |
| `rtl_starter.ipynb` | spoiler-free starter: loading, first cleaning pass, heatmaps, a baseline for Forecast A |
| `score.py` | grades your answers against the answer key |
| `assets/cover.png` | cover image for the Kaggle page (1120 x 560) |
| `output/kaggle/README.md` | the Kaggle data card |
| `output/kaggle/dataset-metadata.json` | metadata for the Kaggle CLI |

## What the generator writes

```
output/
  kaggle/                          # the published dataset
    rtl_occupancy_15min.csv        # ~210,000 rows, ~9.5 MB
    rtl_occupancy_15min.parquet    # the same table, ~1.5 MB
    rtl_wifi_hourly.csv
    rtl_weather_daily.csv
    README.md                      # the data card
    dataset-metadata.json
  answer_key/                      # not published
    rtl_calendar_truth.csv         # opening regime, holidays, academic periods, true and unmet demand per day
    rtl_events_and_issues.csv      # every injected event and data problem with timestamps
    rtl_occupancy_clean.csv.gz     # the data before any problems were injected
    rtl_wifi_clean.csv
  competition/                     # optional kit for a Kaggle community competition
    train.csv  test.csv  sample_submission.csv  solution.csv  ...
```

The generated data files are not committed: they are large and reproducible from the notebook. The
answer key stays out of the published dataset, so the tasks in the data card can be checked against it.

## Publishing on Kaggle

1. Run the generator.
2. Check `id` in `output/kaggle/dataset-metadata.json`: it must be `<your Kaggle username>/<dataset slug>`.
3. Upload with the [Kaggle CLI](https://github.com/Kaggle/kaggle-api):
   ```bash
   kaggle datasets create -p output/kaggle --dir-mode zip
   ```
   or drag the files from `output/kaggle/` into the web form and paste `README.md` as the description.
4. Add `assets/cover.png` as the dataset image, and publish `rtl_starter.ipynb` as a notebook on the
   dataset page.

Optional illustrations: save any of `hero.png`, `exam_season.png`, `night_room.png` and `systems.png`
into `assets/`, push them, and rerun the last cell of the generator. The data card then shows them
(served from GitHub) with a note that they are AI-generated.

## Checking answers

```bash
python score.py days      my_day_labels.csv   # date, label: teaching / exams / break (task 5)
python score.py anomalies my_anomalies.csv    # date: days with a data problem (task 7)
python score.py events    my_events.csv       # date: days with a one-off event (task 8)
python score.py forecast  my_forecast.csv     # timestamp, zone, occupancy (tasks 16 and 17)
```

## Competition kit

`output/competition/` holds everything for a Kaggle community competition based on Forecast B: train on
data up to 31 October 2025, predict the true occupancy for November and December, scored by MAE.
`solution.csv` has the `Usage` column Kaggle needs for the public and private leaderboards. The full
dataset contains the test period, so run the competition first or publish only one of the two.

## Licence

[CC0 1.0](LICENSE), matching the Kaggle dataset licence.
