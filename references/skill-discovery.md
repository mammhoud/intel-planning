# Skill Discovery Reference

Installing or using find-skills, skill activation rules.

## find-skills CLI

- `npx skills find [query] [--owner <owner>]` — Search for skills
- `npx skills add <package>` — Install a skill from GitHub
- `npx skills update` — Update all installed skills

## Skill Activation Rules (from SKILL.md)

- **Active**: installed AND domain matches feature AND referenced in project config
- **Disabled**: installed but not referenced in project config OR domain does not match
- **Recommended**: not installed but domain matches feature (optional install)

## Project Config Files Checked

| File | What it declares |
|------|-----------------|
| `skills-lock.json` | Installed skills with hashes and sources |
| `opencode.json` / `opencode.jsonc` | Agents, skills, instructions, permissions, MCP |
| `.opencode/skills/` | Local skill directory |

## How skills_probe.py Decides State

1. Scans `~/.agents/skills/` for installed skills (each with `SKILL.md`)
2. Computes domain relevance from skill name → domain keyword map
3. Checks project config references for each skill
4. Assigns `active` / `disabled` / `recommended`
5. Writes `skills-used.md`

## Never Auto-Install

Recommended skills are offered as optional tasks:
`npx skills add <owner/repo@skill>`

Never auto-install; never auto-edit a skill's `SKILL.md`.