"""Build the installable web app (PWA) in app/ from the prototype design/game3d.html.

- full-screen layout (no phone frame, no Hebrew note), safe areas for the iPhone notch
- three.js served locally so the game works with weak reception
- manifest + icons + service worker so it can be added to the home screen
"""
import os, re, shutil, json, hashlib, urllib.request
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = "design/game3d.html", "app"
os.makedirs(f"{OUT}/vendor", exist_ok=True); os.makedirs(f"{OUT}/icons", exist_ok=True)
src = open(SRC, encoding="utf-8").read()

# --- 1. page shell ---
title = re.search(r"<title>.*?</title>", src).group(0)
body = src.replace(title, "").replace('<meta name="claude:viewport-fit-sides" content="cover">', "")
body = body.replace("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js", "vendor/three.min.js")
body = re.sub(r'\s*<p class="note">.*?</p>', "", body, flags=re.S)
# full-screen instead of a phone mock-up
body = body.replace("</style>", """
/* ---- web app: the game fills the whole screen ---- */
html,body{height:100%;overflow:hidden;overscroll-behavior:none}
.stage{display:block;min-height:0;height:100%;padding:0}
.phone{width:100%;max-width:none;height:100%;min-height:0;border-radius:0;box-shadow:none}
.top{top:calc(env(safe-area-inset-top,0px) + 10px)}
.bottom{bottom:calc(env(safe-area-inset-bottom,0px) + 12px + var(--kb,0px))}
.layer{padding-left:max(14px,env(safe-area-inset-left,0px));padding-right:max(14px,env(safe-area-inset-right,0px))}
.home{padding-top:calc(env(safe-area-inset-top,0px) + 24px);padding-bottom:calc(env(safe-area-inset-bottom,0px) + 22px)}
.end{padding-top:calc(env(safe-area-inset-top,0px) + 28px);padding-bottom:calc(env(safe-area-inset-bottom,0px) + 22px)}
@media (min-width:700px){.phone{max-width:430px;margin:0 auto}}
</style>""", 1)
body = body.replace("</script>\n", """</script>
<script>if("serviceWorker" in navigator)window.addEventListener("load",()=>navigator.serviceWorker.register("sw.js").catch(()=>{}));</script>
""", 1) if False else body
head = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,user-scalable=no">
{title.replace("Long Shot 3D", "Long Shot")}
<meta name="theme-color" content="#05070d">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Long Shot">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" href="icons/icon-192.png">
<style>body{{margin:0;background:#05070d}}[hidden]{{display:none!important}}</style>
</head>
<body>
"""
tail = """
<script>if("serviceWorker" in navigator)window.addEventListener("load",()=>navigator.serviceWorker.register("sw.js").catch(()=>{}));</script>
</body>
</html>
"""
open(f"{OUT}/index.html", "w", encoding="utf-8").write(head + body + tail)

# --- 2. data + library ---
# players.txt and days/ are written straight into app/ by scripts/export_days.py
for old in ("day.json", "names.txt"):
    if os.path.exists(f"{OUT}/{old}"): os.remove(f"{OUT}/{old}")
lib =f"{OUT}/vendor/three.min.js"
if not os.path.exists(lib):
    urllib.request.urlretrieve("https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js", lib)

# --- 3. icons: a ball flying over a night pitch ---
def icon(size, path, pad=0):
    im = Image.new("RGB", (size, size), "#05070d"); d = ImageDraw.Draw(im); s = size / 512
    d.rectangle([0, int(300 * s), size, size], fill="#1f7a3e")
    for i in range(6): d.rectangle([0, int((300 + i * 36) * s), size, int((318 + i * 36) * s)], fill="#2a8a47")
    d.ellipse([int(150 * s), int(330 * s), int(362 * s), int(430 * s)], outline="#ffffff", width=max(2, int(6 * s)))
    pts = [(int((70 + i * 30) * s), int((420 - 260 * (i / 10) * (2 - i / 10)) * s)) for i in range(11)]
    for i, (x, y) in enumerate(pts[:-1]):
        r = int((4 + i * 1.6) * s); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 210, 63))
    bx, by = int(380 * s), int(165 * s); R = int(62 * s)
    d.ellipse([bx - R, by - R, bx + R, by + R], fill="#ffffff", outline="#141824", width=max(2, int(5 * s)))
    d.regular_polygon((bx, by, int(22 * s)), 5, fill="#141824")
    im.save(path)
icon(512, f"{OUT}/icons/icon-512.png"); icon(192, f"{OUT}/icons/icon-192.png"); icon(180, f"{OUT}/icons/apple-touch-icon.png")

# --- 4. manifest ---
json.dump({"name": "Long Shot", "short_name": "Long Shot", "description": "Daily football quiz: the rarer the player, the further it flies.",
           "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait", "background_color": "#05070d", "theme_color": "#05070d",
           "icons": [{"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]},
          open(f"{OUT}/manifest.webmanifest", "w"), indent=1)

# --- 5. service worker: app files cached (works with weak reception), today's questions always fetched fresh when online ---
h = hashlib.md5(open(f"{OUT}/index.html", "rb").read() + open(f"{OUT}/players.txt", "rb").read() + open(f"{OUT}/aliases.txt", "rb").read()).hexdigest()[:8]
open(f"{OUT}/sw.js", "w", newline="\n").write(f"""const CACHE="longshot-{h}";
const SHELL=["./","index.html","vendor/three.min.js","manifest.webmanifest","icons/icon-192.png","players.txt","aliases.txt"];
self.addEventListener("install",e=>{{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))}});
self.addEventListener("activate",e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim()))}});
self.addEventListener("fetch",e=>{{const u=new URL(e.request.url);if(e.request.method!=="GET"||u.origin!==location.origin)return;
  if(u.pathname.includes("/days/")){{e.respondWith(fetch(e.request).then(r=>{{const c=r.clone();caches.open(CACHE).then(x=>x.put(e.request,c));return r}}).catch(()=>caches.match(e.request)));return}}
  e.respondWith(caches.match(e.request,{{ignoreSearch:true}}).then(r=>r||fetch(e.request)))}});
""")
print("built app/ (cache", h + ")")
