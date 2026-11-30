# Skills

A skill is a folder with a `SKILL.md`: a short procedure Claude loads only when its description matches the task. Copy a skill folder into `.claude/skills/` to use it in a project, or into `~/.claude/skills/` to use it everywhere.

## When a note should become a skill

- The same lesson has come up at least twice.
- It is a procedure (steps), not a fact. Facts stay in memory.
- You have checked it on a case it was not written from.

## Keep it small

- One job per skill. A few short, reviewed skills work better than many long ones.
- Keep `SKILL.md` under 500 lines; move reference material to separate files.
- The `description` says *when* to use it. Put the key use case first.

## Skeleton

```markdown
---
name: <kebab-case-name>
description: Use when <the situation>. <What it makes sure of.>
---

# <Title>

1. <Step>
2. <Step>

## Why these rules exist

- <date>: <what went wrong>
```

Made one that works? Send it to the speaker; the address is on the last slide.
