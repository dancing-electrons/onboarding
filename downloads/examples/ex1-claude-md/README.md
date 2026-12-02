# Example 1: the same request, with and without CLAUDE.md

**What it shows:** ten lines of project context change what you get back, without changing the request.

## Run 1: without CLAUDE.md

```bash
mkdir -p ~/talk-examples/ex1/run1/data && cd ~/talk-examples/ex1/run1
cp <downloads>/examples/data/temperature.csv data/
claude
```

Paste the prompt from `prompt.txt`. No `CLAUDE.md` exists yet anywhere in the example, so run 1 cannot read it.

## Run 2: with CLAUDE.md

Only after run 1 is over:

```bash
mkdir -p ~/talk-examples/ex1/run2/data && cd ~/talk-examples/ex1/run2
cp <downloads>/examples/data/temperature.csv data/
cp <downloads>/examples/ex1-claude-md/CLAUDE.md .
claude
```

Paste the same prompt in this new session.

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
