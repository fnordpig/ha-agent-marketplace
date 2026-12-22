# Security Model

## Official MCP permissions

On HA 2026.12 the [official server](https://www.home-assistant.io/integrations/mcp_server/) offers all tool sets by default, subject to user permissions. Device control can operate exposed entities and scripts; it is not read-only. The administrator-only Home Assistant set can inspect private configuration and run actions beyond voice exposure. Explicitly restrict the server-side tool sets and use a non-admin identity for household voice or observation. Client profile names, prompts and setup scripts are not access controls. Recheck advertised tools after upgrades or account changes. Never log raw configs or traces containing credentials.

## Trust Boundaries

Read-only state can still expose household behavior. Treat entity names, areas, people, schedules, logs, and history as private.

Configuration authoring can break automations or expose devices. Prefer diff-only proposals until the user approves.

Repo editing is safer than live mutation but still requires validation before deployment.

Live deployment is high privilege. It requires backup confirmation, config validation, diff summary, deployment status, rollback path, and explicit approval.

## Dashboard publication

Approval to publish a dashboard covers its layout, not executing the controls,
changing permissions or taking ownership of generated dashboards. Preserve existing
restrictions and do not expose additional cameras, coordinates or credentials.
Use an authorized client outside this repository. Keep before/after exports,
entity inventories and checker output together in private, access-restricted
storage. The [offline checker](../plugins/ha-dashboard-designer/scripts/check_dashboards.py)
needs neither network access nor a token. Protect its diagnostics like the source
data. Verify the saved revision before restoring a single object; never overwrite
intervening edits or share screenshots of private views.

## Sensitive Targets

- `.storage/`
- `secrets.yaml`
- `known_devices.yaml`
- UI-managed `automations.yaml`
- entity and device registries
- config entries
- HACS, add-ons, themes, and custom components
- restart, reboot, delete, remove, and `rm -rf` operations

## Rollback

Every deploy plan must describe the backup used, the validation result, the exact files changed, and the rollback command or UI path.

