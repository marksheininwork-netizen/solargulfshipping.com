# Migration: solargulfshipping.com (Base44 → static site on GitHub)

Captured: 2026-12-09. Source: the live site at https://solargulfshipping.com (built on Base44, images on Base44's Supabase storage).

Status: **rebuilt and checked against the original; not deployed; the live site and DNS are untouched.**

## 1. Inventory of the original

| Path | What it is | Notes |
|---|---|---|
| `/` | Home (the only page) | One long page: hero, Services, Why Choose Us, Our Presence, Industries, Mission, Contact footer |
| `/home` | Same Home page | Base44 maps its "Home" page to `/home` as well |
| any other path | Base44 "404 Page Not Found" screen | e.g. `/about`, `/privacy` show the 404 screen |
| `/sitemap.xml` | Lists `/` only | |
| `/robots.txt` | `Allow: /` + sitemap | |
| `/manifest.json` | Web app manifest | Redirected to a Base44 API URL |

There are **no footer pages** (no Privacy, Terms, Cookies or Accessibility pages), **no navigation menu**, **no forms**, and **no documents** (no PDFs or other files) on the site.

### Images (all self-hosted now in `site/images/`, same file names as the original)

| File | Size | Used for |
|---|---|---|
| `19f707c9b_Screenshot2025-12-16at230046.png` | 1024×836 | Logo in hero and footer |
| `a9834c653_Screenshot2025-12-16at230441.png` | 1024×986 | "Our Dubai Headquarters" |
| `5799e8f79_Screenshot2025-12-16at231934.png` | 1024×846 | "Global Shipping Operations" |
| `0c9dd724d_logo.png` | 480×480 | Favicon, app icon |
| `og-image.png` | 1200×630 | Social preview (the original made this on the fly from `0c9dd724d_logo.png`) |

All icons on the page are inline SVGs (Lucide), copied as they were.

### Links and buttons

| Element | Original target | New target |
|---|---|---|
| Get a Quote | `mailto:client.broker@solar-group.com` | same |
| Explore Services | scrolls to Services | same (smooth scroll) |
| Down arrow in hero | scrolls to Services | same, now also keyboard-usable |
| Contact Us Today | `mailto:client.broker@solar-group.com` | same |
| Email | `mailto:client.broker@solar-group.com` | same |
| Tel | `tel:+97143207232` | same |
| Mobile | `tel:+971508451388` | same |

### Forms and tracking

- Forms: none.
- Analytics: the original runs Base44's own analytics and visitor-tracking scripts. They are **not** carried over (they only work inside Base44). No Google Analytics or other tag was found.

## 2. How it was rebuilt

- The page's rendered HTML was captured and kept as-is: same elements, same Tailwind classes, same text, same order (`tools/original/home.rendered.html`).
- The original compiled stylesheet is kept byte-for-byte at the same path: `site/assets/index-EaqlKM__.css`.
- Base44's runtime (React app, auth, analytics, Supabase media) is removed. The page is plain HTML + CSS with a 1 KB script (`site/assets/site.js`) for the scroll-in animations and the "Explore Services" scroll.
- The animations (fade/slide-in on scroll, pulsing glows, moving wave, bouncing arrow) were recreated from the original's motion settings with CSS. Visitors who ask for reduced motion get a still page.
- Small accessibility additions that don't change the look: a `<main>` landmark, decorative icons hidden from screen readers, keyboard focus outline, and the hero arrow is reachable by keyboard.
- `tools/build.py` regenerates `site/index.html` from the captured HTML; `tools/parity.py` re-runs the content check below.

## 3. Parity check

| Check | `/` | `/home` | 404 page |
|---|---|---|---|
| Route exists | pass (200 on local server) | pass (200) | pass (unknown paths return 404) |
| Content: every word, heading and line break | **pass** (2,928 characters, identical) | pass (same file as `/`) | pass (same wording as the Base44 404 screen) |
| Images present, same files, alt text set | **pass** (4 of 4, same alt text as original) | pass | n/a |
| Element structure and styling classes | **pass** (308 of 308 elements identical) | pass | pass |
| Links and buttons | **pass** (all 7 targets identical) | pass | pass ("Go Home") |
| Forms | n/a (none) | n/a | n/a |
| SEO: title, description, Open Graph, Twitter card, canonical, favicon, sitemap, robots | **pass** (same text; image URLs now on the site's own domain) | pass (canonical points to `/`) | pass (`noindex`) |
| Accessibility: labels, contrast, focus, zoom | pass for labels/focus/zoom (no fixed sizes, viewport allows zoom); contrast same as original | pass | pass |
| Layout: side-by-side screenshots, mobile and desktop | **not verified** (no preview deploy yet; see below) | not verified | not verified |
| Base44/Supabase references left | 0 | 0 | 0 |

**Result: 1 of 1 content pages passes every check that could be run; the visual side-by-side waits for a preview.**

Screenshots of the original are in `docs/screenshots/` (desktop 1440 px and mobile 500 px; the capture browser could not go narrower than 500 px).

## 4. Open issues

1. **Visual check needs a preview.** The page uses the original stylesheet and identical markup, so it should look the same, but it has not been seen side by side yet. A preview (for example GitHub Pages or Netlify) needs a go-ahead, because it puts a public copy of the site on a second web address.
2. **Image capture method.** Base44's storage serves the original image files as downloads, which this environment could not save directly. The three photos and the favicon were captured pixel-for-pixel at full size from Base44's own image server and saved as PNG under their original names. They should be visually identical; if the original files are available (for example from whoever made them), dropping them into `site/images/` with the same names replaces them with no other change.
3. **Existing typo in the favicon image.** `0c9dd724d_logo.png` reads "SOLAR Gullfping". It is kept as-is because content must stay the same; flagging it in case it should be fixed.
4. **Base44 analytics** stop working after the switch. Add a new analytics tool only if wanted.

## 5. Switch plan (not started; needs Mark's go-ahead)

1. Choose a host for `site/` (GitHub Pages needs a paid GitHub plan for a private repo, or make the repo public; Netlify/Cloudflare Pages work with private repos).
2. Deploy a preview and finish the visual check above.
3. Before any DNS change, save the current DNS records for solargulfshipping.com verbatim here (rollback plan).
4. Point the domain at the new host, re-check every route on the real domain, and keep the Base44 site available until confirmed.
