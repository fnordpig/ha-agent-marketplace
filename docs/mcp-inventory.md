# Marketplace MCP Inventory

This file maps marketplace plugins to canonical MCP integrations and skill-pack handling. It is the cross-check between plugin purpose, upstream inventory, and opt-in MCP templates.

Both Codex and Claude Code auto-start a plugin-root `.mcp.json` (and Codex also starts MCP servers declared in a plugin manifest). The Home Assistant MCP templates in this repository contain placeholder URLs and tokens, so they live under `docs/templates/` instead of plugin root. Copy the relevant template into local Codex or Claude Code configuration only after replacing placeholders with real values — or run the `ha-mcp-setup` workflow, which targets either host (`--client codex|claude`).

| Plugin | Canonical MCP or pack | Opt-in template | Transport | Runtime command or endpoint | Notes |
|---|---|---|---|---|---|
| `ha-foundation-skills` | Local curated skills, inspired by `homeassistant-ai/skills` categories | Shared setup script | Skill files and local script | `plugins/ha-foundation-skills/scripts/setup_ha_mcps.py` | Local safety baseline and canonical setup for observer, builder, deployer, and full profiles. Targets Codex or Claude Code via `--client`. |
| `home-assistant-skills` | Canonical upstream `homeassistant-ai/skills` pack | Direct Git plugin source plus maintainer submodule | Skill files | `https://github.com/homeassistant-ai/skills.git` at `44adb82118b6d802cbc7e64aae15338821654276` | Upstream MIT skill pack. Codex accepts its `.claude-plugin/plugin.json` manifest and default `skills/` directory. Marketplace name matches upstream plugin manifest. |
| `ha-context-official` | Official Home Assistant MCP Server | `plugins/ha-context-official/docs/templates/mcp.json` | HTTP | `home-assistant-official` at `http(s)://<host>/api/mcp` | Canonical official endpoint. Configure through the shared `ha-mcp-setup` workflow. |
| `ha-config-ha-mcp` | `homeassistant-ai/ha-mcp` | `plugins/ha-config-ha-mcp/docs/templates/mcp.json` | stdio and HTTP | `uvx ha-mcp@latest` or `${HA_MCP_URL}` | `uvx` stdio is the canonical local client template. The shared builder profile writes the HA URL and references `HOMEASSISTANT_TOKEN`; HTTP/add-on/proxy mode remains a manual template. Current upstream adds approval policies, auto-backups for write/destructive calls, Assist pipeline management, config subentries folded into integration/helper tools, and dashboard screenshots. |
| `ha-repo-poweruser` | Local stdlib repo scanner plus `ha-pilot` concept reference | None | Local scripts | `uv run python scripts/scan_ha_entity_refs.py` | `ha-pilot` repo was unavailable to inspect; no MCP template is shipped for it. |
| `ha-deploy-vibecode` | Coolver `@coolver/home-assistant-mcp` bridge to HA Vibecode Agent | `plugins/ha-deploy-vibecode/docs/templates/mcp.json` | stdio | `npx -y @coolver/home-assistant-mcp@latest` | Canonical deployer bridge uses `HA_AGENT_URL` and `HA_AGENT_KEY`. The HA-side agent now supports Supervisor add-on and standalone Docker modes. Opt in only when the agent is installed, reachable, and protected by an explicit deployment approval workflow. |
| `ha-dashboard-designer` | Local dashboard skills; optional ha-mcp dashboard tools through `ha-config-ha-mcp` | None | Skill files | `plugins/ha-dashboard-designer/skills/*/SKILL.md` | Dashboard writes should go through repo files or `ha-config-ha-mcp`, not this plugin alone. |
| `ha-review-gates` | Local review skills and optional hook templates | None | Optional local hooks/scripts | `plugins/ha-review-gates/hooks/hooks.json` | No MCP server; review skills are installed normally; hooks are opt-in templates. |

## Choose per operation

| Task | Official MCP (HA 2026.12+) | ha-mcp |
|---|---|---|
| Exposed state and device control | Device control set; use non-admin for household access | Not needed for simple control |
| History, action attribution, organization, integration setup | Inspect advertised Home Assistant administrator tools; not limited to exposed entities | Use scoped history, Activity, trace and registry reads; report missing component or coverage |
| Edit an automation or dashboard | Do not infer editor support from a tool that reads config or runs an action | Use the matching config tool when advertised; compare current config, update with hash when supported, then read back |
| Git edits or deployment | Neither an official-server entitlement nor an exposure setting | Use the repo or approved deployer workflow, not an arbitrary service call |

Check the [official integration](https://www.home-assistant.io/integrations/mcp_server/) and live tool schemas before choosing. Never silently escalate when a read is denied.

## Skill Packs

Skill packs are handled as layered guidance, not hard dependencies.

1. The marketplace ships a small local curated pack in `ha-foundation-skills` so the scaffold is useful even without upstream checkout.
2. `homeassistant-ai/skills` is exposed to Codex as a direct Git plugin source so marketplace install does not depend on submodule hydration.
3. The repository also keeps `homeassistant-ai/skills` as a maintainer submodule at `plugins/homeassistant-ai-skills`.
4. Codex currently uses plain `git clone` for marketplace add and plugin source materialization. It does not run `git clone --recurse-submodules` or `git submodule update --init`, so the submodule is not the install path.
5. `homeassistant-ai/ha-mcp` may expose skills as MCP resources or resource-reading tools for clients that support them. Treat those as optional runtime context.
6. Local skills remain conservative safety overlays rather than trying to mirror every upstream skill.
