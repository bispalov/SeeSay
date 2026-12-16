# v14 = 🔍 «Лупа»: задняя камера, увеличение 1–8× (zoom камеры или цифровое), контраст (обычно / чётко / белое на чёрном),
# стоп-кадр, фонарик (если умеет камера), камера выключается при уходе. Камера в тестах — холст с текстом (captureStream).
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(e.closest('.magw'))return;if(r.right>W+1.5||r.left<-1.5)bad.push('out:'+(e.id||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
CAM = """()=>{const g=navigator.mediaDevices.getUserMedia;window.__cam=0;window.__camC=[];window.__camQ=null;navigator.mediaDevices.getUserMedia=async c=>{if(!c.video)return g(c);if(window.__camDeny)throw new DOMException('no','NotAllowedError');window.__cam++;window.__camQ=c;
 const cv=document.createElement('canvas');cv.width=640;cv.height=480;const x=cv.getContext('2d');x.fillStyle='#f4efe4';x.fillRect(0,0,640,480);x.fillStyle='#222';x.font='bold 34px serif';x.fillText('Парацетамол 500 мг',60,180);
 const st=cv.captureStream(10),t=st.getVideoTracks()[0];window.__camT=t;t.getCapabilities=()=>(window.__noCap?{}:{zoom:{min:1,max:5},torch:true});t.applyConstraints=async c=>{__camC.push(c.advanced[0])};return st}}"""
check = Res(); errors = []
def wait(pg, ms=100): pg.wait_for_timeout(ms)
SETS = lambda p, **k: {'ss.settings': json.dumps(dict(profile=p, **k))}

with sync_playwright() as p:
    b = p.chromium.launch()
    for prof in ('hoh', 'deaf', 'mute', 'both', 'simple'):
        pg = mk(b, ls={'ss.settings': None}, errors=errors)
        pg.evaluate(f"settings.profile='{prof}';Object.assign(settings,{{tiles:Object.assign({{}},DEF.tiles,PROFILES['{prof}'].tiles),order:PROFILES['{prof}'].order.slice()}});saveSettings();render()"); wait(pg)
        check(f'profile {prof}: 🔍 off by default, last in the order', pg.locator('.tile.t-mag').count() == 0 and pg.evaluate("settings.order.slice(-1)[0]") == 'mag')
        pg.context.close()
    pg = mk(b, ls=SETS('hoh', tiles={'conv': 1}), errors=errors)
    check('existing user: 🔍 off', pg.evaluate("settings.tiles.mag") == 0)
    pg.click('#tileEdit'); wait(pg); pg.click('.tile.t-mag .tmv'); pg.click('.tedone'); wait(pg)
    check('turned on in «✏️ Arrange tiles» → tile on home', pg.locator('.tile.t-mag').count() == 1)
    pg.evaluate(CAM); pg.click('.tile.t-mag'); wait(pg, 500)
    check('screen: back camera asked, live video, 1×', pg.evaluate("__cam") == 1 and pg.evaluate("__camQ.video.facingMode.ideal") == 'environment' and pg.evaluate("!!document.querySelector('#magV').srcObject&&!document.querySelector('#magV').paused") and pg.inner_text('.mgzt') == '1×')
    check('− inactive at 1×; freeze active', pg.is_disabled('.mgm') and not pg.is_disabled('.mgf'))
    pg.click('.mgp'); wait(pg)
    check('+ → 2×, camera zoom used (1 + 1/7 of its range)', pg.inner_text('.mgzt') == '2×' and abs(pg.evaluate("__camC.slice(-1)[0].zoom") - (1 + 4 / 7)) < 1e-6 and pg.evaluate("document.querySelector('#magV').style.transform") == '')
    for _ in range(7): pg.click('.mgp') if not pg.is_disabled('.mgp') else None
    check('up to 8× (camera max), + inactive', pg.inner_text('.mgzt') == '8×' and pg.is_disabled('.mgp') and pg.evaluate("__camC.slice(-1)[0].zoom") == 5)
    cls = []
    for _ in range(3):
        cls.append(pg.get_attribute('#magV', 'class')); pg.click('.mgc'); wait(pg)
    check('contrast: normal → sharp → white on black → normal, saved', cls == ['magv mc0', 'magv mc1', 'magv mc2'] and pg.get_attribute('#magV', 'class') == 'magv mc0' and pg.evaluate("JSON.parse(localStorage.getItem('ss.settings')).magC") == 0)
    pg.click('.mgc'); pg.click('.mgc'); wait(pg)
    check('white on black: inverted grey filter', 'invert(1)' in pg.evaluate("getComputedStyle(document.querySelector('#magV')).filter") and '● Біле на чорному' == pg.inner_text('.mgc'))
    check('zoom kept after redraw', pg.inner_text('.mgzt') == '8×' and pg.evaluate("__camC.slice(-1)[0].zoom") == 5)
    pg.click('.mgf'); wait(pg, 300)
    check('⏸ freeze → still frame (snapshot), button «▶ Live»', pg.evaluate("document.querySelector('#magV').tagName") == 'CANVAS' and pg.inner_text('.mgf') == '▶ Далі' and 'on' in pg.get_attribute('.mgf', 'class'))
    pg.click('.mgf'); wait(pg, 300)
    check('▶ → live again', pg.evaluate("document.querySelector('#magV').tagName==='VIDEO'&&!document.querySelector('#magV').paused"))
    check('🔦 shown when the camera can', pg.evaluate("getComputedStyle(document.querySelector('.mgt')).visibility") == 'visible')
    pg.click('.mgt'); wait(pg)
    check('🔦 → torch on', pg.evaluate("__camC.some(c=>c.torch===true)") and 'on' in pg.get_attribute('.mgt', 'class'))
    pg.click('#homeBtn'); wait(pg, 200)
    check('leaving the screen turns the camera off', pg.evaluate("__camT.readyState") == 'ended' and pg.evaluate("MAG.st===null"))
    pg.evaluate("window.__noCap=true"); pg.click('.tile.t-mag'); wait(pg, 500)
    check('camera without zoom/torch: 🔦 hidden (its place kept)', pg.evaluate("getComputedStyle(document.querySelector('.mgt')).visibility") == 'hidden')
    pg.evaluate("MAG.z=1;render()"); pg.click('.mgp'); pg.click('.mgp'); wait(pg)
    check('… digital zoom: video scaled 3×', pg.evaluate("document.querySelector('#magV').style.transform") == 'scale(3)')
    pg.evaluate("history.back()"); wait(pg, 300)
    check('«Back» → home, camera off', pg.evaluate("scr") == 'home' and pg.evaluate("MAG.st===null"))
    pg.context.close()
    pg = mk(b, ls=SETS('hoh', magC=7), errors=errors); pg.evaluate("go('mag')"); wait(pg, 400)
    check('no camera (default test phone) → message, freeze inactive; broken contrast → normal', 'Камери не знайдено' in pg.inner_text('.magw') and pg.is_disabled('.mgf') and pg.evaluate("settings.magC") == 0)
    pg.evaluate("go('home')"); pg.evaluate(CAM); pg.evaluate("window.__camDeny=true"); pg.evaluate("go('mag')"); wait(pg, 400)
    check('permission denied → explains how to allow', 'Немає дозволу на камеру' in pg.inner_text('.magw'))
    pg.click('#helpBtn'); wait(pg)
    check('help on the screen: magnifier', pg.evaluate("[...document.querySelectorAll('#help details.hi')].map(d=>d.dataset.k).join()") == 'mag' and 'катаракті' in pg.inner_text('#help'))
    check('help: same length in all languages, item after «Today»', pg.evaluate("['uk','ru','en'].every(L=>HELP[L].length===HELP_KEYS.length)&&HELP_KEYS.indexOf('mag')===HELP_KEYS.indexOf('today')+1&&HELP.ru[HELP_KEYS.indexOf('mag')][0].startsWith('🔍')"))
    for L in ('ru', 'en'): check(f'{L}: strings and tour', pg.evaluate(f"Object.keys(S.uk).filter(k=>/^mg_/.test(k)||['t_mag','d_mag'].includes(k)).every(k=>S['{L}'][k]&&(S['{L}'][k]!==S.uk[k]||k==='t_mag'||k==='mg_fr'))&&S['{L}'].tr.mag.length===4"))
    check('version ≥ 14, index.html ≤ 300 KB', pg.evaluate("APP_VERSION") >= 14 and len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()

    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors); pg.evaluate(CAM)
            over, dark = [], []
            for name, js in (('live', "go('mag')"), ('inv', "settings.magC=2;MAG.fr=true;render()"), ('nocam', "go('home');window.__camDeny=true;go('mag')")):
                pg.evaluate(js); wait(pg, 400)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if name == 'live': vis = pg.evaluate("(()=>{const r=document.querySelector('.magc').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();return r.bottom<=b.top+1})()")
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v14_{name}_{L}_{W}.png'))
            check(f'layout v14 {W}×{H} {L}: no overflow, controls visible' + ('' if not over else f' {over[:2]}'), not over and vis)
            check(f'dark theme v14 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.evaluate("go('home')"); pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
