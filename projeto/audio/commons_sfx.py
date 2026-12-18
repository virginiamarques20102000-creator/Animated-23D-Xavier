"""Procura sons livres no Wikimedia Commons (licença, duração, autor). Uso: python3 commons_sfx.py "busca" [n]"""
import sys, json, urllib.request, urllib.parse
UA = {"User-Agent": "kids-video-sfx/1.0"}
def api(**p):
    p.update(format="json"); u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
q = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
r = api(action="query", generator="search", gsrsearch=q + " filetype:audio", gsrnamespace=6, gsrlimit=n,
        prop="imageinfo", iiprop="url|size|extmetadata|mediatype")
for pg in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 0)):
    ii = pg["imageinfo"][0]; m = ii.get("extmetadata", {})
    lic = m.get("LicenseShortName", {}).get("value", "?"); art = m.get("Artist", {}).get("value", "?")
    import re; art = re.sub("<[^>]+>", "", art)[:30]
    print(f"{pg['title'][5:][:60]:60s} | {lic:14s} | {ii.get('duration', 0) or 0:7.1f}s | {art} | {ii['url']}")
