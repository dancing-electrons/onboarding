# Example 1: the same request, with and without CLAUDE.md

**What it shows:** ten lines of project context change what you get back, without changing the request.

## Set up

```bash
mkdir -p ~/talk-examples/ex1/data && cd ~/talk-examples/ex1
cp <downloads>/examples/data/temperature.csv data/
cp <downloads>/examples/ex1-claude-md/CLAUDE.md CLAUDE.md.off   # parked for run 1
```

## Run 1: without CLAUDE.md

Start `claude` in the folder and paste the prompt from `prompt.txt`. Save what you get (`mv figures figures-run1`).

## Run 2: with CLAUDE.md

```bash
mv CLAUDE.md.off CLAUDE.md
```

Start a **new** `claude` session (so run 1 is not in its context) and paste the same prompt.

## Compare

| Check | Run 1 | Run 2 |
|---|---|---|
| Temperatures shown in °C (the data are in °F) | | |
| Axis labels have units | | |
| Each monthly mean states N | | |
| Each mean has an uncertainty | | |
| Figure file has a date suffix | | |
| Numbers name their source file | | |

The point is not that run 1 is wrong. It is that "it can" does not mean "it will": the agent follows the conventions you write down, and guesses the rest.

The data are synthetic (see `../data/make_data.py`).
