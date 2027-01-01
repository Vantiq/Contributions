"""Draws the request/task flow of the A2UI order desk as a sequence diagram.

Run from this directory with the aimanager python venv (it has matplotlib):

    ../../../../../../../.gradle/python/bin/python flow_diagram.py

Writes a2ui-orderdesk-flow.pdf and a2ui-orderdesk-flow.png next to this script.
"""
import matplotlib

matplotlib.use("Agg")
import textwrap

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

W, H = 17.0, 17.5
LANES = [
    ("Browser\na2base renderer\n(@a2ui/angular)", 1.6),
    ("A2A REST binding\n/a2a/<agent>/message:stream\n(A2ARestService)", 5.0),
    ("Agent task\nOrderDeskAgent\n(AgentServiceBase)", 8.6),
    ("Skill\nOrderDeskAgent.runApprovalDesk\n(VAIL)", 12.2),
    ("Order type\ncom.vantiq.a2ui.Order", 15.5),
]
X = {i: x for i, (_, x) in enumerate(LANES)}
BROWSER, REST, AGENT, SKILL, DB = range(5)

INK = "#1f2933"
MUTED = "#616e7c"
REQ = "#1d4ed8"      # requests and calls
EVT = "#047857"      # events and replies back toward the browser
A2UI = "#b45309"     # a2ui payload notes
STATE = "#7c3aed"    # task state
BAND = "#f1f5f9"

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(H, 0)
ax.axis("off")

ax.text(0.5, 0.45, "A2UI order approval desk: requests, tasks and surfaces", fontsize=15, weight="bold", color=INK, va="center")
ax.text(0.5, 0.8, "One A2A task stays open across every turn; each turn is one message:stream request whose SSE stream ends when the agent is waiting again.",
        fontsize=9, color=MUTED, va="center")

# Lifelines
TOP = 1.25
for i, (label, x) in enumerate(LANES):
    ax.add_patch(FancyBboxPatch((x - 1.35, TOP), 2.7, 0.72, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc="white", ec=INK, lw=1.0))
    ax.text(x, TOP + 0.36, label, ha="center", va="center", fontsize=8.2, color=INK)

y = TOP + 1.05
STEP = 0.36
rows = []


def band(title):
    global y
    y += 0.1
    ax.add_patch(FancyBboxPatch((0.4, y - 0.14), W - 0.8, 0.3, boxstyle="square,pad=0", fc=BAND, ec="none", zorder=0))
    ax.text(0.55, y + 0.01, title, fontsize=9, weight="bold", color=INK, va="center")
    y += 0.42


def arrow(src, dst, text, color=REQ, dashed=False, note=None):
    """A horizontal message from lane src to lane dst at the current row."""
    global y
    x0, x1 = X[src], X[dst]
    ax.annotate("", xy=(x1, y), xytext=(x0, y),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, linestyle="--" if dashed else "-",
                                shrinkA=0, shrinkB=0, mutation_scale=11))
    # Labels hang from the arrow's left end so short arrows can carry long text
    left = min(x0, x1) + 0.15
    lines = textwrap.wrap(text, 110)
    ax.text(left, y - 0.07, "\n".join(lines), ha="left", va="bottom", fontsize=7.6, color=color, linespacing=1.15)
    if len(lines) > 1:
        y += 0.14 * (len(lines) - 1)
    if note:
        ax.text(left, y + 0.07, note, ha="left", va="top", fontsize=7.0, color=A2UI, style="italic")
        y += 0.16
    y += STEP


def selfcall(lane, text, color=REQ):
    global y
    x = X[lane]
    ax.plot([x, x + 0.55, x + 0.55, x + 0.08], [y, y, y + 0.16, y + 0.16], color=color, lw=1.1)
    ax.annotate("", xy=(x + 0.02, y + 0.16), xytext=(x + 0.12, y + 0.16),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.1, mutation_scale=11))
    ax.text(x + 0.65, y + 0.08, text, ha="left", va="center", fontsize=7.6, color=color)
    y += STEP + 0.08


def state(lane, text):
    global y
    x = X[lane]
    ax.add_patch(FancyBboxPatch((x - 0.95, y - 0.11), 1.9, 0.24, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc="#f5f3ff", ec=STATE, lw=0.9))
    ax.text(x, y + 0.01, text, ha="center", va="center", fontsize=7.4, color=STATE)
    y += STEP


# Turn 1
band("Turn 1: open the desk")
arrow(BROWSER, REST, "POST message:stream  {message: text \"Open the approval desk\", metadata.agentSkillId, extensions [a2ui], a2uiClientCapabilities}",
      note="headers: Authorization, Accept: text/event-stream, A2A-Extensions / X-A2A-Extensions")
arrow(REST, AGENT, "message/stream (service procedure)")
state(AGENT, "Task T created: submitted")
arrow(AGENT, BROWSER, "SSE  kind=task  (id, contextId; renderer remembers both)", color=EVT, dashed=True)
arrow(AGENT, SKILL, "direct skill dispatch (LLM tool call fills the arguments)")
arrow(SKILL, DB, "SELECT pending orders")
selfcall(SKILL, "buildDesk: createSurface + updateComponents + updateDataModel (/)")
arrow(SKILL, AGENT, "io.vantiq.ai.A2UI.requestAction(messages)  ->  requestUserInput(DataPart)",
      note="A2UIValidator screens the part; metadata.mimeType = application/a2ui+json; data = [messages]")
state(AGENT, "Task T: input-required")
arrow(AGENT, BROWSER, "SSE  kind=status-update  final=true  state=input-required  status.message.parts[DataPart]   (stream ends)", color=EVT, dashed=True)
selfcall(BROWSER, "renderer.processMessages -> surface \"desk\" rendered from the basic catalog", color=EVT)

# Turn 2
band("Turn 2: the user approves an order (repeat for every approve / reject)")
selfcall(BROWSER, "click Approve -> action {name, surfaceId, sourceComponentId, context {orderId, shippingMethod}} (paths resolved)", color=EVT)
arrow(BROWSER, REST, "POST message:stream  {message: taskId, contextId, parts [DataPart [{version, action}]], extensions [a2ui]}")
arrow(REST, AGENT, "message/stream continues task T (data-first part allowed: T is awaiting input)")
arrow(AGENT, BROWSER, "SSE  kind=task  (status.message cleared: the old surface is history now)", color=EVT, dashed=True)
selfcall(AGENT, "processUserInput -> unwrapReply -> action object returned to the blocked requestAction")
state(AGENT, "Task T: working")
arrow(SKILL, DB, "UPDATE Order (status, shippingMethod, decidedBy)")
arrow(SKILL, AGENT, "requestAction([updateDataModel \"/\" -> message, remaining orders])")
state(AGENT, "Task T: input-required")
arrow(AGENT, BROWSER, "SSE  kind=status-update  final=true  state=input-required  [DataPart updateDataModel]   (stream ends)", color=EVT, dashed=True)
selfcall(BROWSER, "renderer re-renders the list from the new data model", color=EVT)

# Turn 3
band("Turn 3: the user finishes")
arrow(BROWSER, REST, "POST message:stream  {taskId, contextId, parts [DataPart [{version, action: done}]]}")
arrow(REST, AGENT, "message/stream continues task T")
selfcall(AGENT, "action \"done\" returned to the skill; loop ends")
arrow(SKILL, AGENT, "io.vantiq.ai.A2UI.sendMessages([deleteSurface])  ->  sendTaskArtifactUpdate")
arrow(AGENT, BROWSER, "SSE  kind=artifact-update  artifact a2ui:desk  [DataPart deleteSurface]", color=EVT, dashed=True)
arrow(SKILL, AGENT, "return {decisions, remaining}  (emitted artifacts replace the return value)")
state(AGENT, "Task T: completed")
arrow(AGENT, BROWSER, "SSE  kind=status-update  final=true  state=completed   (stream ends; renderer drops taskId)", color=EVT, dashed=True)

for _, x in LANES:
    ax.plot([x, x], [TOP + 0.72, y + 0.05], color="#cbd2d9", lw=1.0, zorder=0)

# Legend
ly = y + 0.35
ax.add_patch(FancyBboxPatch((0.4, ly - 0.2), W - 0.8, 0.75, boxstyle="round,pad=0.02,rounding_size=0.08", fc="white", ec="#cbd2d9", lw=0.8, zorder=0))
ax.plot([0.65, 1.25], [ly, ly], color=REQ, lw=1.1, zorder=3)
ax.text(1.35, ly, "request or call", fontsize=7.6, color=INK, va="center")
ax.plot([3.1, 3.7], [ly, ly], color=EVT, lw=1.1, linestyle="--", zorder=3)
ax.text(3.8, ly, "SSE event or reply toward the browser", fontsize=7.6, color=INK, va="center")
ax.add_patch(FancyBboxPatch((7.3, ly - 0.09), 0.6, 0.18, boxstyle="round,pad=0.01,rounding_size=0.05", fc="#f5f3ff", ec=STATE, lw=0.8, zorder=3))
ax.text(8.0, ly, "A2A task state on the agent", fontsize=7.6, color=INK, va="center")
ax.text(10.6, ly, "italic: A2UI payload details", fontsize=7.6, color=A2UI, style="italic", va="center")
ax.text(0.65, ly + 0.33,
        "Not shown: the skill's turn loop is bounded (100 turns); a non-A2UI client gets the request as plain text and may reply \"done\"; "
        "malformed A2UI parts are replaced by a text part and logged at WARN before they reach the task.",
        fontsize=7.4, color=MUTED, va="center")

# Save just the drawn extent (figure inches are measured from the bottom, data y from the top)
from matplotlib.transforms import Bbox

extent = Bbox([[0.0, H - (ly + 0.65)], [W, H]])
for ext in ("pdf", "png"):
    fig.savefig(f"a2ui-orderdesk-flow.{ext}", dpi=170, bbox_inches=extent)
print("wrote a2ui-orderdesk-flow.pdf and .png")
