#!/usr/bin/env python3
"""Build the redesigned Solar Gulf Shipping site into redesign/dist.

The words are the original site's, unchanged. Layout and photos are new; the company's
logo and the photo of its Dubai headquarters are kept.

    python3 -I redesign/build.py [--base /prefix]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kit"))
import kit
from kit import e, icon, img, u, page, stats_html

EMAIL = "client.broker@solar-group.com"
NAME = "Solar Gulf Shipping D.M.C.C."
kit.CONFIG.update({
    "name": "Solar Gulf Shipping", "legal": NAME, "domain": "https://solargulfshipping.com",
    "out": os.path.join(HERE, "dist"), "static": os.path.join(HERE, "static"),
    "logo_html": '<img class="logo" src="/img/logo.png" alt="">', "brand_sub": "D.M.C.C. · Dubai",
    "favicon": "/img/favicon.png", "email": EMAIL,
    "phones": [("+97143207232", "+971 4 320 7232", "Tel"), ("+971508451388", "+971 50 845 1388", "Mobile")],
    "address": "3906, Mazaya Business Avenue AA 1, Plot No: JLTE-PH25-AA1, Jumeirah Lakes Towers, Dubai, UAE",
    "nav": [("Services", "/#services"), ("Why Us", "/#why"), ("Presence", "/#presence"), ("Industries", "/#industries"), ("Contact", "/#contact")],
    "cta": ("Get a Quote", f"mailto:{EMAIL}"), "topbar_tag": "DUBAI · JLT", "search": False,
    "footer_about": "Smart shipping solutions connecting the Gulf to the world.",
    "footer_cols": [("Company", [("Our Services", "/#services"), ("Why Choose Us", "/#why"), ("Our Presence", "/#presence"), ("Industries", "/#industries")])],
    "footer_note": "Fax: +971 4 320 7233",
    "home_title": "Solar Gulf Shipping", "title_name": "Solar Gulf Shipping",
    "og_image": "og-image.png",
    "theme_css": """:root{--ink:#0b2433;--ink-2:#12344a;--ink-3:#1d4a63;--paper:#f4f1ea;--paper-2:#ebe5d8;--line:#ddd4c3;
--accent:#ef8a1f;--accent-ink:#a95a0b;--accent-soft:#fde9d2;--accent-light:#ffc27a;--sea:#1b7f8c;--glow:rgba(239,138,31,.3)}
.hero h1{font-size:clamp(2.4rem,5vw,4.4rem);max-width:18ch}""",
})
# The logo file is reached by an absolute path in CONFIG; make it respect --base.
kit.setup(sys.argv)
kit.CONFIG["logo_html"] = f'<img class="logo" src="{u("/img/logo.png")}" alt="">'

SERVICES = [
    ("ship", "ocean", "Ocean Freight (FCL & LCL)", "Cost-effective and reliable sea transportation for global imports and exports with full container and consolidated options."),
    ("plane", "air", "Air Freight", "Fast and flexible air cargo solutions for time-sensitive shipments requiring urgent delivery worldwide."),
    ("layers", "multi", "Multimodal Transportation", "Seamless integration of sea, air, and land transport for optimized delivery routes and maximum efficiency."),
    ("package", "project", "Project & Special Cargo", "Customized solutions for oversized, heavy-lift, and complex cargo requiring specialized handling."),
    ("box", "warehouse", "Warehousing & Distribution", "Secure storage, consolidation, and distribution services in strategic locations across the globe."),
    ("doc", "customs", "Customs Clearance", "Professional handling of customs procedures and trade documentation for smooth cross-border operations."),
]
WHY = [
    ("Strategic Location", "Headquartered in Dubai, one of the world's leading logistics hubs."),
    ("Global Network", "Trusted partners and agents across key international trade routes."),
    ("Tailored Solutions", "Every shipment planned according to your business needs and cargo requirements."),
    ("Reliability & Transparency", "Clear communication, accurate tracking, and dependable execution at every stage."),
    ("Compliance-Focused", "We adhere to international trade regulations and best practices in shipping."),
]
INDUSTRIES = [("cart", "Trading & Distribution"), ("factory", "Manufacturing & Industrial"), ("bolt", "Energy & Commodities"),
              ("tag", "Retail & Consumer"), ("building", "Project & Infrastructure")]

svc = "".join(f'''<article class="svc rv"><figure>{img(p, t, "(max-width: 600px) 100vw, (max-width: 1080px) 50vw, 33vw")}</figure>
<div class="body"><span class="idx">{n + 1:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></div></article>''' for n, (_, p, t, d) in enumerate(SERVICES))
why = "".join(f'<div class="card rv"><span class="idx">{n + 1:02d}</span><h3>{e(h)}</h3><p>{e(p)}</p></div>' for n, (h, p) in enumerate(WHY))
ind = "".join(f"<li>{icon(i)}{e(t)}</li>" for i, t in INDUSTRIES)
phones = "".join(f'<a href="tel:{p}">{e(d)}</a> <span style="color:var(--muted)">({e(l)})</span><br>' for p, d, l in kit.CONFIG["phones"])

body = f'''<section class="hero">{img("hero", "Dubai skyline across the water at sunset", eager=True)}<div class="wrap">
  <span class="label">{e(NAME)}</span>
  <h1>Smart Shipping Solutions <em>Connecting the Gulf to the World</em></h1>
  <p class="lead">Reliable, efficient, and tailored freight solutions for global trade. Based in Dubai, serving the world.</p>
  <div class="btn-row"><a class="btn" href="mailto:{EMAIL}">Get a Quote {icon("arrow")}</a><a class="btn ghost" href="#services">Our Services</a></div>
  {stats_html([("15+", "Years Experience"), ("50+", "Global Partners"), ("24/7", "Support")], "hero-stats")}
</div></section>

<section class="section" id="services"><div class="wrap">
  <div class="section-head"><div><span class="label">What We Offer</span><h2>Our Services</h2></div>
  <p>We offer a full range of logistics and shipping services to meet your global trade needs</p></div>
  <div class="grid g3">{svc}</div>
</div></section>

<section class="section dark" id="why"><div class="wrap">
  <div class="split" style="align-items:start">
    <div class="rv"><span class="label">Why Choose Us</span><h2 style="color:#fff">Your Trusted Partner in Global Logistics</h2>
      <p class="lead" style="color:#cbd6e1">With deep regional expertise and a global partner network, we help our clients navigate complex supply chains and deliver goods with confidence.</p>
      {stats_html([("15+", "Years Experience"), ("50+", "Global Partners"), ("24/7", "Support")])}</div>
    <div class="grid g2">{why}</div>
  </div>
</div></section>

<section class="section" id="presence"><div class="wrap">
  <div class="section-head"><div><span class="label">Our Presence</span><h2>Delivering Excellence Worldwide</h2></div><p></p></div>
  <div class="grid g2">
    <article class="trade rv"><figure><img src="{u("/img/office.jpg")}" alt="Solar Gulf Shipping Office Building" loading="lazy"></figure><div class="body"><h3>Our Dubai Headquarters</h3></div></article>
    <article class="trade rv"><figure>{img("ops", "Solar Gulf Shipping Containers", "(max-width: 860px) 100vw, 50vw")}</figure><div class="body"><h3>Global Shipping Operations</h3></div></article>
  </div>
</div></section>

<section class="section alt" id="industries"><div class="wrap">
  <div class="section-head"><div><span class="label">Industries We Serve</span><h2>Serving Diverse Sectors</h2></div>
  <p>We work with clients across multiple industries, delivering specialized logistics solutions</p></div>
  <ul class="chips-plain rv">{ind}</ul>
</div></section>

<section class="section"><div class="wrap split">
  <div class="rv"><p class="statement">At Solar Gulf Shipping D.M.C.C., we believe that logistics is more than transportation — it is about trust, precision, and long-term partnerships.</p>
    <p class="lead">Our mission is to simplify global trade for our clients by delivering dependable shipping solutions and exceptional service quality.</p></div>
  <div class="logo-feature rv"><img src="{u("/img/logo.png")}" alt="Solar Gulf Shipping Logo" loading="lazy"></div>
</div></section>

<section class="section dark" id="contact"><div class="wrap split" style="align-items:start">
  <div class="rv"><span class="label">Get in Touch</span><h2 style="color:#fff">Ready to Move Your Business Forward?</h2>
    <p class="lead" style="color:#cbd6e1">Whether you are moving a single shipment or managing a complex supply chain, Solar Gulf Shipping D.M.C.C. is ready to support your logistics needs.</p>
    <a class="btn" href="mailto:{EMAIL}">Contact Us Today {icon("arrow")}</a></div>
  <div class="card rv"><ul class="meta-list">
    <li><span>Email</span><span><a href="mailto:{EMAIL}">{EMAIL}</a></span></li>
    <li><span>Tel</span><span><a href="tel:+97143207232">+971 4 320 7232</a></span></li>
    <li><span>Fax</span><span>+971 4 320 7233</span></li>
    <li><span>Mobile</span><span><a href="tel:+971508451388">+971 50 845 1388</a></span></li>
    <li><span>Address</span><span>3906, Mazaya Business Avenue AA 1,<br>Plot No: JLTE-PH25-AA1,<br>Jumeirah Lakes Towers, Dubai, UAE</span></li>
  </ul></div>
</div></section>'''

page("", NAME, "Reliable, efficient, and tailored freight solutions for global trade. Based in Dubai, serving the world.", body, active="", aliases=("home",))
kit.finish()
