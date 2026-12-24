import { describe, expect, test } from "bun:test";
import { buildCommandPrompt } from "../src/prompts";

describe("buildCommandPrompt", () => {
  test("preserves request, evidence capture and approval gate in planning mode", () => {
    const prompt = buildCommandPrompt("plan", "Add team invitations");
    expect(prompt).toContain("Add team invitations");
    expect(prompt).toContain("explicit approval");
    expect(prompt).toContain("micro, quick, standard, deep, or critical");
    expect(prompt).toContain("PLAN is read-only");
    expect(prompt).toContain("full Lenses");
  });

  test("requires implementation and test evidence for verified requirements", () => {
    const prompt = buildCommandPrompt("review", "Review PL-004");
    expect(prompt).toContain("PL-004");
    expect(prompt).toContain("test evidence");
    expect(prompt).toContain("evidence manifests");
  });

  test("status distinguishes stale and inferred information", () => {
    const prompt = buildCommandPrompt("status");
    expect(prompt).toContain("stale");
    expect(prompt).toContain("inferred");
  });

  test("follow-up requires traceable acceptance and verification", () => {
    const prompt = buildCommandPrompt("followup", "Close uncovered requirements");
    expect(prompt).toContain("source REQ/PL");
    expect(prompt).toContain("measurable acceptance/verification");
    expect(prompt).toContain("release blockers");
  });

  test("deprecation mode never guesses dates or removes without evidence", () => {
    const prompt = buildCommandPrompt("deprecations");
    expect(prompt).toContain("Use unknown when absent");
    expect(prompt).toContain("Do not remove code");
    expect(prompt).toContain("stable PL IDs");
  });

  test("adaptive mode requires verified ledger and labeled sample floors", () => {
    const prompt = buildCommandPrompt("adaptive");
    expect(prompt).toContain("learning ledger");
    expect(prompt).toContain("minimum sample floors");
    expect(prompt).toContain("without activating");
  });
});
