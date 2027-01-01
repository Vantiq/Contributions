# A2UI Incident Triage

An agent that composes the operator's decision UI at runtime. A substation anomaly opens an incident; the agent
gathers the asset's readings, maintenance history, similar past incidents and the crews on shift, asks an LLM
to design an [A2UI](https://a2ui.org) surface for exactly that situation, validates it, shows it to the
operator, and records the decision. This is the dynamic-UI use of A2UI; `A2UIOrderDesk` is the fixed-surface
one, and its `docs/` folder has the deployment diagram that applies to both.

## What is in it

| Path | What it is |
|---|---|
| `types/.../Asset`, `Reading`, `MaintenanceRecord`, `Crew`, `Incident` | The plant model; `Incident.decision` holds what the operator chose |
| `llms/com.vantiq.a2ui.composer.json` | The composer LLM (OpenAI via the `VANTIQ_A2A_SECRET` secret) |
| `services/.../IncidentAgent.json` | The agent: A2UI extension, skill `triageIncident(incidentId)`, helpers `seedPlant` and `simulateAnomaly` |
| `procedures/.../IncidentAgent_*.vail` | The triage steps below |
| `services/.../IncidentDriver.json`, `procedures/.../IncidentDriver_*.vail` | A VAIL A2A client that runs a triage without a browser and returns a trace |
| `projects/com.vantiq.a2ui.IncidentTriage.json` | Project grouping the above |

## How a triage runs

1. `gatherContext` collects the incident, asset, readings, maintenance, similar resolved incidents, crews on
   shift and the viable remediation options, recommended one first.
2. `composeSurface` prompts the composer LLM for a JSON array of A2UI messages and checks the answer twice:
   `io.vantiq.ai.A2UI.validate` for structure, then `contractErrors` for what the agent relies on (message
   order, surface id, a `root` component, an initial data model with the recommended option and closest crew,
   approve and escalate buttons whose context binds `/option`, `/crewId` and `/overrideReason`). Errors are fed
   back for one retry; after that `fallbackSurface` supplies a fixed form.
3. `io.vantiq.ai.A2UI.requestAction` shows the surface and blocks until the operator acts.
4. `recordDecision` stores the choice on the incident; `resultSurface` confirms it; `noticeSurface` offers the
   next open incident, a simulated new one, or close.

The model is free in layout and wording; the agent only ever reads three paths and two action names, so the
VAIL that acts on the decision is deterministic.

## Running it

Same prerequisites as `A2UIOrderDesk` (GenAI Flow connector and `VANTIQ_A2A_SECRET` in the namespace):

```
vantiq -s <profile> import -d A2UIIncidentTriage
vantiq -s <profile> run procedure com.vantiq.a2ui.incident.IncidentAgent.seedPlant
vantiq -s <profile> run procedure com.vantiq.a2ui.incident.IncidentDriver.run
```

`simulateAnomaly assetId:B-7 faultType:breaker-trip` opens another incident (fault types: `overtemperature`,
`oil-pressure-low`, `breaker-trip`). In a browser, point an A2UI client at
`<server>/a2a/com.vantiq.a2ui.incident.IncidentAgent` with `metadata.agentSkillId` of `triageIncident` and an
opening text such as `Triage the next open incident`.
