import sys
from PIL import Image
src, w, h, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
im = Image.open(src).convert('RGB')
W, H = im.size
bg = (14, 14, 14)
best = None
for ox in range(max(0,(W-w)//2-2), min(W-w,(W-w)//2+2)+1):
    for oy in range(max(0,(H-h)//2-2), min(H-h,(H-h)//2+2)+1):
        # score: outside pixels must be bg, edge pixels inside should not all be bg
        score = 0
        for y in range(oy, oy+h, 7):
            if ox-1 >= 0: score += im.getpixel((ox-1, y)) == bg
            if ox+w < W: score += im.getpixel((ox+w, y)) == bg
            score -= im.getpixel((ox, y)) == bg
            score -= im.getpixel((ox+w-1, y)) == bg
        for x in range(ox, ox+w, 7):
            if oy-1 >= 0: score += im.getpixel((x, oy-1)) == bg
            if oy+h < H: score += im.getpixel((x, oy+h)) == bg
            score -= im.getpixel((x, oy)) == bg
            score -= im.getpixel((x, oy+h-1)) == bg
        if best is None or score > best[0]: best = (score, ox, oy)
s, ox, oy = best
im.crop((ox, oy, ox+w, oy+h)).save(out, optimize=True)
print(out, 'offset', ox, oy, 'score', s)
