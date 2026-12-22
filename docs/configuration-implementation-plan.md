# Home Assistant improvement rollout

**Status: proposed, not deployed.** This is the implementation DAG that follows the [configuration audit](configuration-audit.md). The [design](configuration-improvement-design.md) defines ownership rules, test cases and reasons to leave working behavior alone. Use role names below as placeholders; bind them to verified local objects in the operator's private working copy. Do not put that binding, credentials, addresses, traces or snapshots in this repository.

## What ships first

1. Make security status truthful and reduce unnecessary voice privileges. Do not wait for unrelated integrations to recover.
2. Restore data and repair the routines and cards that consume it. A successful provider test is not a repaired dashboard, and a valid dashboard is not a healthy provider.
3. Simplify overlapping lighting rules and pilot dashboard changes. Preserve the existing human controls, entry points and recovery path.

## Dependency graph

Each box is a work item, not a long-running agent or a new HA component. Arrows mean **requires this evidence**, not merely "usually happens later." Independent ready items may proceed without an inter-batch pause. A scope or approval gate on one branch is not a reason to hold the others.

```mermaid
flowchart TD
    B0["B0 Baseline and recovery"]
    ID["ID Bind physical roles and consumers"]
    VO["VO Narrow voice exposure"]
    WK["WK Verify voice input paths"]
    LK["LK Lock telemetry and security status"]
    CR["CR Isolate credential handling"]
    AU["AU Repair provider authentication"]
    WZ["WZ Repair saved routes"]
    RF["RF Repair controller and media references"]
    DK["DK Restore paired desk-light behavior"]
    PO["PO Resolve lighting ownership"]
    LT["LT Apply scoped lighting changes"]
    UI["UI Pilot navigation and controls"]
    RM["RM Repair room dashboard bindings"]
    CM["CM Restore commute cards"]
    EN["EN Restore energy views"]
    SE["SE Pilot security and garage presentation"]
    CL["CL Validate, promote or defer by scope"]
    PK["PK Validate marketplace guidance"]
    B0 --> ID
    B0 --> VO
    B0 --> WK
    B0 --> CR
    B0 --> AU
    B0 --> WZ
    ID --> LK
    ID --> RF
    ID --> DK
    ID --> PO
    PO --> LT
    ID --> UI
    RF --> RM
    DK --> RM
    UI --> RM
    WZ --> CM
    ID --> CM
    AU --> EN
    ID --> EN
    LK --> SE
    ID --> SE
    VO --> CL
    WK --> CL
    CR --> CL
    LT --> CL
    RM --> CL
    CM --> CL
    EN --> CL
    SE --> CL
```

## Work orders

The predecessor column is authoritative. For a work order with several devices or providers, apply dependencies **per affected slice**: the heating account gates thermal data, not the Energy tab or the unrelated presence account. Each item can ship once its own acceptance checks pass; CL accounts for the whole rollout, not one big release. PK is an independent documentation handoff.

| ID | Requires | Owner and change | Acceptance evidence | Inverse or hold |
|---|---|---|---|---|
| B0 | none | Operator + reviewer: refresh version, grants, config hashes, repairs, available history and affected objects. Capture private scoped preimages. Verify a recent backup covers the proposed work and the owner can access recovery material. | Dated baseline, inaccessible surfaces listed, approved scope, acceptance check and specific recovery path for each proposed write. | No live edit. Never treat an old backup date or a config check as a restore test. |
| ID | B0 | Config reviewer: bind source, device record, endpoint, effective area, physical load, group/relay edges and every known consumer. Inspect referenced registry UUIDs as well as entity strings. | Each proposed replacement has corroborating identity evidence; unassigned, ambiguous, switched-off, composite and unscannable cases flagged. | No edits; unresolved items cannot become automatic substitutions. |
| VO | B0 | Voice admin: snapshot exposure per assistant; remove camera maintenance controls from household voice discovery, not from HA. Decide the policy for automatic exposure of future entities separately. | Compare before/after grants and discovery; intended lights, routines and explicitly approved security scripts remain discoverable. No test unlock, disarm, SSH or privacy-mode toggle. | Restore only reviewed exposure settings; keep automatic-exposure policy unchanged unless separately approved. |
| WK | B0 | Voice operator: map actual microphone to pipeline, wake stage (satellite or server), STT, conversation and TTS. Repair unavailable wake provider only where required. | A harmless query succeeds on the intended input and the local fallback in an agreed daytime test. No routing or voice-model change merely because a spare provider is offline. | Restore prior pipeline assignment/options; defer the acoustic test if occupied or quiet. |
| LK | ID | Device owner + operator: restore lock telemetry; separate security status from the permissive policy a lighting automation may use. Deliver the unknown-status wording even if a hardware visit is pending. | Trusted lock state after a naturally occurring or owner-supervised transition. Inject unavailable/unknown in an offline fixture: neither produces a secure claim. | Revert a bad binding or status presentation; never restore false certainty, actuate the lock as a probe or change alarm policy. |
| CR | B0 | Security owner: review the inline alarm credential privately. Use only a supported protected mechanism; arrange rotation separately if exposure is suspected. | No plaintext copied into tickets, templates, traces in docs or agent output. Owner verifies supported recovery and intended access; no broader voice exposure. | If no safe mechanism is available, record restricted follow-up. Do not migrate credentials by rewriting the bedtime script in bulk. |
| AU | B0 | Account owner reauthenticates the affected heating and presence integrations through their supported UI, one entry at a time. | Repair clears and at least one appropriate existing entity from each repaired feed supplies fresh, plausible data. No duplicate entries. | Keep IDs; if auth fails, use provider account recovery. Revoked credentials are not reversible through an HA snapshot. |
| WZ | B0 | Route operator: compare both saved directions' endpoint types, resolvability, region and options; inspect one redacted automatic retry. Preserve entry IDs. | Each direction reports a plausible numeric duration on two successive **automatic** polls; report evidence even if the numeric value repeats. A public coordinate lookup is a control, not acceptance. | Restore only changed options. No repeat external route probe, disclosure of private endpoints, or entry recreation without separate scope. |
| RF | ID | Config reviewer: restore or classify retrying light controllers; repair verified missing media/light targets in their scripts. Retain tracker and control records with distinct roles. | Exact old/new bindings and traces or passive observations for the affected consumers. A room control cannot actuate another room's similarly named controller. | Restore the one consumer's preimage. Leave power-gated or unresolved candidates in place. |
| DK | ID | Automation owner: identify the missing device action in the paired room-light routine. Replace it with the verified endpoint or omit it only after retirement is confirmed. | Repair clears; both routines load. Ordinary use demonstrates lamp off and shelf at its intended low level, not blanket off. Preserve the on path. | Restore the original routine if there is a regression; report its pre-existing fault. Do not guess the third load. |
| PO | ID | Household owner + reviewer: sign off on season membership, boundaries, door ownership, indoor-tree policy and physical outlet/relay mapping. Compute old/new direct and indirect targets. | An explained set difference per action; no protected loads, fans, garage remote lockout or unknown circuits in the proposed shutdown footprint. | Design only. Hold the affected branch when an indirect path or policy is uncertain. |
| LT | PO | Automation owner: coordinate the approved schedule, door-light behavior and bedtime **lighting** edits. Preserve canonical script ID, callers, mode, and untouched HVAC, security and lock actions. | Hash-checked readback, unchanged nonlighting branches, fixture cases pass. Observe a real dusk/dawn and normal bedtime invocation; keep status "configured, awaiting observation" until then. | Restore the affected objects as a set if partial success would leave competing writers. No whole-house test invocation. |
| UI | ID | Dashboard owner: pilot stable links, ordinary one-tap lighting, optional exceptions and one automatic section using a room with verified loads. | No absent literals in pilot scope; membership diff, mobile and wall-panel walkthrough, external bookmarks checked. Old entry points remain during pilot. | Drop pilot or restore prior links/views. Disabling a duplicate sidebar entry is preferable to deleting its dashboard. |
| RM | RF, DK, UI | Dashboard owner: apply the proven controls to rooms with broken bindings, then review overlapping views. A deferred controller gets an explicit unavailable state, not a guessed replacement. | Each restored widget resolves to its intended load; unrelated controls and bookmarked destinations survive. No control silently disappeared. | Restore previous bindings/navigation; show operator-visible faults for unresolved devices. |
| CM | WZ, ID | Dashboard owner: replace both obsolete commute references in every verified consumer with the **correct direction**. | Both displays agree with current provider values and units; stale/unavailable is identified, never shown as zero. | Restore prior card configs; show a temporary data-unavailable state while the provider branch is open. |
| EN | AU, ID | Energy reviewer: fix thermal-source bindings before chart changes. Compare native Energy and the bespoke Power views; retain the specialized analysis. | Plausible units and recording periods, historical threshold provenance, separate residual/unavailable/observed-zero cases. Manual mobile view check. | Restore only changed cards or statistic bindings. No history purge or recalibration to hide an outage. |
| SE | LK, ID | Dashboard owner: pilot explicit security states, native alerts and camera playback. Preserve approved alarm controls and a deliberate opener gesture. | Normal, insecure and unverifiable fixtures all legible. A contact sensor never offers actuation. View-only camera check under a household identity; no door movement. | Restore the alarm/garage views from scoped preimages. Never broaden camera permissions to fix a tile. |
| CL | VO, WK, CR, RM, LT, CM, EN, SE | Reviewer: account for every slice with its approval, readback, observed behavior and inverse. For unchanged surfaces record a keep decision. | Private disposition ledger: verified, rolled back, waiting for ordinary use, or explicitly deferred with owner and next condition. Unknown or deferred is not a pass. | Revert the failing slice; do not roll back unrelated successful work. |
| PK | none | Marketplace maintainer: review pending guidance/pins independently of the home rollout. Validate catalogs, skills, example scan and both client install paths before publication. | Offline checks pass, reviewed diff has no private material, and client smoke results are recorded; if either install path is unverified, mark the release pending. | Leave unpublished until the release is approved; no live HA test from this checkout. |

## Execution discipline

- **Ready first:** B0 for the home and PK for the offline marketplace. After home preflight, VO, WK, AU, WZ, CR and ID do not depend on each other. A homeowner sign-in, unresolved mapping or an overnight observation should not stall read-only or separately approved work elsewhere.
- **One writer per object:** CR and LT can touch the same script; UI, CM, EN and SE can touch shared dashboards. Serialize writes to the same object. Re-fetch, compare current hash/revision and rebase the scoped diff or stop if the preimage changed. Do not replay a timed-out write without reading it back.
- **Stage before promoting:** capture the original, validate the intended change, perform one bounded write, read it back, verify behavior independently, and record the inverse. For a multi-object change, record commit order and restore in reverse if a safe intermediate state cannot be maintained. HA does not supply a transaction across these objects.
- **Do not wait noisily:** leave a branch pending if the next real event is sunset, a commute poll, a normal lock transition or a manual voice check. Never force it with repeated commands, a global restart or an after-hours announcement.
- **No automatic cleanup:** an offline state, a restored registry record, a missing literal, an old view or one duplicate trigger is a lead. None is authorization to remove an integration, delete data, change script concurrency, or publish.
