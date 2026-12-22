# Architecture

This marketplace is layered so users can choose the least privilege profile that fits the job.

1. Skills provide Home Assistant configuration judgment: native primitives first, helper selection, template safety, dependency scanning, and review checklists.
2. `ha-context-official` uses the official server. Its observer profile requires restricted tool sets; an administrator connection on HA 2026.12 can also manage configuration. See `docs/security-model.md`.
3. `ha-config-ha-mcp` references `homeassistant-ai/ha-mcp` for broad configuration authoring, search, logs, traces, backups, and config checks.
4. `ha-repo-poweruser` supports repo-first YAML workflows with local stdlib scanners and layout helpers.
5. `ha-deploy-vibecode` references Coolver Vibecode Agent and its MCP bridge for high-privilege onboard deployment.
6. `ha-dashboard-designer` isolates dashboard design guidance.
7. `ha-review-gates` provides validation skills and conservative hook templates.

Upstream projects are integration references. They are not vendored.

Use the [configuration audit DAG](configuration-audit.md) for whole-home reviews, including dashboard modernization.

See `docs/mcp-inventory.md` for the canonical MCP and skill-pack mapping for each marketplace plugin.

See `docs/teaching-home-assistant-mcp.md` for the ontology and curriculum that teaches these layers as Home Assistant practice rather than as isolated tools.
