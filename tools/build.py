import time, json
import os
D = os.path.dirname(os.path.abspath(__file__)) + '/../'
src = open(D + 'src/app.html', encoding='utf-8').read()
# fontes dentro do app: a página não espera o Google Fonts para aparecer (rede lenta ou ausente = tela preta na abertura)
GF = '<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Barlow:wght@400;500;600&display=swap" onload="this.onload=null;this.rel=\'stylesheet\'">'
assert src.count(GF) == 1, 'o link das fontes mudou em src/app.html'
src = src.replace(GF, '<link rel="stylesheet" href="fonts/fonts.css">')
FONTS = sorted(f for f in os.listdir(D + 'fonts') if f.endswith(('.woff2', '.css')))
SHELL_FONTS = ''.join(", './fonts/" + f + "'" for f in FONTS)
ver = time.strftime('%Y%m%d%H%M', time.gmtime())  # UTC; o app converte para a hora local
head = f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover, interactive-widget=resizes-content">
<meta name="theme-color" content="#12161b">
<script>window.FERRO_BUILD = '{ver}';</script>
<link rel="manifest" href="manifest.json">
<link rel="icon" href="icon-192.png">
<link rel="apple-touch-icon" href="icon-192.png">
<style>:root{{padding-top:max(env(safe-area-inset-top,0px),var(--safe-area-inset-top,0px));padding-bottom:max(env(safe-area-inset-bottom,0px),var(--safe-area-inset-bottom,0px))}}body{{margin:0}}[hidden]{{display:none!important}}img{{max-width:100%}}</style>
</head>
<body>
'''
tail = f'''
<script>
if (!window.Capacitor && 'serviceWorker' in navigator && (location.protocol === 'https:' || location.hostname === 'localhost')) navigator.serviceWorker.register('sw.js?v={ver}').catch(() => {{}});
</script>
</body>
</html>
'''
open(D + 'index.html', 'w', encoding='utf-8').write(head + src + tail)
json.dump({"name": "Diário de Ferro", "short_name": "Ferro", "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
           "background_color": "#12161b", "theme_color": "#12161b", "lang": "pt-BR",
           "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}]},
          open(D + 'manifest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(D + 'sw.js', 'w').write(f'''const CACHE = 'ferro-{ver}';
const SHELL = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png'{SHELL_FONTS}];
self.addEventListener('install', e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
self.addEventListener('fetch', e => {{
  const r = e.request; if (r.method !== 'GET') return;
  const url = new URL(r.url);
  if (url.origin === location.origin) {{
    // app: usa o que está guardado; atualiza em segundo plano quando houver rede
    e.respondWith(caches.match(r, {{ignoreSearch: true}}).then(hit => {{
      const net = fetch(r).then(res => {{ if (res.ok) caches.open(CACHE).then(c => c.put(r, res.clone())); return res; }}).catch(() => hit);
      return hit || net;
    }}));
  }} else if (url.host.includes('fonts.g')) {{
    e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => {{ caches.open(CACHE).then(c => c.put(r, res.clone())); return res; }}).catch(() => new Response('', {{status: 504}}))));
  }}
}});
''')
# app Android (Capacitor): mesma página, sem service worker
import shutil
W = D + 'android-app/www/'
os.makedirs(W, exist_ok=True)
shutil.copy(D + 'index.html', W + 'index.html')
for f in ('icon-192.png', 'icon-512.png', 'manifest.json'): shutil.copy(D + f, W + f)
os.makedirs(W + 'fonts', exist_ok=True)
for f in FONTS: shutil.copy(D + 'fonts/' + f, W + 'fonts/' + f)
print('built', ver)
