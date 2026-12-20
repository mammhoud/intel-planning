# Intel Planning brand system

**Brand promise:** Evidence-driven planning. Verifiable delivery.

## Positioning

Intel Planning is a developer and agent workflow toolkit that connects requirements, repository evidence, implementation tasks, tests, documentation, and follow-up decisions. It is not an autonomous coding agent, project-management suite, or predictive oracle.

### Core message

Turn feature intent into traceable work and verifiable outcomes.

### Audience

- Software engineers and technical leads managing multi-file changes.
- Agent authors integrating structured planning into coding workflows.
- Reviewers who need requirement-to-evidence traceability.
- Maintainers who need honest release gates and reproducible measurement.

## Voice and writing

| Principle | Use | Avoid |
|---|---|---|
| Precise | Name the command, artifact, and boundary | Vague claims like "fully automated" |
| Evidence-led | Say what was tested and where evidence lives | Unsupported metrics or certainty |
| Practical | Show commands and expected outputs | Marketing filler |
| Calm and technical | Explain trade-offs plainly | Hype, fear, or inflated promises |
| Honest | Label manual, heuristic, planned, and verified work | Treating plans as implementation |

## Visual identity

The mark uses a compact geometric compass/trace motif: a central point, four directional edges, and a connected evidence path. It represents navigation from intent to evidence, not surveillance or artificial omniscience.

### Color tokens

| Token | Hex | Usage |
|---|---|---|
| Ink | `#111827` | Primary text and dark backgrounds |
| Slate | `#334155` | Secondary structure |
| Signal blue | `#2563EB` | Primary accent, links, active states |
| Cyan | `#06B6D4` | Evidence/data accent |
| Amber | `#D97706` | Caution, beta, pending review |
| Green | `#16A34A` | Verified/success only |
| Mist | `#F1F5F9` | Light surfaces and diagram backgrounds |
| White | `#FFFFFF` | Contrast and negative space |

Do not use green for an unverified claim. Keep diagrams accessible with text labels and shape differences, not color alone.

### Typography

- Headings: system sans-serif, bold, short.
- Body: system sans-serif with readable line length.
- Code and identifiers: monospace.
- Use sentence case. Keep identifiers exactly formatted: `REQ-###`, `PL-###`, `KPI-##`, and `G1–G10`.

## Logo and asset rules

- Use `assets/intel-planning-mark.svg` for repository and documentation branding.
- Preserve clear space equal to at least one-quarter of the mark width.
- Do not stretch, recolor individual mark elements arbitrarily, add shadows, or place it on low-contrast backgrounds.
- Use the wordmark text "Intel Planning"; do not invent alternate product names.
- Conceptual diagrams must be labelled as diagrams/mockups, not runtime screenshots.

## Naming and metadata

Canonical product name: **Intel Planning**.  
Python distribution: `intel-planning`.  
Python import: `intel_planning`.  
OpenCode package: `@mammhoud/intel-planning-opencode`.  
Skill identifier: `intel-planning`.

Use the same version for the Python distribution, skill metadata, and plugin package when a coordinated release is intended. A documentation-only commit does not require a package version bump unless published artifacts change.

## Brand checklist

- [ ] Product name and tagline consistent.
- [ ] Links point to the canonical repository and branch.
- [ ] Badge state matches actual release state.
- [ ] No unsupported performance or automation claims.
- [ ] Mark has alt text and sufficient contrast.
- [ ] Diagrams have labels and are not misrepresented as screenshots.
- [ ] Skill copies are synchronized.
