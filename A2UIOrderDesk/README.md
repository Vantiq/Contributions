# A2UI Order Desk

An agent that drives an interactive order approval desk through [A2UI](https://a2ui.org) surfaces, rendered by
any A2UI client that speaks the A2A HTTP+JSON binding. The surface is fixed and built in VAIL; each turn only
replaces the data model, so the list of orders re-renders.

![Browser, Vantiq server, GenAI Flow service and OpenAI](docs/a2ui-architecture.png)

The request and task flow is in `docs/a2ui-orderdesk-flow.png`; both diagrams have PDF versions and the
matplotlib scripts that draw them.

## What is in it

| Path | What it is |
|---|---|
| `types/.../Order.json` | `com.vantiq.a2ui.Order`: id, customer, lines, total, shipping method, status |
| `services/.../OrderDeskAgent.json` | The agent: A2UI extension with the basic catalog, tools dispatch, skill `runApprovalDesk`, helper `seedOrders` |
| `procedures/.../OrderDeskAgent_*.vail` | The skill and its helpers: build the surface, build the data model, apply decisions |
| `services/.../OrderDeskDriver.json`, `procedures/.../OrderDeskDriver_*.vail` | A VAIL A2A client that opens the desk, approves the first order and finishes, returning a trace |
| `projects/com.vantiq.a2ui.OrderDesk.json` | Project grouping the above |

## Running it

In a namespace with the GenAI Flow service connector registered and the `VANTIQ_A2A_SECRET` secret set to an
OpenAI key (the agent framework's dispatch LLM uses it):

```
vantiq -s <profile> import -d A2UIOrderDesk
vantiq -s <profile> run procedure com.vantiq.a2ui.OrderDeskAgent.seedOrders
vantiq -s <profile> run procedure com.vantiq.a2ui.OrderDeskDriver.run      # walk a session without a browser
```

In a browser, point an A2UI client at `<server>/a2a/com.vantiq.a2ui.OrderDeskAgent` with a token for the
namespace and `metadata.agentSkillId` of `runApprovalDesk`. Approve or reject orders, add more with
**Add 3 orders**, start over with **Reset desk**, and end the task with **Finished**. What a client has to handle
(binding, extension activation, where surfaces arrive, how actions are sent) is in the Vantiq agents
documentation under A2UI.
