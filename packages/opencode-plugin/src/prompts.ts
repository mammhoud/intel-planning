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
      "Select planning depth independently from tasking: micro, quick, standard, deep, or critical; pair with atomic, sequential, parallel, or gated.",
      "Inspect repository instructions and git status before proposing changes. Discover and cite actual paths/symbols; never invent paths.",
      "PLAN mode is read-only for product source code. Produce numbered requirements,",
      "acceptance criteria, PL task tags, dependencies, risks, and focused verification. During ANALYZE, fingerprint relevant source/test files with evidence snapshot and record explicit decisions in hash-chained project memory linked to the manifest digest.",
      "After drafting, run the result-tuning pass on the generated artifact; inspect changes and findings, preserve the original, and resolve gaps without inventing content.",
      "Do not implement until the plan is linted and explicitly approved.",
    ].join(" "),
    review: [
      "Use the intel-planning skill to audit the current feature or change.",
      "Trace each requirement to implementation and test evidence. Verify the relevant evidence manifest before reusing analysis; treat changed hashes as stale findings. Verify project-memory chains and revalidate their referenced source evidence before relying on stored decisions.",
      "Classify findings as release-blocking gap, risk, or optional enhancement.",
      "Run the result tuner on the review artifact, inspect all cleanup and structural findings, and do not treat a passing tuning report as semantic verification.",
      "Never mark a requirement verified without concrete code and test evidence.",
      "Return prioritized findings with impact, evidence, fix, and acceptance criteria.",
    ].join(" "),
    status: [
      "Use the intel-planning skill to report project planning and execution status.",
      "Inspect only relevant spec artifacts and current git state.",
      "Summarize requirement coverage, PL task progress, gates, blockers, and follow-ups.",
      "Distinguish verified facts from stale, missing, or inferred information.",
      "Before presenting generated status documentation, apply conservative result tuning and inspect its report; preserve original artifacts.",
    ].join(" "),
  };
  return `${instructions[mode]}\n\nUser request:\n${request}`;
}
