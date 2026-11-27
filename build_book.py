# Builds the /book/ pages from manuscript.txt
# Run from the repo folder:  python3 build_book.py
# Then git add, commit and push as normal.

import html
import os
import re

BOOK_TITLE = "The Weight of Wanting"
AUTHOR = "Jide Agboke"
TAGLINE = "A novel. Lagos, the northeast, Accra. 2010 to 2014."
PDF_LINK = ""  # e.g. "/book/the-weight-of-wanting.pdf" once you add one

SCENE_HEADINGS = ("Scene ", "The War", "Tola – The Other Side of Waiting", "The Homecoming")

CSS = """
:root { --paper:#f7f4ee; --ink:#1d1f22; --muted:#5f6368; --rule:#ddd6ca; --accent:#0f6b5c; --accent-soft:#e2efe9; }
@media (prefers-color-scheme: dark) {
  :root { --paper:#16181b; --ink:#ecebe7; --muted:#9a9ea4; --rule:#2c2f34; --accent:#5fc4ad; --accent-soft:#1d2c29; }
}
* { box-sizing: border-box; }
html { font-size: 18px; }
body { margin:0; background:var(--paper); color:var(--ink);
  font-family: Charter, "Bitstream Charter", "Sitka Text", Cambria, Georgia, serif; line-height:1.7; }
.wrap { max-width: 36rem; margin: 0 auto; padding: 3rem 1.5rem 4rem; }
nav { display:flex; gap:1.25rem; font-family:system-ui, sans-serif; font-size:.85rem; margin-bottom:3rem; }
nav a { color:var(--muted); text-decoration:none; }
nav a:hover, nav a[aria-current] { color:var(--ink); }
a { color:var(--accent); text-underline-offset:3px; }
.kicker { font-family:system-ui, sans-serif; font-size:.8rem; font-weight:600; text-transform:uppercase;
  letter-spacing:.12em; color:var(--muted); margin:0 0 .4rem; }
h1 { font-size:2.1rem; line-height:1.15; margin:0 0 2.5rem; }
h2 { font-size:1.2rem; margin:3.5rem 0 .2rem; }
.dateline { font-style:italic; color:var(--muted); margin:0 0 1.5rem; }
.chapter p { margin:0; text-indent:1.5em; }
.chapter h2 + p, .chapter .dateline + p, .chapter .break + p, .chapter .letter + p { text-indent:0; }
.break { text-align:center; color:var(--muted); margin:1.6rem 0; letter-spacing:.6em; }
.letter { margin:1.5rem 0; padding:1.25rem 1.5rem; background:var(--accent-soft); border-radius:4px; font-style:italic; }
.letter p { text-indent:0 !important; margin:0 0 .8rem; }
.letter p:last-child { margin:0; }
.pager { display:flex; justify-content:space-between; gap:1rem; margin-top:4rem; padding-top:1.25rem;
  border-top:1px solid var(--rule); font-family:system-ui, sans-serif; font-size:.9rem; }
.hero { display:flex; gap:2rem; align-items:flex-start; margin-bottom:1rem; }
.cover { flex:0 0 170px; aspect-ratio:2/3; border-radius:3px 6px 6px 3px; background:var(--accent);
  box-shadow: inset 10px 0 0 rgba(0,0,0,.18), 0 8px 24px rgba(0,0,0,.15); color:#fff;
  padding:1.2rem 1rem 1rem 1.6rem; display:flex; flex-direction:column; justify-content:space-between;
  font-weight:700; line-height:1.2; }
.cover small { font-family:system-ui, sans-serif; font-weight:500; font-size:.7rem; opacity:.85; }
.hero h1 { margin-bottom:.4rem; }
.sub { color:var(--muted); font-size:1.05rem; margin:0 0 1.25rem; }
.btn { display:inline-block; padding:.55rem 1rem; border-radius:4px; text-decoration:none; background:var(--accent);
  color:var(--paper); font-family:system-ui, sans-serif; font-size:.9rem; font-weight:600; margin-right:.5rem; }
.btn.ghost { background:transparent; color:var(--accent); box-shadow: inset 0 0 0 1.5px var(--accent); }
.contents h2 { font-family:system-ui, sans-serif; font-size:.8rem; font-weight:600; text-transform:uppercase;
  letter-spacing:.12em; color:var(--muted); margin:3rem 0 1rem; padding-bottom:.4rem; border-bottom:1px solid var(--rule); }
.contents h3 { font-size:1.05rem; margin:1.5rem 0 .3rem; }
.contents ol { list-style:none; padding:0; margin:0; }
.contents li { padding:.15rem 0; }
footer { margin-top:4rem; font-family:system-ui, sans-serif; font-size:.8rem; color:var(--muted); }
@media (max-width:560px) { .hero { flex-direction:column; } .cover { width:150px; flex-basis:auto; } }
"""


def page(title, body, current="book"):
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<title>{html.escape(title)}</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
<nav>
  <a href="/">Home</a>
  <a href="/#projects">Projects</a>
  <a href="/#writing">Writing</a>
  <a href="/book/" aria-current="page">Book</a>
</nav>
{body}
<footer>© 2026 {AUTHOR}</footer>
</div>
</body>
</html>
"""


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def read_acts(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    acts = []
    for line in lines[1:]:  # first line is the book title
        line = line.strip()
        if line.startswith("•••"):
            name = line.strip("• ").strip()
            number, _, title = name.partition(" – ")
            acts.append({"number": number, "title": title, "scenes": []})
        elif line.startswith(SCENE_HEADINGS):
            acts[-1]["scenes"].append({"heading": line, "lines": []})
        elif acts and acts[-1]["scenes"]:
            acts[-1]["scenes"][-1]["lines"].append(line)
    return acts


def scene_parts(heading, lines):
    # "Scene Three – Tola" -> title "Tola"; a date after the title becomes the dateline
    title = heading.split(" – ", 1)[1] if heading.startswith("Scene ") else heading
    dateline = ""
    match = re.match(r"(.+?)\. (.+\d{4}\.?)$", title)
    if match:
        title, dateline = match.group(1), match.group(2).rstrip(".")
    elif lines and re.search(r"\d{4}\.$", lines[0]):
        dateline = lines[0].rstrip(".")
        lines = lines[1:]
    return title.rstrip("."), dateline, lines


def render_scene(title, dateline, lines):
    out = [f'<h2 id="{slug(title)}">{html.escape(title)}</h2>']
    if dateline:
        out.append(f'<p class="dateline">{html.escape(dateline)}</p>')
    in_letter = False
    letter = []
    for line in lines:
        # Ade's letter runs from "Tola." to "Ade." in Act Three
        if line == "Tola." and not in_letter:
            in_letter = True
            if 'class="break"' in out[-1]:
                out.pop()  # the letter box already separates it
        if line == "" and out and 'class="letter"' in out[-1]:
            continue
        if in_letter:
            if line:
                letter.append(f"<p>{html.escape(line)}</p>")
            if line == "Ade.":
                out.append('<div class="letter">' + "".join(letter) + "</div>")
                in_letter = False
            continue
        if line == "":
            out.append('<div class="break" aria-hidden="true">* * *</div>')
        else:
            out.append(f"<p>{html.escape(line)}</p>")
    # a scene break right at the end of a scene isn't needed
    while out and "class=\"break\"" in out[-1]:
        out.pop()
    return "\n".join(out)


def build(acts):
    os.makedirs("book", exist_ok=True)

    for i, act in enumerate(acts, start=1):
        body = [f'<p class="kicker">{html.escape(BOOK_TITLE)} · {html.escape(act["number"])}</p>',
                f'<h1>{html.escape(act["title"])}</h1>', '<div class="chapter">']
        for scene in act["scenes"]:
            title, dateline, lines = scene_parts(scene["heading"], scene["lines"])
            body.append(render_scene(title, dateline, lines))
        body.append("</div>")

        prev_link = f'<a href="/book/act-{i - 1}/">← {acts[i - 2]["number"]}</a>' if i > 1 else '<a href="/book/">← Contents</a>'
        next_link = f'<a href="/book/act-{i + 1}/">{acts[i]["number"]} →</a>' if i < len(acts) else '<a href="/book/">Contents</a>'
        body.append(f'<div class="pager">{prev_link}{next_link}</div>')

        os.makedirs(f"book/act-{i}", exist_ok=True)
        with open(f"book/act-{i}/index.html", "w", encoding="utf-8") as f:
            f.write(page(f'{act["number"]}: {act["title"]} — {BOOK_TITLE}', "\n".join(body)))

    contents = []
    for i, act in enumerate(acts, start=1):
        contents.append(f'<h3><a href="/book/act-{i}/">{act["number"]}: {html.escape(act["title"])}</a></h3><ol>')
        for scene in act["scenes"]:
            title, _, _ = scene_parts(scene["heading"], scene["lines"])
            contents.append(f'<li><a href="/book/act-{i}/#{slug(title)}">{html.escape(title)}</a></li>')
        contents.append("</ol>")

    pdf_button = f'<a class="btn ghost" href="{PDF_LINK}">Download PDF</a>' if PDF_LINK else ""
    landing = f"""
<div class="hero">
  <div class="cover"><span>{BOOK_TITLE}</span><small>{AUTHOR}</small></div>
  <div>
    <h1>{BOOK_TITLE}</h1>
    <p class="sub">{TAGLINE}</p>
    <a class="btn" href="/book/act-1/">Start reading</a>{pdf_button}
  </div>
</div>
<section class="contents">
<h2>Contents</h2>
{"".join(contents)}
</section>
"""
    with open("book/index.html", "w", encoding="utf-8") as f:
        f.write(page(f"{BOOK_TITLE} — {AUTHOR}", landing))

    print(f"Built {len(acts)} acts:", ", ".join(f'{a["number"]} ({len(a["scenes"])} scenes)' for a in acts))


if __name__ == "__main__":
    build(read_acts("manuscript.txt"))
