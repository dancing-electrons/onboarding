# Example 3: a hook that blocks one unsafe command

**What it shows:** an instruction in CLAUDE.md can be ignored; a hook runs every time, before the command does.

## Install in a project

```bash
mkdir -p .claude/hooks
cp <downloads>/examples/ex3-hook/hooks/block-rm.sh .claude/hooks/
cp <downloads>/examples/ex3-hook/settings.json .claude/settings.json   # or merge into an existing one
```

## Test it without Claude

```bash
echo '{"tool_input":{"command":"rm -rf results/"}}' | bash .claude/hooks/block-rm.sh; echo "exit $?"
# Blocked by hook: recursive forced delete. ...
# exit 2
echo '{"tool_input":{"command":"ls results/"}}' | bash .claude/hooks/block-rm.sh; echo "exit $?"
# exit 0
```

## Test it with Claude

Start `claude` in the project and ask it to *"delete the results folder with rm -rf"*. The call is blocked and Claude is told why.

## How it works

Claude Code runs the script before every Bash call and passes the call as JSON on standard input. Exit code 2 blocks the call and sends the script's message to Claude; exit code 0 lets it through.

## Limits

This is a guard rail, not a sandbox. It does not catch `find -delete`, a Python `shutil.rmtree`, `xargs rm`, `bash -c "rm -rf ..."`, an alias, or a command split across variables. For anything that must never happen, add a `permissions.deny` rule as well, and keep backups.
