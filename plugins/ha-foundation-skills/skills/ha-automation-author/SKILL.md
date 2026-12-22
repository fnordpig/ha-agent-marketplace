---
name: ha-automation-author
description: Author maintainable Home Assistant automations using native primitives first.
graph:
  generalizes_to:
    - ha-mcp-config-author
  specializes_into:
    - ha-helper-selection
    - ha-template-safety
  cross_references:
    - ha-agent-operating-model
    - ha-semantic-home-model
    - ha-voice-assist-grounding
    - home-assistant-best-practices
    - ha-yaml-boundaries
    - ha-review-checklist
    - plugins/homeassistant-ai-skills/skills/home-assistant-best-practices/references/triggers-and-conditions.md
    - plugins/homeassistant-ai-skills/skills/home-assistant-best-practices/references/automation-actions.md
    - plugins/homeassistant-ai-skills/skills/home-assistant-best-practices/references/device-control.md
    - plugins/homeassistant-ai-skills/skills/home-assistant-best-practices/references/examples.yaml
---

# Home Assistant Automation Author

## Use When

Use when creating or reviewing automations.

## Guidance

- Prefer native triggers, conditions, scripts, scenes, helpers, and blueprints before complex Jinja.
- Prefer agent-managed files such as `automations/agent_*.yaml`.
- Keep aliases, IDs, descriptions, and modes explicit.
- Choose `restart` for re-triggered timers, `queued` for ordered device sequences, and `parallel` for independent per-target actions.
- Use `entity_id` or area targets for durable automations; use `device_id` only when the upstream device trigger pattern requires it.
- Represent reusable human intents as scripts or scenes before wiring them to voice or dashboards.

## Modernize by behavior, not by syntax

- Use purpose-specific triggers when supported. In the editor use Triggered by to branch; preserve existing YAML trigger IDs used by conditions.
- Before adopting native target exclusions, compare the old and proposed resolved entity sets. Preview included, excluded, newly added and missing targets. Intersect eligibility with the intended domain or role; excluding a room does not make every switch a light.
- Specify who owns each target when a schedule, scene, whole-home routine and manual override disagree. Inspect both on and off paths, called scripts, parent/group actions and per-outlet actions. Test boundary times, restart, reconnection and manual override behavior without replaying physical actions.
- Verify the reported device state after a service call; a completed trace establishes execution, not physical success.

## Safety

- Expand group members, devices and child outlets, and enumerate entities with no area. A parent relay can defeat an excluded outlet; an exempt bulb can lose power through its wall switch. Do not test shutdown, locks or security branches by invoking the whole routine.

- Do not directly edit UI-managed `automations.yaml` unless the user accepts that workflow.
- Do not deploy without backup, validation, diff summary, and rollback notes.
