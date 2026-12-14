"""Shared site kit for the redesigned client sites (static HTML, no framework).

A site's build.py fills CONFIG, then calls page() for each route and finish().
Header, footer, search, accessibility panel, sitemap, robots and 404 come from here.
"""
import html, json, os, re, shutil, sys

e = lambda s: html.escape(s or "", quote=True)

CONFIG = {
    "name": "", "legal": "", "domain": "", "base": "", "out": "", "static": "",
    "logo_html": "",          # markup for the brand mark (the client's own logo)
    "brand_text": True, "brand_sub": "",
    "favicon": "",            # path under the site, e.g. /img/logo.png
    "email": "", "phones": [],  # [(tel, display, label)]
    "address": "", "map_q": "",
    "nav": [],                # [(label, href)] or [(label, [(title, href, sub)])] or [(label, [(group, [(title, href, sub)])], "mega")]
    "cta": None,              # (label, href)
    "topbar": True, "topbar_tag": "",
    "footer_about": "", "footer_cols": [],  # [(heading, [(title, href)])]
    "footer_note": "",
    "theme_css": "",          # extra :root overrides
    "og_image": "",
    "search": True,
    "home_title": "",
}
search_index, written = [], []


def u(path):
    return CONFIG["base"] + path


def setup(argv):
    if "--base" in argv:
        CONFIG["base"] = argv[argv.index("--base") + 1].rstrip("/")
    if "--out" in argv:
        CONFIG["out"] = os.path.abspath(argv[argv.index("--out") + 1])
    out = CONFIG["out"]
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)), "base"), out, dirs_exist_ok=True)
    for sub in os.listdir(CONFIG["static"]):
        src = os.path.join(CONFIG["static"], sub)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(out, sub), dirs_exist_ok=True)
        else:
            shutil.copy(src, os.path.join(out, sub))


ICONS = {
    "arrow": '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    "mail": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
    "pin": '<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "check": '<circle cx="12" cy="12" r="10"/><path d="m8 12 3 3 5-6"/>',
    "file": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/>',
    "ext": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    "down": '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M5 21h14"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20z"/>',
    "tag": '<path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/>',
    "badge": '<circle cx="12" cy="8" r="6"/><path d="M15.5 13 17 22l-5-3-5 3 1.5-9"/>',
    "a11y": '<circle cx="12" cy="4.5" r="2"/><path d="M4 8.5 12 10l8-1.5"/><path d="M12 10v5l-3.5 6.5M12 15l3.5 6.5"/>',
    "package": '<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="m3 8 9 5 9-5"/><path d="M12 13v8"/>',
    "ship": '<path d="M2 20c2 1 4 1 6 0s4-1 6 0 4 1 6 0"/><path d="M4 17 3 12h18l-2 5"/><path d="M12 12V4"/><path d="M8 8h8"/>',
    "plane": '<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
    "truck": '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.62L18.3 9.38a1 1 0 0 0-.78-.38H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/>',
    "layers": '<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 17 10 5 10-5"/><path d="m2 12 10 5 10-5"/>',
    "box": '<path d="M21 8 12 3 3 8v8l9 5 9-5z"/><path d="M3 8l9 5 9-5M12 13v8"/>',
    "doc": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M9 13h6M9 17h6"/>',
    "leaf": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6"/>',
    "factory": '<path d="M2 20V8l6 4V8l6 4V4h8v16z"/><path d="M17 20v-4M12 20v-4M7 20v-4"/>',
    "bolt": '<path d="M13 2 3 14h9l-1 8 10-12h-9z"/>',
    "cart": '<circle cx="8" cy="21" r="1"/><circle cx="19" cy="21" r="1"/><path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/>',
    "building": '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>',
    "star": '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    "tree": '<path d="M12 22v-7"/><path d="M5 15h14l-4-5h3l-6-8-6 8h3z"/>',
}


def icon(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def img(name, alt, sizes="100vw", cls="", eager=False, ext="jpg", srcset=True):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    if srcset and ext == "jpg":
        return (f'<img{c} src="{u("/img/" + name + ".jpg")}" srcset="{u("/img/" + name + "-sm.jpg")} 900w, {u("/img/" + name + ".jpg")} 1800w" '
                f'sizes="{sizes}" alt="{e(alt)}" {load} decoding="async">')
    return f'<img{c} src="{u("/img/" + name + "." + ext)}" alt="{e(alt)}" {load} decoding="async">'


def inline(text):
    out, pos = [], 0
    for m in re.finditer(r"\[((?:mailto|tel|https?):[^\]]+)\]\s*([^\[]+?)(?=\s*\[|$)", text):
        out.append(e(text[pos:m.start()]))
        out.append(f'<a href="{e(m.group(1))}">{e(m.group(2).strip())}</a>')
        pos = m.end()
    out.append(e(text[pos:]))
    s = "".join(out)
    s = re.sub(r"^([A-Z][A-Za-z ()/&\-]{1,40}):\s", r"<strong>\1:</strong> ", s)
    return s


def slugify(t):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t.lower().replace("&", "and"))).strip("-")[:70].rstrip("-")


def md_body(lines):
    out, ul = [], False
    for l in lines:
        if l.startswith("- "):
            if not ul:
                out.append("<ul>"); ul = True
            out.append(f"<li>{inline(l[2:])}</li>"); continue
        if ul:
            out.append("</ul>"); ul = False
        if l.startswith("#### "):
            out.append(f"<h4>{inline(l[5:])}</h4>")
        elif l.startswith("### "):
            out.append(f'<h3 id="{slugify(l[4:])}">{inline(l[4:])}</h3>')
        elif l.startswith("## "):
            out.append(f'<h2 id="{slugify(l[3:])}">{inline(l[3:])}</h2>')
        elif l.startswith("> "):
            out.append(f"<blockquote>{inline(l[2:])}</blockquote>")
        else:
            out.append(f"<p>{inline(l)}</p>")
    if ul:
        out.append("</ul>")
    return "\n".join(out)


def brand(cls="brand", sub=True):
    c = CONFIG
    text = f'<span><b>{e(c["name"])}</b>{f"<small>{e(c[chr(98)+chr(114)+chr(97)+chr(110)+chr(100)+chr(95)+chr(115)+chr(117)+chr(98)])}</small>" if sub and c["brand_sub"] else ""}</span>' if c["brand_text"] else ""
    return f'<a class="{cls}" href="{u("/")}" aria-label="{e(c["legal"] or c["name"])} home">{c["logo_html"]}{text}</a>'


def _href(h):
    return h if h.startswith(("http", "mailto:", "tel:", "#")) else u(h)


def header(active):
    c = CONFIG
    cur = lambda h: ' aria-current="page"' if h.strip("/") == (active or "").strip("/") else ""
    items, drawer = [], []
    for n, item in enumerate(c["nav"]):
        label, target = item[0], item[1]
        kind = item[2] if len(item) > 2 else ""
        if isinstance(target, str):
            items.append(f'<li><a class="nav-link" href="{_href(target)}"{cur(target)}>{e(label)}</a></li>')
            drawer.append(f'<a class="solo" href="{_href(target)}">{e(label)}</a>')
            continue
        mid = f"m-{n}"
        if kind == "mega":
            cols = "".join(f'<div><h5>{e(g)}</h5><div class="{"cols-2" if len(links) > 5 else ""}">' + "".join(
                f'<a href="{_href(h)}"{cur(h)}>{e(t)}{f"<span>{e(s)}</span>" if s else ""}</a>' for t, h, s in links) + "</div></div>" for g, links in target)
            items.append(f'<li><button class="nav-link" aria-expanded="false" aria-controls="{mid}">{e(label)} {icon("chev")}</button><div class="menu mega" id="{mid}">{cols}</div></li>')
            flat = [(t, h) for _, links in target for t, h, _ in links]
        else:
            links = "".join(f'<a href="{_href(h)}"{cur(h)}>{e(t)}{f"<span>{e(s)}</span>" if s else ""}</a>' for t, h, s in target)
            items.append(f'<li><button class="nav-link" aria-expanded="false" aria-controls="{mid}">{e(label)} {icon("chev")}</button><div class="menu" id="{mid}">{links}</div></li>')
            flat = [(t, h) for t, h, _ in target]
        drawer.append(f"<details><summary>{e(label)}</summary>" + "".join(f'<a href="{_href(h)}">{e(t)}</a>' for t, h in flat) + "</details>")
    top = ""
    if c["topbar"]:
        phones = "".join(f'<a href="tel:{p}">{e(d)}{f" <span class=tb-hide>({e(l)})</span>" if l else ""}</a>' for p, d, l in c["phones"][:2])
        top = f'''<div class="topbar"><div class="wrap"><div class="tb-group">{f'<span class="mono tb-hide">{e(c["topbar_tag"])}</span>' if c["topbar_tag"] else ""}{phones}</div>
<div class="tb-group">{f'<a href="mailto:{c["email"]}">{e(c["email"])}</a>' if c["email"] else ""}</div></div></div>'''
    cta = f'<a class="btn" href="{_href(c["cta"][1])}">{e(c["cta"][0])}</a>' if c["cta"] else ""
    search_btn = f'<button class="icon-btn search-trigger" type="button" data-search aria-label="Search the site">{icon("search")}</button>' if c["search"] else ""
    dsearch = '<button class="solo" type="button" data-search style="background:none;border:0;border-bottom:1px solid var(--line);width:100%;text-align:left;font:inherit;font-weight:600;cursor:pointer;color:inherit">Search</button>' if c["search"] else ""
    return f'''<a class="skip" href="#main">Skip to content</a>
{top}
<header class="site-header"><div class="wrap">
  {brand()}
  <nav aria-label="Main"><ul class="nav">{"".join(items)}</ul></nav>
  <div class="header-actions">{search_btn}{cta}
    <button class="icon-btn menu-toggle" type="button" aria-label="Open menu" aria-expanded="false">{icon("menu")}</button></div>
</div></header>
<div class="drawer" role="dialog" aria-modal="true" aria-label="Menu"><div class="drawer-bg"></div><div class="drawer-panel">
  <div class="drawer-top">{brand(sub=False)}<button class="icon-btn drawer-close" type="button" aria-label="Close menu">{icon("x")}</button></div>
  {"".join(drawer)}{dsearch}{f'<a class="btn" href="{_href(c["cta"][1])}">{e(c["cta"][0])}</a>' if c["cta"] else ""}
</div></div>'''


def footer():
    c = CONFIG
    cols = "".join(f'<div><h5>{e(h)}</h5><ul>' + "".join(f'<li><a href="{_href(hr)}">{e(t)}</a></li>' if hr else f"<li>{e(t)}</li>" for t, hr in links) + "</ul></div>" for h, links in c["footer_cols"])
    contact = "".join(f'<li><a href="tel:{p}">{e(d)}</a>{f" <span>({e(l)})</span>" if l else ""}</li>' for p, d, l in c["phones"])
    if c["email"]:
        contact += f'<li><a href="mailto:{c["email"]}">{e(c["email"])}</a></li>'
    if c["address"]:
        contact += f"<li>{e(c['address'])}</li>"
    contact_col = f"<div><h5>Contact</h5><ul>{contact}</ul></div>" if contact else ""
    search = f'<dialog id="search" aria-label="Search the site"><div class="search-head">{icon("search")}<input type="search" placeholder="Search..." aria-label="Search"><kbd>Esc</kbd></div><ul class="search-results"></ul></dialog>' if c["search"] else ""
    ncols = 1 + len(c["footer_cols"]) + (1 if contact else 0)
    return f'''<footer class="site-footer"><div class="wrap">
  <div class="foot-top" style="--foot-cols:1.5fr{" 1fr" * (ncols - 1)}">
    <div>{brand()}<p>{e(c["footer_about"])}</p></div>{cols}{contact_col}
  </div>
  <div class="foot-bottom"><span>© <span data-year>2026</span> {e(c["legal"] or c["name"])}. All rights reserved.</span><span>{c["footer_note"]}</span></div>
  <div class="foot-big" aria-hidden="true">{e(c.get("foot_big") or c["name"])}</div>
</div></footer>
{search}
<button class="a11y-btn" type="button" aria-label="Accessibility settings" aria-expanded="false">{icon("a11y")}</button>
<div class="a11y-panel" hidden role="region" aria-label="Accessibility settings"><h2>Accessibility</h2>
  <div class="opt"><span>Text size</span><span class="seg"><button data-size="s" aria-label="Small text">A−</button><button data-size="m" aria-label="Normal text">A</button><button data-size="l" aria-label="Large text">A+</button><button data-size="xl" aria-label="Largest text">A++</button></span></div>
  <div class="opt"><span>High contrast</span><button class="toggle" data-opt="contrast">On/Off</button></div>
  <div class="opt"><span>Underline links</span><button class="toggle" data-opt="links">On/Off</button></div>
  <div class="opt"><span>Readable spacing</span><button class="toggle" data-opt="spacing">On/Off</button></div>
  <div class="opt"><span>Stop animations</span><button class="toggle" data-opt="motion">On/Off</button></div>
  <button class="reset" type="button">Reset all settings</button></div>'''


def page(route, title, desc, body, active=None, keywords="", featured=False, og_image=None, aliases=()):
    c = CONFIG
    full = c["home_title"] if not route else f'{title} | {c.get("title_name") or c["name"]}'
    canonical = c["domain"] + "/" + route
    ogi = og_image or c["og_image"]
    doc = f'''<!DOCTYPE html>
<html lang="en" data-base="{e(c["base"])}" data-email="{e(c["email"])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(c["legal"] or c["name"])}">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}">
{f'<meta property="og:image" content="{c["domain"]}/img/{ogi}">' if ogi else ""}<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{u(c["favicon"])}">
<link rel="preload" href="{u("/fonts/" + c.get("display_font_file", "archivo.woff2"))}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{u("/css/site.css")}">
<link rel="stylesheet" href="{u("/css/theme.css")}">
<script>try{{var s=JSON.parse(localStorage.getItem("site_a11y"))||{{}};var r=document.documentElement;r.style.setProperty("--scale",{{s:.9,m:1,l:1.15,xl:1.3}}[s.size||"m"]);["contrast","links","spacing","motion"].forEach(function(k){{if(s[k])r.classList.add("a11y-"+k)}})}}catch(e){{}}</script>
</head>
<body>
{header(active if active is not None else route)}
<main id="main">
{body}
</main>
{footer()}
<script src="{u("/js/site.js")}" defer></script>
</body>
</html>
'''
    for r in (route,) + tuple(aliases):
        d = os.path.join(c["out"], r) if r else c["out"]
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
            f.write(doc)
        written.append(r)
    search_index.append({"t": title, "d": desc, "u": "/" + route, "k": keywords, "f": featured})
    return doc


def page_hero(title, lead, photo=None, alt="", crumbs=None, extra="", label=""):
    cr = ""
    if crumbs:
        cr = '<nav class="crumbs" aria-label="Breadcrumb">' + " <span>/</span> ".join(
            f'<a href="{u(h)}">{e(t)}</a>' if h else f"<span>{e(t)}</span>" for t, h in crumbs) + "</nav>"
    bg = img(photo, alt, eager=True) if photo else ""
    lab = f'<span class="label">{e(label)}</span>' if label else ""
    return f'<section class="page-hero{"" if photo else " plain"}">{bg}<div class="wrap">{cr}{lab}<h1>{e(title)}</h1>{f"<p>{e(lead)}</p>" if lead else ""}{extra}</div></section>'


def cta_band(h, p, links, label=""):
    btns = "".join(f'<a class="btn{" ghost" if i else ""}" href="{_href(href)}">{e(lab)} {icon("arrow") if not i else ""}</a>' for i, (href, lab) in enumerate(links))
    lb = f'<span class="label">{e(label)}</span>' if label else ""
    return f'<section class="section tight"><div class="wrap"><div class="cta rv"><div>{lb}<h2>{e(h)}</h2>{f"<p>{e(p)}</p>" if p else ""}</div><div class="btn-row">{btns}</div></div></div></section>'


def stats_html(stats, cls="stats"):
    n = len(stats)
    style = f' style="--n:{n}"' if n != 4 else ""
    return f'<div class="{cls}"{style}>' + "".join(f"<div><b>{e(v)}</b><span>{e(l)}</span></div>" for v, l in stats) + "</div>"


def checks(items, cols=False):
    return f'<ul class="checks{" cols" if cols else ""}">' + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>"


def contact_items(extra=()):
    c = CONFIG
    out = []
    if c["phones"]:
        out.append(("phone", "Phone", "<br>".join(f'<a href="tel:{p}">{e(d)}</a>{f" <span style=color:var(--muted)>({e(l)})</span>" if l else ""}' for p, d, l in c["phones"])))
    if c["email"]:
        out.append(("mail", "Email", f'<a href="mailto:{c["email"]}">{e(c["email"])}</a>'))
    if c["address"]:
        out.append(("pin", "Address", e(c["address"])))
    out += list(extra)
    return '<div class="contact-list">' + "".join(f'<div class="contact-item"><span class="ic">{icon(i)}</span><div><b>{e(t)}</b>{v}</div></div>' for i, t, v in out) + "</div>"


def contact_form(title="Send Us a Message", done_h="Message Sent!", done_p="Thank you for your message. We will get back to you soon!", fields=None):
    c = CONFIG
    return f'''<div class="form-card"><div class="form-body"><h3 style="font-size:1.6rem">{e(title)}</h3>
    <form id="contact-form" novalidate>
      <div class="row2"><div class="field"><label for="c-name">Name <i>*</i></label><input id="c-name" name="name" placeholder="Your name" required autocomplete="name"></div>
      <div class="field"><label for="c-email">Email <i>*</i></label><input id="c-email" name="email" type="email" placeholder="your@email.com" required autocomplete="email"></div></div>
      {fields or ""}
      <div class="field"><label for="c-subject">Subject</label><input id="c-subject" name="subject" placeholder="How can we help?"></div>
      <div class="field"><label for="c-msg">Message <i>*</i></label><textarea id="c-msg" name="message" placeholder="Tell us about your needs..." required></textarea></div>
      <button class="btn" type="submit">Send Message {icon("arrow")}</button>
      <p class="form-note">Sending opens your email program with your message addressed to {e(c["email"])}.</p>
    </form></div>
    <div class="form-done" role="status">{icon("check")}<h3>{e(done_h)}</h3><p>{e(done_p)}</p></div></div>'''


def map_embed(q=None):
    q = q or CONFIG["map_q"]
    return f'<div class="map"><iframe title="Map: {e(q)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://maps.google.com/maps?q={e(q.replace(" ", "%20"))}&amp;z=15&amp;output=embed"></iframe></div>'


def finish(extra_redirects=None):
    c = CONFIG
    out = c["out"]
    canon = {}
    for r in written:
        if r:
            canon[r.lower()] = "/" + r
            if "/" not in r:
                canon[re.sub(r"(?<!^)(?=[A-Z])", "-", r).lower()] = "/" + r
    canon.update(extra_redirects or {})
    body = f'''<section class="page-hero plain"><div class="wrap"><span class="label">Error 404</span><h1>Page Not Found</h1><p>The page you are looking for doesn't exist or has been moved.</p>
<div class="btn-row" style="margin-top:2rem"><a class="btn" href="{u("/")}">Go Home</a></div></div></section>'''
    doc = page("__404", "Page Not Found", "Page not found", body, active="")
    search_index.pop(); written.pop()
    shutil.rmtree(os.path.join(out, "__404"))
    fix = f'''<script>(function(){{var m={json.dumps(canon)};var b="{c["base"]}";var p=location.pathname;if(b&&p.indexOf(b)===0)p=p.slice(b.length);p=p.replace(/^\\/+|\\/+$/g,"").toLowerCase();if(m[p]&&m[p]!=="/"+p)location.replace(b+m[p]+location.search+location.hash);}})();</script>'''
    doc = doc.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">\n' + fix, 1)
    with open(os.path.join(out, "404.html"), "w", encoding="utf-8") as fh:
        fh.write(doc)
    with open(os.path.join(out, "search-index.json"), "w") as fh:
        json.dump(search_index, fh, separators=(",", ":"))
    urls = "".join(f"<url><loc>{c['domain']}/{r}</loc></url>" for r in written)
    with open(os.path.join(out, "sitemap.xml"), "w") as fh:
        fh.write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
    with open(os.path.join(out, "robots.txt"), "w") as fh:
        fh.write(f"User-agent: *\nAllow: /\nSitemap: {c['domain']}/sitemap.xml\n")
    with open(os.path.join(out, "css", "theme.css"), "w") as fh:
        fh.write(c["theme_css"])
    open(os.path.join(out, ".nojekyll"), "w").close()
    print(f"Built {len(written)} pages into {out}")
