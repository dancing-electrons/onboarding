"""Make a synthetic year of daily mean temperatures for the talk's examples.

The numbers are invented: a seasonal cycle plus noise, seeded so every copy is identical.
Run: python make_data.py  (writes temperature.csv next to this file)
"""
import csv
import math
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(20261202)
start = date(2025, 1, 1)
rows = []
for day in range(365):
    seasonal = 12.5 - 11.0 * math.cos(2 * math.pi * (day - 15) / 365)
    rows.append(((start + timedelta(days=day)).isoformat(), round(seasonal + random.gauss(0, 2.5), 1)))
out = Path(__file__).with_name("temperature.csv")
with out.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["date", "temp_c"])
    writer.writerows(rows)
print("wrote", out, len(rows), "rows")
