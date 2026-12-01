"""Make five synthetic years of daily mean temperatures, in °F, for the talk's examples.

The numbers are invented: a seasonal cycle plus noise, seeded so every copy is identical.
Run: python3 make_data.py  (writes temperature.csv next to this file)
"""
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(20261202)
start, end = date(2021, 1, 1), date(2025, 12, 31)
rows = []
for day in range((end - start).days + 1):
    d = start + timedelta(days=day)
    seasonal = 54.5 - 19.8 * math.cos(2 * math.pi * (d.timetuple().tm_yday - 15) / 365.25)
    rows.append((d.isoformat(), round(seasonal + random.gauss(0, 4.5), 1)))
out = Path(__file__).with_name("temperature.csv")
with out.open("w", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["date", "temp_f"])
    writer.writerows(rows)
print("wrote", out, len(rows), "rows")
