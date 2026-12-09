# solargulfshipping.com

Website of Solar Gulf Shipping D.M.C.C., moved off Base44 into a plain static site.

- `site/` is the website. Every file there is served as-is; no build step is needed to host it.
- `MIGRATION.md` has the page inventory, the page-by-page check against the original, open issues and the switch plan.
- `tools/` holds the captured original page, the script that rebuilds `site/index.html` from it, and the content check.

## Preview locally

```
npx http-server site -p 8080
```

Then open http://localhost:8080.

## Re-run the content check

```
python3 -I tools/parity.py tools/original/home.rendered.html site/index.html
```

The live domain still points at Base44. Nothing here changes it.
