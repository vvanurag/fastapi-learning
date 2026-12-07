"""Turn tracks.md into index.html (the front page): the capstone across the top, the five tracks side by side.

Edit tracks.md, then run:  python3 build_tracks.py

In tracks.md:
  ## N. Name        starts a track (the capstone is the one whose name starts with "Capstone")
  a plain line      under "##" is the track's one-line description
  ### Heading       a group inside a track
  - [x] / - [ ]     a topic, ticked or not
  - [x] {Track} ... in the capstone: a chip naming the track it exercises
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


title, intro, tracks = "", [], []
for line in (HERE / "tracks.md").read_text().splitlines():
    if line.startswith("# "):
        title = line[2:]
    elif line.startswith("## "):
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
  .capstone {{ margin-top: 24px; }}
  .capstone .body {{ columns: 3 340px; column-gap: 28px; }}
  .capstone h3 {{ break-after: avoid; }}
  .capstone li {{ break-inside: avoid; }}
  .chip {{ display: inline-block; font-size: 0.72rem; font-weight: 600; color: var(--c); border: 1px solid var(--c); border-radius: 10px; padding: 0 7px; margin-right: 6px; white-space: nowrap; }}
</style>
</head>
<body>
<header>
<h1>{html.escape(title)}</h1>
{"".join(f"<p>{inline(p)}</p>" for p in intro)}
<div class="overall"><div style="width:{pct}%"></div></div>
<p>{total_done} of {total} topics covered across the five tracks ({pct}%) · <a href="list.html">see it as one list</a></p>
</header>
{chr(10).join(capstone_cards)}
<div class="grid">
{chr(10).join(cards)}
</div>
</body>
</html>
"""
(HERE / "index.html").write_text(page)
print(f"index.html written: {total_done}/{total} covered across the five tracks")
