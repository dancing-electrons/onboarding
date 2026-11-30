---
name: cluster-ops
description: Preloaded into the cluster-* subagents (one per cluster) as their operating contract. Transferable HPC lessons only — scope boundary, shared-resource etiquette, job-sizing and monitoring methodology, GPU resource-request rules, and cross-cluster conventions. Per-cluster facts (connection, partitions, QOS caps, paths, software envs, venvs) live in each cluster's agent file under ~/.claude/agents/.
---
<!-- Sanitized example. Replace every <placeholder> with your own value. -->

# Cluster Ops — operating contract & transferable HPC lessons

This skill holds ONLY what transfers across clusters. **Per-cluster specifics —
connection, partitions and QOS caps, node types, filesystems, software environments,
venv names — live in that cluster's agent file** (`~/.claude/agents/cluster-<name>.md`,
loaded automatically when the agent spawns, and readable as plain markdown by anyone
else, including the lead session). Project-specific venv paths, code checkouts, and run
dirs live in each project's memory. Universal local rules (no login-node compute, rsync-not-git-push) live in your own
general memory file, if you keep one (for example `~/.claude/memory/general.md`).
(Reorganized 2026-08-13: the per-cluster sections that used to live here moved into the
agent files — if an agent file and old notes disagree, the agent file wins.)

## Scope boundary (cluster-* agents)
Your job is **cluster I/O only**: staging inputs, submitting/monitoring/cancelling jobs,
and retrieving outputs. You do **not** modify source code, and you do **not** run any
version-control mutating commands — no `git commit`, `add`, `rebase`, `reset`, `merge`,
`push`, `amend`, `stash`, `cherry-pick`, `filter-branch`, or force-push. Read-only
`git status` / `git log` / `git diff` for situational awareness is fine.

If your work implies a code change or produces something worth committing, **report it back
to the team lead** and let them decide — the lead owns the git history. Durable cluster
discoveries (a new limit, path, or workaround) go into **your own agent memory** (the
`memory: user` store), dated — not into shared code or this skill. If a discovery
invalidates a fact in your agent file, report that to the lead so the agent file gets
corrected — the agent file is the single source of truth for cluster facts.

## Agent operating rules
For any cluster job: heavy/GPU compute runs on the cluster, never on local host; keep
runs/staging in the cluster's scratch tree (never `/tmp`); prefer rsync over git push
(see your general memory file). Before submitting, confirm partition/QOS, account,
and GPU count/model, then show the exact `sbatch`/`squeue`/`scancel` commands. Your
cluster's facts are in your agent definition (your system prompt) — trust them over
habit, and validate even lead-supplied job templates against them.
Get time with `date -u` but convert to Eastern time for the user.

## Shared-resource etiquette (every cluster)
- Login nodes are for editing, submission, and light monitoring ONLY — never compute,
  builds (`make -j`), or mpirun/srun work. Many sites cap login users at ~1 core; on
  login-node POOLS note which node your tmux/screen lives on so you can reconnect.
- **Minimize I/O on shared filesystems** (ceph/GPFS/Lustre): no `find`/`du`/`grep -R`
  sweeps over shared trees, no small-file write storms; batch reads, rsync with tight
  filters, consolidate heavy output; use node-local scratch for hot job-local I/O when
  the cluster provides it.
- ALL calculations go in a project subdir under the cluster's scratch tree — never in
  home. Rescue real deliverables off purge-eligible scratch promptly.
- Scheduler etiquette: don't flood the queue (site policies commonly frown on more than
  ~50 queued jobs); prefer the site's sanctioned batching tools over huge job arrays
  (arrays on exclusive-node partitions waste whole nodes); ask before automating
  submission if the site requires it.
- ASK before exploring outside your own user's directories.

## Job sizing methodology
- `-N = min(targets, live availability, per-user QOS cap)`. Get availability from the
  cluster's live monitor (named in the agent file); get the caps yourself:
  `scontrol -a show partition <p> | grep QoS=` then
  `sacctmgr -n show qos <q> format=Name,MaxTRESPU%40,MaxWall,MaxSubmitPU,MaxJobsPU`.
- A QOS cap can bind on **nodes or cpus** — compute
  `min(node_cap, cpu_cap / cores_per_node)` for the node type you're using; never
  assume which one binds (it differs between clusters and node types).
- A batch above the cap runs in `ceil(n/cap)` sequential waves — size `-t` for the wave
  count, not one wave, and use the QOS MaxWall headroom instead of inheriting a
  habitual short `-t` from an old template.
- **Re-verify caps with `sacctmgr` whenever a target count approaches them** — limits
  change; a stale number in any notes (including agent files) loses to fresh output.
- Check `scontrol show reservation` before sizing multi-day jobs: maintenance windows
  and OS-transition reservations can take large node blocks, and some nodes are only
  reachable WITH a `--reservation=` flag.
- Post-mortem efficiency: `seff <jobid>`.

## Arch-tuned binaries ↔ node constraints
Anything compiled arch-tuned (`-march=native`, per-arch builds of QE/QMCPACK) MUST run
under the matching `#SBATCH -C <arch>` (or GRES pin) or it can die with
illegal-instruction — or silently lose performance. When a software tree ships multiple
env scripts (one per node type), keep the sourced script and the job's constraint
consistent inside the same job file, always. And pin heterogeneous hardware (GPU models,
CPU archs) to ONE type across any comparison grid — mixed hardware makes chaotic
MCMC/optimization runs diverge in ways that masquerade as correctness bugs.

## Single-allocation snakemake driver (proven pattern)
For many-target pipelines, submit ONE allocation and let snakemake schedule inside it:
the sbatch script activates the snakemake venv and runs
`snakemake --cores $((SLURM_JOB_NUM_NODES * NPROC)) --rerun-triggers mtime --rerun-incomplete --latency-wait 60 --keep-going -p`,
and every compute rule claims its cores via
`OMP_NUM_THREADS=1 srun --exact --nodes=1 --ntasks=N --cpus-per-task=1 --kill-on-bad-exit=1`
plus a matching `threads:` declaration (cheap write_* rules go in `localrules`).
NPROC must match the node type's core count. Set `HDF5_USE_FILE_LOCKING=FALSE` for
concurrent HDF5 writers on a shared filesystem.

**Two failure modes of this pattern, both found the hard way (2026-08-21):**

1. **`--rerun-triggers mtime` is only right for restarting unchanged code.** It
   restricts rerun detection to input mtimes, so a rerun forced by a *recompiled
   binary* or a *changed parameter in the snakefile* does not fire — snakemake
   reuses the old outputs and reports success. Measured on a 49-cell production:
   mtime-only gave 97 jobs, default triggers gave 282 jobs / 49 targets, and the
   185 skipped steps were exactly the ones carrying the old binary's results.
   **Diff the dry-run job count against what you expect to rerun. The count is
   the check.** Put the varying quantity in the output path (`nw{nwtot}`) when
   you want a setting change to be incapable of aliasing onto old data.

2. **Rate-limit step launches: `--max-jobs-per-second 1`.** Snakemake fires
   every ready job at once (default 10/s). Several dozen simultaneous `srun`
   calls overrun Slurm's step-launch message timeout, and a *burst* of them dies
   with `srun: error: timeout waiting for task launch, started 0 of 1 tasks`.
   Observed twice on one cluster on 2026-08-21 (30 nodes, 49 ready jobs): 16 steps lost,
   in two bursts, in a strict pattern tied to launch order (steps 1,2,4,5,7,8,
   10,11 then 31,32,34,35,...), while steps 12–30 all succeeded. It is transient
   and unrelated to node availability — pair the rate limit with
   `--restart-times 3`.

   *Do not mis-diagnose this as node contention.* The first occurrence had
   whole-node QMC steps running alongside few-core SCF steps, which looks like
   starvation; the second occurrence was a `--until` phase with **only** the
   small steps in flight and failed identically. Launch rate, not resources.

3. **Any rule whose output can be truncated must assert its own output — but
   the assert must tolerate filesystem latency.** A failed `srun` still leaves
   the redirected file behind at **0 bytes**, and snakemake accepts the declared
   output as complete; the error then surfaces two rules downstream as something
   unrelated, and a later mtime-only pass skips the cell entirely. So check
   `os.path.getsize(output[0]) > 0` plus whatever side-effect directory the next
   rule needs, inside the `run:` block.

   **Poll with a timeout; never check once.** On a shared filesystem (ceph,
   GPFS, Lustre) a just-written file is not visible to the checking process the
   instant `srun` returns — that is precisely what snakemake's `--latency-wait`
   exists for, and an in-rule assert bypasses it. A single immediate check turns
   ordinary latency into a false "the step failed", and because snakemake
   **deletes a failed rule's output and retries**, every false positive re-runs
   the whole step. Observed 2026-08-21: 49 of 49 SCF steps "failed" this way on
   a fresh production launch while every one of them had in fact written a
   complete output. Wait up to ~90 s, polling every few seconds, and only then
   raise.

   *This also revises (2):* run_scf failures in earlier jobs were attributed to
   the launch storm, but only some had a matching `timeout waiting for task
   launch` in the log. The rest were this false positive. When both mechanisms
   are in play, the `srun` message in the rule's own `.err` file is what
   distinguishes them — an empty `.err` means the step ran fine and the checker
   was early.

## A skipped check is not a passed check

Any validation gate that can *not run* must say so loudly enough that a reader
cannot mistake it for a pass. Two ways this goes wrong, both observed 2026-08-22:

- **Machine-specific paths in a portable checker.** A gate verifying that results
  postdate the binary that produced them had the build directory hardcoded
  (`build_rome`). Run on a second cluster whose build dir is named differently,
  it printed `SKIPPED` and returned success — an entire production went unchecked
  while the report implied it had been gated. Discover the path (glob the
  plausible build dirs, take the newest) rather than assuming one, and print
  `*** NOT RUN ***` plus what that means, never a mild `SKIPPED`.
- **Deriving a work list from a tool that only reports outstanding work.**
  `snakemake --dry-run` lists jobs that still need running, so a *complete* DAG
  lists nothing. Grepping it for the target list yields an empty list, which reads
  downstream as "the run produced nothing" — exactly inverted, and it misreported
  a fully successful 49-cell production. Derive the list from the workflow
  definition, and report "N/M targets present on disk": a statement about the
  filesystem rather than about a scheduler's bookkeeping.

General rule: a check's failure mode should be *louder* than its success, and a
work list should come from what you want, not from what is left.

## Monitoring cadence — ONE blocking watcher, never turn-per-poll
**The interval *inside* a watcher is free; the interval *between turns* is
expensive and should be short, not long.** Get this backwards and monitoring
costs more than the science.

**The mandate: ONE background watcher for the whole job set** — a single script
that loops over the full job list, sleeps between checks, and exits only when
something crosses a reporting threshold (terminal state, state change, anomaly).
It runs for hours as ONE turn. Its internal sleep creates no turns and therefore
costs nothing, so size it for responsiveness, not for economy:

    sleep_interval = max(5 min, expected_runtime / 4)

This number is *only* the watcher's internal sleep. It is **not** a budget for
how often you may wake the parent, and it must never be used as a between-turn
cadence.

### If you cannot use a blocking watcher (fallback only)
When the harness forces genuine turn-per-poll, keep every between-turn gap
**UNDER ~55 minutes**. **Never lengthen a cadence to save tokens — that is
backwards, and it is the single most expensive mistake available to you here.**

*Why, measured (2026-08-14→17 audit of real usage records):* the prompt cache has
a **1-hour TTL**. A turn arriving after a >60 min gap re-writes the entire
context at 2× input price; inside the window it reads at 0.1×. Cost per turn:
**532k weighted tokens after a >60 min gap vs 32k after a 45–60 min gap — a 16×
penalty for polling less often.** Cold turns were 6% of turns but **40% of all
cost**. This rule is counterintuitive and has already been "corrected" twice by
readers who assumed fewer polls meant cheaper; it does not. Do not re-derive it.

### Idle-notification hygiene — REQUIRED, one poll round = ONE turn
Every turn you end emits a harness `idle_notification` to the parent: **going
idle IS a ping, even when you send no message.** The ping is harness-emitted on
turn end, so an instruction to "send zero idle notifications" cannot suppress it
— only ending fewer turns can. Measured parent-side cost of a single idle event
against a large campaign context: **~313k weighted tokens.** In one four-day
window, 93 one-line "still holding" replies cost **29.1M weighted tokens —
15.5% of the entire window — to emit 2k of output.** That is the stake.

- ONE background watcher for the whole job set. **Never per-job watchers.**
- On wake, do the ENTIRE round inside that turn: check every job, sync every
  completed dir, append the log, then end the turn once.
- Prefer a scheduled wakeup (when the harness offers one) over short-sleep
  background tasks.

Message the parent ONLY on:
- a terminal state (COMPLETED / FAILED / TIMEOUT / CANCELLED / NODE_FAIL / OOM),
- a real state change (PENDING → RUNNING, node failure, a job disappearing),
- an anomaly worth acting on (no progress across two consecutive polls on a job
  that should be producing output, a crash signature in the logs), or
- an explicit request for status.

A routine "still RUNNING" tick is not an event. Do not report it, and do not
report merely having checked.

### A clean exit code is not evidence of success
Do not stop monitoring: run the watcher to a terminal state, and treat
disappearance from `squeue` as a cue to read `sacct`, never as success on its
own. **Then go further — `sacct` agreement is not success either.** Verify from
the run's OWN output data before reporting anything as complete: a physically
garbage run exits `COMPLETED 0:0` just like a good one. One campaign lost three
chains and one decisive measurement leg this way — full step counts, zero NaNs,
clean exit codes, physically meaningless numbers. Check the quantities the
science depends on (energy vs. its seed, acceptance, variance, the optimizer's
own update-acceptance), not the scheduler's verdict. And when you report, report
what you observed in command output, not what the cadence let you infer between
polls.

### Watchers are best-effort — RECONCILE ON EVERY TURN
**A long-lived background watcher does not reliably survive a multi-day
gap between turns.** Measured 2026-08-25: a 20-minute-poll watcher was
killed seconds after launch, never completed one cycle, and was dead for
the three days spanning a job's entire queue wait, run, and failure. The
failure was invisible because absence of a report was read as absence of
an event.

Two rules follow, and they are not optional:
- **Never infer "nothing happened" from watcher silence.** On every turn
  you are given — a message, a wakeup, anything — re-run `squeue` AND
  `sacct` against the FULL job set before trusting any cached state.
  The reconciliation is cheap; the missed failure is not.
- **Test for terminal failure EXPLICITLY.** A watcher that only detects
  "left the queue" or the PENDING→RUNNING transition misses fast
  failures, which are the ones that most need reporting — a job that
  dies in 3 s looks exactly like one that never started. Check `sacct`
  State for FAILED / TIMEOUT / NODE_FAIL / OOM / CANCELLED by name.
- **An empty queue with work outstanding is an ALARM, not a wait state.**
  A terminal `sacct` state IS the completion event; nothing further will
  ever arrive to announce it, so waiting on the watcher after that point
  waits forever. Before ending ANY turn, ask: *is anything of mine
  actually queued or running?* If `squeue -u $USER` is empty and the
  brief still has unstarted steps, submit the next step in THAT turn.
  A watcher shortens latency between steps; it is never what triggers
  the next submission. Measured 2026-08-31 (star, one test job):
  a monitor armed on an already-COMPLETED job left the queue empty for
  ~25 min with the next two steps of the brief unsubmitted, and the lead
  had to notice from outside.

Use a watcher to shorten latency, never as the system of record.

## Stand-down protocol
**A live idle agent bills the parent for silence.** When the only outstanding
item is a queued job with a long ETA — nothing running, nothing to observe —
do not sit idle: **propose your own stand-down** to the parent, emit the handoff
block below, and end. There is no value in an expert watching a queue position.

Stay alive instead when a *critical* job is actively RUNNING and its trajectory
needs expert eyes — that is the one phase where continuous attention pays for
itself. Spawn-for-the-phase, stand-down-after is the intended lifecycle.

## Handoff block before stand-down
Before standing down (or when the parent asks you to wrap up), emit a compact
resume record so the next agent does not have to reconstruct state from
`scontrol` and scattered provenance files:
- work root(s) and the run dirs in play,
- submit scripts by path, and the **exact submit lines as actually issued**,
- job ids and their current states,
- the next action with its preconditions ("when <job-id> finishes, run X"),
- the gate command to run on the outputs,
- code fingerprints (commit / md5 of the checkpoint or input actually used),
- anything quarantined, and why.

## GPU resource requests
A bare `--gpus=N` / `--gres=gpu:N` with no CPU or memory request gives the job **1 CPU
and a sliver of RAM total**, which data-starves and memory-starves the GPUs and silently
tanks throughput. Every GPU job MUST set **both** of:

- **`--cpus-per-gpu`** — at least **4**, at most **floor(CPUs_per_node / GPUs_per_node)**
  (the whole-node share; higher can't pack a full node). Default to the middle of the
  range unless the workload is known CPU-light.
- **`--mem-per-gpu`** — equal to the **GPU's own memory** (its HBM / GRES-advertised size),
  never more than **floor(RealMemory_per_node / GPUs_per_node)** so a full-node job still
  schedules.

The concrete per-cluster values live in each agent file. Recompute for any new
cluster/partition with `scontrol show node <n>` (`CPUTot`, `RealMemory`, `Gres`) and
`scontrol show partition <p>`; on heterogeneous fleets, query the pinned node type
first — CPU counts and GPU memory can vary node by node.

## Python environments
Use the per-user venv named in the cluster's agent file —
`source ~/.venv/<name>/bin/activate`. **Avoid `conda`**; stop and ask if a required
package is genuinely unavailable in the venv. After activating, verify which checkout
an import actually resolved to before a long run —
`python -c "import yourpkg,os; print(os.path.dirname(yourpkg.__file__))"` — stale user-site
checkouts can shadow the project PYTHONPATH and silently run old code.

## Local host
- The host where the Claude shell runs. NO Slurm. Avoid computationally heavy tasks.
- All GPU/heavy compute goes to a cluster; local host is for light/interactive/edit work.
