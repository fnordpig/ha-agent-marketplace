# Home Assistant configuration audit

Audit the running version, not release headlines. Keep household findings, route endpoints, raw configuration and screenshots out of the marketplace. Separate read-only inspection from remediation.

After the findings review, use the [implementation DAG](configuration-implementation-plan.md) to schedule repairs and the [design and test cases](configuration-improvement-design.md) to decide what a correct change looks like.

```mermaid
flowchart TD
  A[Inventory version, grants and accessible sources] --> B[Resolve identity, groups, loads and areas]
  A --> C[Inventory dashboards and views]
  A --> D[Check repairs, integration health and recorder coverage]
  B --> E[Compare routine targets and competing actions]
  D --> E
  B --> F[Review voice exposure and tool permissions]
  B --> G[Review dashboard tasks and release features]
  C --> G
  D --> G
  E --> H[Rank findings and agree on disposition]
  F --> H
  G --> H
  H --> I[Apply approved batches and verify]
```

| Node | Evidence required before closing |
|---|---|
| A | Record Core version, available reads, counts, pagination and inaccessible sources. Do not elevate credentials to improve coverage. |
| B | Map entities to integration entries, devices, inherited areas, groups and physical endpoints. Label uncertain wiring rather than exercising a relay. |
| C | Enumerate stored, generated and YAML surfaces separately. Inventory nested cards, badges, visibility, tap actions and destinations. A missing stored config is not an empty screen. |
| D | Separate setup errors, retry, disabled and idle. Read Repairs. For recorder evidence distinguish requested window, first observation and last valid reading. |
| E | Expand targets and exceptions, trace nested scripts and compare schedule, routine and manual ownership. Preserve security and life-safety boundaries; do not replay a whole routine to inspect it. |
| F | Compare intended household commands with actual aliases, areas, exposures and tool sets. An exposed script can perform much more than its display name suggests. |
| G | For each view identify audience, primary task, device form factor and authoritative data. Mark keep, pilot, fix source first, or retire after dependency review. Test rendered layout and interaction separately from config readback. |
| H | For each finding record evidence, coverage gap, impact, confidence, owner, proposed change, acceptance check and rollback. Rank broken behavior before cosmetic work. |
| I | Snapshot only the approved scope, make one reversible change, read back and verify outcomes. Use a cloned or hidden pilot view before replacing a household dashboard. |

## Dashboard decision tests

- Dynamic sections: compare generated membership to the curated list. Check inherited areas, hidden entities, ordering and sensitive controls. Retain deliberate exceptions.
- Visibility and alerts: compare normal, fault and unavailable states. Hide noise, not faults. Keep security status visible even when there are no active alerts.
- Tiles and gestures: test the intended one-tap action separately from details, brightness and color controls; preserve confirmation for sensitive actions.
- Camera and cover controls: distinguish contact sensors from actual actuators. Check viewing permissions, mobile playback and safe gestures without moving a door as a test.
- Energy and statistics: verify units, sign, attribution, retention and gaps. Distinguish an unavailable feed from a true zero; compare the built-in Energy view with bespoke analytics before replacing either.
- Consult the installed version's release notes: [September](https://www.home-assistant.io/blog/2026/09/02/release-20269/), [October](https://www.home-assistant.io/blog/2026/10/07/release-202610/), [November](https://www.home-assistant.io/blog/2026/11/04/release-202611/), [December](https://www.home-assistant.io/blog/2026/12/02/release-202612/). Feature availability is not a reason to change a working view.
