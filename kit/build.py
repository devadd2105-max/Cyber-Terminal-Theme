"""Build a project page and README header in Devadarshan's terminal theme.

Usage:
    python build.py site.json OUT_DIR [--readme README.md]

Writes OUT_DIR/index.html, OUT_DIR/assets/terminal.css, OUT_DIR/assets/banner.svg
and OUT_DIR/.nojekyll. With --readme, puts the shared header at the top of that
README (between marker comments, so running it again replaces it).
Standard library only.
"""
import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORTFOLIO = "https://devadd2105-max.github.io/"
START, END = "<!-- terminal-header:start -->", "<!-- terminal-header:end -->"


def inline(text):
    """Escape text, then allow `code`, **bold** and [label](link)."""
    out = html.escape(text, quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)

    def link(m):
        label, url = m.group(1), m.group(2)
        if not (url.startswith("https://") or not re.match(r"^[a-z]+:", url)):
            return label
        return f'<a href="{html.escape(url)}">{label}</a>'

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, out)


def block(b, repo_url):
    kind = b["type"]
    if kind == "p":
        return f"<p>{inline(b['text'])}</p>"
    if kind == "callout":
        return f'<div class="callout">{inline(b["text"])}</div>'
    if kind == "table":
        num = set(b.get("num", []))
        head = "".join(f"<th scope=\"col\">{inline(h)}</th>" for h in b["head"])
        rows = []
        for r in b["rows"]:
            cells = "".join(
                f'<td class="num">{inline(c)}</td>' if i in num else f"<td>{inline(c)}</td>"
                for i, c in enumerate(r))
            rows.append(f"<tr>{cells}</tr>")
        cap = f"<caption class=\"vh\">{inline(b['caption'])}</caption>" if b.get("caption") else ""
        return f'<div class="tbl"><table>{cap}<thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    if kind == "code":
        lines = []
        for ln in b["lines"]:
            if ln.startswith("$ "):
                lines.append(f'<span class="p">$ </span>{html.escape(ln[2:])}')
            elif ln.startswith("#"):
                lines.append(f'<span class="cm">{html.escape(ln)}</span>')
            else:
                lines.append(html.escape(ln))
        return "<pre><code>" + "\n".join(lines) + "</code></pre>"
    if kind == "log":
        items = "".join(
            f'<li><span class="tag {html.escape(i.get("tag", "info"))}">{html.escape(i["label"])}</span>'
            f"<span>{inline(i['text'])}</span></li>" for i in b["items"])
        return f'<ul class="log">{items}</ul>'
    raise ValueError(f"unknown block type: {kind}")


def page(s):
    repo_url = f"https://github.com/{s['repo']}"
    slug = s["slug"]
    nav = "".join(f'<a href="#{html.escape(sec["id"])}">{html.escape(sec["title"])}</a>'
                  for sec in s["sections"][:5])
    chips = "".join(f"<li>{html.escape(c)}</li>" for c in s.get("chips", []))
    stats = "".join(
        f'<li class="stat"><div class="v">{html.escape(st["value"])}</div>'
        f'<div class="l">{inline(st["label"])}</div>'
        + (f'<div class="n">{inline(st["note"])}</div>' if st.get("note") else "") + "</li>"
        for st in s.get("stats", []))
    sections = []
    for sec in s["sections"]:
        body = "".join(block(b, repo_url) for b in sec["blocks"])
        sections.append(
            f'<section id="{html.escape(sec["id"])}" aria-labelledby="h-{html.escape(sec["id"])}">'
            f'<h2 id="h-{html.escape(sec["id"])}">{html.escape(sec["title"])}</h2>{body}</section>')
    title = f"{s['name']}: {s['tagline']}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(s['summary'])}">
<meta name="author" content="Balamurugan Devadarshan">
<meta name="theme-color" content="#060b1f">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(s['summary'])}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/terminal.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="bar"><div class="wrap">
  <a class="who" href="{PORTFOLIO}"><span class="logo">BD</span><span><b>devadarshan</b>@sec:~/{html.escape(slug)}</span></a>
  <nav class="nav" aria-label="On this page">{nav}</nav>
</div></header>
<main id="main" class="wrap">
  <div class="term">
    <div class="tb" aria-hidden="true"><i></i><i></i><i></i><span>~/{html.escape(slug)} — bash</span></div>
    <div class="body">
      <p class="prompt" aria-hidden="true"><b>$</b> ./{html.escape(slug)} --about<span class="cursor"></span></p>
      <h1>{html.escape(s['name'])}</h1>
      <p class="tagline">{inline(s['tagline'])}</p>
      <p class="summary">{inline(s['summary'])}</p>
      <ul class="chips" aria-label="ATT&amp;CK techniques and tools">{chips}</ul>
      <div class="actions">
        <a class="btn pri" href="{repo_url}">View the code</a>
        <a class="btn sec" href="#{html.escape(s.get('run_section', 'run'))}">Run it</a>
      </div>
    </div>
  </div>
  <ul class="stats" aria-label="Key results">{stats}</ul>
  {''.join(sections)}
</main>
<footer><div class="wrap">
  <span>Built by Balamurugan <b>Devadarshan</b></span>
  <span><a href="{PORTFOLIO}">Portfolio</a> · <a href="{repo_url}">Source on GitHub</a></span>
</div></footer>
</body>
</html>
"""


def banner(s):
    """A 1200x320 terminal-window banner for the README."""
    e = html.escape
    chips, x = [], 64
    for c in s.get("chips", [])[:5]:
        w = 16 + 9 * len(c)
        chips.append(f'<rect x="{x}" y="244" width="{w}" height="28" rx="14" fill="#1236d6" fill-opacity=".28" stroke="#27387a"/>'
                     f'<text x="{x + w / 2}" y="263" text-anchor="middle" class="m" font-size="14" fill="#b3c1ff">{e(c)}</text>')
        x += w + 10
    tag = s.get("banner_tagline", s["tagline"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="1200" height="320" role="img" aria-label="{e(s['name'])}: {e(tag)}">
<style>.m{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace}}.s{{font-family:Manrope,'Segoe UI',Arial,sans-serif}}</style>
<rect width="1200" height="320" rx="18" fill="#060b1f"/>
<rect x="1" y="1" width="1198" height="318" rx="17" fill="none" stroke="#27387a" stroke-width="2"/>
<path d="M1 18a17 17 0 0 1 17-17h1164a17 17 0 0 1 17 17v29H1z" fill="#101a42"/>
<circle cx="30" cy="24" r="6.5" fill="#ff8a8a"/><circle cx="52" cy="24" r="6.5" fill="#fdc500"/><circle cx="74" cy="24" r="6.5" fill="#8aa0ff"/>
<text x="100" y="29" class="m" font-size="14" fill="#8f9dd8">~/{e(s['slug'])} — bash</text>
<text x="64" y="98" class="m" font-size="20" fill="#8aa0ff"><tspan fill="#fdc500">$</tspan> ./{e(s['slug'])} --about</text>
<text x="64" y="168" class="m" font-size="58" font-weight="700" fill="#fdc500">{e(s['name'])}</text>
<text x="64" y="214" class="s" font-size="24" fill="#e8edff">{e(tag)}</text>
{''.join(chips)}
<text x="1136" y="296" text-anchor="end" class="m" font-size="14" fill="#8f9dd8">Balamurugan <tspan fill="#fdc500" font-weight="700">Devadarshan</tspan></text>
</svg>
"""


def readme_header(s):
    page_url = f"https://devadd2105-max.github.io/{s['repo'].split('/')[1]}/"
    run = s.get("run_section", "run")
    return (f"{START}\n"
            f'<p align="center"><img src="assets/banner.svg" alt="{html.escape(s["name"])}: '
            f'{html.escape(s.get("banner_tagline", s["tagline"]))}" width="100%"></p>\n\n'
            f'<p align="center"><a href="{page_url}"><b>Project page</b></a> · '
            f'<a href="{page_url}#{run}">Run it</a> · '
            f'<a href="{PORTFOLIO}">Portfolio</a> · Built by Balamurugan <b>Devadarshan</b></p>\n'
            f"{END}\n")


def put_header(readme_path, s):
    text = Path(readme_path).read_text(encoding="utf-8")
    hdr = readme_header(s)
    if START in text:
        text = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", hdr, text, flags=re.S)
    else:
        # The README's own "# Name" heading stays under the header for search and screen readers.
        text = hdr + "\n" + text
    Path(readme_path).write_text(text, encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("site")
    ap.add_argument("out")
    ap.add_argument("--readme")
    a = ap.parse_args(argv)
    s = json.loads(Path(a.site).read_text(encoding="utf-8"))
    out = Path(a.out)
    (out / "assets").mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page(s), encoding="utf-8")
    shutil.copyfile(HERE / "terminal.css", out / "assets" / "terminal.css")
    (out / "assets" / "banner.svg").write_text(banner(s), encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    if a.readme:
        put_header(a.readme, s)
    print(f"built {out / 'index.html'}")


if __name__ == "__main__":
    sys.exit(main())
