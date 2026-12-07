# pstack (vendored)

pstack is a third-party skill pack by Lauren Tan, MIT licensed (see `LICENSE`).
Upstream: https://github.com/cursor/plugins/tree/main/pstack

| Field | Value |
|---|---|
| Version | 0.15.51 |
| Upstream commit | `fed69df5f88e94d4915417e88d6f7c37759625b6` (2026-12-07) |
| Source tree | `harness/pstack/claude-code/`, the copy that upstream generates for Claude Code |

The files are copied unchanged. `.claude/` plays the role of the plugin root, so the links inside the
skills (`../../docs/harness/claude-code.md`, `../../README.md`) resolve.

| Upstream path | Here |
|---|---|
| `skills/<name>/` (60 skills) | `.claude/skills/<name>/` |
| `agents/poteto-agent.md`, `agents/comment-sicko.md` | `.claude/agents/` |
| `docs/harness/claude-code.md`, `docs/guide/` | `.claude/docs/` |
| `README.md`, `LICENSE` | `.claude/README.md`, `.claude/LICENSE` |

The project's own skills (`android-build`, `api-contract`, `backend-verify`, `model-training`) are not
part of pstack. How the project uses pstack, and which rules win, is in the root `CLAUDE.md`.

## Differences from the plugin install

- Commands have no `pstack:` prefix. Type `/poteto-mode`, not `/pstack:poteto-mode`. The adapter in
  `docs/harness/claude-code.md` still writes `pstack:poteto-agent` and `pstack:comment-sicko`. Here the
  subagent types are `poteto-agent` and `comment-sicko`.
- No auto-update. Update by hand (below).

## Update

Run from the repository root. Review the upstream diff before you copy.

```bash
tmp=$(mktemp -d)
git clone --quiet --depth 1 --filter=blob:none --sparse https://github.com/cursor/plugins.git "$tmp/plugins"
git -C "$tmp/plugins" sparse-checkout set harness/pstack
src="$tmp/plugins/harness/pstack/claude-code"
cp -Rp "$src/skills/." .claude/skills/
cp -p "$src/agents/"*.md .claude/agents/
cp -Rp "$src/docs/." .claude/docs/
cp -p "$src/README.md" .claude/README.md
cp -p "$src/LICENSE" .claude/LICENSE
```

`cp` does not delete skills that upstream removed. Compare `ls "$src/skills"` with `.claude/skills/`
and delete the extras by hand, never the four project skills. Then update the version and commit above.

`.graphifyignore` keeps every folder in `.claude/skills/` out of the code graph except the project
skills it lists with `!`. A new project skill needs its own `!` line there.
