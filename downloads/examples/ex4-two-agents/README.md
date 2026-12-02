# Example 4: two named agents message each other

Two Claude Code sessions work in the same folder, side by side in tmux. Each one gets a name when
you start it: Alice writes, Bob reviews. Because they have names, each can message the other with
an @-mention, such as `@Bob`. Neither session sees the other's context, so Bob reads the draft
with fresh eyes. You start the exchange; after that they talk to each other.

Needs: tmux, Claude Code v2.1.232 or later (`claude --version`), and `data/temperature.csv` from
the examples. On native Windows, use v2.1.234 or later, or run everything inside WSL 2.

## Set up

```bash
mkdir -p ex4/data && cp temperature.csv ex4/data/
cd ex4
tmux new -s ex4
```

Press `Ctrl-b %` to split the window into left and right panes. Use `Ctrl-b` followed by an
arrow key to move between them. Start one named session in each pane:

- Left pane: `claude --name Alice`
- Right pane: `claude --name Bob`

Check that they can see each other: type `/list-agents` in either pane. The other session should
be listed by name.

## Run one round

1. **Right pane (Bob), first:**

   ```
   You are the critic. When @Alice sends you a draft, list its 3 most serious problems, each with its line. Don't edit the draft. Send the list back to @Alice.
   ```

2. **Left pane (Alice):**

   ```
   Draft a 150-word poster abstract from data/temperature.csv. Save it as draft.md, then ask @Bob to review it. When he replies, fix what you agree with; for the rest, say why.
   ```

When you type `@` and the first letters of a name, Claude Code offers the session from a list,
the same way it offers files. Bob's review arrives in Alice's pane as a short line starting
`Message from @Bob`; press `Ctrl+O` to read it in full.

## What to look at

- Did Bob find anything Alice missed, such as a claim the data can't support or a number with no
  units or uncertainty?
- Did Alice push back on any point? Bob can be wrong too.
- A message is plain text. If Alice writes `@draft.md` in her message, Bob doesn't get the file
  attached; he opens it himself.
- Run `/context` in both panes: each session paid for its own reading.
- Two sessions can keep answering each other, and every message costs tokens. If the exchange
  doesn't stop after one round, exit one of the sessions (`/exit`).

The Superpowers and oh-my-claudecode plugins automate this loop: a fresh agent reviews, and the
work goes back for fixes, without you starting each step.

Source: Claude Code documentation, "Message your other Claude Code sessions"
(https://code.claude.com/docs/en/cross-session-messaging).
