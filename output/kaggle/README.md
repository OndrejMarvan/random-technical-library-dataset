# Random Technical Library: Who Studies at 2 AM?

*It is 1:47 on a January night. The main hall closed hours ago and the night floor is emptying, but a
small room by the side entrance is full. Every seat is taken, and people are still coming in.*

This dataset is two years of what the people counters of the **Random Technical Library (RTL)** saw:
every zone, every 15 minutes, from 1 January 2024 to 31 December 2025. Sensors that count heads,
turnstiles that count entries and exits, Wi-Fi that counts devices, and the weather outside.

It is **fully synthetic**, produced by an open-source simulation, and it behaves like the real thing:
morning rushes and empty Sundays, exam seasons that fill every desk, holidays, daylight saving changes,
and a counting system that fails in all the ways real ones do.

> **Synthetic data.** No real visitor data was used and the library is fictional. Its layout and opening
> hours are loosely inspired by the published opening hours of the National Library of Technology (NTK)
> in Prague, but the dataset has no connection to NTK and says nothing about its real visitors.
> The generator is public: https://github.com/OndrejMarvan/random-technical-library-dataset

## Why this dataset

- **It is messy in realistic ways.** Missing days, stuck counters, duplicated rows, inconsistent labels
  and values that cannot be right. Cleaning is part of the job.
- **There is a ground truth.** Real occupancy data never tells you whether your anomaly detector was
  right. This one can: the generator writes an answer key, and a scoring script grades your answers.
- **Three systems that disagree.** Occupancy sensors, turnstiles and Wi-Fi measure the same people in
  different ways and fail independently. Working out which one to trust is half the fun.
- **Something for every level.** Twenty tasks, from a first heatmap to forecasting and anomaly detection.

## Meet the library

| zone | seats | what it is |
|---|---|---|
| `main_building` | 1,286 | The daytime heart of the library. On a quiet Sunday you can pick any desk; on some weekdays you will not find one. |
| `floor3_night` | 320 | When the main building closes, one floor stays open late for everyone who is not done yet. |
| `after_hours_room` | 80 | A small room with its own entrance for night owls and very early birds. It opens when everything else is closed. |

Opening hours change with the day of the week, public holidays, the Christmas period and the summer.
They are not listed here on purpose: reconstructing them is one of the tasks.

## Mysteries in the data

A few questions to get you started. The full list is further down.

- **Who is in the library in August?** The universities next door are on holiday, yet the desks are not empty.
- **Are 80 seats enough at 2 AM?** How many night owls never find a seat?
- **Does rain send students to the library?** And what does a heatwave do?
- **Which holidays close the doors?** Some shut the library, others only change the hours.
- **What happened on that day?** One-off events leave footprints in the data. Find them all.
- **Can Wi-Fi fill the gap?** When the gates go dark, the Wi-Fi keeps counting.

## Files

| file | rows | content |
|---|---|---|
| `rtl_occupancy_15min.csv` | 210,317 | headcount and turnstile counts per zone, every 15 minutes |
| `rtl_occupancy_15min.parquet` | 210,317 | the same table as Parquet, with typed columns |
| `rtl_wifi_hourly.csv` | 17,534 | connected Wi-Fi devices in the whole building, every hour |
| `rtl_weather_daily.csv` | 731 | daily weather for the same period |

## Columns

`rtl_occupancy_15min.csv`

| column | description |
|---|---|
| `timestamp` | start of the 15-minute slot, **local Prague time**, no UTC offset |
| `zone` | zone label |
| `zone_seats` | number of seats in the zone |
| `occupancy` | people inside the zone at the **end** of the slot, from the occupancy sensors |
| `entries` | people counted entering the zone during the slot, from the turnstiles |
| `exits` | people counted leaving the zone during the slot, from the turnstiles |

`rtl_wifi_hourly.csv`

| column | description |
|---|---|
| `timestamp` | start of the hour, local Prague time, no UTC offset |
| `connected_devices` | average number of devices connected to the building Wi-Fi during the hour, all zones together |

`rtl_weather_daily.csv`

| column | description |
|---|---|
| `date` | calendar date |
| `temp_mean_c` | daily mean temperature, degrees Celsius |
| `temp_max_c` | daily maximum temperature, degrees Celsius |
| `precip_mm` | precipitation, mm |
| `snow` | 1 if the precipitation fell as snow |

## Things to know before you start

- **Timestamps are local time.** The spring daylight saving change skips an hour and the autumn one
  repeats an hour, so one day a year has 92 slots per zone and one has 100. These are real, not errors.
- **Three separate systems.** Occupancy sensors, turnstiles and Wi-Fi are independent. Entries minus
  exits will not always add up to the change in occupancy, and each system fails in its own way.
- Every zone is listed in every slot, including when it is closed. A closed zone should read 0.
- The data has not been cleaned. Expect missing slots, duplicates, inconsistent labels and values that
  cannot be right.
- Czech public holidays are listed at <https://en.wikipedia.org/wiki/Public_holidays_in_the_Czech_Republic>.

## Tasks

Levels are a rough guide: 🟢 beginner, 🟡 intermediate, 🔴 advanced.

1. 🟢 Clean the data: zone labels, duplicates, missing slots, impossible values. Which duplicates are real errors and which are not?
2. 🟢 Describe daily, weekly and yearly patterns. Build a weekday by hour heatmap per zone.
3. 🟢 Reconstruct each zone's opening hours and how they change over the year.
4. 🟢 Find the Czech public holidays. On which is the library closed, and on which does it use weekend hours? Compare with the official list.
5. 🟡 Label every day as teaching, exams or break, using the data only.
6. 🟡 The library stays busy for part of the summer. Who is using it, and when does their exam period end?
7. 🟡 Find the days when the counting or turnstile system failed. Describe each failure type.
8. 🔴 Find the one-off events.
9. 🟡 Find the days with reduced capacity.
10. 🟢 Compare the two years. Which patterns move with the calendar and which stay fixed?
11. 🟡 When is the library full? Share of open hours at or near capacity, by period.
12. 🔴 Is the after hours room big enough? Estimate unmet night demand during exams.
13. 🔴 Recommend staffing or opening hours changes.
14. 🟢 Join the weather file. Does rain or heat change attendance, and by how much?
15. 🟡 Is there a long-term trend once seasonality is removed?
16. 🟡 Forecast A: train on 2024, forecast all of 2025. Report MAE and RMSE.
17. 🔴 Forecast B: train up to 31 October 2025, forecast November and December.
18. 🔴 Build an anomaly detector and see how many of the task 7 problems it catches.
19. 🟡 Use the Wi-Fi file to fill the gaps in the occupancy data. How good is the reconstruction?
20. 🔴 Where do Wi-Fi and the counters disagree, and which system is wrong each time?

## Getting started

The starter notebook loads the files, does a first (deliberately incomplete) cleaning pass, draws a
heatmap per zone and fits a seasonal baseline for Forecast A. Beat its score. It is published with this
dataset and also lives in the repository as `rtl_starter.ipynb`.

## Check your answers

Run the generator from the repository to get the answer key: the true calendar, every injected event and
data problem, and the clean data before anything broke. `score.py` grades your day labels, anomaly days,
event days and forecasts against it. Try the tasks before you look: the generator code contains the answers.

## Provenance and licence

Generated with `SEED = 2025`. Running the notebook with the same seed reproduces these files exactly.
The answer key is produced by the same notebook but is not part of this dataset.

Licence: CC0 1.0 (public domain dedication). If you build something with it, share your notebook:
the most interesting answers are the ones nobody planned for.
