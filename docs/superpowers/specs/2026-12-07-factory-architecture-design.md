# Hybrid Factory v2 — Architecture Design

Date: 2026-12-07 · Status: draft for approval · Supersedes the routing parts of `AGENTS.md` (autopilot version) and restores the safeguards of `factory-v1`.

## 1. Intent

The Hybrid Factory is not a project. It is the permanent workshop that builds every project
(software, marketing, creative work, outreach, anything else). Projects live around it, in their own repos.
The factory has to:

- turn one prompt into finished, verified work in any domain;
- run several builders side by side without them colliding;
- spend the free-model quota and Antigravity's small quota carefully; paid Claude carries the heavy work;
- get better from every run, with the owner approving what it learns.

## 2. Goals, non-goals, anti-goals

**Goals**
- One front door: the owner prompts Claude Code in VS Code (this session), which builds interactive coding work
  directly and sends background, recurring and multi-system work to Hermes (§5b).
- Hermes plans, splits the work into lanes, assigns each lane a builder and a model, and checks the results.
- Three builders work in parallel: Claude Code (via `ce`), Antigravity (`agy`) and Hermes itself.
- Every run leaves a record that feeds a learning loop.
- Domain knowledge comes from skill packs, not from rules in AGENTS.md.

**Non-goals**
- Agents chatting freely with each other. All coordination goes through Hermes and the run folder.
- Fully autonomous self-modification. The factory proposes changes; the owner approves them.
- Replacing n8n. Hermes drives n8n through `n8n-mcp`; long-running automations stay in n8n.

**Anti-goals: failure even if everything "works"**
- Client data or Outreach lead data sent to a free pool.
- Outreach (email, LinkedIn, DMs) sent without the owner's explicit yes.
- A cron job or retry loop draining the daily free quota.
- An agent editing AGENTS.md, SOUL.md or a skill without review.
- Work reported "done" without a check that actually ran.

## 3. Constraints (from PLAN.md and FREEZE.md)

- Paid Claude is kept (owner's decision, 2026-12-07) and is the main builder. `bin/ce` still fails over to 9Router
  `factory-coder`, then FreeLLMAPI, when Claude is unhealthy or rate-limited; its date cutoff is removed (§11).
  **Nothing may call `claude` directly.** The autopilot AGENTS.md does (`claude -p --model opus`), bypassing that failover.
- Free pools: 9Router combos (`factory-agent`, `factory-coder`, `factory-fast`, `factory-growth`), FreeLLMAPI `auto`,
  OpenRouter as the last resort (~50 `:free` requests per day shared; FreeLLMAPI capped at 30).
- Antigravity runs on its own free Google quota, which is small. It cannot carry a whole site or a long job, so it
  gets short, high-value jobs only, under a daily lane cap Hermes counts against.
- Hermes limits: 120 turns per session, 3 sessions, 3 subagents × 80 turns, terminal timeout 900 s.
- Storage stays on `D:\TheHybridFactory\` (the WSL disk lives there).
- Hard rules that stay in force: privacy (PLAN rule 2), client portability via `CLIENT_LLM_*` (rule 3),
  HANDOFF on every tier change (rule 4), self-training under review (rule 5).

## 4. Approaches considered

| | Approach | Trade-off | Verdict |
|---|---|---|---|
| A | Hermes does everything; Claude Code only for hard code | Simple, but a free model does all the hardest thinking and the plugins go unused | Rejected |
| B | Claude Code plans and does everything; Hermes only executes | Wastes Hermes's cron, channels and memory; nothing runs when the terminal is closed | Rejected |
| **C** | **Claude Code is the front door; Hermes manages; Claude Code, Antigravity and Hermes all build** | One handoff format to get right | **Chosen by the owner** |

## 5. Roles

| Role | Who | Owns | Never does |
|---|---|---|---|
| Front door, direct builder + final reviewer | Claude Code in VS Code (this session) | Taking the owner's prompt and applying the split (§5b): building interactive coding tasks itself, sending the rest to Hermes, checking returned diffs and tests, reporting to the owner | Background, recurring or multi-system work (that goes to Hermes) |
| Manager | Hermes (`hermes-gateway`) | Plan, lanes, model choice, quota ledger, privacy gate, run folder, integration, commits, HANDOFF, LEARNINGS, cron | Writing core product logic |
| Builder: main | Claude Code headless via `~/factory/bin/ce -p` | Most building: whole features and sites, long jobs, architecture, core logic, security, tests, docs, high-stakes copy | Files outside its lane |
| Builder: specialist | Antigravity `agy --mode accept-edits` | Short jobs: browser QA, small UI fixes, second-opinion review | Long jobs, whole features, files outside its lane |
| Builder: native | Hermes itself | n8n workflows (`n8n-mcp`), Supabase schema (`supabase` MCP), research, summaries, first-draft content, git, housekeeping | Core product code (v1 rule 0 stays) |

## 5b. The split: direct or factory (owner's decision)

Routing every task through Hermes costs minutes, free-pool requests and detail (the brief is a lossy summary written
by the weakest model) and buys nothing when the owner is present and the work is code. So the front door decides first:

| Goes **direct** (this Claude Code session builds it, with its plugins and subagents) | Goes to **Hermes / the factory** |
|---|---|
| The owner is here and the task is mainly code or docs in one repo | The owner is away, or says "in the background" / "while I'm away" |
| Interactive: may need questions, previews, quick adjustments | Recurring or scheduled (cron, weekly content, reports) |
| Fits one session, even if it is large | Spans several systems at once (code + Supabase + n8n + content) |
| | Big enough to want parallel lanes plus a second-opinion review |
| | Outreach, lead handling, anything driven by n8n or external triggers |

- Unclear → direct, and say so in one line; the owner can redirect with "send it to the factory".
- The owner can force either side: "do it here" or "send it to the factory".
- **Direct work still feeds the learning loop:** at the end of a direct task, Claude Code appends one ledger line
  (same schema as factory runs, `engine: direct`) with packs used, checks run and outcome.
- Direct work follows the same safeguards: the privacy rule, `feat/*` branches, real checks before "done",
  and nothing sent externally without the owner's yes.

## 5c. Control from anywhere: WhatsApp (owner's decision)

Two front doors, one factory:
- **Here (Claude Code in VS Code):** full control of everything: projects, the factory, n8n (`n8n-mcp`) and
  Supabase (`supabase` MCP), plus the direct/factory split (§5b).
- **Anywhere (WhatsApp → Hermes gateway):** start factory tasks, check runs, trigger n8n workflows, query Supabase,
  and approve or reject. Everything from WhatsApp is factory work (the split's "owner away" case).

**Setup.** `hermes whatsapp` (personal account, QR pairing via the Baileys bridge; no public webhook needed).
`gateway.allow_all_users` stays `false`: only the owner's number is allowed. The Meta Business Cloud API
(`whatsapp-cloud`) is not used: it needs a business account and a public webhook.

**Results go back where the request came from (design call).**
- A WhatsApp request gets a WhatsApp reply: a short summary (what changed, checks passed or failed, branch) and,
  where needed, an approval prompt ("reply YES to merge / send / publish, NO to stop").
- Full diffs, review findings and long reports stay in the repo and the kanban card; the WhatsApp summary links to
  them by card id and branch so they can be read here in Claude Code.
- Approvals from WhatsApp count as the owner's yes for merges and external sends.
- Run completion is delivered with `hermes kanban notify-subscribe --platform whatsapp` on the synthesizer card.

**Privacy.** WhatsApp messages never carry client or lead data: summaries for `data: client` projects show counts
and ids only.

## 6. A run, end to end

```
Owner ──prompt──► Claude Code (VS Code)
                      │  timeout 900 hermes --in ~/factory -z "<prompt + contract>"
                      ▼
                  HERMES: PLAN
                  1. privacy gate: client/lead data? → client endpoint only, or stop and ask
                  2. pick skill packs (≤3 per lane) from the skill index
                  3. split into lanes with disjoint owned paths + acceptance checks
                  4. pick builder + model per lane from the cost ladder (§7)
                  5. create the kanban swarm for the run, create branch feat/<slug>
                      │
          ┌───────────┼─────────────────┐   lanes run in parallel
          ▼           ▼                 ▼
     ce (Claude)   agy (Antigravity)   Hermes-native
          │           │                 │   each posts its report as a kanban comment:
          └───────────┴────────┬────────┘   changed files, checks run + output, status, questions
                               ▼
                  HERMES: INTEGRATE
                  run every lane's acceptance checks itself (never trusts a report)
                  failed lane → retry once with the failure attached → then escalate one tier up
                               ▼
                  REVIEW: ce reviews the combined diff against the brief and the loaded skills
                  fixes → scoped [CRITIQUE-FIX] lane → re-check
                               ▼
                  HERMES: CLOSE
                  commit on feat/<slug> · append ledger line · write summary
                               ▼
                  Claude Code verifies (git diff, tests on the branch) ──► reports to owner
                  outreach / external sends wait here for the owner's yes
```

**Run length (design call).** Each builder call stays under Hermes's 900 s terminal timeout (`--max-runtime` per card).
A run that needs longer than an hour is split into stages, each with its own synthesizer card.

**Review independence (design call).** Claude builds, so a fresh `ce` session reviews routine runs against the brief.
Important runs (security, payments, client data, anything shipped to users) also get an Antigravity second opinion,
a different model family, counted against its daily cap. If `ce` has failed over to the free pool, the Antigravity
review is mandatory.

**Privacy gate input (design call).** Hermes does not guess whether data is sensitive. Each project's `AGENTS.md`
declares `data: synthetic | client`, and a prompt can override with `[client-data]`. `client` routes every lane to
the project's `CLIENT_LLM_*` endpoint or to `ce` while it runs on paid Claude, and never to a free pool.

**The run board is Hermes's own kanban (teacher tool, §8b).** No custom run file format.
- One kanban board per project (`hermes kanban boards`). A run is built from `hermes kanban create` cards, not
  `swarm` (swarm cannot set a lane's body, model or limits): lane cards in parallel → a verifier card
  (`--parent` every lane: the checks + review) → a synthesizer card (integrate, commit, summary).
- Each lane card: `--body-file` (brief, acceptance checks, owned paths, skills to load + overlays, budget),
  `--assignee <profile>`, `--model` (the quota choice for the Hermes worker, §7), `--max-runtime`, `--max-retries 2`
  (auto-blocks a lane that keeps failing; Hermes then escalates it one rung).
- Builder lanes are assigned to Hermes profiles whose only job is to drive their builder:
  `main` → `~/factory/bin/ce -p`, `specialist` → `agy`, `native` → Hermes tools/MCP. The `specialist` worker pastes the
  card body into the `agy` prompt (Antigravity cannot read kanban). The worker posts the builder's report
  (changed files, checks run + output, questions) as a card comment and completes or blocks the card.
- **Workspaces (design call).** Each lane card runs in its own git worktree on branch `lane/<run>/<lane>`
  (kanban's native isolation, safe for parallel work). The synthesizer merges the lane branches into `feat/<slug>`;
  owned paths are disjoint, so merges are clean, and a conflict means a planning error and blocks the run.
- The kanban dispatcher runs inside `hermes-gateway`; runs only move while the gateway service is up.
- `.agents/ACTIVE_RUN.json` is retired; GEMINI.md is rewritten for "your brief arrives in the prompt".

**Front door and completion (design call).** `hermes -z` returns once the cards exist and prints the run's
synthesizer card id. Claude Code then waits in the background (`hermes kanban watch`/`show` on that card, with a
3,600 s ceiling) and reads the synthesizer's summary comment when it completes or blocks.

**How agents talk to each other.** Through kanban comments, with Hermes as the hub. No builder calls another builder.
A blocked builder blocks its task with its question; Hermes answers in a comment or asks the owner.
Every exchange is stored in `kanban.db`, auditable and cheap.

**Parallel safety.** One `feat/<slug>` branch per run, disjoint owned paths per lane, and **only Hermes commits**.
Builders never run git writes.

## 7. Model and quota policy (Hermes's "keen eye")

**Cost ladder.** Hermes picks the cheapest rung that can do the lane well. Real building goes to rung 4; rungs 0–3
are for glue work that does not need a strong model:

| Rung | Engine | Costs the free pool? | Use for |
|---|---|---|---|
| 0 | No model: script, n8n node, existing tool | No | Anything deterministic |
| 2 | `factory-fast` | Little | Triage, classification, summaries, cron |
| 3 | `factory-coder` / `factory-agent` | Yes | Hermes planning, worker edits |
| 4 | `ce` on paid Claude (falls back to `factory-coder` when Claude is unhealthy) | Subscription; pool only on fallback | Main builder: features, sites, long jobs, architecture, review |
| 4s | Antigravity | Its own small quota (daily lane cap); its driver uses the pool | Short specialist jobs: browser QA, small UI fixes, second-opinion review |
| — | OpenRouter `:free` | Yes, scarce | Last resort only |

**Builder drivers (owner's decision).** The Hermes worker that drives a `ce` or `agy` lane runs on `factory-fast`
with a cap of about 5 turns: start the builder, run the checks, post the report, complete or block. That costs about
3–5 small requests per lane and keeps kanban's retries, comments and history. The driver never fixes work itself;
a failure goes back through `--max-retries` and escalation.

**Specialist fallback when Antigravity runs out (owner's request).** Antigravity has a weekly Gemini quota
(`agy usage`; 33% left on 2026-12-07) and only runs Gemini models, so free models cannot run inside it. Instead the
`specialist` driver switches engines and leaves Hermes alone:
1. Before a lane: `agy usage`. Below a reserve (e.g. 10%), the lane starts on the fallback engine directly.
2. During a lane: if `agy` exits on a quota or rate-limit error, the driver keeps the lane's worktree as it is and
   re-runs the lane on the fallback engine with the brief plus "continue from the current `git diff`".
   The card is not failed and Hermes is not woken; the switch is logged as a card comment and in the ledger.
3. Fallback engine: Claude Code CLI on a **dedicated 9Router combo `factory-specialist`** (same mechanism as `ce`'s
   free mode). For second-opinion reviews the combo uses non-Claude, non-builder families (Gemini Flash, Qwen,
   gpt-oss via FreeLLMAPI), so the review stays independent.
4. Hermes's quota is protected: `factory-specialist` excludes OpenRouter (the scarce shared ~50/day), has its own
   daily request cap in 9Router, and yields: when Hermes's combos report low headroom, specialist fallback lanes
   wait (card scheduled) instead of competing. Hermes's own combos never fall back into `factory-specialist`.

**Fast path.** Trivial tasks (one file, no new module, no client data, no external send) skip the board:
Hermes sends them straight to one builder on the cheapest fitting rung, runs the checks, commits and logs a ledger
line. Everything else uses the board.

**Rules**
- Every lane task declares a budget (max turns, max requests). Hermes stops a lane that hits it.
- Hermes logs requests per pool per run in the ledger (§9) and checks the remaining daily headroom before a run.
  If headroom is below the run's declared total, it trims lanes to cheaper rungs or queues the run and says so.
- Any 429 from every pool: stop, update HANDOFF.md, wait for the daily reset. Never retry in a loop.
- Cron jobs run only on rung 0–2 and have their own daily cap.
- Escalation: same lane fails twice → one rung up. A rung-4 failure goes to the owner, not a loop.

## 8. Skills and plugins

**One library, three readers.** Source of truth: `~/factory/skills/` (in git), organised as packs:

```
skills/
  INDEX.md            one line per skill: name · pack · when to use (Hermes reads this, not every SKILL.md)
  core/               always available: verification, debugging, TDD, planning, code review
  dev/                engineering (mattpocock, karpathy/ponytail pick, fullstack picks)
  design/             ui-ux-pro-max, impeccable, hci-design, logo-design
  marketing/          li-* pack, copy, SEO/AEO picks
  outreach/           li-dm, li-inbox, email (draft-only)
  ops/                n8n, Supabase, obsidian, research
```

- Hermes reads the library through `skills.external_dirs` in `config.yaml` (repo-local skill dirs also need
  `hermes skills trust`); Antigravity through `.agents/skills`
  (symlink); Claude Code through user plugins plus `.claude/skills` (symlink).
- **Install only skill folders, never whole repos.** `bin/install-skill-repo.sh` is replaced by an installer that copies
  `*/SKILL.md` folders into one pack, adds them to INDEX.md and refuses duplicates. The current dumps in `~/.hermes/skills`
  and `.agents/skills` (README, tests, package.json, a second copy of superpowers) are removed.
- **Overlap rule.** One skill per job per pack. Where two overlap (grilling ×3, karpathy vs ponytail), the pack keeps one
  and INDEX.md names the winner.
- **Per-lane loading.** Hermes names at most 3 skills per lane in the lane task; builders load only those.
- **Claude Code plugins.** Global (user scope): superpowers and the core picks. Domain plugins are enabled per project repo
  in that repo's `.claude/settings.json`, so a SaaS repo and an outreach repo load different packs.

## 8b. Teacher and students

The owner's model: **Hermes's own tools and built-in skills are the teacher; the skills installed from GitHub
(superpowers, mattpocock, ponytail, obsidian, ui-ux-pro-max, impeccable, li-*, …) are the students.**
The teacher does the work its tools are best at; students bring method and domain craft; the teacher grades them
and refines how they are used, run after run.

**1. Division: teacher acts, student guides.** When a job is covered by both, Hermes's native tool executes it and
the student skill supplies the method, checklist or output format.

| Job | Teacher (Hermes native) | Students (GitHub skills) |
|---|---|---|
| Parallel work, subagents | kanban `swarm`, `delegate_task` | superpowers dispatching-parallel-agents, subagent-driven-development (how to split and brief) |
| Planning | kanban `decompose`/`specify`, `todo` | superpowers brainstorming, writing-plans; mattpocock grilling |
| Research | `web` search/extract, `grounded-citations`, `arxiv` | mattpocock research (output shape) |
| Code review / simplicity | `codebase-inspection`, `simplify-code` | ponytail-review, mattpocock code-review, superpowers requesting-code-review — **one** per run (INDEX picks) |
| Prototype | `spike` | mattpocock prototype |
| Debugging | `terminal`, `code_execution` | superpowers systematic-debugging, mattpocock diagnosing-bugs, TDD |
| UI / visual design | `claude-design`, `popular-web-designs`, `vision`, `browser` (look at the result) | ui-ux-pro-max, impeccable, hci-design, logo-design |
| Notes / vault | builtin `obsidian` | obsidian plugin skills (markdown, bases, canvas, cli) |
| Human-sounding copy | `humanizer` | li-human, li-post, li-* pack |
| Inbox / outreach | `email-inbox-triage`, `himalaya` (draft only) | li-inbox, li-dm, li-reply |
| Weekly planning | `weekly-review-planning` | li-plan |
| Automations / data | `n8n-mcp`, `supabase` MCP, `cronjob` | — |
| Memory / recall | `memory`, `session_search` | — |
| Writing agent docs | `skills` toolset | mattpocock writing-for-agents, superpowers writing-skills |

**2. Students stay pristine; lessons go in overlays.** GitHub skills are never edited in place, so plugin updates keep
working. What the factory learns about using a student goes in `skills/overlays/<skill>.md`: when to load it, which
steps the teacher's tool replaces ("step 2: use Hermes `web_extract`, not curl"), known failure modes and fixes.
A lane that loads a student also loads its overlay.

**3. The teacher grades.** Each ledger line (§9) records which students a lane loaded and the outcome: checks passed
first time, retries, review findings. The periodic review turns that into overlay edits for students that keep
causing the same finding, and "retire" proposals for students that are loaded but never help.

**4. The teacher learns too.** When a pattern repeats across runs (same 3-step method, same fix), the periodic review
may propose a new factory skill written with the `skills` toolset, following writing-for-agents. Same approval path.

**5. Claude Code applies the same model inside its lanes.** A `ce` lane gets the student skills and overlays named
in its task; the plugin is the student, the overlay carries the teacher's corrections.

## 9. Learning loop

```
every run ──► ledger line ──► periodic review (cron, factory-fast) ──► proposals ──► owner approves ──► promoted
```

1. **Ledger** (`~/factory/ledger/runs.jsonl`, one line per run): task type, packs, lanes, builder + model per lane,
   requests per pool, retries, escalations, check results, review findings, duration, outcome.
2. **Lane lessons.** The review step tags each finding as one-off or reusable. Reusable ones become ledger entries.
3. **Periodic review** (Hermes cron, rung 2, capped; weekly at first, nightly once volume justifies it, §12):
   reads the ledger since the last review and writes `proposals/<date>.md` with at most
   5 proposals, each a concrete diff and its evidence (run ids). Kinds: routing (model X keeps failing lane type Y),
   skill edit, new skill, retire skill, budget change.
   Sources: `hermes kanban stats`/`runs` (attempts, failures, models), plus the verifier's findings.
4. **Approval.** The owner reviews proposals in Claude Code; approved ones are applied on a `learn/<date>` branch and merged.
   AGENTS.md, SOUL.md and skills are protected files: no agent writes them outside this path.
5. **Memory split.** Hermes memory holds owner preferences only (it is 2,200 chars). Facts about projects live in each
   project's own docs. Lessons live in LEARNINGS.md and skills.
6. **Weekly scorecard** (in the first review report of each week): success rate per task type, pool usage vs caps,
   most-escalated lane type, skills never loaded (retire candidates).

## 10. Projects

- **New project = a fixed template script** (`bin/new-project <name> --data synthetic|client --packs dev,design`):
  creates the repo, its `AGENTS.md`, `.claude/settings.json` plugin set, kanban board and first commit. Hermes runs it;
  it never improvises a layout.
- Each project gets its own repo, e.g. `~/projects/<name>`; `factory/projects/` is retired after its two tests move out.
- A project repo carries: a short `CLAUDE.md`/`AGENTS.md` pointer ("built by the Hybrid Factory; packs: dev, design"),
  its `.claude/settings.json` plugin set, and its own tests. Hermes runs with `--in <project>` for that project's work.
- Client-facing products read `CLIENT_LLM_BASE_URL` / `CLIENT_LLM_API_KEY` (PLAN rule 3).

## 11. Repairs to the current state (part of this work)

0. `bin/ce`: remove the `CUTOFF` date check; fail over on health and rate limits only. Update PLAN.md/FREEZE.md to
   record that paid Claude is kept.
1. Restore the v1 safeguards in AGENTS.md: privacy rule, "never call `claude` directly, use `ce`", quota limits,
   stop-on-429, kill switch. Rewrite its routing around §5–§7.
2. GEMINI.md: drop `ACTIVE_RUN.json`; Antigravity's brief arrives in its prompt. Enable the `kanban` toolset
   (currently disabled) and create the `main`, `specialist`, `native` profiles.
3. Clean `~/.hermes/skills` and `.agents/skills`, build `skills/` + INDEX.md, replace the installer.
4. SOUL.md: keep; it already defers to AGENTS.md for routing and privacy.
5. CLAUDE.md (front door): replace "never implement directly" with the split (§5b); keep the Hermes hand-off for
   factory work, add "verify on the run's branch and read the synthesizer card's summary comment" and the direct-work
   ledger line.

## 12. Staged rollout (owner's decision)

Each stage is built, proven with a real task, and tagged (`factory-v2.N`) before the next one starts, like Factory v1.

| Stage | Delivers | Proven when |
|---|---|---|
| 1. Safeguards + one lane | §11 repairs (privacy, `ce`-only, quotas, stop-on-429, kill switch); skill clean-up; kanban on; `main` profile with the cheap driver; one lane card → verifier → synthesizer; front-door wait; fast path; `bin/new-project`; CLAUDE.md split (§5b) + direct-work ledger line; WhatsApp pairing + owner-only allowlist + completion notices (§5c) | A real task runs end to end through one `ce` lane and a trivial task through the fast path, with checks passing, and the privacy gate refuses a `[client-data]` test prompt on a free pool |
| 2. Parallel lanes | `specialist` and `native` profiles; Antigravity daily cap; `factory-specialist` combo + mid-lane fallback (proven by forcing a quota error); worktree per lane; synthesizer merge; second-opinion review | One task split into 2–3 lanes across different builders merges cleanly and passes review |
| 3. Teacher and students | `skills/` packs + INDEX.md + overlap winners (owner confirms the list); overlays; per-lane skill loading; new installer | Lanes load only their named skills + overlays, and Hermes's ledger records which students each lane used |
| 4. Learning loop | Ledger; **weekly** review proposals (moves to nightly once there are ~10+ runs a day); approval branch; scorecard | One proposal, backed by run evidence, is approved and promoted through the `learn/<date>` path |

Mechanical manager: card creation, merging and ledger writing are fixed scripts and templates Hermes fills in, not
free-form reasoning, because Hermes runs on free models, the weakest in the system.

## 13. Left to the builder

- Exact lane-card body template and ledger schema, file names of new scripts, cron times.
- How Hermes measures pool headroom (9Router/FreeLLMAPI stats endpoints or its own ledger counts).
- The exact `agy` quota/rate-limit exit signal, the reserve percentage, and `factory-specialist`'s model list and cap.
- Which skills land in which pack, and the winners of each overlap; the owner confirms the list once.
- Order of the repairs, as long as §11.1 (safeguards) ships first.
