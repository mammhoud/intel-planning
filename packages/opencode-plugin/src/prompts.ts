/** Small, explicit prompt builders used by the OpenCode commands. */
export type PlanningMode = "plan" | "review" | "status";

/**
 * Build a bounded command instruction while preserving the user's request.
 *
 * The plugin deliberately does not execute shell commands, edit files, or
 * bypass the skill's approval and verification gates.
 */
export function buildCommandPrompt(mode: PlanningMode, userText = ""): string {
  const request = userText.trim() || "Inspect the current project and report its state.";
  const instructions: Record<PlanningMode, string> = {
    plan: [
      "Use the intel-planning skill for this request.",
      "Start with the lowest risk-appropriate profile: quick, standard, or deep.",
      "Inspect repository instructions and git status before proposing changes.",
      "PLAN mode is read-only for product source code. Produce numbered requirements,",
      "acceptance criteria, PL task tags, dependencies, risks, and focused verification.",
      "Do not implement until the plan is linted and explicitly approved.",
    ].join(" "),
    review: [
      "Use the intel-planning skill to audit the current feature or change.",
      "Trace each requirement to implementation and test evidence.",
      "Classify findings as release-blocking gap, risk, or optional enhancement.",
      "Never mark a requirement verified without concrete code and test evidence.",
      "Return prioritized findings with impact, evidence, fix, and acceptance criteria.",
    ].join(" "),
    status: [
      "Use the intel-planning skill to report project planning and execution status.",
      "Inspect only relevant spec artifacts and current git state.",
      "Summarize requirement coverage, PL task progress, gates, blockers, and follow-ups.",
      "Distinguish verified facts from stale, missing, or inferred information.",
    ].join(" "),
  };
  return `${instructions[mode]}\n\nUser request:\n${request}`;
}
