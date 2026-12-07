"""Turn README.md into list.html (the single-list version of the page).

Edit README.md, then run:  python3 build.py
"""
import html
import re
from pathlib import Path

HERE = Path(__file__).parent


def inline(text):
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"(https?://\S+)", r'<a href="\1">\1</a>', text)
    return text


body, open_list, done, total = [], None, 0, 0
for line in (HERE / "README.md").read_text().splitlines():
    task = re.match(r"- \[( |x)\] (.*)", line)
    number = re.match(r"\d+\. (.*)", line)
    kind = "ul" if task else "ol" if number else None
    if open_list and kind != open_list:
        body.append(f"</{open_list}>")
        open_list = None
    if kind and not open_list:
        body.append(f'<{kind} class="{"tasks" if task else "next"}">')
        open_list = kind
    if task:
        ticked = task.group(1) == "x"
        total += 1
        done += ticked
        body.append(f'<li class="{"done" if ticked else "todo"}"><span class="box">{"✓" if ticked else ""}</span><span>{inline(task.group(2))}</span></li>')
    elif number:
        body.append(f"<li>{inline(number.group(1))}</li>")
    elif line.startswith("### "):
        body.append(f"<h3>{inline(line[4:])}</h3>")
    elif line.startswith("## "):
        body.append(f"<h2>{inline(line[3:])}</h2>")
    elif line.startswith("# "):
        title = line[2:]
        body.append(f"<h1>{inline(title)}</h1>")
    elif line.strip() and not line.startswith("Live page:"):
        body.append(f"<p>{inline(line)}</p>")
if open_list:
    body.append(f"</{open_list}>")

pct = round(100 * done / total)
progress = f'<div class="progress"><div class="bar" style="width:{pct}%"></div></div><p class="count">{done} of {total} topics covered ({pct}%)</p>'
body.insert(1, progress + '<p class="count"><a href="./">see it as six tracks</a></p>')

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  body {{ font-family: -apple-system, "Segoe UI", Roboto, sans-serif; max-width: 760px; margin: 40px auto; padding: 0 20px; color: #1f2328; line-height: 1.55; }}
  h1 {{ margin-bottom: 4px; }}
  h2 {{ margin-top: 32px; padding-bottom: 4px; border-bottom: 1px solid #d0d7de; font-size: 1.2rem; }}
  h3 {{ margin: 18px 0 4px; font-size: 1rem; color: #57606a; }}
  code {{ background: #f3f4f6; padding: 1px 5px; border-radius: 4px; font-size: 0.9em; white-space: nowrap; }}
  ul.tasks {{ list-style: none; padding: 0; }}
  ul.tasks li {{ display: flex; gap: 10px; padding: 4px 0; }}
  .box {{ flex: none; width: 18px; height: 18px; border: 1.5px solid #8c959f; border-radius: 4px; font-size: 13px; line-height: 18px; text-align: center; margin-top: 3px; }}
  li.done .box {{ background: #1f883d; border-color: #1f883d; color: white; }}
  li.todo {{ color: #57606a; }}
  .progress {{ height: 10px; background: #eaeef2; border-radius: 5px; overflow: hidden; margin-top: 16px; }}
  .bar {{ height: 100%; background: #1f883d; }}
  .count {{ font-size: 0.9rem; color: #57606a; margin-top: 6px; }}
</style>
</head>
<body>
{chr(10).join(body)}
</body>
</html>
"""
(HERE / "list.html").write_text(page)
print(f"list.html written: {done}/{total} covered")
