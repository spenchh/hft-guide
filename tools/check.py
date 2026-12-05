"""Check links, navigation, overview density and the source budget."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import json
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self): super().__init__();self.links=[];self.ids=set();self.checks=[];self.nav=[];self.innav=False;self.headings=0;self.text=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="nav":self.innav=True
        if "id" in a:self.ids.add(a["id"])
        if tag in ("a","link") and a.get("href"):self.links.append(a["href"])
        if tag=="script" and a.get("src"):self.links.append(a["src"])
        if tag=="a" and self.innav:self.nav.append(a["href"])
        if "data-check" in a:
            assert tag=="button" and a.get("role")=="checkbox" and a.get("aria-checked")=="false"
            self.checks.append(a["data-check"])
        if tag=="h1":self.headings+=1
    def handle_endtag(self,tag):
        if tag=="nav":self.innav=False
    def handle_data(self,data):self.text.append(data)
pages={}
for f in ROOT.rglob("*.html"):
    p=Page();p.feed(f.read_text(encoding="utf8"));pages[f]=p
assert len(pages)==54,len(pages)
for f,p in pages.items():
    for t in p.text:
        assert not t.rstrip().endswith("."),(f,t)
for f,p in pages.items():
    assert p.headings==1,(f,p.headings)
    assert len(p.checks)==len(set(p.checks)),f
    expected=[ROOT/"index.html",ROOT/"project/index.html",ROOT/"reading/index.html"]
    assert [(f.parent/x).resolve() for x in p.nav]==expected,(f,p.nav)
    for href in p.links:
        u=urlsplit(href)
        if u.scheme or u.netloc:continue
        target=(f.parent/unquote(u.path)).resolve() if u.path else f
        assert target.exists(),(f,href)
        if u.fragment and target in pages:assert unquote(u.fragment) in pages[target].ids,(f,href)
for name in ["index.html","project/index.html","reading/index.html"]:
    txt=" ".join(pages[ROOT/name].text).lower()
    assert not any(s in txt for s in [" hours"," h /"," h total","160","309"]),name
plan=json.loads((ROOT/"data/plan.json").read_text())
assert sum(w["total"] for w in plan["weeks"])==309
for k in ["p","f","i","b"]:assert sum(w[k] for w in plan["weeks"])==plan["totals"][k]
for w in plan["weeks"]:
    assert sum(w[k] for k in ["p","f","i","b"])==w["total"]
public_text="\n".join(p.read_text(encoding="utf8") for p in ROOT.rglob("*") if p.is_file() and p.suffix in [".json",".html",".md"])
for marker in ["@group.calendar.google.com","CarMax","NASA |","AA 5121","kogomaspencer@gmail","C:\\Users","drive.google.com/file"]:
    assert marker not in public_text,marker
print(f"PASS: {len(pages)} pages; all local links/anchors; shared navigation; overview density; 309-hour budget; private-data check.")
