# Example 2: delegate the reading

**What it shows:** when subagents read the papers and return short summaries, the main session's context stays small.

## Set up

```bash
mkdir -p ~/talk-examples/ex2/papers && cd ~/talk-examples/ex2
# put three PDFs you are allowed to share with the model into papers/
```

## Run 1: direct

Start `claude`, paste `prompt-direct.txt`. When it finishes, run `/context` and note the tokens used by messages.

## Run 2: delegated

Start a **new** session, paste `prompt-delegated.txt`, then run `/context` again.

## Compare

- How many tokens does the main session hold after each run?
- Pick one bullet and check its page number yourself. A summary is only as good as what the subagent chose to keep.

## What the evidence says

Delegation keeps the main session's context smaller; whether the final answer is better depends on the task. It helps most when the pieces are independent (three separate papers) and can hurt when they are tightly linked (one long derivation).
