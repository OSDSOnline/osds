# The OSDS expert team

The team is a set of subagents: 10 expert reviewers and 6 builders (see
"Builders" below). Any thread or session that works in this repository can
call them. Each expert has two files:

- `.claude/agents/<role>.md` is the subagent. It tells Claude Code who the
  expert is, what to read first, what to check, and how to report.
- `docs/team/<role>.md` holds study notes: rules, numbers,
  test methods and a list of real sources (papers, books, standards, Epic
  docs). The subagent reads this file before it starts.

## The team's goal

The owner's goal changes by release phase. In the 4.0 cycle (set 2026-12-05) the goal is to build 4.0 in loops: research, team meeting, implement, test, play, think, repeat. Tracks come first (lap times, ghost, AI cars, turn helpers), then car state, world and graphics. The team feeds the next ranked items to the PC thread after each loop. The plan is in the 4.0 plan document (see project memory) and in `docs/team/cycles/`. Main changes only when the owner approves a hash.

Reviews of the current game are input to the plan. Current driving bugs that the team finds go to the release thread through the coordinator.

**Meeting rules (read first):** `docs/team/meeting-rules.md`. Every expert reads the code before it speaks and cites file and line. Licences must be free, open and commercial-use OK.

The experts review and advise the sessions that do the work. The work flow is `docs/agents/workflow.md`. Bugs that an expert finds go to the issue tracker through the session that called the expert.

## Charter and ownership

The team charter and the map of teams, leads, owner threads and current work are in `docs/team/ownership.md`. Read it first.

## The members

Sixteen roles since 2026-12-27; before, there were 37. Nothing was thrown away: the checks of a folded role are in `docs/team/checklists/`, its study notes are where they were, and the role that took it over names both.

| Reviewer | Call it for | Took over |
|---|---|---|
| `art-director` | The look: light, camera, roadside, terrain, surfaces, what a driver notices | `lighting-director`, `cinematographer`, `environment-artist`, `terrain-landscape-artist`, `materials-scientist`, `magician` |
| `car-expert` | Car data, tyres, load transfer, integrator, car state, tuning, drift, sim racers | `vehicle-dynamics-physicist`, `automotive-engineer`, `race-engineer`, `drift-tuner`, `sim-racer` |
| `track-designer` | Tracks, turn helpers, computer drivers, the ghost | `racing-ai-engineer` |
| `player` | Reason to drive, first five minutes, menus, controls, comfort | `pro-gamer`, `game-designer`, `ux-accessibility` |
| `gis-data-scientist` | Map data, road geometry, aerial photos and lidar, sampling, error budgets | `research-scientist`, `applied-mathematician` |
| `game-developer` | Unreal C++ review | |
| `performance-engineer` | Frame time, hitches, presets | |
| `sound-designer` | Engine, tyre, road and wind sound | |
| `qa-playtester` | Test plans, repro steps, severity | |
| `licence-auditor` | Every asset, model, data set and tool | |

## Builders

Builders change code in the caller's ticket Worktree, under the rules in each file (done test first, checks in the background, never merge to main).

| Builder | Owns | Took over | Main reviewers |
|---|---|---|---|
| `release-lead` | Ranking, merge queue, local merge gate, tests, scripts, packages, the merge note for the Owner | `integration-lead`, `tools-engineer`, `test-automation-engineer`, `producer` | `qa-playtester` |
| `systems-programmer` | Hitches, pools, GC, tile install budget, threads | | `game-developer`, `performance-engineer` |
| `world-engineer` | Road profile, seams, ground, roadside rules, aerial photos | `imagery-engineer` | `gis-data-scientist`, `art-director` |
| `rendering-engineer` | Materials, Lumen, upscalers, rigs, AI graphics | `technical-artist`, `ai-graphics-engineer` | `art-director`, `performance-engineer` |
| `gameplay-programmer` | Menus, medals, trips, logbook, ghosts, race states | | `player`, `track-designer` |
| `vehicle-artist` | Clean car bodies with proof, cockpits, the CarAsset check | | `licence-auditor`, `car-expert` |

**Two lanes.** The PC runs at most two work sessions. The engine and world lane runs W0, W1, W2 and W5. The game and cars lane runs W3, W4 and W6. Each lane has one wave open at a time. See `docs/team/cycles/v4.0-r2.md`.

**A builder does not grade its own work.** The reviewers in the right column judge the result: `/code-review` for code, and the `art-director` on fresh frames for the look.

## How to call the team

From any Claude Code session in this repository (a lane worktree on the PC
or a cloud clone), use the Agent tool with the role as `subagent_type`:

```
Agent(subagent_type: "car-expert",
      prompt: "Review my change to OsdsTireModel.cpp (diff below). Check the slip definition and the relaxation length.")
```

Rules for callers:

1. Give the expert the goal, the files or the diff, and what you already know.
2. Call only the experts that the change touches. Two or three is normal,
   and three is the limit unless the Owner asks for more. Each expert is a
   full session that reads its notes and the code again, so each one costs
   tokens and time. An expert gives a second pair of eyes, not a smarter
   model.
3. For a large question, call several experts in one message. They run at
   the same time. Then merge their findings into one ranked list.
4. The experts review and advise. They do not change files unless you ask.
5. The experts follow the current wave in `docs/team/cycles/v4.0-r2.md`.

Each expert returns ranked findings in one format:
`severity (P0/P1/P2) | title | evidence (file:line or test) | fix | how to verify`.

## Team review (all members)

A full team review calls every expert the question touches (up to all 10) in one message with the same
question, then writes one joint ranked list. It is the most expensive call
in this repository. Run it only when the Owner asks for it. The first review is in
`docs/team/review-2026-11-12/` and the joint list is
`docs/team/review-2026-11-12/joint-findings.md`.

## Meeting at the end of every loop

Since 2026-12-05 the team meets at the end of every build loop (not every hour, not every playtest wave):

1. Read what changed since the last meeting (`git log <last>..origin/main` and the open PR heads).
2. Call the experts whose areas the change touches. Each one follows `docs/team/meeting-rules.md`.
3. Add one game-design research item per loop (driving and track-day games, progression, feel, onboarding) from `player`.
4. Merge the findings into one ranked list with a done-when test for each item.
5. Write short minutes to `docs/team/meetings/<YYYY-MM-DD>-<topic>.md`.
6. Send the next 2-3 items to the PC thread through the project coordinator.

If nothing changed, the minutes say so in one line.

## How to keep the team trained

When an expert learns a new verified fact (a measured number, a new paper,
a test result from the game), add it to `docs/team/<role>.md` with its
source. Keep each notes file short enough to read in one pass.
