"""Draws the deployment picture of the A2UI sample apps: browser, Angular dev server, Vantiq server, GenAI Flow
service, LLM and developer tools.

Run from this directory with the aimanager python venv (it has matplotlib). Writes a2ui-architecture.pdf and
a2ui-architecture.png next to this script.
"""
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

W, H = 16.0, 10.6
INK = "#1f2933"
MUTED = "#616e7c"
BROWSER = "#1d4ed8"
WEB = "#0e7490"
SERVER = "#047857"
PYTHON = "#b45309"
EXTERNAL = "#7c3aed"
TOOLS = "#52606d"

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(H, 0)  # y grows downward, like a page
ax.axis("off")

ax.text(0.5, 0.5, "A2UI sample apps: the parts and how they talk", fontsize=15, weight="bold", color=INK, va="center")
ax.text(0.5, 0.85, "Local development layout. Each box names the code that runs there; arrows are the connections between processes.",
        fontsize=9, color=MUTED, va="center")


# Icons. Each draws inside the square (x, y, s) in data units, y downward, in the given color.

def icon_window(x, y, s, c):
    ax.add_patch(FancyBboxPatch((x, y + 0.08 * s), s, 0.84 * s, boxstyle="round,pad=0,rounding_size=0.1",
                                fc="white", ec=c, lw=1.1, mutation_scale=s))
    ax.add_patch(Rectangle((x, y + 0.08 * s), s, 0.24 * s, fc=c, ec="none"))
    for i in range(2):
        ax.add_patch(Circle((x + (0.16 + 0.2 * i) * s, y + 0.2 * s), 0.05 * s, fc="white", ec="none"))


def icon_rack(x, y, s, c):
    for i in range(3):
        top = y + (0.06 + 0.31 * i) * s
        ax.add_patch(FancyBboxPatch((x, top), s, 0.24 * s, boxstyle="round,pad=0,rounding_size=0.05",
                                    fc="white", ec=c, lw=1.1, mutation_scale=s))
        ax.add_patch(Circle((x + 0.82 * s, top + 0.12 * s), 0.045 * s, fc=c, ec="none"))
        ax.add_patch(Rectangle((x + 0.12 * s, top + 0.09 * s), 0.4 * s, 0.06 * s, fc=c, ec="none"))


def icon_cog(x, y, s, c):
    cx, cy = x + s / 2, y + s / 2
    pts = []
    teeth = 8
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        r = s * (0.48 if (i % 4) in (0, 1) else 0.36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    ax.add_patch(Polygon(pts, closed=True, fc=c, ec="none"))
    ax.add_patch(Circle((cx, cy), 0.14 * s, fc="white", ec="none"))


def icon_cloud(x, y, s, c):
    for (dx, dy, r) in ((0.3, 0.58, 0.22), (0.52, 0.44, 0.3), (0.74, 0.6, 0.2)):
        ax.add_patch(Circle((x + dx * s, y + dy * s), r * s, fc=c, ec="none"))
    ax.add_patch(FancyBboxPatch((x + 0.1 * s, y + 0.58 * s), 0.84 * s, 0.26 * s,
                                boxstyle="round,pad=0,rounding_size=0.1", fc=c, ec="none", mutation_scale=s))


def icon_doc(x, y, s, c):
    fold = 0.22 * s
    left, top, right, bottom = x + 0.12 * s, y + 0.02 * s, x + 0.88 * s, y + 0.98 * s
    ax.add_patch(Polygon([(left, top), (right - fold, top), (right, top + fold), (right, bottom), (left, bottom)],
                         closed=True, fc="white", ec=c, lw=1.1))
    ax.add_patch(Polygon([(right - fold, top), (right - fold, top + fold), (right, top + fold)],
                         closed=True, fc=c, ec=c, lw=0.8))
    for i in range(3):
        ax.add_patch(Rectangle((left + 0.14 * s, top + (0.42 + 0.16 * i) * s), (0.48 - 0.12 * (i == 2)) * s, 0.055 * s,
                               fc=c, ec="none"))


def icon_terminal(x, y, s, c):
    ax.add_patch(FancyBboxPatch((x, y + 0.1 * s), s, 0.8 * s, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=c, ec="none", mutation_scale=s))
    ax.text(x + 0.5 * s, y + 0.52 * s, ">_", fontsize=7.5 * s / 0.26, family="monospace", weight="bold",
            color="white", ha="center", va="center")


def icon_cylinder(x, y, s, c):
    rx, ry = 0.44 * s, 0.13 * s
    cx = x + s / 2
    ax.add_patch(Rectangle((cx - rx, y + 0.2 * s), 2 * rx, 0.6 * s, fc="white", ec="none"))
    ax.plot([cx - rx, cx - rx], [y + 0.2 * s, y + 0.8 * s], color=c, lw=1.1)
    ax.plot([cx + rx, cx + rx], [y + 0.2 * s, y + 0.8 * s], color=c, lw=1.1)
    ax.add_patch(Ellipse((cx, y + 0.8 * s), 2 * rx, 2 * ry, fc="white", ec=c, lw=1.1))
    ax.add_patch(Rectangle((cx - rx - 0.02 * s, y + 0.5 * s), 2 * rx + 0.04 * s, 0.3 * s, fc="white", ec="none"))
    ax.plot([cx - rx, cx - rx], [y + 0.2 * s, y + 0.8 * s], color=c, lw=1.1)
    ax.plot([cx + rx, cx + rx], [y + 0.2 * s, y + 0.8 * s], color=c, lw=1.1)
    ax.add_patch(Ellipse((cx, y + 0.8 * s), 2 * rx, 2 * ry, fc="none", ec=c, lw=1.1))
    ax.add_patch(Ellipse((cx, y + 0.2 * s), 2 * rx, 2 * ry, fc=c, ec=c, lw=1.1))


def icon_key(x, y, s, c):
    ax.add_patch(Circle((x + 0.28 * s, y + 0.5 * s), 0.24 * s, fc=c, ec="none"))
    ax.add_patch(Circle((x + 0.28 * s, y + 0.5 * s), 0.09 * s, fc="white", ec="none"))
    ax.add_patch(Rectangle((x + 0.48 * s, y + 0.44 * s), 0.5 * s, 0.12 * s, fc=c, ec="none"))
    ax.add_patch(Rectangle((x + 0.8 * s, y + 0.56 * s), 0.08 * s, 0.14 * s, fc=c, ec="none"))
    ax.add_patch(Rectangle((x + 0.64 * s, y + 0.56 * s), 0.08 * s, 0.1 * s, fc=c, ec="none"))


def icon_link(x, y, s, c):
    # two opposing arrows: a connection that carries traffic both ways
    ax.add_patch(FancyArrowPatch((x + 0.05 * s, y + 0.36 * s), (x + 0.95 * s, y + 0.36 * s), arrowstyle="-|>",
                                 mutation_scale=7 * s / 0.26, lw=1.3, color=c))
    ax.add_patch(FancyArrowPatch((x + 0.95 * s, y + 0.66 * s), (x + 0.05 * s, y + 0.66 * s), arrowstyle="-|>",
                                 mutation_scale=7 * s / 0.26, lw=1.3, color=c))


def icon_spark(x, y, s, c):
    cx, cy = x + s / 2, y + s / 2
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        r = s * (0.48 if i % 2 == 0 else 0.14)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    ax.add_patch(Polygon(pts, closed=True, fc=c, ec="none"))
    ax.add_patch(Circle((x + 0.84 * s, y + 0.2 * s), 0.07 * s, fc=c, ec="none"))


ICONS = {"window": icon_window, "rack": icon_rack, "cog": icon_cog, "cloud": icon_cloud, "doc": icon_doc,
         "terminal": icon_terminal, "cylinder": icon_cylinder, "key": icon_key, "link": icon_link,
         "spark": icon_spark}


def zone(x, y, w, h, title, color, icon):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="white", ec=color, lw=1.4, ls="--"))
    ICONS[icon](x + 0.2, y + 0.12, 0.32, color)
    ax.text(x + 0.62, y + 0.28, title, fontsize=10, weight="bold", color=color, va="center")


def box(x, y, w, h, title, lines, color, icon):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc="#f8fafc", ec=color, lw=1.1))
    ICONS[icon](x + 0.14, y + 0.13, 0.26, color)
    ax.text(x + 0.5, y + 0.26, title, fontsize=8.8, weight="bold", color=INK, va="center")
    ty = y + 0.52
    for line in lines:
        ax.text(x + 0.15, ty, line, fontsize=7.6, color=MUTED, va="center")
        ty += 0.24
    return (x, y, w, h)


def arrow(p0, p1, text, color, rad=0.0, dashed=False, above=True):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=12, lw=1.2, color=color,
                                 connectionstyle=f"arc3,rad={rad}", linestyle="--" if dashed else "-",
                                 shrinkA=2, shrinkB=2))
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    if p0[0] == p1[0]:
        # vertical arrow: label beside the line, not on it
        ax.text(mx + 0.08, my, text, fontsize=7.4, color=color, ha="left", va="center")
    else:
        ax.text(mx, my + (-0.14 if above else 0.14), text, fontsize=7.4, color=color, ha="center",
                va="bottom" if above else "top")


# Zones
zone(0.4, 1.3, 4.3, 5.1, "Browser", BROWSER, "window")
zone(0.4, 6.7, 4.3, 1.45, "Angular dev server  (npm start, localhost:4200)", WEB, "doc")
zone(0.4, 8.45, 4.3, 1.85, "Developer tools", TOOLS, "terminal")
zone(5.4, 1.3, 6.2, 9.0, "Vantiq server  (localhost:8080, namespace a2ui_apps)", SERVER, "rack")
zone(12.3, 1.3, 3.3, 3.2, "GenAI Flow service  (python, uvicorn :8008)", PYTHON, "cog")
zone(12.3, 5.2, 3.3, 1.5, "OpenAI", EXTERNAL, "cloud")

# Browser (connection on top so it lines up with the REST binding it talks to)
box(0.65, 1.8, 3.8, 1.3, "AgentConnection + a2a-transport",
    ["fetch to message:stream, parses SSE, extracts A2UI parts,",
     "sends actions on the open task"], BROWSER, "link")
box(0.65, 3.4, 3.8, 1.3, "A2UI renderer  (@a2ui/angular v0.9)",
    ["basic catalog components, JSON Pointer data binding,",
     "dispatches actions when the user clicks"], BROWSER, "window")
box(0.65, 5.0, 3.8, 1.2, "a2base page  (Angular 22)",
    ["app.ts / app.html: one <a2ui-v09-surface> per open surface,",
     "status line, Start again, the two diagrams"], BROWSER, "doc")

# Angular dev server: static files only, no proxying
box(0.65, 7.15, 3.8, 0.85, "ng serve  (Angular CLI)",
    ["serves index.html, the compiled JS bundles and these diagrams;",
     "holds no app state and proxies nothing"], WEB, "doc")

# Developer tools
box(0.65, 8.9, 3.8, 1.25, "Vantiq CLI / A2UISampleAppsTest",
    ["import -d aimanager/src/test/resources/a2ui/<app>",
     "run procedure ...Driver.run (VAIL A2A client, no browser)"], TOOLS, "terminal")

# Server
box(5.65, 1.8, 2.8, 1.3, "A2A REST binding",
    ["A2ARestService: /a2a/<agent>/message:stream,",
     "message:send, tasks; CORS allows A2A-Extensions"], SERVER, "link")
box(8.7, 1.8, 2.7, 1.3, "io.vantiq.ai.A2UI built-ins",
    ["createSurface, updateComponents, updateDataModel,",
     "requestAction, sendMessages, validate"], SERVER, "cog")
box(5.65, 3.4, 5.75, 1.5, "Agent framework  (AgentServiceBase)",
    ["one Task per conversation; skill dispatch via LLM tool call; requestUserInput blocks the skill",
     "until the client replies; every part is screened by A2UIValidator before it reaches a client;",
     "input-required status message carries the surface, artifact-update carries deleteSurface"], SERVER, "cog")
box(5.65, 5.2, 2.8, 1.6, "OrderDeskAgent  (VAIL)",
    ["fixed surface built in VAIL,", "data model replaced per turn,", "actions: approve/reject/more/reset/done"],
    SERVER, "doc")
box(8.7, 5.2, 2.7, 1.6, "IncidentAgent  (VAIL)",
    ["gathers context, LLM composes the", "surface, validate + contract check,", "retry, fallback; hub: next/simulate/close"],
    SERVER, "spark")
box(5.65, 7.1, 5.75, 1.0, "Types in MongoDB  (ars_master_ci)",
    ["Order; Incident, Asset, Reading, MaintenanceRecord, Crew; decisions stored on the records"], SERVER, "cylinder")
box(5.65, 8.3, 5.75, 0.6, "Secret VANTIQ_A2A_SECRET; LLMs io.vantiq.a2a.agentDispatch and com.vantiq.a2ui.composer",
    [], SERVER, "key")

# Python and OpenAI
box(12.55, 1.8, 2.8, 1.2, "Service connector GenAIFlowService",
    ["external connector registered in the", "namespace; server opens a websocket to it"], PYTHON, "link")
box(12.55, 3.2, 2.8, 1.1, "genaiflow_service.py  (LangChain)",
    ["runs dispatch flows (tool calls) and", "submitPrompt for the composer"], PYTHON, "cog")
box(12.55, 5.7, 2.8, 0.85, "openai/gpt-5.4-mini", ["dispatch LLM and surface composer"], EXTERNAL, "spark")

# Arrows
arrow((4.45, 2.15), (5.65, 2.15), "POST message:stream", BROWSER)
arrow((5.65, 2.75), (4.45, 2.75), "SSE events", BROWSER, dashed=True, above=False)
ax.text(5.05, 3.3, "direct,\ncross-origin", fontsize=6.8, color=BROWSER, ha="center", va="center", style="italic")
arrow((2.55, 3.1), (2.55, 3.4), "", BROWSER)
arrow((2.55, 3.4), (2.55, 3.1), "", BROWSER)
ax.text(2.75, 3.25, "A2UI messages down, actions up", fontsize=7.2, color=BROWSER, va="center")
arrow((2.55, 4.7), (2.55, 5.0), "", BROWSER)
arrow((1.6, 6.7), (1.6, 6.4), "", WEB)
ax.text(1.75, 6.55, "GET /  (index.html, JS bundles, PNGs) once, on page load", fontsize=7.2, color=WEB, va="center")
arrow((7.05, 3.1), (7.05, 3.4), "message/stream", SERVER)
arrow((10.05, 3.1), (10.05, 3.4), "", SERVER)
arrow((7.05, 4.9), (7.05, 5.2), "skills", SERVER)
arrow((10.05, 4.9), (10.05, 5.2), "skills", SERVER)
arrow((8.5, 6.8), (8.5, 7.1), "SELECT / INSERT / UPDATE", SERVER)
arrow((11.4, 3.75), (12.55, 3.75), "LLM calls\n(ws)", PYTHON)
arrow((13.95, 4.3), (13.95, 5.7), "HTTPS", EXTERNAL)
arrow((4.45, 9.5), (5.65, 9.5), "REST", TOOLS)

for ext in ("pdf", "png"):
    fig.savefig(f"a2ui-architecture.{ext}", dpi=170, bbox_inches="tight", pad_inches=0.25)
print("wrote a2ui-architecture.pdf and .png")
