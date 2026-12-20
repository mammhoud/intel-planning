import { readFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { Plugin, Skill } from "@opencode/plugin";
import { buildCommandPrompt } from "./prompts";

const packageDirectory = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const skillPath = resolve(packageDirectory, "skills/intel-planning/SKILL.md");

/**
 * Register Intel Planning as an OpenCode V2 skill and add focused slash commands.
 *
 * The plugin is intentionally conservative: it adds guidance and commands only.
 * It does not run shell commands, edit project files, create branches, or push
 * commits. Those actions remain under the agent's normal permissions and gates.
 */
export default Plugin.define({
  id: "intel-planning",
  async setup(ctx) {
    const skillContent = await readFile(skillPath, "utf8");

    await ctx.skill.transform((editor) => {
      editor.add({
        id: Skill.ID.make("intel-planning"),
        name: Skill.Name.make("Intel Planning"),
        description: "Evidence-driven feature planning, requirement coverage, implementation review, and execution tracking.",
        path: Skill.Info.fields.path.make(skillPath),
        content: skillContent,
        autoinvoke: true,
      });
    });

    await ctx.command.transform((editor) => {
      editor.add({
        name: "intel-plan",
        description: "Create a risk-appropriate, evidence-driven implementation plan.",
        execute: async ({ sessionID, prompt, delivery }) => {
          await ctx.session.prompt({
            ...prompt,
            sessionID,
            text: buildCommandPrompt("plan", prompt.text),
            delivery,
          });
        },
      });
      editor.add({
        name: "intel-review",
        description: "Audit requirements against implementation and test evidence.",
        execute: async ({ sessionID, prompt, delivery }) => {
          await ctx.session.prompt({
            ...prompt,
            sessionID,
            text: buildCommandPrompt("review", prompt.text),
            delivery,
          });
        },
      });
      editor.add({
        name: "intel-status",
        description: "Summarize planning, verification gates, blockers, and follow-ups.",
        execute: async ({ sessionID, prompt, delivery }) => {
          await ctx.session.prompt({
            ...prompt,
            sessionID,
            text: buildCommandPrompt("status", prompt.text),
            delivery,
          });
        },
      });
    });
  },
});
