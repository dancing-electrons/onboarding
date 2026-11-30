# Project: <one line on what this project is>

- Question: <what you are trying to find out>
- Data: <where the data lives>. Never modify anything there.
- Deliverable: <paper, poster, report, code> due <date>

## Rules

- Save figures as 300-dpi PNG under `figures/`; never overwrite one, add a date suffix.
- Label every axis, with units; use a colorblind-safe palette.
- State N and an uncertainty for every mean.
- Name the source file for every number you report.
- If something is unknown, say so instead of guessing.
- Run the tests (`<test command>`) before saying something works.

## Where things are

- Notes Claude should keep: `memory/`, one file per topic. Its index, imported on the next line, loads every session:

@memory/MEMORY.md

- Procedures: `.claude/skills/`

<!-- Keep this file under 200 lines. Move procedures to skills and details to memory/. -->
