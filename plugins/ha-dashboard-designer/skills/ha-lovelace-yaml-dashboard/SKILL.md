---
name: ha-lovelace-yaml-dashboard
description: Design, audit, publish, and verify Home Assistant dashboards in YAML or storage mode.
graph:
  generalizes_to:
    - ha-marketplace-orientation
  specializes_into:
    - ha-mobile-dashboard
    - ha-wall-panel-dashboard
  cross_references:
    - ha-agent-operating-model
    - ha-semantic-home-model
    - ha-mcp-config-author
    - ha-yaml-boundaries
    - home-assistant-best-practices
    - plugins/homeassistant-ai-skills/skills/home-assistant-best-practices/references/dashboard-guide.md
    - plugins/homeassistant-ai-skills/skills/home-assistant-best-practices/references/dashboard-cards.md
    - plugins/homeassistant-ai-skills/skills/home-assistant-best-practices/references/safe-refactoring.md
---

# HA Lovelace Dashboards

## Guidance

Read [the publication playbook](../../docs/dashboard-publication.md) for a redesign,
direct publication, or review across dashboards. Keep the existing ownership model.

- Prefer YAML dashboards for agent-managed dashboards.
- Organize around rooms, people, modes, and exceptions.
- Avoid exotic custom cards unless the user asks for them.
- Start from the semantic home model, not a raw entity dump.
- Use history/statistics only when they inform a decision or threshold.
- Check private exports with [the offline checker](../../scripts/check_dashboards.py)
  before and after publication. Review templates and service calls separately.

## BPMN Workflow

```mermaid
flowchart LR
  start((Start)) --> job[Define dashboard job and user posture]
  job --> model[Map areas, devices, helpers, scripts, scenes, exceptions]
  model --> cards[Select built-in cards and sections]
  cards --> risk{Storage-mode or risky controls?}
  risk -->|Yes| review[Run review and approval gate]
  risk -->|No| draft[Draft YAML dashboard]
  review --> patch[Check authorization and preserve the original object]
  patch --> validate[Check targets, state branches and layout]
  draft --> validate
  validate --> publish{Publication approved?}
  publish -->|Yes| verify[Apply narrow change, read back and render]
  publish -->|No| report
  verify --> report
  report[Report coverage, verification and rollback]
```

## Safety

- Do not mutate storage-mode dashboards without supported tooling and approval.
