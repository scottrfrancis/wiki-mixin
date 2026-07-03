#!/usr/bin/env python3
"""okf-render — render an OKF-S v0.2 bundle to a self-contained static HTML site.

Zero dependencies (no CDN — WAN-independent). Each concept becomes <path>.html with a
frontmatter metadata box incl. a color-coded VISIBILITY badge; .md cross-links → .html.
Ported from home-ops/tools/okf-render.py; adds visibility/domain for the multi-tier federation.

Usage:  python3 okf-render.py [bundle_dir] [out_dir] [site_title]
"""
import os, re, sys, html, glob

CSS = """
:root{--fg:#1c2530;--mut:#5b6b7b;--bg:#fbfcfd;--card:#fff;--line:#e3e9ef;--accent:#1591a8;--warn:#b5294a}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 -apple-system,Segoe UI,Roboto,sans-serif;color:var(--fg);background:var(--bg)}
.wrap{max-width:820px;margin:0 auto;padding:24px 18px 80px}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
h1{font-size:1.7em;margin:.2em 0 .4em}h2{font-size:1.3em;border-bottom:1px solid var(--line);padding-bottom:.2em;margin-top:1.6em}h3{font-size:1.1em}
code{background:#eef3f6;padding:.1em .35em;border-radius:4px;font-size:.9em}
pre{background:#16323f;color:#e8eef2;padding:14px;border-radius:8px;overflow:auto;font-size:.85em}pre code{background:none;padding:0;color:inherit}
table{border-collapse:collapse;width:100%;margin:1em 0;font-size:.93em}th,td{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}th{background:#f0f4f7}
blockquote{margin:1em 0;padding:.4em 1em;border-left:4px solid var(--accent);background:#f0f8fa;color:var(--mut)}
ul,ol{padding-left:1.4em}hr{border:none;border-top:1px solid var(--line);margin:1.6em 0}
.meta{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:0 0 18px;font-size:.85em;color:var(--mut)}
.meta b{color:var(--fg)}.tag{display:inline-block;background:#eef3f6;border-radius:12px;padding:1px 9px;margin:2px 3px 2px 0;font-size:.85em}
.vis{display:inline-block;border-radius:6px;padding:1px 8px;font-weight:600;font-size:.8em;color:#fff}
.vis-public{background:#2e7d46}.vis-family{background:#1591a8}.vis-private{background:#b5822a}.vis-sensitive{background:#b5294a}
.bar{position:sticky;top:0;background:rgba(251,252,253,.95);backdrop-filter:blur(6px);border-bottom:1px solid var(--line);padding:8px 18px;font-size:.9em}
.crumb{color:var(--mut)}.warn{color:var(--warn)}
"""

def parse(path):
    t = open(path, encoding="utf-8").read()
    fm, body = {}, t
    if t.startswith("---"):
        end = t.find("\n---", 3)
        if end != -1:
            for ln in t[3:end].splitlines():
                m = re.match(r"^([a-z_]+):\s*(.*)$", ln.strip())
                if m: fm[m.group(1)] = m.group(2).strip().strip('"')
            body = t[end+4:]
    return fm, body

def md2html(md, depth):
    up = "../"*depth
    def link(m):
        txt, url = m.group(1), m.group(2)
        if url.startswith(("http://","https://","mailto:")): pass
        elif url.startswith("/"): url = up + url[1:].replace(".md",".html")
        else: url = url.replace(".md",".html")
        return f'<a href="{url}">{txt}</a>'
    def inline(s):
        s = html.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<i>\1</i>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, s)
        return s
    out, i, lines = [], 0, md.split("\n")
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith("```"):
            i += 1; buf = []
            while i < len(lines) and not lines[i].strip().startswith("```"): buf.append(lines[i]); i += 1
            out.append("<pre><code>"+html.escape("\n".join(buf))+"</code></pre>"); i += 1; continue
        if re.match(r"^#{1,4}\s", ln):
            n = len(ln) - len(ln.lstrip("#")); out.append(f"<h{n}>{inline(ln.strip('# ').rstrip())}</h{n}>"); i += 1; continue
        if ln.strip().startswith("|") and i+1 < len(lines) and re.match(r"^\s*\|[-:| ]+\|\s*$", lines[i+1]):
            hdr = [c.strip() for c in ln.strip().strip("|").split("|")]; i += 2; rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            th = "".join(f"<th>{inline(c)}</th>" for c in hdr)
            tb = "".join("<tr>"+"".join(f"<td>{inline(c)}</td>" for c in r)+"</tr>" for r in rows)
            out.append(f"<table><tr>{th}</tr>{tb}</table>"); continue
        if ln.strip().startswith(">"):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"): buf.append(lines[i].strip()[1:].strip()); i += 1
            out.append("<blockquote>"+inline(" ".join(buf))+"</blockquote>"); continue
        if re.match(r"^\s*[-*]\s", ln):
            buf = []
            while i < len(lines) and re.match(r"^\s*[-*]\s", lines[i]): buf.append(inline(re.sub(r"^\s*[-*]\s","",lines[i]))); i += 1
            out.append("<ul>"+"".join(f"<li>{b}</li>" for b in buf)+"</ul>"); continue
        if re.match(r"^\s*\d+\.\s", ln):
            buf = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s", lines[i]): buf.append(inline(re.sub(r"^\s*\d+\.\s","",lines[i]))); i += 1
            out.append("<ol>"+"".join(f"<li>{b}</li>" for b in buf)+"</ol>"); continue
        if ln.strip() == "---": out.append("<hr>"); i += 1; continue
        if ln.strip() == "": i += 1; continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#{1,4}\s|\s*[-*]\s|\s*\d+\.\s|>|\||```)", lines[i]):
            buf.append(lines[i]); i += 1
        out.append("<p>"+inline(" ".join(buf))+"</p>")
    return "\n".join(out)

def meta_box(fm):
    if not fm:
        return ""
    badge = ""
    vis = fm.get("visibility")
    if vis:
        cls = f"vis-{vis}" if vis in ("public","family","private","sensitive") else ""
        badge = f'<span class="vis {cls}">{html.escape(vis)}</span> '
    bits = [f"<b>{k}:</b> {html.escape(v)}" for k, v in fm.items()
            if k in ("type","domain","layer","verified","volatility","status","generated_by","resource","runs_on")]
    tags = fm.get("tags", "")
    tagsh = "".join(f'<span class="tag">{html.escape(t.strip(" []"))}</span>' for t in tags.split(",")) if tags else ""
    return '<div class="meta">' + badge + " &nbsp;·&nbsp; ".join(bits) + (f"<br>{tagsh}" if tagsh else "") + "</div>"

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else "home-ops"
    out = sys.argv[2] if len(sys.argv) > 2 else "site"
    site_title = sys.argv[3] if len(sys.argv) > 3 else "📚 OKF Knowledge"
    files = sorted(glob.glob(os.path.join(src, "**/*.md"), recursive=True))
    n = 0
    for f in files:
        rel = os.path.relpath(f, src)
        depth = rel.count(os.sep)
        fm, body = parse(f)
        title = fm.get("title", os.path.basename(rel)[:-3])
        up = "../"*depth
        page = f"""<!doctype html><html><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head><body>
<div class=bar><a href="{up}index.html">{html.escape(site_title)}</a> <span class=crumb>/ {html.escape(rel)}</span></div>
<div class=wrap>{meta_box(fm)}{md2html(body, depth)}</div></body></html>"""
        dest = os.path.join(out, rel[:-3]+".html")
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "w", encoding="utf-8").write(page)
        n += 1
    print(f"okf-render: wrote {n} pages to {out}/  (open {out}/index.html)")

if __name__ == "__main__":
    sys.exit(main())
