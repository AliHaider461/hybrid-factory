# Hybrid Factory

**A personal software-build system where one request becomes checked, reviewable code, with a human only at the gates.**

Hermes (a cheap, always-on manager) is the **harness and controller**: it takes requests, routes them, schedules work, enforces the guardrails and asks for a human YES before anything leaves the machine. **Claude Code** is the **builder**: it writes the code and owns the n8n and Supabase work. Antigravity and a free-model pool take the small jobs. Every run is logged, and a weekly, model-free review proposes improvements that I approve.

> **Portfolio write-up.** This repository explains the design and shows selected samples. The working system lives in a private repository, so the full source, agent rules, run history and notes are not published. Not open source: see [LICENSE](LICENSE).

## At a glance

| | |
|---|---|
| **What it is** | A multi-agent build pipeline: manager, parallel builders, verifier, synthesizer |
| **Built with** | Python 3, Bash, Hermes Agent, Claude Code, n8n, Supabase |
| **Size** | About 20 scripts and 187 automated tests |
| **Built** | Four staged releases between 2026-12-07 and 2026-12-09, each merged through a reviewed pull request |
| **Related** | [linkedin-approval-gate](https://github.com/AliHaider461/linkedin-approval-gate): the n8n workflow that is the factory's last gate before anything is posted |

## Who does what

| Role | Does | Never does |
|---|---|---|
| **Hermes** (controller) | Intake from WhatsApp and chat, routing, kanban boards, crons, YES gates, ledger, reports | Write product code, touch n8n or Supabase, push or merge |
| **Claude Code** (builder) | Code, docs, tests, n8n and Supabase, verification of each run branch | Send anything external without the owner's yes |
| **Antigravity + free pool** | Short specialist jobs: browser QA, small UI fixes, second-opinion review | See client data |
| **Owner** | Approves proposals, posts and merges | |

## How a run works

```
request ─► Hermes ─► lane cards ─► builders in parallel ─► verifier ─► synthesizer ─► feat/<slug> branch
 (WhatsApp /           │                │                       │
  Claude Code)         │         Claude Code                checks + read-only review
                       │         Antigravity                + optional second opinion
                       └─ fast path for trivial tasks
```

- **Routing:** trivial tasks take a fast path straight to a builder. Larger tasks become 2 to 3 lanes with owned, non-overlapping paths, each in its own git worktree.
- **Cheap manager, deterministic drivers:** the fixed logic (build, check, commit; all checks, review, second opinion) lives in scripts. The manager model only runs a script, posts its output and completes or blocks the card.
- **Cost ladder:** every task uses the cheapest engine that does the job. A lane that fails twice moves up a rung. A failure at the top rung goes to the owner, not into a retry loop.
- **Fallbacks:** the paid builder is health-checked, the Antigravity lane has a daily cap, and a free specialist pool takes over on quota errors.

## Safeguards

- **Client data never reaches a free model.** It is detected by explicit rules only (a tag, a `data: client` marker in a repo, or a path list), never by keyword guessing. A working sample with tests is in [samples/privacy-gate](samples/privacy-gate).
- **Nothing goes out without a fresh YES**: email, DMs, outreach, LinkedIn posts. The posting workflow refuses any request that is not explicitly approved, and rate-limits real posts.
- **Agents never push, open PRs or merge to `main`.** Runs work on `feat/*` branches and the owner merges.
- **Rules files are protected.** The agents' rules and skills change only through a reviewed branch.
- **Secrets stay out of the repo** and are never printed.
- **Kill switch:** one command stops all agent and cron work.

## Learning loop

Each run appends a ledger line (kind, builders, skills, outcome, checks). A weekly review reads the ledger and kanban history **with no model involved**, prints a scorecard and writes at most five evidence-backed proposals, each citing run ids. I approve them and they are promoted on a dated branch. Details: [docs/learning-loop.md](docs/learning-loop.md).

## In this repository

| | |
|---|---|
| [docs/superpowers/specs](docs/superpowers/specs) | The original architecture design |
| [docs/learning-loop.md](docs/learning-loop.md) | How the weekly review works |
| [samples/privacy-gate](samples/privacy-gate) | The client-data gate and its tests (runs with `python3 -m unittest discover -s tests`) |

## Status, honestly

- **Proven live** on a small test project: parallel lanes with merge, quota fallback, the privacy gate, the verifier writing lessons, and the weekly review on real run data.
- **Not proven live:** Antigravity's auto mode, the real second opinion, real LinkedIn posting through the approval gate, and larger real projects. A lane driver still often needs one retry on its first attempt.
