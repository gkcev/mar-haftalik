"""Haftalık MAR & YZ notu: full.md -> docs/ statik site (GitHub Pages /docs)."""
import html
import pathlib
import re
import sys

import markdown

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "full.md")
OUT = ROOT / "docs"

TR = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def slug(text: str) -> str:
    s = text.translate(TR).lower()
    s = re.sub(r"[–—]", "-", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "sayfa"


CSS = """
:root{--red:#B82A20;--navy:#0B1E3F;--bg:#ffffff;--fg:#1c2230;--muted:#5b6577;--line:#e4e7ec;--card:#f7f8fa}
@media (prefers-color-scheme:dark){:root{--bg:#0d1322;--fg:#e8ebf1;--muted:#9aa3b5;--line:#25304a;--card:#141c30;--navy:#9fb4dc}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif}
header{border-bottom:3px solid var(--red)}
header .wrap{display:flex;justify-content:space-between;align-items:baseline;gap:16px;flex-wrap:wrap;padding-top:20px;padding-bottom:14px}
header a.brand{color:var(--navy);font-weight:700;text-decoration:none;font-size:18px}
header span{color:var(--muted);font-size:14px}
.wrap{max-width:780px;margin:0 auto;padding:0 16px}
main{padding:28px 0 64px}
h1{font-size:30px;line-height:1.25;color:var(--navy);margin:0 0 8px}
h2{font-size:22px;color:var(--navy);margin:36px 0 10px}
h3{font-size:18px;color:var(--red);margin:30px 0 8px;letter-spacing:.01em}
a{color:var(--red)}
li{margin:0 0 12px}
ul{padding-left:20px}
p.meta{color:var(--muted);margin:0 0 24px;font-size:14px}
.lead{background:var(--card);border-left:4px solid var(--red);padding:14px 18px;border-radius:6px}
.weeks{list-style:none;padding:0;margin:0}
.weeks li{border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:0 0 14px;background:var(--card)}
.weeks a{font-weight:700;font-size:18px;text-decoration:none;color:var(--navy)}
.weeks p{margin:6px 0 0;color:var(--muted);font-size:15px}
nav.pager{display:flex;justify-content:space-between;gap:12px;margin-top:40px;padding-top:16px;border-top:1px solid var(--line);font-size:15px}
footer{color:var(--muted);font-size:13px;padding:24px 0 40px;border-top:1px solid var(--line)}
"""


def page(title: str, body: str, depth: int = 0) -> str:
    up = "../" * depth
    return f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{up}style.css"></head>
<body><header><div class="wrap"><a class="brand" href="{up}index.html">Haftalık MAR &amp; YZ Notu</a>
<span>Havayolu perakendeciliği ve yapay zeka</span></div></header>
<main class="wrap">{body}</main>
<footer class="wrap">Haberler kamuya açık kaynaklardan derlenmiştir; her maddenin yanında kaynak linki vardır.</footer>
</body></html>"""


def md(text: str) -> str:
    return markdown.markdown(text, extensions=["extra", "sane_lists"])


def main() -> None:
    src = SRC.read_text(encoding="utf-8")
    parts = re.split(r"(?m)^## ", src)
    weeks, base = [], []
    for p in parts[1:]:
        heading, _, rest = p.partition("\n")
        if heading.startswith("Hafta:"):
            weeks.append((heading.strip(), rest.strip()))
        else:
            base.append("## " + p)

    OUT.mkdir(exist_ok=True)
    (OUT / "hafta").mkdir(exist_ok=True)
    (OUT / "style.css").write_text(CSS, encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    items = []
    for i, (heading, body) in enumerate(weeks):
        label = heading.replace("Hafta:", "").strip()
        s = slug(label)
        m = re.search(r"\*\*Kısa özet:\*\*\s*(.+?)(?:\n|$)", body)
        summary = m.group(1) if m else ""
        first = summary if len(summary) <= 230 else summary[:230].rsplit(" ", 1)[0] + "…"
        nav = []
        if i + 1 < len(weeks):
            nav.append(f'<a href="{slug(weeks[i+1][0].replace("Hafta:", "").strip())}.html">← {html.escape(weeks[i+1][0])}</a>')
        else:
            nav.append('<a href="../baslangic.html">← Başlangıç notu</a>')
        nav.append(f'<a href="{slug(weeks[i-1][0].replace("Hafta:", "").strip())}.html">{html.escape(weeks[i-1][0])} →</a>' if i > 0 else "<span></span>")
        body_html = md(body).replace("<p><strong>Kısa özet:</strong>", '<p class="lead"><strong>Kısa özet:</strong>', 1)
        content = f"<h1>{html.escape(heading)}</h1>{body_html}<nav class=\"pager\">{''.join(nav)}</nav>"
        (OUT / "hafta" / f"{s}.html").write_text(page(heading, content, 1), encoding="utf-8")
        items.append(f'<li><a href="hafta/{s}.html">{html.escape(label)}</a><p>{html.escape(first)}</p></li>')

    if base:
        (OUT / "baslangic.html").write_text(
            page("Başlangıç notu", "<h1>Başlangıç notu (Kasım 2026)</h1>" + md("\n\n".join(base))),
            encoding="utf-8",
        )
        items.append('<li><a href="baslangic.html">Başlangıç notu (Kasım 2026)</a><p>Serinin ilk, kapsamlı strateji notu.</p></li>')

    index = (
        "<h1>Haftalık MAR &amp; YZ Notu</h1>"
        '<p class="meta">Modern airline retailing, yapay zeka, yeni gelir modelleri ve ortaklıklar üzerine haftalık derleme. En yeni hafta en üstte.</p>'
        f'<ul class="weeks">{"".join(items)}</ul>'
    )
    (OUT / "index.html").write_text(page("Haftalık MAR & YZ Notu", index), encoding="utf-8")
    print(f"{len(weeks)} hafta, başlangıç notu: {bool(base)}")


if __name__ == "__main__":
    main()
