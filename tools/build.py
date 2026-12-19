"""Build the standalone Shwakey site from original/index.html (the claude.ai version).

Run from the repo root:  python tools/build.py
It writes index.html and bumps the cache version in sw.js so installed phones pick up the change.
"""
import hashlib, pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'original' / 'index.html').read_text(encoding='utf-8')
s = src

def sub(old, new, count=1):
    global s
    if old not in s:
        raise SystemExit('build.py: expected text not found:\n' + old[:120])
    s = s.replace(old, new, count)

# 1. Home-screen app setup: edge to edge, manifest, icons, status bar
sub('<meta name="viewport" content="width=device-width,initial-scale=1">',
    '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-title" content="Shwakey">\n'
    '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
    '<meta name="theme-color" content="#25293E">\n'
    '<link rel="manifest" href="manifest.webmanifest">')
sub('<link rel="apple-touch-icon" href="icon-180.jpg">', '<link rel="apple-touch-icon" href="icons/icon-180.png">')

# 2. Storage: no claude.ai account storage here, so start straight on the phone's own storage
start = s.index('(async()=>{\n  let tries=0;')
end = s.index('\n})();', start) + len('\n})();')
s = s[:start] + ("setTimeout(()=>{useLocal();try{navigator.storage&&navigator.storage.persist&&navigator.storage.persist()}catch(e){}},0);  // after the whole script has run") + s[end:]
sub("apply(lread());setReady('Saving on this device only.');", "apply(lread());setReady('');")

# 3. Offline: register the service worker
sub('</body>', "<script>if('serviceWorker' in navigator){const had=!!navigator.serviceWorker.controller;let done=false;navigator.serviceWorker.addEventListener('controllerchange',()=>{if(had&&!done){done=true;location.reload()}});addEventListener('load',()=>navigator.serviceWorker.register('sw.js').then(r=>{r.update();document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')r.update().catch(()=>{})})}).catch(()=>{}))}</script>\n</body>")

(root / 'index.html').write_text(s, encoding='utf-8')

# 4. Bump the service worker cache name from the content of every cached file
files = ['index.html', 'logo.jpg', 'manifest.webmanifest', 'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png']
h = hashlib.sha256()
for f in files:
    h.update((root / f).read_bytes())
sw = (root / 'sw.js').read_text(encoding='utf-8')
sw = re.sub(r"const VERSION='[^']*'", "const VERSION='" + h.hexdigest()[:12] + "'", sw)
(root / 'sw.js').write_text(sw, encoding='utf-8')
print('Built index.html, cache version', h.hexdigest()[:12])
