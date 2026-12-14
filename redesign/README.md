# Solar Gulf Shipping — redesign

A new design for solargulfshipping.com. The words are the original site's, unchanged; the layout and
stock photos are new. Kept from the original: the Solar Gulf logo, the favicon, the social-share
image and the photo of the Dubai headquarters.

- Build: `python3 -I redesign/build.py` (writes `redesign/dist/`, which is what gets hosted).
  For a preview under a sub-path: `python3 -I redesign/build.py --base /solargulfshipping.com`.
- `redesign/kit/` is the shared page kit (header, footer, accessibility panel, styles) used by all the redesigned sites.
- Photos are free-licence Unsplash photos; `photo-credits.tsv` lists each one and its photographer.
- Contact buttons open the visitor's email program (client.broker@solar-group.com), as on the original.
- The live site and DNS are unchanged. The exact copy stays on `main`.
