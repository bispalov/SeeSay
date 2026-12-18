# v16 = пожелание пользователя: «Лупа» на весь экран и обратно (⛶ / ⤡), кнопки внизу поверх, режим запоминается,
# «Назад» сначала выходит из полного экрана.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
CAM = """()=>{const g=navigator.mediaDevices.getUserMedia;window.__camC=[];navigator.mediaDevices.getUserMedia=async c=>{if(!c.video)return g(c);
 const cv=document.createElement('canvas');cv.width=640;cv.height=480;const x=cv.getContext('2d');x.fillStyle='#f4efe4';x.fillRect(0,0,640,480);
 const st=cv.captureStream(10),t=st.getVideoTracks()[0];t.getCapabilities=()=>({zoom:{min:1,max:5},torch:true});t.applyConstraints=async c=>{__camC.push(c.advanced[0])};return st}}"""
check = Res(); errors = []
def wait(pg, ms=200): pg.wait_for_timeout(ms)
TOP = "(()=>{const e=document.elementFromPoint(innerWidth/2,5);return !!(e&&e.closest('.magbox'))})()"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = mk(b, errors=errors); pg.evaluate(CAM); pg.evaluate("go('mag')"); wait(pg, 500)
    check('⛶ button in the second row, normal view', pg.inner_text('.mgx') == '⛶' and pg.get_attribute('.mgx', 'aria-label') == 'На весь екран' and not pg.evaluate(TOP))
    pg.evaluate("()=>{window.__fsReq=0;document.documentElement.requestFullscreen=()=>{__fsReq++;return Promise.resolve()}}")
    pg.click('.mgx'); wait(pg)
    check('v17: no browser full-screen request (Chrome would show its «how to exit» message)', pg.evaluate('__fsReq') == 0)
    r = pg.evaluate("(()=>{const r=document.querySelector('.magbox').getBoundingClientRect();return [r.x,r.y,r.width,r.height,innerWidth,innerHeight]})()")
    check('⛶ → picture and buttons cover the whole screen (header and bottom bar hidden)', r[0] == 0 and r[1] == 0 and r[2] == r[4] and r[3] == r[5] and pg.evaluate(TOP) and pg.evaluate("(()=>{const e=document.elementFromPoint(innerWidth/2,innerHeight-3);return !!(e&&e.closest('.magbox'))})()"))
    check('picture bigger than before, buttons visible at the bottom', pg.evaluate("document.querySelector('.magw').getBoundingClientRect().height") > 400 and pg.evaluate("(()=>{const r=document.querySelector('.magr').getBoundingClientRect();return r.bottom<=innerHeight})()"))
    check('button becomes ⤡ «Leave full screen», mode saved', pg.inner_text('.mgx') == '⤡' and pg.get_attribute('.mgx', 'aria-label') == 'Вийти з повного екрана' and json.loads(pg.evaluate("localStorage.getItem('ss.settings')"))['magFs'] is True)
    pg.click('.mgp'); pg.click('.mgc'); pg.click('.mgf'); wait(pg)
    check('zoom, contrast and still frame work in full screen', pg.inner_text('.mgzt') == '2×' and pg.evaluate("document.querySelector('#magV').tagName") == 'CANVAS' and pg.evaluate("!!document.querySelector('.magbox.fs')"))
    pg.click('.mgf'); wait(pg)
    pg.evaluate("go('home')"); pg.evaluate("go('mag')"); wait(pg, 500)
    check('next visit opens in full screen (remembered)', pg.evaluate(TOP))
    pg.evaluate("history.back()"); wait(pg, 300)
    check('«Back» → out of full screen, still the magnifier, camera on', pg.evaluate("scr") == 'mag' and not pg.evaluate(TOP) and pg.evaluate("!!MAG.st") and not pg.evaluate("settings.magFs"))
    pg.click('.mgx'); wait(pg); pg.click('.mgx'); wait(pg)
    check('⤡ → normal view', not pg.evaluate(TOP) and pg.inner_text('.mgx') == '⛶')
    pg.evaluate("history.back()"); wait(pg, 300)
    check('second «Back» → home, camera off', pg.evaluate("scr") == 'home' and pg.evaluate("MAG.st===null"))
    pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'magFs': 'x'})}, errors=errors)
    check('broken saved value → normal view', pg.evaluate("settings.magFs") is False)
    for L in ('ru', 'en'): check(f'{L}: strings', pg.evaluate(f"['mg_fs1','mg_fs0'].every(k=>S['{L}'][k]&&S['{L}'][k]!==S.uk[k])"))
    check('help «Magnifier» mentions ⛶ in all languages', all('⛶' in pg.evaluate(f"HELP['{L}'][HELP_KEYS.indexOf('mag')][1]") for L in ('uk', 'ru', 'en')))
    check('version ≥ 16, index.html ≤ 300 KB', pg.evaluate("APP_VERSION") >= 16 and len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, ls={'ss.settings': json.dumps({'profile': 'hoh', 'magFs': True, 'magC': 2})}, errors=errors); pg.evaluate(CAM); pg.evaluate("go('mag')"); wait(pg, 400)
            bad = pg.evaluate("[...document.querySelectorAll('.magc button')].filter(b=>{const r=b.getBoundingClientRect();return r.right>innerWidth+1||r.bottom>innerHeight+1||r.left<-1||b.scrollWidth>b.clientWidth+2}).map(b=>b.className)")
            f = pg.evaluate(AUDIT)
            check(f'full screen {W}×{H} {L}: all buttons on screen and readable, picture ≥ 45% of height' + (f' {bad}' if bad else ''), not bad and pg.evaluate("document.querySelector('.magw').getBoundingClientRect().height") >= H * 0.45)
            check(f'dark theme {W}×{H} {L}: 0 findings' + (f' {f[:2]}' if f else ''), not f)
            if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v16_fs_{L}_{W}.png'))
            pg.evaluate("go('home')"); pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
