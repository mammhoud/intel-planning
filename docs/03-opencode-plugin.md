# 03. OpenCode V2 plugin and agent integration

## 3.1 Plugin contract

The plugin is a thin host adapter. It registers the canonical workflow as an OpenCode skill and adds three commands. It does not implement a second planning engine.

Implementation:
- Entry point: `packages/opencode-plugin/src/index.ts`
- Prompt builders: `packages/opencode-plugin/src/prompts.ts`
- Bundled skill: `packages/opencode-plugin/skills/intel-planning/SKILL.md`
- Local adapter: `.opencode/plugins/intel-planning/index.ts`

## 3.2 Lifecycle

1. OpenCode loads the plugin's default `Plugin.define({ id, setup })` export.
2. Setup reads the bundled skill from the package directory.
3. The plugin registers the skill through `ctx.skill.transform`.
4. The plugin registers commands through `ctx.command.transform`.
5. A command forwards a bounded instruction and the user's original text to the current session.
6. The agent follows the skill's own approval, execution, and verification gates.

![OpenCode plugin conceptual mockup](assets/01-opencode-plugin.svg)

## 3.3 Commands

| Command | Prompt contract | Must not do |
|---|---|---|
| `intel-plan` | Lowest safe profile, numbered requirements, PL tasks, tests, approval gate | Modify product source during PLAN |
| `intel-review` | Trace requirements to implementation/test evidence; prioritize findings | Claim verified without evidence |
| `intel-status` | Report current progress, blockers, gates, follow-ups | Treat stale files as current facts |

## 3.4 Permissions and side effects

The plugin currently:
- Reads one bundled Markdown skill file at startup.
- Registers skill metadata and command handlers.
- Sends the user's command prompt to the current OpenCode session.

The plugin does not:
- Run shell commands or spawn subprocesses.
- Read arbitrary project files itself.
- Install dependencies, MCP servers, or skills.
- Write source files, create branches, commit, push, or open PRs.
- Send telemetry or project content to an external service.

Any source changes are performed by the agent under the host's normal permissions and the skill's explicit approval gates.

## 3.5 Developing the adapter

```bash
cd packages/opencode-plugin
bun install
bun run typecheck
bun test
```

The test suite currently covers prompt construction and preservation of approval/evidence rules. A full host integration test must additionally load the plugin in the supported OpenCode version and exercise all three commands.

## 3.6 API compatibility

Use the OpenCode V2 API from `@opencode/plugin`. Do not replace it with the V1 `@opencode-ai/plugin` import or V1 `plugin` config key. Pin the tested host API version in the local dependency manifest and update it only with a compatibility test.

## 3.7 Portability to other agents

The canonical `SKILL.md` can be copied into other agents' native skill locations. This does not make the OpenCode plugin itself cross-host compatible. A separate adapter is required for each host's plugin lifecycle, command registration, permissions, and packaging contract.
