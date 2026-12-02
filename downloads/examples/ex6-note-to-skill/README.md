# Example 6: a memory note becomes a skill

**What it shows:** facts stay in memory; a procedure that keeps coming back becomes a skill, and the note shrinks to a pointer.

- `before/memory/figures.md`: two dated notes, each a lesson learned the hard way.
- `after/skills/make-figure/SKILL.md`: the same lessons as a short procedure (17 lines of body).
- `after/memory/figures.md`: what is left in memory, a one-line pointer.

## Try it

1. Put `before/memory/figures.md` in your project's `memory/` folder.
2. Ask Claude: *"The figure notes in memory/ describe a procedure. Turn them into a skill at .claude/skills/make-figure/SKILL.md, keep the dated reasons at the bottom, and replace the notes with a one-line pointer."*
3. Read the skill it writes before you keep it. Compare with `after/`.
4. Copy `after/skills/make-figure/` to `.claude/skills/make-figure/` (Claude Code finds project skills only under `.claude/skills/`).

## Or let skillify do it

In a second copy of the project with the same `before/memory/figures.md`, run oh-my-claudecode's skillify instead of the plain prompt:

```
/oh-my-claudecode:skillify The figure notes in memory/ describe a procedure. Turn them into a skill for this project.
```

Skillify first asks whether the workflow is worth a skill at all, and may answer "documentation only". If it writes one, the file is `.omc/skills/<name>.md` (a flat file with `triggers:` in its frontmatter, loaded by oh-my-claudecode), not `.claude/skills/<name>/SKILL.md`, and it leaves the memory note as it was. Compare the two skill files: which rules, pitfalls and checks does each keep?

## When to promote a note

- The same lesson has come up at least twice.
- It is a procedure (steps), not a fact.
- You have checked it on a case it was not written from.

This example keeps notes in a project folder called `memory/`. Claude Code's built-in auto memory keeps them in `~/.claude/projects/<project>/memory/`; the idea is the same.
