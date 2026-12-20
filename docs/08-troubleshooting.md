# 08. Troubleshooting

## 8.1 Plugin does not load

- Confirm OpenCode 2.x and the V2 `@opencode/plugin` package.
- Do not install `@opencode-ai/plugin` for this V2 adapter.
- Check `opencode.json(c)` uses the `plugins` key and the path points to a directory.
- Check the local plugin dependency is installed.
- Inspect OpenCode server logs for module resolution and type errors.

## 8.2 Skill is not listed

- Confirm the plugin setup completed.
- Check that `packages/opencode-plugin/skills/intel-planning/SKILL.md` is included in the installed package.
- Confirm the plugin has permission to load.
- Restart the OpenCode server after package changes.

## 8.3 Slash command is unavailable

- Confirm the plugin loaded successfully.
- Check command registration in the current OpenCode version.
- Try a new session after reloading the plugin.
- Check for command-name collisions.

## 8.4 Typecheck fails

```bash
cd packages/opencode-plugin
bun install
bun run typecheck
```

Use the pinned API package version and review the upstream V2 migration notes before changing API imports.

## 8.5 Planning claims completion too early

- Check requirement-coverage.md for REQ rows marked verified without code and test evidence.
- Re-run the relevant tests.
- Move unsupported statuses back to partial, gap, or blocked.
- Keep release-blocking issues open.

## 8.6 Token or time savings are unclear

Do not estimate from intuition. Capture provider usage, file-read counts, skill loads, elapsed time, verified requirement count, and test outcomes for baseline and enhanced runs.
