---
name: ha-mobile-dashboard
description: Design mobile Home Assistant dashboards for fast repeated use.
graph:
  generalizes_to:
    - ha-lovelace-yaml-dashboard
  specializes_into: []
  cross_references:
    - ha-agent-operating-model
    - ha-semantic-home-model
    - ha-helper-selection
    - ha-mcp-config-author
    - plugins/homeassistant-ai-skills/skills/home-assistant-best-practices/references/dashboard-guide.md
    - plugins/homeassistant-ai-skills/skills/home-assistant-best-practices/references/dashboard-cards.md
---

# HA Mobile Dashboard

## Guidance

- Use compact views for modes, rooms, people, and exceptions.
- Keep common actions reachable without raw entity dumps.
- Put high-frequency controls first and diagnostics behind navigation.
- Prefer scripts/scenes for multi-step mobile actions.
- Use the [publication playbook](../../docs/dashboard-publication.md). Render the
  narrowest phone and verify the longest option, active, offline, and blocked states.
- Keep a repeated task within one tap of the first screen. Move infrequent options
  to a linked subview. Keep the physical power path usable when bulbs disappear.

## Safety

- Require an explicit confirmation or the native guarded dialog for high-risk actions.
  Labels and visibility conditions do not replace authorization.
