"""Grade answers to the RTL dataset tasks against the answer key written by the generator notebook.

Usage:
    python score.py days      my_day_labels.csv   # columns: date, label (teaching / exams / break)
    python score.py anomalies my_anomalies.csv    # columns: date  (days with a data problem, task 7)
    python score.py events    my_events.csv       # columns: date  (days with a one-off event, task 8)
    python score.py forecast  my_forecast.csv     # columns: timestamp, zone, occupancy  (tasks 16 and 17)

Add --key PATH if the answer key is not in output/answer_key.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROW_LEVEL = {"dropped_row", "duplicated_row"}   # row problems, graded by task 1 rather than by day
ZONE_ALIASES = {"AH_ROOM": "after_hours_room"}


def covered_days(issues):
    """Map every day touched by an event or problem to the problem names on that day."""
    days = {}
    for e in issues.itertuples():
        start = pd.Timestamp(e.start).normalize()
        if e.name == "zone_renamed" or pd.isna(e.end) or e.end == "":
            last = start
        else:
            last = (pd.Timestamp(e.end) - pd.Timedelta(minutes=1)).normalize()
        for d in pd.date_range(start, last):
            days.setdefault(d, set()).add(e.name)
    return days


def precision_recall(found, truth_days, label):
    found = set(pd.to_datetime(pd.Series(found)).dt.normalize())
    hits = found & set(truth_days)
    precision = len(hits) / len(found) if found else 0.0
    recall = len(hits) / len(truth_days) if truth_days else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    print(f"{label}: {len(found)} days submitted, {len(truth_days)} true days")
    print(f"precision {precision:.2f}   recall {recall:.2f}   F1 {f1:.2f}\n")
    by_name = {}
    for d, names in truth_days.items():
        for n in names:
            by_name.setdefault(n, [0, 0])
            by_name[n][1] += 1
            by_name[n][0] += d in found
    print("recall by type (days found / days):")
    for n, (h, t) in sorted(by_name.items()):
        print(f"  {n:28s} {h:3d} / {t:3d}")


def score_days(sub, key):
    truth = pd.read_csv(key / "rtl_calendar_truth.csv", parse_dates=["date"])
    sub = sub.assign(date=pd.to_datetime(sub.date), label=sub.label.str.strip().str.lower())
    m = truth.merge(sub, on="date", how="left")
    missing = m.label.isna().sum()
    acc = (m.label == m.tech_kind).mean()
    print(f"accuracy against the technical-university calendar: {acc:.3f}  ({missing} days not labelled)\n")
    print(pd.crosstab(m.tech_kind, m.label.fillna("(none)"), rownames=["true"], colnames=["yours"]))


def score_anomalies(sub, key):
    issues = pd.read_csv(key / "rtl_events_and_issues.csv")
    issues = issues[(issues.category == "data_issue") & ~issues.name.isin(ROW_LEVEL)]
    precision_recall(sub.date, covered_days(issues), "data problem days")


def score_events(sub, key):
    issues = pd.read_csv(key / "rtl_events_and_issues.csv")
    precision_recall(sub.date, covered_days(issues[issues.category == "event"]), "event days")


def score_forecast(sub, key):
    clean = pd.read_csv(key / "rtl_occupancy_clean.csv.gz")
    sub = sub.assign(zone=sub.zone.replace(ZONE_ALIASES), timestamp=pd.to_datetime(sub.timestamp).dt.strftime("%Y-%m-%d %H:%M:%S"))
    # the repeated autumn hour gives two rows with the same timestamp; match them in order
    for df in (clean, sub):
        df["n"] = df.groupby(["timestamp", "zone"]).cumcount()
    m = sub.merge(clean, on=["timestamp", "zone", "n"], how="left", suffixes=("_pred", ""))
    unmatched = m.occupancy.isna().sum()
    m = m.dropna(subset=["occupancy", "occupancy_pred"])
    err = m.occupancy_pred - m.occupancy
    print(f"{len(m):,} rows scored ({unmatched} not found in the clean data)\n")
    print(f"{'zone':18s} {'MAE':>8s} {'RMSE':>8s}")
    for z, e in err.groupby(m.zone):
        print(f"{z:18s} {e.abs().mean():8.2f} {np.sqrt((e ** 2).mean()):8.2f}")
    print(f"{'all':18s} {err.abs().mean():8.2f} {np.sqrt((err ** 2).mean()):8.2f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task", choices=["days", "anomalies", "events", "forecast"])
    ap.add_argument("file", type=Path)
    ap.add_argument("--key", type=Path, default=Path("output/answer_key"))
    args = ap.parse_args()
    if not args.key.exists():
        raise SystemExit(f"answer key not found in {args.key}; run rtl_dataset_generator.ipynb first")
    sub = pd.read_csv(args.file)
    {"days": score_days, "anomalies": score_anomalies, "events": score_events,
     "forecast": score_forecast}[args.task](sub, args.key)


if __name__ == "__main__":
    main()
