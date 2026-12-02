---
name: make-figure
description: Use when making or updating any figure for this project. Fixes file naming, resolution, labels and palette so a figure can go straight into a paper or poster.
---

# Making a figure

1. Read the data with pandas; never edit files under `data/`.
2. Plot with matplotlib, use the `tab10` palette, and label every axis with units.
3. For any mean, put N and the standard error in the legend or caption.
4. Save as PNG at 300 dpi under `figures/` with a date suffix:
   `figures/<name>_<YYYY-MM-DD>.png`. Never overwrite an existing file.
5. Save the script that made it next to the figure: `figures/<name>_<YYYY-MM-DD>.py`.
6. Open the PNG and look at it before reporting: labels readable, nothing clipped.
7. Report the figure path, the script path, and the data file used.

## Why these rules exist

- 2026-11-12: a figure already in the draft was overwritten.
- 2026-11-19: a 72-dpi figure looked blurry on the poster.
