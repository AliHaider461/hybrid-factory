# Learning loop (stage 4)

```
run ──► ledger line (+ kind) ──► bin/factory-review (weekly, no model) ──► proposals/<date>.md ──► owner approves ──► learn/<date> ──► merged
```

- **Evidence**: `ledger/runs.jsonl` plus Hermes kanban (`ls`, `runs`, `show`) per project board. Retries, failed attempts and
  verifier `LESSON(reusable|one-off): ...` lines come from there, never from a model's count. Malformed lesson tags are dropped.
- **Run it**: `bin/factory-review` (add `--dry-run` to print only). It remembers the last review in `proposals/.last`.
- **Weekly cron** (owner's yes needed, costs no tokens):
  `hermes cron create --name factory-review --no-agent --script ~/factory/bin/factory-review "0 9 * * 1"`
- **Proposals**: at most 5 per review, each with run ids. Kinds: routing, budget, skill edit, new skill, retire skill.
  Retire candidates need >= 10 factory runs in 30 days.
- **Approval**: the owner reads `proposals/<date>.md` in Claude Code. Approved items are drafted as diffs on a `learn/<date>`
  branch and merged by the owner. AGENTS.md, SOUL.md, CLAUDE.md, GEMINI.md and skills change only on this path.
- **Kinds** for `--kind`: feature, bugfix, refactor, docs, infra, automation, agentic, ship, other.
- **Nightly** stays off until there are ~10+ runs a day.
