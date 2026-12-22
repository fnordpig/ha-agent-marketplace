# Review and publish Home Assistant dashboards

Work in the user's authorized Home Assistant client. Keep the marketplace offline:
do not put household data, access details, exports, or screenshots in this repository.
Use the installed server's skill guide and matching references before reading or
writing. Check the live tool schemas, frontend resources, and Core version first.

## Flow

```mermaid
flowchart TD
  start((Start)) --> inventory[Inventory dashboards, routes, devices and capabilities]
  inventory --> brief[Define the job, viewer, posture and first three decisions]
  brief --> evidence[Compare the old view with available controls and recent history]
  evidence --> scope{Owner and scope clear?}
  scope -->|No| pause[Preserve the view and record the question]
  scope -->|Yes| design[Compose sections, drill-downs, actions and artwork]
  design --> test[Check references, edge states and action contracts]
  test --> publish{Approved to publish?}
  publish -->|No| proposal[Provide a proposed diff without a write]
  publish -->|Yes| snapshot[Keep a private rollback copy and check the latest hash]
  snapshot --> match{Same revision?}
  match -->|No| evidence
  match -->|Yes| write[Patch only the intended paths]
  write --> verify[Read back and render production in two sizes and themes]
  verify --> ok{Functional, legible, reversible?}
  ok -->|No| repair[Fix the narrow defect or restore the object]
  repair --> test
  pause --> next
  proposal --> next
  ok -->|Yes| next{Another dashboard?}
  next -->|Yes| brief
  next -->|No| audit[Check cross-links, duplication and uncovered jobs]
  audit --> done((Handoff))
```

## Start with the job

1. Record the audience, typical device, lighting, and consequence of a wrong tap.
   Finish the sentence: "From here I need to know ..., decide ..., and do ...".
   A bedroom is for settling in and waking up; a security view is for verifying
   openings and panel state; a utility view is for finding an exception and its cause.
2. List dashboards and read each stored definition using `ha_config_get_dashboard`.
   Index the root URL, tab order, explicit paths, numeric links, subviews, back paths,
   visibility, user restrictions, pop-up hashes, and inbound links. Preserve them.
   Do not take control of a generated dashboard or treat a failed read as an empty one.
3. Join areas, devices, registry siblings, labels, groups, scripts, scenes and current
   states. Follow aliases, service targets, template references and nested cards.
   Match by device and capability, not the spelling of an old entity ID. Check units,
   color modes, feature flags, select options and button availability. A button with
   no last press can be available even when its state reads `unknown`.
4. Use history and activity to distinguish a switched-off power circuit from a stale
   bulb, a contact from an actuator, and a current value from an old sample. Check at
   least one representative cycle if available. Treat gaps as unknown, never as zero,
   locked, safe, or proof that a device is dead. Verify thresholds against the device
   scale, source guidance or measured history; distinguish estimates from measurements.
5. Keep a private coverage table: job, real source, current surface, action, unavailable
   behavior, intended destination. Give each important job a primary home. Keep shortcuts
   for frequent cross-room work. Record unsupported jobs instead of inventing controls.

Use one line per decision, not one per entity. Example working sheet:

| Decision | Authoritative signal | Action | Exception | Surface |
| --- | --- | --- | --- | --- |
| Is the fixture powered? | Wall relay, then group when relay is unavailable | Existing power-aware script | Relay off overrides stale bulb state | Room |
| Did a cycle finish? | Operation state plus completion time | Open cycle details | A retained session total is not a running cycle | Appliance |
| Is an entrance secure? | Physical contact, bolt, panel, each independent | Open native dialog | Unknown contact is not a closed door | Security |
| What is drawing power? | Named circuits, comparable units and sample windows | Open ranked loads | Keep residual separate from devices | Utilities |

Start with `ha_list_floors_areas`, `ha_get_device` and `ha_get_state`. Use
`ha_get_history` for recent events and its statistics mode for trends.
Check `ha_list_services` and follow scripts with `ha_config_get_script`.
Inspect nested field groups, selector values, direct targets and indirect script
targets. A script that exists can still operate a retired device. Prefer a known
working path; report a broken script separately. Do not silently repair it.

Compare an integration's last report to its normal reporting cadence. A steady
temperature, a door that rarely opens and a power meter that normally reports
every few minutes need different freshness rules. If all feeds stall, show the
last report time, suppress live claims and retain a route to historical readings.
Do not use a sporadic contact as a heartbeat. Do not treat a percentage as a
replacement for a device's own fault signal. Surface conflicting readings together.

## Compose the interaction

- Use a sections grid. Put primary actions and exceptions in the first phone viewport.
  Group peers into stable rows; match heights when a control changes with state.
  Label icons. Make the icon and body agree. Check the actual touch target, not just
  the card width. Put maintenance, long histories, maps, and fine settings on linked
  details views. Make the return route unambiguous.
- Prefer native tiles, shortcuts, selectors, thermostat features and state-aware
  picture entities. Reuse supported resources only where native controls cannot do
  the job. Keep an existing guarded routine behind one familiar entry point.
  Do not hard-code a second list of appliance programs or rebuild an open selector
  on every unrelated state update.
- Show a single control per fixture. Preserve the power path when smart bulbs are
  unreachable. Only offer brightness, color and temperature for supported modes.
  Use an existing power-aware script if present; new script or automation behavior
  is a separate change. An effect must have an obvious stop path while running.
- Show readiness, active progress and local finish time, completed, blocked and
  offline states distinctly. Separate state from command. Verify running controls
  against what the integration actually enables. Never equate a closed contact with
  a locked door, a remote lockout with an entry lock, or a panel state with safety.
- Keep lock, alarm, door, heat, charging and destructive controls behind the native
  dialog, existing safeguards or explicit confirmation. Never embed a PIN. Visibility
  is not authorization. Do not expand camera or location exposure. Do not actuate
  equipment to test a layout.

## Choose images by meaning

- Give a place, routine or named effect a recognizable motif. Use a quiet night
  landscape for sleep, a lit and unlit hearth for a fireplace, or snow and evergreens
  for a holiday effect. Leave numeric readings and ordinary toggles unillustrated.
  Use a coherent medium across the set without repeating one scene everywhere.
- Compose for the crop. Keep the subject away from labels and check portrait and
  wide crops. Generate matching on and off images from the same composition only
  for verified states. Keep a text label and a neutral fallback for unknown state.
  Never make an illustration look like a real camera, alert or safety indicator.
- Use approved or original images. Upload through Home Assistant's image library,
  use a relative served path, and check that the image loads. Use a thumbnail for
  buttons and a cover image with restrained opacity for backgrounds. Inspect both
  themes; adjust opacity for the least readable heading. Do not bake text into art.

## Run an offline preflight

Keep three private inputs **outside the checkout**. Use one JSON file per stored
dashboard in each export directory; put the inventory file beside the directories.
Keep the original config hash for publication, not as a substitute for a backup.

```json
{"url_path":"example-room","config":{"views":[{"path":"lights","cards":[{"type":"tile","entity":"light.example","features":[{"type":"light-brightness"}]}]}]}}
```

```json
{"light.example":{"supported_color_modes":["brightness"]},"switch.example":{}}
```

From the plugin root, with `PRIVATE` pointing to that private directory:

```sh
uv run python scripts/check_dashboards.py "$PRIVATE/candidate" --baseline "$PRIVATE/before" --inventory "$PRIVATE/inventory.json"
uv run python -m unittest discover -s scripts
```

Repeat with fresh readbacks replacing the candidates. Resolve exit 1 (defects)
or 2 (input errors) before proceeding. Review notes even on exit 0. Supply every
known entity ID, including temporarily unavailable devices. Only include the light
capabilities needed for checks; omit tokens, locations and state history.

The [checker](../scripts/check_dashboards.py) reads literal entity fields, scene
keys, light features, scoped pop-up anchors, absolute view routes, tab positions
and view visibility. It cannot infer the intent of a numeric tab, detect reordered
unnamed views, evaluate templates, resolve arbitrary custom-card syntax, verify
service behavior or prove a device works. Check external routes and unlinked
subviews manually. Keep bookmarked subviews unless removal is explicitly approved.

## Exercise the states

Test the saved rules, not a separate idealized copy. Enumerate the following inputs
as fixtures without setting real device states. Assert which controls are visible,
which are actionable and where the user can recover:

| Inputs | Required behavior |
| --- | --- |
| Switch on/off/unknown/unavailable x bulb group in each state | Exactly one primary fixture tile. Preserve a path to power. Never count individual bulbs as additional fixtures. |
| Door open/closed/moving/unknown x motor x obstruction | Never offer conflicting commands. Keep stop available during movement. Suppress new movement if clearance is unknown. |
| Idle/running/paused/completed x connectivity x readiness x remote permission | Offer only supported actions. Keep stop independent of start permission unless the integration explicitly requires it. |
| Date before/at/after both boundaries, across two years | Evaluate in home time. A running effect keeps its stop path even outside the start window. |
| No data, stale samples, brief outage, valid zero, outlier | Distinguish each. Verify units, aggregation, reset behavior, rankings, gauge scale and the title of every graph. |

## Publish and verify

1. Summarize the change and preserve a private, access-restricted copy of the
   original object. Verify the backup is readable. Keep secrets and images out of
   reports. Authorization for a dashboard change does not authorize device actions,
   changing access controls, deleting dashboards, or editing automations.
2. Test normal, inactive, missing, unavailable, partial and conflicting states.
   Check predicates with `ha_eval_template` or fixtures. Check exclusive branches,
   date boundaries in local time, night mode, empty graphs, stale aliases and targets.
   Keep simulated checks distinct from actual device verification.
3. For storage mode, re-read with `force_reload`, compare the config hash, then use
   `ha_config_set_dashboard` with that hash and JSON Patch tests and replacements.
   Never edit internal storage. For YAML use the owner's reviewed source workflow.
   When direct publication is approved, skip preview copies, not checks. Respect
   other edits: rebase on drift, never force a stale object over a newer one.
4. Read back the full object. Compare to the intended result and verify untouched
   sections. Check every link and entity. Render the real route with
   `ha_get_dashboard_screenshot` after controls and charts settle. Test narrow phone
   and desktop at minimum, tablet for panels, and both light and dark. Inspect below
   the fold, clipping, layout gaps, labels, unavailable states, errors and overlays.
   Restrict sensitive views to the minimum necessary; never export private images.
5. If the write times out, read before retrying. If a regression cannot be fixed,
   apply the inverse patch against the current hash only after checking for other
   changes. Re-read and render again. Do not restore an entire instance for one view.
6. Across the set, check consistent names, tap behavior, orphaned paths, redundant
   dashboards and recurring tasks with no obvious home. Recommend a new dashboard
   only for a distinct job backed by real entities. Report routes, verification,
   known gaps and rollback scope; do not imply that a screenshot tests a service.

Keep a private handoff with one row per dashboard: original hash, verified hash,
entry route, change, device sizes checked, outstanding issue and rollback location.
When a new device belongs to an existing decision, extend that screen. When the
same question recurs across rooms, propose a cross-room view. Do not add a new
sidebar destination for a single missing tile.
