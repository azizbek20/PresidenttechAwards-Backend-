# CLAUDE.md — EYE DETECT AI

Diabetic-retinopathy screening demo: the phone photographs the fundus, the backend grades it (ICDR 0–4) with Claude vision, and the app shows a traffic light and the referable-DR probability (no heatmap since the Claude migration). It also does external-eye analysis (Claude; skin, oral and nail have no deployed model) and eye-care exercises.

| Path | What | Rules |
|---|---|---|
| `backend/` | FastAPI + SQLAlchemy, Claude vision over raw HTTP (DR, external eye), ONNX for the skin analyzer, Streamlit admin; deployed on Vercel | `backend/CLAUDE.md` (hard rules, frozen files), `backend/SPEC.md` wins on conflicts |
| `composeApp/` | Kotlin Multiplatform / Jetpack Compose Android app (CameraX, MediaPipe, Room+SQLCipher, WorkManager) | README.md, PLAN.md |
| `training/` | DR and skin model training/eval (separate CUDA venv) | training/README.md |
| `docs/superpowers/` | past design specs and plans | |

User-visible strings (app UI and API error `detail`) are **Uzbek**. The app also ships `ru` and `en`.
Code style guide: `clean-code-solid-dry-kiss.md`.

## Project skills (`.claude/skills/`)

- `backend-verify`: CI-identical backend gate (ruff, mypy, pytest markers, smoke, docker) and how to run the API and admin locally.
- `android-build`: Gradle tasks, `local.properties` keys, debug vs release URL, Android pitfalls.
- `api-contract`: backend ⇄ Kotlin wire contract. Use it for **any** request/response field change.
- `model-training`: train/eval/export/deploy models, licence and quality-gate rules.

Global skills that fit this repo, if installed: `fastapi`, `async-python-patterns`, `python-resilience`, `python-background-jobs`, `security-audit`, `ml-training-recipes`, `superpowers:test-driven-development`, `superpowers:systematic-debugging`.

## pstack (vendored skill pack, `.claude/PSTACK.md`)

The other 60 folders in `.claude/skills/` are pstack. Each runs only when the user types it (`/poteto-mode`, no `pstack:` prefix) or when `/poteto-mode` routes to it. Then read `.claude/docs/harness/claude-code.md` once, and read and follow `.claude/skills/<name>/SKILL.md`.

| When | Skill |
|---|---|
| Any non-trivial task | `/poteto-mode`. It picks a playbook (bug fix, feature, refactoring, perf, ...). |
| Before building a feature | `/in-your-own-words` to play back the goal, `/architect` for code that crosses a function boundary, `/interrogate` or `/arena` for a contested design |
| Understanding code or its history | `/how`, `/why`, `/teach`, after `graphify query` |
| Fixing a bug | `/tdd` |
| Before opening a PR | `/blast-radius` for a small risky diff, `/interrogate` for the branch diff, then `backend-verify` or `android-build` |
| After a UI or API change | Prove it on the running app. `/create-verification-skill` can generate a `verify-*` skill for that. |
| Reporting a measured number | `/benchmark-checklist` |
| Docs, PR bodies, commit messages | `/technical-writing`, `/unslop` |

Project rules win over pstack:

- Never merge a PR, turn on auto-merge or force-push a shared branch. The Shipping and Autopilot-full playbooks stop at merge-ready, like Autopilot-stack. The user merges.
- Ask before anything reaches people outside this session (chat, tickets, PR comments), whatever poteto-mode's Autonomy section and `worker.md` say.
- Where a `CLAUDE.md` asks for tests first in their own commits (`backend/`), `/tdd`'s "skip the test" exit does not apply.
- Frozen files in `backend/CLAUDE.md` stay read-only for every skill, `/no-comments` and `/correct` included.
- `/no-prose`, `/correct` and `/reflect` show their edits to `CLAUDE.md` files, `SPEC.md`, `docs/MIGRATION_PLAN.md` and project skills, and wait for the user's OK.
- A request or response field change goes through `api-contract`, also inside a playbook.
- UI strings (uz, ru, en) and API `detail` text are product copy. `/unslop` and `/technical-writing` don't rewrite them.
- Spawn pstack's subagents as `poteto-agent` and `comment-sicko` (no `pstack:` prefix). Pass `model` and `effort` on each `poteto-agent` call, because its frontmatter holds a Cursor model slug. Put the graphify rule in every brief that explores code.
- Ask before a step installs a tool or writes outside the repo: `bun` for poteto-mode's PR watcher, `mise`, Java and Lean for `/statechart`, Tailscale for `/make-bot-ui`, `~/.claude/rules/` for `/setup-pstack`, `~/.claude/skills/` for `/reflect` and `/automate-me`.
- The Worktree-cleanup playbook removes only paths the user names. `.claude/worktrees/` holds other live sessions.
- `/deslop`, `control-ui` and `control-cli` come from a Cursor plugin that is not installed. Skip those steps with one line.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
