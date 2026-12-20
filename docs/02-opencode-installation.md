# 02. OpenCode installation

## 2.1 Compatibility

The bundled adapter targets the OpenCode V2 plugin API and `@opencode/plugin 2.6.3`. The V1 package `@opencode-ai/plugin` is a different API and is not compatible with this adapter.

Check your installed version before configuring the plugin:

```bash
opencode --version
```

## 2.2 Repository-local installation

Clone the repository, then add the local plugin entry to the target project's `opencode.json` or `opencode.jsonc`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugins": [
    { "package": "./.opencode/plugins/intel-planning" }
  ]
}
```

Copy both `.opencode/plugins/intel-planning/` and `packages/opencode-plugin/` into the target project, preserving their relative paths. The local entrypoint re-exports the implementation from the package directory. If the repository checkout is shared, configure the plugin path to that checkout instead of copying the files.

Install the local plugin dependency in the target project's OpenCode directory:

```bash
mkdir -p .opencode
cat > .opencode/package.json <<'JSON'
{
  "private": true,
  "dependencies": {
    "@opencode/plugin": "2.6.3"
  }
}
JSON
```

Restart OpenCode after dependency installation. Confirm the plugin loads without server-plugin errors.

## 2.3 Install the skill without the plugin

If only the skill instructions are needed, copy the canonical file into OpenCode's project skill directory:

```bash
mkdir -p .opencode/skills/intel-planning
cp /path/to/intel-planning/SKILL.md .opencode/skills/intel-planning/SKILL.md
```

The skill is portable Markdown. The OpenCode plugin adds slash commands and registers the same bundled skill through the V2 skill registry.

## 2.4 Available commands

| Command | Use |
|---|---|
| `/intel-plan <request>` | Create a quick, standard, or deep plan |
| `/intel-review <feature or tag>` | Audit requirements against code and tests |
| `/intel-status [feature]` | Report progress, gates, blockers, and follow-ups |

Example:

```text
/intel-plan Add idempotent payment reconciliation
/intel-review payment-reconciliation
/intel-status payment-reconciliation
```

## 2.5 Python utilities (optional)

The plugin itself does not require Python. Install the Python package only when you need the CLI, deterministic utilities, or planning scripts:

```bash
python -m pip install -e ".[dev]"
python -m intel_planning --help
python -m pytest
```

## 2.6 Verify installation

1. Start OpenCode in the target project.
2. Inspect plugin diagnostics and confirm `intel-planning` is loaded.
3. Confirm the `intel-planning` skill is listed.
4. Run `/intel-status` on a disposable or read-only test project.
5. Run `/intel-plan` and confirm it proposes a plan without editing product source files.
6. Run `/intel-review` and confirm it distinguishes missing evidence from verified behavior.

## 2.7 Uninstall

Remove the plugin entry from `opencode.json(c)`, remove the local plugin directory and dependency if no longer needed, then restart OpenCode. For skill-only installation, remove `.opencode/skills/intel-planning/`.
