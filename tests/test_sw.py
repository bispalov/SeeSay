# Service worker и манифест: кэш seesay-vN:/SeeSay/, офлайн (в том числе ярлык ?open=… и словарь lex/), соседство с
# Govorim, MyVoice и SpeechRehab на одном сайте (их кэши и страницы не трогаются), обновление v1 → v2, копия в другой папке.
# Соседи — маленькие заглушки со своими service worker (их кэши названы как у настоящих приложений).
import os, sys, json, re, shutil, tempfile; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import APP, serve, VER, Res
from playwright.sync_api import sync_playwright
check = Res(); errors = []
root = tempfile.mkdtemp(prefix='seesay-sw-')
IGN = shutil.ignore_patterns('tests', '.git', '__pycache__')
shutil.copytree(APP, os.path.join(root, 'SeeSay'), ignore=IGN)
os.makedirs(os.path.join(root, 'copy')); shutil.copytree(APP, os.path.join(root, 'copy', 'SeeSay'), ignore=IGN)
NB = {'Govorim': 'govorim-v81', 'MyVoice': 'myvoice-v14', 'SpeechRehab': 'speech-rehab-v99'}
for app, v in NB.items():
    d = os.path.join(root, app); os.makedirs(d)
    open(os.path.join(d, 'index.html'), 'w').write(f'<!DOCTYPE html><title>{app}</title><h1 id="nb">{app}</h1><script>navigator.serviceWorker.register("./sw.js")</script>')
    open(os.path.join(d, 'sw.js'), 'w').write(
        f"const CN='{v}:/{app}/';self.addEventListener('install',e=>e.waitUntil(caches.open(CN).then(c=>c.addAll(['/{app}/','/{app}/index.html'])).then(()=>self.skipWaiting())));"
        "self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));"
        "self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(!u.pathname.startsWith('/" + app + "/'))return;e.respondWith(caches.match(e.request,{ignoreSearch:true}).then(r=>r||fetch(e.request)))});")
srv, port = serve(root)
O = f'http://127.0.0.1:{port}'
INIT = "if(!localStorage.getItem('ss.settings'))localStorage.setItem('ss.settings',JSON.stringify({profile:'hoh'}));try{speechSynthesis.getVoices=()=>[{lang:'uk-UA',name:'uk',voiceURI:'uk'}]}catch(e){}"
KEYS = "caches.keys().then(k=>k.sort())"
def ready(pg):
    pg.wait_for_function("navigator.serviceWorker&&navigator.serviceWorker.controller", timeout=15000)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={'width': 360, 'height': 640})
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(O) else r.abort())
    ctx.add_init_script(INIT)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
    for app in NB:
        pg.goto(f'{O}/{app}/index.html'); pg.wait_for_timeout(300); pg.reload(); ready(pg)
    pg.goto(f'{O}/SeeSay/index.html'); pg.wait_for_timeout(500); pg.reload(); ready(pg); pg.wait_for_timeout(300)
    keys = pg.evaluate(KEYS)
    check(f'own cache seesay-v{VER}:/SeeSay/', f'seesay-v{VER}:/SeeSay/' in keys)
    check('neighbours’ caches in place', all(f'{v}:/{a}/' in keys for a, v in NB.items()))
    files = pg.evaluate(f"caches.open('seesay-v{VER}:/SeeSay/').then(c=>c.keys()).then(r=>r.map(x=>new URL(x.url).pathname).filter(x=>!x.includes('/lex/')).sort())")
    check('precache: page, help (v9), manifest, icons', files == sorted(['/SeeSay/', '/SeeSay/index.html', '/SeeSay/tools.js', '/SeeSay/mag.js', '/SeeSay/sett.js', '/SeeSay/help.js', '/SeeSay/manifest.json', '/SeeSay/icon-192.png', '/SeeSay/icon-512.png']))
    regs = pg.evaluate("navigator.serviceWorker.getRegistrations().then(r=>r.map(x=>new URL(x.scope).pathname).sort())")
    check('four registrations, one per folder', regs == ['/Govorim/', '/MyVoice/', '/SeeSay/', '/SpeechRehab/'])
    st = pg.evaluate("fetch('lex/uk.txt').then(r=>r.status)")
    pg.wait_for_timeout(300)
    check('lex/ fetched from the network and cached', st == 200 and pg.evaluate(f"caches.open('seesay-v{VER}:/SeeSay/').then(c=>c.match('/SeeSay/lex/uk.txt')).then(r=>!!r)"))
    m = pg.evaluate("fetch('manifest.json').then(r=>r.json())")
    sc = [s['url'] for s in m.get('shortcuts', [])]
    check('manifest: id /SeeSay/, start_url, scope, dark splash', m['id'] == '/SeeSay/' and m['start_url'] == './index.html' and m['scope'] == './' and m['background_color'] == '#12181F' and m['theme_color'] == '#12181F')
    check('manifest: 5 shortcuts conv/snd/say/sos/card', sc == ['./index.html?open=conv', './index.html?open=snd', './index.html?open=say', './index.html?open=sos', './index.html?open=card'])
    # офлайн
    ctx.set_offline(True)
    pg.goto(f'{O}/SeeSay/index.html'); pg.wait_for_timeout(500)
    check('offline: app opens', pg.locator('#main .tile').count() >= 3)
    pg.evaluate('helpOpen()'); pg.wait_for_timeout(200)
    check('offline: help from cache (help.js, v9)', pg.locator('#help details.hi').count() >= 20 and pg.locator('#help .hna').count() == 0)
    pg.evaluate('closeHelp()')
    pg.goto(f'{O}/SeeSay/index.html?open=card'); pg.wait_for_timeout(500)
    check('offline: shortcut ?open=card', pg.locator('#card').count() == 1)
    check('offline: lex from cache', pg.evaluate("fetch('lex/uk.txt').then(r=>r.ok).catch(()=>false)"))
    for app in NB:
        pg.goto(f'{O}/{app}/index.html'); pg.wait_for_timeout(300)
        check(f'offline: {app} opens by its own worker', pg.locator('#nb').inner_text() == app)
    ctx.set_offline(False)
    # обновление v1 → v2 (по номеру из файлов)
    nv = VER + 1
    sp = os.path.join(root, 'SeeSay', 'sw.js'); s = open(sp).read(); open(sp, 'w').write(re.sub(r"seesay-v\d+", f'seesay-v{nv}', s, count=1))
    ip = os.path.join(root, 'SeeSay', 'index.html'); s = open(ip).read(); open(ip, 'w').write(re.sub(r'const APP_VERSION = \d+', f'const APP_VERSION = {nv}', s, count=1))
    pg.goto(f'{O}/SeeSay/index.html'); ok = False
    for i in range(40):
        pg.wait_for_timeout(500)
        try:
            if pg.evaluate("typeof APP_VERSION!=='undefined'&&APP_VERSION") == nv: ok = True; break
        except Exception: pass
        if i in (15, 30): pg.reload()
    check(f'update to v{nv} from the first open (one reload)', ok)
    keys = pg.evaluate(KEYS)
    check('old own cache removed, new one in place', f'seesay-v{nv}:/SeeSay/' in keys and f'seesay-v{VER}:/SeeSay/' not in keys)
    check('neighbours’ caches still in place after update', all(f'{v}:/{a}/' in keys for a, v in NB.items()))
    # копия в другой папке
    pg.goto(f'{O}/copy/SeeSay/index.html'); pg.wait_for_timeout(500); pg.reload(); ready(pg); pg.wait_for_timeout(300)
    keys = pg.evaluate(KEYS)
    check('copy in /copy/SeeSay/: own cache, others untouched', f'seesay-v{VER}:/copy/SeeSay/' in keys and f'seesay-v{nv}:/SeeSay/' in keys)
    ctx.set_offline(True); pg.goto(f'{O}/copy/SeeSay/index.html'); pg.wait_for_timeout(500)
    check('copy offline', pg.locator('#main .tile').count() >= 3)
    pg.evaluate('helpOpen()'); pg.wait_for_timeout(200)
    check('copy offline: help works in another folder', pg.locator('#help details.hi').count() >= 20)
    ctx.close(); b.close()
check('no page errors', not errors)
if errors: print(errors[:5])
srv.shutdown()
sys.exit(0 if check.done() else 1)
