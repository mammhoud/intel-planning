# Automatic Attribute Selection

![Evidence-driven automatic attribute selection pipeline](assets/06-automatic-selection.svg)


## What is selected

The selector recommends a workflow, planning profile, tasking profile, prompt profile, lenses, and classification tags from the task statement plus explicitly observed repository signals and changed paths.

It is deterministic and explainable, not an ML classifier or a claim of perfect prediction. Every inferred value includes a reason and source. Explicit user values override inference. High-risk safeguards cannot be disabled by an ordinary lens exclusion.

## Evidence priority

1. Explicit user choices.
2. Direct repository evidence supplied by the host: changed paths, manifests, CI/runtime facts, dependency information, tests, and scoped instructions.
3. Task wording and bounded phrase rules.
4. Conservative fallback when evidence is missing.

Do not pass guesses as repository signals. A filename alone does not prove runtime behavior, risk, or ownership.

## Python API

    from intel_planning.selector import SelectionRequest, select_attributes

    selection = select_attributes(SelectionRequest(
        task="Migrate payment ledger schema in production and preserve rollback",
        changed_paths=(
            "src/payments/models.py",
            "migrations/0042_ledger.sql",
            "tests/payments/test_ledger.py",
        ),
        repository_signals=("PostgreSQL 16 confirmed in project manifest and CI",),
    ))

    print(selection.workflow)
    print(selection.planning_profile, selection.tasking_profile, selection.prompt_profile)
    print(selection.lenses)
    print(selection.tags)
    print(selection.confidence, selection.needs_review)
    for item in selection.evidence:
        print(item.attribute, item.value, item.source, item.reason)

## Selection policy

- Workflow uses weighted task phrases and path evidence. A tie or weak signal lowers confidence.
- Risk is conservative: payment, security, privacy, production, migration, and data-integrity signals escalate safeguards.
- Scope uses explicit user input, task wording, and observed path distribution.
- Uncertainty rises for exploratory requests or when paths are absent.
- Planning profile follows risk, scope, and uncertainty. Tasking follows risk and dependency shape.
- Prompt profile follows planning depth unless explicitly overridden.
- Lenses combine workflow requirements, task/repository signals, and path families.
- Tags derive from selected attributes; they never replace status.
- High/critical risk always retains security and recovery lenses.
- Weak evidence returns a conservative fallback and needs_review=True.

## Accuracy controls

1. Keep selection deterministic and testable; never let an LLM invent repository evidence.
2. Record why every attribute was selected and distinguish explicit choices from inference.
3. Re-run selection when task text, changed paths, risk, scope, requirements, or repository evidence changes.
4. Invalidate dependent approvals and acceptance evidence when workflow or mandatory lenses change.
5. Verify the resulting plan independently. Selection is not proof of correctness.
6. Never auto-assign a real person/agent, permissions, or file ownership. Confirm capability and availability first.
7. For low confidence, high risk, or conflicting signals, pause for review rather than pretending certainty.

## Lens catalog

The selector supports workflow-matrix lenses plus requirements, provenance, recovery, compatibility, performance, and freshness. Unknown lens names fail validation. Full definitions remain in references/workflow-matrix.md.

## Focus versus lenses\n\n`focus` is a prioritized subset of up to three selected lenses. It directs initial inspection effort; `lenses` remains the complete required inspection set. Explicit focus values are included in lenses, and workflow-required and safety lenses cannot be removed. Reviewed learning is used only as a tie-breaker after evidence scores.\n\n## Reading the selection report

- `workflow` identifies the dominant change shape; inspect `evidence` when several workflow signals compete.
- `risk`, `scope`, and `uncertainty` are separate dimensions. A multi-file task is not automatically cross-system, and a multi-file task is not automatically parallel.
- `planning_profile` controls analysis depth, `tasking_profile` controls coordination, and `prompt_profile` controls hand-off detail. They must not be treated as synonyms.
- `lenses` are the required inspection concerns. Workflow-required and high-risk safeguards remain selected even when an ordinary exclusion is supplied.
- `tags` are derived metadata, not task status, owner, due date, or proof of completion.
- `needs_review` is a stop-and-check signal, not a warning to ignore. Resolve missing facts before execution.

## Review triggers

Review is required when confidence is below the configured threshold, risk is high/critical, uncertainty is high, signals conflict, or an important repository fact is absent. Re-run selection after requirements, changed paths, risk, dependencies, or repository facts change. Invalidate prior approvals and verification that depend on the old selection.

## Limits

The engine uses facts supplied by its caller. It does not crawl a repository, parse AST/call graphs, inspect manifests, run tests, or infer agent capabilities. The host must collect those facts and provide them as signals. No accuracy percentage is claimed until a labeled evaluation dataset and confusion-matrix report exist.
