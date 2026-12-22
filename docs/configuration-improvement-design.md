# Designing a quieter, more trustworthy Home Assistant

**Design proposal, not a deployment manifest.** Use with the [rollout DAG](configuration-implementation-plan.md) and [audit method](configuration-audit.md). Applies to the 2026.12 feature set; rediscover the installed version, actual tool grants, integration capabilities and entity ownership before acting. Examples describe roles and synthetic cases, not the registry of a particular home.

## Design decisions

| Decision | Why | Simpler alternative or reason to defer |
|---|---|---|
| Show what the house knows, including unknowns. Separate security from convenience policy. | A lighting rule can ignore an offline contact to avoid leaving lights on. A status report cannot infer that a door is locked. | Use native status/alert cards plus explicit unavailable text first; add a shared status helper only if more than one surface needs identical logic. |
| Keep one public entry point per human intent. Bind buttons, voice and dashboards to it. | A bedtime routine should behave the same regardless of its caller. A second request rejected in single mode while the first finishes is not evidence that the first failed. | Preserve IDs and concurrency behavior. Do not introduce a second bedtime script, double-press shortcut or delayed retry to mask a device fault. |
| Use native selectors for eligible loads, not domain-wide shutdown. | Area and label exclusions follow changes in the home. HA target expansion and physical power dependencies are different things. | Keep a small reviewed explicit set for exceptions that are not expressible safely. Do not require a new helper for each bulb or switch. |
| Give schedules and normal controls different jobs. | A door event should not cancel a seasonal display. A user should still be able to stop a light without an automation fighting them every minute. | Retain independent simple time/solar automations for independent loads. Share a resolver only where multiple writers actually collide. |
| Keep UI storage mode and the existing dashboard URLs. Improve small sections in place after a pilot. | A familiar switch in a fixed position is easier to operate than one that moves as usage or discovery changes. | No wholesale move to YAML, new custom cards, second health dashboard or infrastructure upgrade to obtain screenshots. |
| Separate observation, device control and administrator configuration. | Voice exposure, connected user permissions, and MCP tool sets are independent. Hiding a tile or changing an LLM prompt is not access control. | Narrow an exposure or fix a name before changing a model, replacing a pipeline or granting administrative tools. |

### Decisions that need a household answer

| Question | Working default for the plan | What can proceed without an answer |
|---|---|---|
| Which physical outlet feeds which decoration? | No group, parent relay or cross-room rebind until confirmed. Prefer a label on the individual load endpoint over the whole device. | Repair names in a private mapping proposal; preview target sets. |
| Should the indoor display turn off early at bedtime? When does the outdoor season end? | Keep the requested daily window; do not invent a date range. A seasonal toggle is optional, not a prerequisite. | Protect verified dusk-to-dawn loads; preserve all other intents. |
| Should new voice-capable entities be exposed automatically? | Recommend explicit opt-in for new entities. Snapshot current per-assistant exposure and preserve intended routines; verify effective behavior after a discovery refresh before changing a second assistant. | Propose or approve removal of individual maintenance controls independently. |
| Which room dashboard and camera links do people actually use? | Keep published routes and bookmarks. Hide a redundant sidebar item after a pilot; do not delete the surface to find out who needs it. | Pilot a named destination and ordinary controls privately. |

## Identity and ownership (UML)

```mermaid
classDiagram
    IntegrationEntry : +String setupState
    DeviceRecord : +String integrationOwner
    Entity : +String stableId
    PhysicalLoad : +String role
    TriggerSource : +String eventType
    Routine : +String intent
    View : +String path
    VoiceSurface : +String allowedActions
    Observation : +Timestamp sourceObservedAt
    IntegrationEntry "1" --> "0..*" DeviceRecord : provides
    DeviceRecord "0..1" --> "0..*" Entity : exposes
    DeviceRecord --> DeviceRecord : linked representation
    Entity --> Entity : group member
    Entity --> PhysicalLoad : controls or observes
    PhysicalLoad --> PhysicalLoad : supplies power to
    TriggerSource --> Routine : invokes
    Routine --> Routine : calls
    Routine --> Entity : targets
    View --> Entity : displays or controls
    View --> Routine : invokes
    VoiceSurface --> Routine : exposes approved intent
    Observation --> Entity : describes
```

This is an **audit model**, not a database to build. A registry row is not a physical device; two integrations can legitimately observe different aspects of the same equipment. A parent relay and an individual outlet are not interchangeable. Annotate edges as **verified**, **inferred** or **unknown**. Require verified identity for a rebind; unknown wiring blocks actuation, not unrelated repairs. Keep IDs, source evidence and user confirmations in a private ledger. Include effective area (entity override before device area), integration entry, unique ID and endpoint; compare network identity when pertinent, not as sole proof.

### Security and data-quality contract

Report separate sets, not a single green/red flag. Use "monitored doors locked" only for the monitored doors, not "house secure" or "alarm armed." An alarm panel, door contact, physical lock, opener and opener remote lockout are different capabilities.

```text
summarize(required_roles, observations):
    if required_roles is empty: return "Not configured"
    for each role in required_roles:
        if missing binding, unavailable, or insufficient freshness for that source:
            add role to UNVERIFIED
        else if observed state violates the requested condition:
            add role to ATTENTION
    if ATTENTION or UNVERIFIED: report both lists, using plain names and reasons
    else: report the bounded fact that was actually checked
```

Use source-appropriate evidence: a battery lock may remain locked for days without changing state; an old `last_changed` alone does not prove stale telemetry. Look for node health, independent reports, poll/heartbeat where supported, or a normal transition. For numeric feeds distinguish **fresh zero**, **fresh nonzero**, **last valid at a known time**, and **no trustworthy data**. Never coerce missing to zero. Keep security unknowns visible even during quiet hours; do not add unsolicited speech or suppress existing critical alarm notifications.

## Lighting contract

### Who decides?

| Situation | Proposed result | Boundary |
|---|---|---|
| Outdoor display active between sunset and sunrise | Front string, assigned outdoor lighting load and deck display retain their night schedule. Door locking and bedtime do not cancel it. | Treat only the verified lighting load as eligible, never spa circulation/heating or an unverified outlet. Use the available WLED effect/palette combination; no fictitious preset or controller replacement. |
| Sunrise while a door still requests the deck light | End the **seasonal** request. Keep the deck on for its independent door intent if that policy is retained. Front display and scheduled outdoor lighting turn off. | Restoring ordinary deck styling is a separate choice: restore a known pre-season look or use an owner-chosen normal setting. Do not write a random preset. |
| Display not active | Use normal door-driven lighting: the deck and after-dark task lighting keep their established roles. | Do not silently impose a calendar, disable existing year-round schedules or change their current enablement. If the household wants a single seasonal switch, replace independent enable flags deliberately; initialize it to preserve current behavior. |
| Indoor string inside its daily window | The clock owns it. The default proposal preserves the full stated window, including after bedtime. Outside that window it is off. | Early bedtime-off is an opt-in exception, not an inferred meaning of "everything." If adopted, a restart must not re-light the tree that night. Keep this choice separate from enabling the outdoor display. |
| Manual change or manual motion override | A manual lighting change persists until the next applicable scheduled boundary, unless a different explicit ownership rule is agreed. A manual occupancy override must not be overwritten by a sensor flicker. | Do not add per-device timers or permanent override helpers. Add a visible bounded override only if the household needs it; define its reset and restart behavior before enabling it. |

Keep split sun/time triggers if they are the clearest implementation. When one device has both door and holiday writers, compute one desired state for that load and route those requests there. A native script or automation branch is sufficient; this resolver is not an extra service. Start-up, relevant reconnects and boundary events may require reconciliation; do not continuously enforce a state or trigger on one's own writes. For a downstream bulb, first wait for the integration to report it available after the power switch turns on. Do not energize an upstream switch as a discovery test.

```text
on relevant boundary, confirmed door transition, startup, or offline -> available:
    dark = observed_sun_state()                  # TRUE, FALSE or UNKNOWN
    seasonal_night = seasonal_enabled AND dark  # three-valued throughout
    door_request = resolve_monitored_doors()     # TRUE, FALSE or UNKNOWN
    resolve only loads whose policy can change on this event:
        front_string   <- dark if seasonal_enabled else NO_CLAIM
        outdoor_light  <- seasonal_night OR (dark AND door_request)
        deck_light     <- seasonal_night OR door_request
        tree           <- daily_window AND NOT approved_early_off_latch
    # If no early-off exception is adopted, the latch is constant false: no helper.
    # Where legacy door logic intentionally ignores an unavailable lock, preserve
    # that lighting-only rule and its required real transition. Never reuse it
    # as the status of that lock. On ambiguous input, apply a known winning
    # request (TRUE OR UNKNOWN = TRUE); otherwise hold the affected load.
    if NO_CLAIM, UNKNOWN, or actuator unavailable: do not issue this command
    ignore unrelated events; if a manual hold exists, respect its boundary
    write only a difference; do not reselect an effect on every lock event
    check the reported state/mode; if still unknown, record pending, not success
```

For a strict seasonal-calendar or manual-hold feature the table is a **proposed contract**, not a claim that the home already implements it. Session recovery must respect a hold; if it cannot, omit restart reconciliation for that case until agreed. If the sun input is unknown, do not interpret it as daytime. Never turn a heater, lock, cover or alarm on or off as a lighting fallback.

Verify the actuator's actual success condition. A string controller can acknowledge "on" yet stay dark until its playback mode is selected. Preserve a previously working mode from evidence; confirm both light state and mode. For WLED, discover supported effects, palettes and saved presets separately: an effect plus palette is not a stored preset. An unreachable optional accent light must not prevent healthy cabinet lights from responding. Separate independent actions or handle that specific failure; do not apply blanket error suppression to security or safety steps.

### Preview bedtime without running it

```text
old = resolve_current_lighting_targets_without_calling_services()
lights = resolve_proposed_light_action()                 # includes unassigned lights by policy
relays = confirmed_lighting_switch_endpoints_only()       # not all switch.* under a device
candidate = apply_native_exclusions(lights, relays, protected_rooms, active_schedule_roles)
for each target in candidate:
    effects = transitive_group_members_and_physical_loads(target)
    if effects unknown or intersect protected_loads:
        split a verified composite into safe leaf targets, or withhold this target
review additions, removals, retained targets and their indirect effects
require equality of nonlighting branches, wrappers, mode and invocation paths
```

Use `target.exclude` only where the installed action supports it. It is not a recursive physical safety barrier: excluding a modern group excludes the group entity, not every member. Old-style YAML groups have different action versus trigger/condition semantics. Run the target preview separately for lights and switches; check hidden entities and effective areas. Do not convert a domain-wide template to a union of floors that silently drops unassigned lights. Leave fans, protected sleeping/bathing areas, master-zone HVAC, and garage remote lockout outside the lighting diff. See [HA target semantics](https://www.home-assistant.io/docs/automation/targets/).

## Recovery before rewiring

| Symptom | Diagnostic discriminator | Correct change boundary |
|---|---|---|
| Saved travel times unavailable even though a public point-to-point route worked | Compare outbound vs return binding, region, endpoint type, local zone resolution, address lookup, filters and automatic retry exception. Separate client validation errors from upstream responses. | Retain both entries; make the smallest evidenced option or source correction. Public point-to-point success does not establish private address resolution. Redact locations; do not export private endpoints or keep debug logging enabled. Once automatic polls recover, repair both display references. |
| Heating/presence tiles stale | Does the owning entry have a reauth repair or provider token failure? Has a known source produced a fresh post-auth observation? | The owner signs in via HA. Preserve existing entries. Repair presence reporting, not a person's name; restore heating telemetry before tuning a graph. |
| Multiple light controllers with confusing names or retries | Follow config entry to device to endpoint, then to exact script actions. Check switch power and history coverage first. | Fix or defer the controller, then touch only confirmed consumers. Never substitute a reachable outdoor controller for a different unreachable indoor controller. |
| An automation won't load or entertainment scripts miss a target | Match the broken step against its paired routine, sibling endpoints and actual physical intent. Identify which work still succeeds. | Preserve the still-correct actions and their order, especially low/night levels. Only remove a stale step once its retirement is confirmed. |
| Preferred voice pipeline points to an unavailable wake provider | Identify where wake detection actually runs; verify the fallback, microphone assignment and ordinary speech path independently. | Keep local fallback local. A server-side wake entity may be irrelevant to a satellite doing its own detection. Do not repoint every pipeline or test during quiet hours. |

## Dashboard design and quality of life

Use a **daily surface** for the things people do and an **operator view** for diagnosis. This can be two existing views, not two new dashboards. Do not make status depend on color, or make users guess what "needs attention" means.

| Surface | Proposed change | Keep / success criterion |
|---|---|---|
| Room and bedside controls | Fixed order, short spoken-friendly names; tapping a simple light or lighting switch toggles it. Keep details, brightness and color secondary. Show unavailable power-gated bulbs as such; do not promise a toggle while offline. | One deliberate tap for ordinary lighting on both wall and mobile; thermals, security actions and schedules retain their own interaction model. Do not assume unnamed buttons lack a rendered label until inspected. |
| Competing legacy/new room dashboards | Pick the canonical view by tasks, audience, device bookmarks and navigation links. Stage a hidden copy. Move the most-used controls, then hide the old sidebar entry only after consumer review. | Stable explicit view paths; keep old access during migration. A hidden view is not access control. Do not copy a giant dashboard into every room. |
| Security, cameras and garage | Pin normal security status, list specific open/unlocked/unverified conditions, and put maintenance behind a details link. Pilot the native camera player and a deliberate cover interaction. Give the shared camera view a named path before reordering. | A resident can tell "door open", "lock unknown" and "alarm armed" apart without navigating. Opening a camera view is not opening a door. No unsafe one-touch garage or alarm action. |
| Large room/diagnostics view | Try **one** native Entities automatic section limited to known entity types and a verified area/label. Compare rendered members with the old list; use a Device section only when its endpoints belong together. | Stable manual primary controls; no administrative switches or broken/duplicate cards in the household pilot. Retain custom filtering where the native section cannot express it. |
| Power, thermal and charger views | Keep the decision-making graphs: current draw relative to a representative historical distribution and residual unattributed load. Put freshness or reason for missing data next to the graph; use native Energy for measured flows it actually models. Repair a missing charger statistic only with matching units, meter semantics and coverage. | Compare like units and aligned intervals (instantaneous kW is not accumulated kWh). Do not add residual power twice, infer battery flows, or set thresholds from an outage. Hide a persistently **measured** zero only from the daily view, and keep it discoverable in diagnostics. Leave healthy networking trend views alone. |
| Commute and voice status | Label the direction and units once per route. Share the corrected entity between views. Display "last valid" with its time only if known; assistive speech must not announce stale data as current. | User gets a real ETA or "travel time unavailable", not zero minutes. No new poller or helper merely to paper over an invalid ID. |

Two optional comforts after correctness: an **attention strip** with short reason + drill-down, and one explicit **seasonal-display control** if residents want it. Start with dashboard-only issues: no new push notifications, audio or recurring reminder by default. Only introduce a shared helper when the same fact must be rendered or acted on in several places. Use Activity/History Sources and linked script traces for "why"; an actorless state change is an observation, not attribution. Never put raw traces on a shared screen.

Example layout, with synthetic data. The heading names the task, not the technology; exceptions link to evidence rather than exposing a maintenance action:

```text
Evening     Outdoor display on until sunrise       [Schedule]
Security    Door status unverified                 [Details]
Lighting    Ceiling: on      Table: off             [Room]
Commute     Return trip: unavailable                [History]
```

An "until" time must come from the active HA schedule and local solar/time settings, not a separately hardcoded clock. Omit it if that information is not reliable. Good pilot checks: a resident can identify the unverified door without opening a camera, toggle a single ordinary light without opening a modal, and distinguish a failed commute feed from a zero-minute trip.

## Deployment interaction (UML)

```mermaid
sequenceDiagram
    actor Owner
    participant Operator
    participant HA as Supported HA config API
    participant Evidence as History or state readback
    Operator->>HA: Read config, grants, current revision
    Operator->>Operator: Save scoped preimage privately; preview effects
    Operator->>Owner: Show diff, uncertainties, tests and inverse
    alt Scope approved and revision unchanged
        Operator->>HA: Write one approved change
        Operator->>HA: Read back saved config and validate
        alt Config mismatch or partial write
            Operator->>HA: Restore affected preimages if safe; verify restoration
        else Config matches
            Operator->>Evidence: Observe next normal event and actual postcondition
            Evidence-->>Operator: Verified, contradicted, or not observable yet
            Operator-->>Owner: Report outcome; pending is not verified
        end
    else Missing approval or concurrent edit
        Operator-->>Owner: Rebase proposal or defer; no write
    end
```

Use the currently advertised tool for each operation. For example, ha-mcp config reads and hash-aware setters can preserve a routine's identity; official admin tools can inspect integration state when granted. Neither justifies passing an admin connection to a bedroom microphone. Keep raw config, auth, and scoped backups private. No direct storage edits, global restart, automatic package install, production-wide restore or secrets pasted into the agent. Validate reversibility before the first write, not after the last one.

### Evidence to carry between work orders

| Question | Read first | What not to conclude |
|---|---|---|
| Is the target the right physical load? | Registry and integration reads; compare config entry, device, endpoint and companions; check actual relay wiring where ambiguous. | Same name, network identity, or simultaneous state change does not establish identical purpose. |
| Why did this happen? | `ha_get_history` for the time window, `ha_get_logs` with logbook source for Activity, and `ha_get_automation_traces` for a matching run, context and branch. Observe the device afterward. | A nearby trace does not prove actor identity; a completed action is not proof of compliance. |
| Is the provider or the consumer broken? | `ha_get_integration` for entry and retry status; `ha_get_state` for available output; read exact script/dashboard config for consumers. | A repair marked cleared or an entry marked loaded is not a fresh reading. A name search alone misses registry IDs and templates. |
| Is the change ready to promote? | Read the saved object back; use `ha_get_system_health` with `config_check` where appropriate, then inspect ordinary behavior or render the pilot. | A valid HA config cannot detect every dangling reference, unsafe power path or unreadable mobile control. |

In the operator's private record keep one row per change: **work ID; object role and revision; intended difference; evidence window and gaps; approved scope; inverse; result and observation time**. If the writing client cannot express the required guard or does not expose the readback, use the supported HA editor with a scoped backup, or defer. Never widen household voice privileges just to make a maintenance tool available.

## Verification fixtures

Evaluate these cases on synthetic data or a cloned view before any live write. Complete acceptance with passive evidence or an explicitly approved safe test; do not turn locks, heating, alarm, or an entire household on or off to test a design.

| Input / wrong build to catch | Expected observable result |
|---|---|
| One monitored door unlocked, another unavailable; panel reports armed | Report the unlocked and unverified doors and the panel state separately. Never "all secure." |
| Outdoor night display on; doors lock; bedtime runs; a targeted group or upstream relay would cut a protected light | Display remains powered; no physical path to a protected load appears in the approved target list. Morning ends the seasonal claim. |
| All doors locked vs one unlocked at sunrise | Front display and night-only load turn off in both cases; deck follows the approved independent door rule. |
| Synthetic tree schedule 07:00 inclusive to 21:00 exclusive; restart at noon; reconnect at 21:01 | Correct on mode at noon and off after the window, subject to an explicit manual hold. A finished call with no device state change fails verification. |
| Labelled multi-outlet parent contains a non-lighting endpoint; group includes an unassigned light | No parent-wide shutdown. Unassigned lights are reviewed, not dropped by accident. Ineligible relays, fans and protected HVAC never enter the lighting action. |
| Two integrations share a network identity; one returns no in-window history | Keep both records pending role verification. A control entity working does not make a tracker a duplicate, or vice versa. |
| Component search omitted a YAML script; a dashboard template generates its target at runtime | Mark an unresolved consumer, not "unreferenced." Do not delete or mass-replace IDs. |
| Public route works; only one saved direction recovers; a card still uses its obsolete ID | Keep repair open. Both scheduled sensors and both correct display bindings are required. |
| Power feed goes unavailable, then returns a fresh actual zero | No fabricated energy saving or threshold change; distinguish missing, stale and measured zero in both views. |
| Changed camera view path, unavailable security sensor, non-admin viewer, narrow phone | Links still land on the right view; unavailable is explicit, permissions hold, intended ordinary controls remain easy to tap. Verify on a real client if screenshots are disabled. |
| An exposed routine is useful but camera settings and administrative tools are not | Preserve the intended routine; disable only unwanted discovery/grants. No physical security command used to test access. |
| Duplicate bedtime input arrives during single-mode run; offline speaker is an optional step | Do not infer a second device failure from the rejected overlap. Inspect the first run and device outcomes; contain optional failures without weakening security checks. |

## Release grounding and non-goals

- [July: native area-oriented automation authoring](https://www.home-assistant.io/blog/2026/07/01/release-20267/) and [October: trigger selection and card visibility](https://www.home-assistant.io/blog/2026/10/07/release-202610/): prefer supported native triggers and conditions when editing for a reason. Do not churn working YAML to match editor styling.
- [August: per-integration device records](https://www.home-assistant.io/blog/2026/08/05/release-20268/) and [November: naming and child devices](https://www.home-assistant.io/blog/2026/11/03/naming-things-in-home-assistant/): use display names/areas for distinct endpoints where supported; do not change stable IDs merely to match a name.
- [September: History, Activity and the Security dashboard](https://www.home-assistant.io/blog/2026/09/02/release-20269/) and [November: exclusions, dashboard sections and traces](https://www.home-assistant.io/blog/2026/11/04/release-202611/): use these for operator evidence and curated pilots, not indiscriminate exposure or deletion.
- [December: cover dialog, camera player, Energy, buttons and AI tools](https://www.home-assistant.io/blog/2026/12/02/release-202612/) and [official MCP permissions](https://www.home-assistant.io/integrations/mcp_server/): check actual hardware support, data sources and grants. Gesture changes, voice experiments and administrator access are **not** prerequisites for this rollout.

No dashboard flag day, custom orchestration service, broad registry purge, schema migration, new external route service, or new runtime dependency. The success measure is fewer wrong actions and clearer answers for residents, not fewer entities or more cards.
