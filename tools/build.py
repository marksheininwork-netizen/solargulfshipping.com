"""Build the static Solar Gulf Shipping site from the rendered Base44 DOM.

Usage (from the repo root):
  python3 -I tools/build.py tools/original/home.rendered.html site/assets/index-EaqlKM__.css /tmp/site-build
Images, manifest, robots, sitemap and 404 page live in site/ and are not regenerated.
"""
import re
import sys
import shutil
from pathlib import Path
from bs4 import BeautifulSoup

src, css_src, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
IMG_BASE = "https://qtrypzzcjebvfcihiynt.supabase.co/storage/v1/object/public/base44-prod/public/6941d02c09985df0d17a3b08/"
DOMAIN = "https://solargulfshipping.com"
DESC = "Your global partner for smart, reliable, and efficient shipping solutions, connecting the Gulf to the world."
TITLE = "Solar Gulf Shipping"

html = src.read_text()
soup = BeautifulSoup(html, "html.parser")
root = soup.find(id="root")
page = root.find("div", class_="min-h-screen")

# Drop the empty toast container Base44 renders after the page.
for el in root.find_all("div", recursive=False):
    if el is not page:
        el.decompose()

# Self-host images.
for img in page.find_all("img"):
    s = img.get("src", "")
    if s.startswith(IMG_BASE):
        img["src"] = "/images/" + s[len(IMG_BASE):]
        img["loading"] = "eager" if "230046" in s else "lazy"
        img["decoding"] = "async"

hero = page.find("section")

for el in page.find_all(style=True):
    st = el["style"].strip()
    cls = " ".join(el.get("class", []))
    m = re.match(r"opacity: 0; transform: (.*?);?$", st)
    if m:
        t = m.group(1)
        if t == "none":
            t = "translateY(20px)"
        el["data-reveal"] = t
        if hero in el.parents:
            el["data-reveal-load"] = ""
        del el["style"]
    elif st.startswith("transform: scale(") and "rounded-full" in cls:
        if "bg-blue-500" in cls:
            anim = "sg-pulse-b"
        elif "-bottom-20" in cls:
            anim = "sg-pulse-c"
        else:
            anim = "sg-pulse-a"
        el["class"] = el.get("class", []) + [anim]
        del el["style"]
    elif st.startswith("transform: translateY(") and "cursor-pointer" in cls:
        el["class"] = el.get("class", []) + ["sg-bounce"]
        el["data-scroll"] = "services"
        el["role"] = "button"
        el["tabindex"] = "0"
        el["aria-label"] = "Scroll to services"
        del el["style"]
    elif st == "transform: scaleX(0);":
        el["data-reveal"] = "scaleX(0)"
        del el["style"]
    # background-image grid/dot patterns stay as inline styles.

# Hero logo pops in with a spring in the original.
logo_wrap = hero.find("img").parent
logo_wrap["data-reveal"] = "scale(0)"

# Stagger delays for siblings, like the original's index-based delays.
for el in page.find_all(attrs={"data-reveal": True}):
    sibs = [s for s in el.parent.find_all(recursive=False) if s.has_attr("data-reveal")]
    if len(sibs) > 1:
        el["data-delay"] = f"{sibs.index(el) * 0.1:.1f}"
hero_items = [e for e in hero.find_all(attrs={"data-reveal-load": True})]
for i, el in enumerate(hero_items):
    el["data-delay"] = f"{i * 0.1:.1f}"

# Explore Services button scrolls to #services, as before.
for b in page.find_all("button"):
    if b.get_text(strip=True) == "Explore Services":
        b["data-scroll"] = "services"
        b["type"] = "button"

# Animated wave in the hero (same keyframes as the original).
wave = hero.find("svg", attrs={"viewBox": "0 0 1440 120"})
if wave is not None:
    path = wave.find("path")
    path["d"] = "M0,60 C360,120 720,0 1080,60 C1260,90 1380,75 1440,60 L1440,120 L0,120 Z"
    anim = soup.new_tag("animate", attrs={
        "attributeName": "d", "dur": "10s", "repeatCount": "indefinite",
        "calcMode": "spline", "keyTimes": "0;0.5;1", "keySplines": "0.42 0 0.58 1;0.42 0 0.58 1",
        "values": "M0,60 C360,120 720,0 1080,60 C1260,90 1380,75 1440,60 L1440,120 L0,120 Z;"
                  "M0,80 C360,20 720,100 1080,40 C1260,60 1380,85 1440,80 L1440,120 L0,120 Z;"
                  "M0,60 C360,120 720,0 1080,60 C1260,90 1380,75 1440,60 L1440,120 L0,120 Z"})
    path.append(anim)
    wave["aria-hidden"] = "true"

# Decorative icons are hidden from screen readers.
for svg in page.find_all("svg"):
    svg["aria-hidden"] = "true"

# Landmark: wrap content in <main>.
page.name = "main"

body = str(root)

head = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<link rel="canonical" href="{DOMAIN}/">
<link rel="icon" type="image/png" href="/images/0c9dd724d_logo.png">
<link rel="apple-touch-icon" href="/images/0c9dd724d_logo.png">
<link rel="manifest" href="/manifest.json">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="{DOMAIN}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{TITLE}">
<meta property="og:image" content="{DOMAIN}/images/og-image.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{TITLE}">
<meta name="twitter:description" content="{DESC}">
<meta name="twitter:url" content="{DOMAIN}">
<meta name="twitter:image" content="{DOMAIN}/images/og-image.png">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="apple-mobile-web-app-title" content="{TITLE}">
<link rel="stylesheet" href="/assets/index-EaqlKM__.css">
<link rel="stylesheet" href="/assets/site.css">
<script>document.documentElement.classList.add('js')</script>
<script src="/assets/site.js" defer></script>
</head>
<body>
"""
doc = head + body + "\n</body>\n</html>\n"

out.mkdir(parents=True, exist_ok=True)
(out / "index.html").write_text(doc)
(out / "home").mkdir(exist_ok=True)
(out / "home" / "index.html").write_text(doc)
(out / "assets").mkdir(exist_ok=True)
shutil.copy(css_src, out / "assets" / "index-EaqlKM__.css")
for name in ("site.css", "site.js"):
    shutil.copy(Path(__file__).parent / "src" / name, out / "assets" / name)
print("built", len(doc), "bytes")

# Route the hero quote action to the new form and preserve it in future builds.
for link in page.find_all("a", href="mailto:client.broker@solar-group.com"):
    if link.get_text(" ", strip=True) == "Get a Quote":
        link["href"] = "#quote"
        break

quote_section = BeautifulSoup("""
<section class="relative py-24 bg-[#FAFBFC] overflow-hidden" id="quote">
  <div class="max-w-4xl mx-auto px-6">
    <div class="text-center mb-12">
      <span class="inline-block text-[#B8924A] font-medium tracking-[0.2em] text-sm uppercase mb-4">Request a Quote</span>
      <h2 class="text-4xl md:text-5xl font-light text-[#0A1628] mb-4">Tell Us About Your Shipment</h2>
      <p class="text-gray-600 max-w-2xl mx-auto">Share a few details and your email app will open a prepared quote request addressed to our team.</p>
    </div>
    <form class="grid sm:grid-cols-2 gap-5 bg-white rounded-3xl p-6 md:p-10 shadow-xl" id="quote-form">
      <label class="block text-sm font-medium text-[#0A1628]">Name <span aria-hidden="true">*</span><input class="mt-2 w-full rounded-xl border border-gray-300 px-4 py-3" name="name" autocomplete="name" required></label>
      <label class="block text-sm font-medium text-[#0A1628]">Business email <span aria-hidden="true">*</span><input class="mt-2 w-full rounded-xl border border-gray-300 px-4 py-3" type="email" name="email" autocomplete="email" required></label>
      <label class="block text-sm font-medium text-[#0A1628]">Phone<input class="mt-2 w-full rounded-xl border border-gray-300 px-4 py-3" type="tel" name="phone" autocomplete="tel"></label>
      <label class="block text-sm font-medium text-[#0A1628]">Service needed<select class="mt-2 w-full rounded-xl border border-gray-300 px-4 py-3" name="service"><option>Ocean Freight (FCL &amp; LCL)</option><option>Air Freight</option><option>Multimodal Transportation</option><option>Project &amp; Special Cargo</option><option>Warehousing &amp; Distribution</option><option>Customs Clearance</option><option>Other</option></select></label>
      <label class="block sm:col-span-2 text-sm font-medium text-[#0A1628]">Shipment details <span aria-hidden="true">*</span><textarea class="mt-2 w-full rounded-xl border border-gray-300 px-4 py-3" name="details" rows="5" placeholder="Cargo, origin, destination, timing, and any other helpful details" required></textarea></label>
      <div class="sm:col-span-2 flex flex-col sm:flex-row items-start sm:items-center gap-4">
        <button class="px-8 py-4 bg-gradient-to-r from-[#D4A853] to-[#B8924A] text-[#0A1628] font-semibold rounded-full hover:shadow-xl transition-all" type="submit">Prepare Quote Request</button>
        <p class="text-gray-500 text-sm">Your message stays in your email app until you send it. Or email <a class="underline" href="mailto:client.broker@solar-group.com">client.broker@solar-group.com</a>.</p>
      </div>
      <p aria-live="polite" class="sm:col-span-2 text-sm text-gray-600" id="quote-form-status"></p>
    </form>
  </div>
</section>
""", "html.parser").section
footer = page.find("footer")
if footer:
    footer.insert_before(quote_section)
else:
    page.append(quote_section)

