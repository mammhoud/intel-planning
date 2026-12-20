import { describe, expect, test } from "bun:test";
import { buildCommandPrompt } from "../src/prompts";

describe("buildCommandPrompt", () => {
  test("keeps user request and approval gate in planning mode", () => {
    const prompt = buildCommandPrompt("plan", "Add team invitations");
    expect(prompt).toContain("Add team invitations");
    expect(prompt).toContain("explicitly approved");
    expect(prompt).toContain("PLAN mode is read-only");
  });

  test("requires evidence for verified requirements", () => {
    const prompt = buildCommandPrompt("review", "Review PL-004");
    expect(prompt).toContain("PL-004");
    expect(prompt).toContain("test evidence");
  });

  test("status mode distinguishes evidence from inference", () => {
    const prompt = buildCommandPrompt("status");
    expect(prompt).toContain("stale, missing, or inferred");
  });
});
