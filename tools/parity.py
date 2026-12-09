import sys, re
from bs4 import BeautifulSoup
orig = BeautifulSoup(open(sys.argv[1]).read(), "html.parser")
new = BeautifulSoup(open(sys.argv[2]).read(), "html.parser")
o_root = orig.find(id="root").find("div", class_="min-h-screen")
n_root = new.find("main")
def text(r):
    return re.sub(r"\s+", " ", r.get_text(" ")).strip()
to, tn = text(o_root), text(n_root)
print("TEXT identical:", to == tn, len(to), len(tn))
def imgs(r): return [(i.get("src","").rsplit("/",1)[-1], i.get("alt")) for i in r.find_all("img")]
print("IMAGES identical (file, alt):", imgs(o_root) == imgs(n_root), imgs(n_root))
def links(r): return sorted(a.get("href") for a in r.find_all("a"))
print("LINKS identical:", links(o_root) == links(n_root), sorted(set(links(n_root))))
def heads(r): return [(h.name, text(h)) for h in r.find_all(re.compile("^h[1-6]$"))]
print("HEADINGS identical:", heads(o_root) == heads(n_root), len(heads(n_root)))
def classes(r): return [" ".join(e.get("class", [])) for e in r.find_all(True)]
co = [c for c in classes(o_root)]; cn = [re.sub(r" ?sg-(pulse-[abc]|bounce)", "", c) for c in classes(n_root)]
# new has extra <animate> element; drop it
cn_els = [e for e in n_root.find_all(True) if e.name != "animate"]
cn = [re.sub(r" ?sg-(pulse-[abc]|bounce)", "", " ".join(e.get("class", []))) for e in cn_els]
print("ELEMENT TREE + CLASSES identical:", co == cn, len(co), len(cn))
print("Base44/Supabase refs left:", len(re.findall(r"base44|supabase", str(new))))
