"""Turn tracks.md + capstone.md into index.html (the front page): five tracks side by side, the capstone app below.

Edit tracks.md, then run:  python3 build_tracks.py

In tracks.md:
  ## N. Name        starts a track (the capstone is the one whose name starts with "Capstone")
  a plain line      under "##" is the track's one-line description
  ### Heading       a group inside a track
  - [x] / - [ ]     a topic, ticked or not

capstone.md: "## file | port | Track, Track" starts a component card, then one description line and bullets.
"## Not in the app yet" lists what is missing.
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).parent
COLOURS = {
    "FastAPI": "#0969da",
    "Validation & security": "#cf222e",
    "Microservices": "#8250df",
    "LLM calls": "#1a7f37",
    "MCP": "#9a6700",
    "Capstone": "#bc4c00",
}


def inline(text):
    text = html.escape(text)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", text)


def track_key(name):
    name = re.sub(r"^\d+\.\s*", "", name)
    return "Capstone" if name.startswith("Capstone") else name


title, intro, tracks, goals, goals_title, in_goals = "", [], [], [], "", False
for line in (HERE / "tracks.md").read_text().splitlines():
    if line.startswith("# "):
        title = line[2:]
    elif line.startswith("## Goals:"):
        goals_title, in_goals = line[len("## Goals:"):].strip(), True
    elif in_goals and (g := re.match(r"- (?:\{([^}]+)\} )?(.*)", line)):
        goals.append((g.group(1), g.group(2)))
    elif line.startswith("## "):
        in_goals = False
        tracks.append({"name": line[3:], "key": track_key(line[3:]), "desc": "", "parts": []})
    elif line.startswith("### "):
        tracks[-1]["parts"].append(("group", line[4:]))
    elif m := re.match(r"- \[( |x)\] (?:\{([^}]+)\} )?(.*)", line):
        tracks[-1]["parts"].append(("item", m.group(1) == "x", m.group(2), m.group(3)))
    elif line.strip():
        if tracks:
            tracks[-1]["desc"] = line
        else:
            intro.append(line)


def card(t):
    items = [p for p in t["parts"] if p[0] == "item"]
    done = sum(p[1] for p in items)
    capstone = t["key"] == "Capstone"
    colour = COLOURS.get(t["key"], "#57606a")
    out = [f'<section class="card{" capstone" if capstone else ""}" style="--accent:{colour}">',
           f"<h2>{inline(t['name'])}</h2>", f'<p class="desc">{inline(t["desc"])}</p>']
    if not capstone:
        pct = round(100 * done / len(items))
        out.append(f'<div class="progress"><div class="bar" style="width:{pct}%"></div></div>'
                   f'<p class="count">{done} of {len(items)} covered</p>')
    out.append('<div class="body">')
    in_list = False
    for p in t["parts"]:
        if p[0] == "group":
            if in_list:
                out.append("</ul>")
            out.append(f"<h3>{inline(p[1])}</h3><ul>")
            in_list = True
        else:
            if not in_list:
                out.append("<ul>")
                in_list = True
            _, ticked, tag, text = p
            chip = f'<span class="chip" style="--c:{COLOURS.get(tag, "#57606a")}">{inline(tag)}</span>' if tag else ""
            out.append(f'<li class="{"done" if ticked else "todo"}"><span class="box">{"✓" if ticked else ""}</span>'
                       f"<span>{chip}{inline(text)}</span></li>")
    if in_list:
        out.append("</ul>")
    out.append("</div></section>")
    return "\n".join(out), done, len(items)



# ---------- capstone: diagram + one card per file ----------
GREY = "#57606a"


def box(x, y, w, h, colour, title, lines, dashed=False):
    dash = ' stroke-dasharray="6 4"' if dashed else ""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="white" stroke="{colour}" stroke-width="2"{dash}/>',
           f'<text x="{x + w / 2}" y="{y + 28}" class="t" fill="{colour}">{html.escape(title)}</text>']
    for i, line in enumerate(lines):
        out.append(f'<text x="{x + w / 2}" y="{y + 50 + i * 18}" class="s">{html.escape(line)}</text>')
    return "".join(out)


def arrow(x1, y1, x2, y2, label="", lx=None, ly=None, anchor="middle", dashed=False):
    dash = ' stroke-dasharray="5 4"' if dashed else ""
    out = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#8c959f" stroke-width="1.6" marker-end="url(#ah)"{dash}/>'
    if label:
        lx = (x1 + x2) / 2 if lx is None else lx
        ly = (y1 + y2) / 2 - 8 if ly is None else ly
        out += f'<text x="{lx}" y="{ly}" class="l" text-anchor="{anchor}">{html.escape(label)}</text>'
    return out


C = COLOURS
diagram = f"""<svg viewBox="0 0 1100 420" class="diagram" role="img" aria-label="How the parts of the banking app connect">
<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#8c959f"/></marker></defs>
{box(10, 20, 170, 100, GREY, "Analyst / web app", ["HTTP + JSON"])}
{box(10, 200, 170, 100, GREY, "AI assistant", ["MCP client", "mcp_client.py"])}
{box(270, 20, 220, 100, C["FastAPI"], "api.py  :8300", ["login, validation, roles,", "rate limits, error shape", "uses security.py"])}
{box(270, 200, 220, 100, C["MCP"], "mcp_server.py  :8303", ["2 tools, bearer token,", "scopes"])}
{box(580, 20, 220, 100, C["Microservices"], "data_service.py  :8301", ["owns the data,", "service key required"])}
{box(580, 200, 220, 100, C["LLM calls"], "insights.py + llm.py", ["facts → prompt → LLM,", "guardrails, repair, review"])}
{box(580, 330, 220, 80, C["LLM calls"], "eval_insights.py", ["prompt v1 vs v2 vs v3"], dashed=True)}
{box(890, 20, 200, 100, GREY, "bank.db (SQLite)", ["read-only", "built by seed_db.py"])}
{box(890, 200, 200, 100, GREY, "LLM", ["Ollama, gemma2:9b", "OpenAI-compatible API"])}
{arrow(180, 70, 270, 70, "Bearer JWT")}
{arrow(180, 250, 270, 250, "Bearer token")}
{arrow(380, 200, 380, 120, "calls as the user", 390, 165, "start")}
{arrow(490, 70, 580, 70, "service key")}
{arrow(800, 70, 890, 70, "SQL")}
{arrow(490, 110, 580, 225, "facts", 548, 160, "start")}
{arrow(800, 250, 890, 250, "POST /chat/…")}
{arrow(690, 330, 690, 300, "tests", 700, 322, "start", dashed=True)}
</svg>"""

components, missing, cap_title, cap_desc, current = [], [], "", "", None
for line in (HERE / "capstone.md").read_text().splitlines():
    if line.startswith("# "):
        cap_title = line[2:]
    elif line.startswith("## Not in the app yet"):
        current = "missing"
    elif line.startswith("## "):
        name, port, tags = [p.strip() for p in line[3:].split("|")]
        current = {"name": name, "port": port, "tags": [t.strip() for t in tags.split(",") if t.strip()], "desc": "", "points": []}
        components.append(current)
    elif line.startswith("- "):
        (missing if current == "missing" else current["points"]).append(line[2:])
    elif line.strip():
        if current is None:
            cap_desc = line
        elif isinstance(current, dict):
            current["desc"] = line


def chip(tag):
    return f'<span class="chip" style="--c:{COLOURS.get(tag, GREY)}">{inline(tag)}</span>'


comp_cards = []
for c in components:
    colour = COLOURS.get(c["tags"][0], GREY) if c["tags"] else GREY
    port = f'<span class="port">{inline(c["port"])}</span>' if c["port"] else ""
    comp_cards.append(
        f'<div class="comp" style="--accent:{colour}"><div class="comp-head"><code class="file">{inline(c["name"])}</code>{port}</div>'
        f'<div class="chips">{"".join(chip(t) for t in c["tags"])}</div>'
        f'<p class="comp-desc">{inline(c["desc"])}</p><ul>{"".join(f"<li>{inline(p)}</li>" for p in c["points"])}</ul></div>')

capstone_html = f"""<section class="capstone-app">
<h2>{inline(cap_title)}</h2>
<p class="desc">{inline(cap_desc)}</p>
{diagram}
<div class="comps">
{chr(10).join(comp_cards)}
</div>
<p class="missing"><strong>Not in the app yet:</strong> {" · ".join(inline(m) for m in missing)}</p>
</section>"""

goal_tiles = "".join(
    f'<li style="--c:{COLOURS.get(tag, GREY)}"><span class="n">{i}</span><span>{inline(text)}</span></li>'
    for i, (tag, text) in enumerate(goals, 1))
goals_html = f'<section class="goals"><h2>{inline(goals_title)}</h2><ol>{goal_tiles}</ol></section>' if goals else ""

cards, capstone_cards, total_done, total = [], [], 0, 0
for t in tracks:
    html_card, d, n = card(t)
    (capstone_cards if t["key"] == "Capstone" else cards).append(html_card)
    if t["key"] != "Capstone":
        total_done += d
        total += n
pct = round(100 * total_done / total)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  body {{ font-family: -apple-system, "Segoe UI", Roboto, sans-serif; margin: 32px auto; padding: 0 24px; color: #1f2328; line-height: 1.5; background: #f6f8fa; }}
  header {{ max-width: 760px; }}
  h1 {{ margin-bottom: 4px; }}
  header p {{ color: #57606a; margin: 4px 0; }}
  header a {{ color: #0969da; }}
  .overall {{ height: 10px; background: #eaeef2; border-radius: 5px; overflow: hidden; margin-top: 16px; }}
  .overall div {{ height: 100%; background: #1f883d; }}
  .grid {{ display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 16px; align-items: start; margin-top: 16px; }}
  @media (max-width: 1100px) {{ .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
  @media (max-width: 640px) {{ .grid {{ grid-template-columns: 1fr; }} }}
  .card {{ break-inside: avoid; background: white; border: 1px solid #d0d7de; border-top: 4px solid var(--accent); border-radius: 8px; padding: 16px 18px; margin-bottom: 0; }}
  .card h2 {{ margin: 0; font-size: 1.15rem; color: var(--accent); }}
  .desc {{ margin: 4px 0 0; font-size: 0.88rem; color: #57606a; }}
  .progress {{ height: 6px; background: #eaeef2; border-radius: 3px; overflow: hidden; margin-top: 12px; }}
  .bar {{ height: 100%; background: var(--accent); }}
  .count {{ font-size: 0.8rem; color: #57606a; margin: 4px 0 0; }}
  h3 {{ margin: 14px 0 2px; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.04em; color: #57606a; }}
  ul {{ list-style: none; padding: 0; margin: 4px 0; }}
  li {{ display: flex; gap: 8px; padding: 3px 0; font-size: 0.9rem; }}
  li.todo {{ color: #57606a; }}
  .box {{ flex: none; width: 15px; height: 15px; border: 1.5px solid #8c959f; border-radius: 3px; font-size: 11px; line-height: 15px; text-align: center; margin-top: 3px; }}
  li.done .box {{ background: #1f883d; border-color: #1f883d; color: white; }}
  code {{ background: #f3f4f6; padding: 0 4px; border-radius: 4px; font-size: 0.88em; overflow-wrap: anywhere; }}
  .capstone-app {{ margin-top: 28px; background: white; border: 1px solid #d0d7de; border-top: 4px solid #bc4c00; border-radius: 8px; padding: 18px 20px; }}
  .capstone-app h2 {{ margin: 0; font-size: 1.2rem; color: #bc4c00; }}
  .diagram {{ width: 100%; max-width: 1100px; display: block; margin: 18px auto 8px; }}
  .diagram .t {{ font: 600 15px -apple-system, "Segoe UI", Roboto, sans-serif; text-anchor: middle; }}
  .diagram .s {{ font: 12.5px -apple-system, "Segoe UI", Roboto, sans-serif; fill: #57606a; text-anchor: middle; }}
  .diagram .l {{ font: 11.5px -apple-system, "Segoe UI", Roboto, sans-serif; fill: #57606a; }}
  .comps {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; margin-top: 16px; }}
  .comp {{ border: 1px solid #d0d7de; border-left: 4px solid var(--accent); border-radius: 6px; padding: 10px 12px; }}
  .comp-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }}
  .file {{ font-size: 0.95rem; font-weight: 600; background: none; padding: 0; color: var(--accent); }}
  .port {{ font-size: 0.75rem; color: #57606a; font-family: ui-monospace, monospace; }}
  .chips {{ margin: 6px 0 2px; display: flex; flex-wrap: wrap; gap: 4px; }}
  .chips .chip {{ margin-right: 0; }}
  .comp-desc {{ margin: 4px 0; font-size: 0.85rem; font-weight: 600; }}
  .comp ul {{ list-style: disc; padding-left: 18px; margin: 0; }}
  .comp li {{ display: list-item; font-size: 0.85rem; padding: 1px 0; color: #1f2328; }}
  .missing {{ margin: 14px 0 0; font-size: 0.85rem; color: #57606a; }}
  .capstone .body {{ columns: 3 340px; column-gap: 28px; }}
  .capstone h3 {{ break-after: avoid; }}
  .capstone li {{ break-inside: avoid; }}
  .chip {{ display: inline-block; font-size: 0.72rem; font-weight: 600; color: var(--c); border: 1px solid var(--c); border-radius: 10px; padding: 0 7px; margin-right: 6px; white-space: nowrap; }}
  .goals {{ margin-top: 24px; }}
  .goals h2 {{ font-size: 1rem; margin: 0 0 10px; }}
  .goals ol {{ list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; }}
  @media (max-width: 1100px) {{ .goals ol {{ grid-template-columns: repeat(3, minmax(0, 1fr)); }} }}
  @media (max-width: 640px) {{ .goals ol {{ grid-template-columns: 1fr; }} }}
  .goals li {{ display: flex; gap: 10px; align-items: flex-start; background: white; border: 1px solid #d0d7de; border-top: 3px solid var(--c); border-radius: 8px; padding: 10px 12px; font-size: 0.9rem; }}
  .goals .n {{ flex: none; width: 22px; height: 22px; border-radius: 50%; background: var(--c); color: white; font-weight: 700; font-size: 0.8rem; line-height: 22px; text-align: center; }}
  .grid {{ margin-top: 24px; }}
</style>
</head>
<body>
<header>
<h1>{html.escape(title)}</h1>
{"".join(f"<p>{inline(p)}</p>" for p in intro)}
<div class="overall"><div style="width:{pct}%"></div></div>
<p>{total_done} of {total} topics covered across the five tracks ({pct}%) · <a href="list.html">see it as one list</a></p>
</header>
{goals_html}
<div class="grid">
{chr(10).join(cards)}
</div>
{capstone_html}
</body>
</html>
"""
(HERE / "index.html").write_text(page)
print(f"index.html written: {total_done}/{total} covered across the five tracks")
