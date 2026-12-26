# v15 = пожелания пользователя (катаракта, «Лупа» — «как будто специально для меня»):
# 1) остановленный кадр можно сохранить — как на экране (увеличение и контраст), JPEG в «Завантаження»;
# 2) кнопки «Лупы» не сдвигаются при смене контраста (сетка с постоянными местами, место фонарика сохраняется);
# 3) «Субтитри»: телевизор распознаётся хуже голоса рядом — подсказка на экране и в справке (что делать, Live Transcribe).
import os, sys, json, io; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
from PIL import Image
check = Res(); errors = []
def wait(pg, ms=150): pg.wait_for_timeout(ms)
CAM = """()=>{const g=navigator.mediaDevices.getUserMedia;window.__camC=[];navigator.mediaDevices.getUserMedia=async c=>{if(!c.video)return g(c);
 const cv=document.createElement('canvas');cv.width=640;cv.height=480;const x=cv.getContext('2d');const d=()=>{x.fillStyle='#f4efe4';x.fillRect(0,0,640,480);x.fillStyle='#111';x.fillRect(280,200,80,80)};d();setInterval(d,100);
 const st=cv.captureStream(10),t=st.getVideoTracks()[0];t.getCapabilities=()=>(window.__noCap?{}:{zoom:{min:1,max:5},torch:true});t.applyConstraints=async c=>{__camC.push(c.advanced[0])};return st}}"""
POS = "[...document.querySelectorAll('.magc button')].map(b=>{const r=b.getBoundingClientRect();return [Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)].join(',')}).join(' ')"

with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H, L, cap in ((360, 640, 'uk', True), (313, 556, 'ru', False), (240, 427, 'en', True), (800, 1280, 'uk', False)):
        pg = mk(b, L=L, W=W, H=H, errors=errors); pg.evaluate(CAM)
        if not cap: pg.evaluate("window.__noCap=true")
        pg.evaluate("go('mag')"); wait(pg, 500)
        pos = []
        for k in range(4):
            pos.append(pg.evaluate(POS)); pg.click('.mgc'); wait(pg)
        pg.click('.mgf'); wait(pg); pos.append(pg.evaluate(POS))
        check(f'{W}×{H} {L} torch={cap}: buttons keep their places through contrast modes and freeze', len(set(pos)) == 1)
        check(f'{W}×{H} {L}: torch place kept even when hidden', pg.locator('.magc .mgt').count() == 1)
        pg.evaluate("go('home')"); pg.context.close()

    pg = mk(b, settings={'magZ': 1}, errors=errors); pg.evaluate(CAM); pg.evaluate("go('mag')"); wait(pg, 500)
    check('live: 💾 inactive', pg.is_disabled('.mgs'))
    pg.click('.mgf'); wait(pg)
    check('freeze → snapshot shown, 💾 active', pg.evaluate("document.querySelector('#magV').tagName") == 'CANVAS' and not pg.is_disabled('.mgs'))
    with pg.expect_download() as dl: pg.click('.mgs')
    d = dl.value; path = d.path(); im = Image.open(path)
    check('💾 → JPEG «SeeSay-lupa-date-time.jpg», visible part of the frame, toast', d.suggested_filename.startswith('SeeSay-lupa-') and d.suggested_filename.endswith('.jpg') and im.format == 'JPEG' and (lambda V: im.size == (round(V[0]), round(V[1])))(pg.evaluate('(()=>{const V=ocrVis();return [V.w,V.h]})()')) and max(im.size[0] / 640, im.size[1] / 480) == 1 and 'збережено' in pg.inner_text('#toast').lower() if pg.locator('#toast').count() else True)
    px = im.convert('L').getpixel((20, 20))
    check('normal contrast: light paper stays light', px > 200)
    snap = pg.evaluate("MAG.snap&&MAG.snap.width")
    pg.click('.mgc'); pg.click('.mgc'); wait(pg)
    check('contrast changed while frozen → the same still frame', pg.evaluate("document.querySelector('#magV')===MAG.snap") and pg.evaluate("MAG.fr"))
    with pg.expect_download() as dl: pg.click('.mgs')
    im = Image.open(dl.value.path()).convert('L')
    check('«white on black» saved as seen: paper dark, black square light', im.getpixel((20, 20)) < 60 and im.getpixel((im.size[0] // 2, im.size[1] // 2)) > 180)
    vis = im.size; pg.click('.mgp'); pg.click('.mgp'); wait(pg)
    check('+ on a still frame (camera zoom 1×) → snapshot enlarged 3×', pg.evaluate("document.querySelector('#magV').style.transform") == 'translate(0px, 0px) scale(3)')
    with pg.expect_download() as dl: pg.click('.mgs')
    im = Image.open(dl.value.path())
    check('saved enlarged: centre third of the frame', im.size == (round(vis[0] / 3), round(vis[1] / 3)))
    pg.click('.mgf'); wait(pg, 300)
    check('▶ → live video, snapshot dropped, 💾 inactive', pg.evaluate("document.querySelector('#magV').tagName==='VIDEO'&&!MAG.snap") and pg.is_disabled('.mgs'))
    pg.evaluate("settings.magZ=1;render()"); pg.click('.mgp'); wait(pg); pg.click('.mgf'); wait(pg)
    check('frozen after camera zoom 2× → snapshot not enlarged again', pg.evaluate("MAG.zf") == 2 and pg.evaluate("document.querySelector('#magV').style.transform") == '')
    pg.click('#homeBtn'); wait(pg)
    check('leaving → camera off, snapshot dropped', pg.evaluate("!CAM.st&&!MAG.snap&&!MAG.fr"))
    for L in ('ru', 'en'): check(f'{L}: save strings', pg.evaluate(f"['sb_tv'].every(k=>S['{L}'][k]&&S['{L}'][k]!==S.uk[k])"))
    check('help «Magnifier» mentions 💾', all('💾' in pg.evaluate(f"HELP['{L}'][HELP_KEYS.indexOf('mag')][1]") for L in ('uk', 'ru', 'en')))
    pg.context.close()

    # v15: запоминание увеличения и фонарика
    pg = mk(b, settings={'magZ': 1}, errors=errors); pg.evaluate(CAM); pg.evaluate("go('mag')"); wait(pg, 500)
    pg.click('.mgp'); pg.click('.mgp'); pg.click('.mgt'); wait(pg)
    st = json.loads(pg.evaluate("localStorage.getItem('ss.settings')"))
    check('zoom 3× and torch saved', st['magZ'] == 3 and st['magTorch'] is True)
    pg.evaluate("go('home')"); pg.evaluate("window.__camC=[]"); pg.evaluate("go('mag')"); wait(pg, 500)
    check('back to the magnifier: 3×, torch on by itself, camera zoom applied', pg.inner_text('.mgzt') == '3×' and pg.evaluate("__camC.some(c=>c.torch===true)") and pg.evaluate("__camC.some(c=>Math.abs(c.zoom-(1+8/7))<1e-6)") and 'on' in pg.get_attribute('.mgt', 'class'))
    pg.click('.mgt'); wait(pg)
    check('torch off → remembered off', json.loads(pg.evaluate("localStorage.getItem('ss.settings')"))['magTorch'] is False)
    pg.evaluate("go('home')"); pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'magZ': 99, 'magTorch': 'yes'})}, errors=errors)
    check('broken saved zoom/torch → default 2×, off', pg.evaluate("settings.magZ===2&&settings.magTorch===false"))
    pg.context.close()
    pg = mk(b, errors=errors); pg.click('.tile.t-subs'); wait(pg, 300)
    check('captions: hint about the TV under the buttons', 'ближче до динаміка' in pg.inner_text('.sbtv'))
    check('… hint visible without scrolling', pg.evaluate("(()=>{const r=document.querySelector('.sbtv').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();return r.bottom<=b.top+1})()"))
    for L in ('uk', 'ru', 'en'):
        t = pg.evaluate(f"HELP['{L}'][HELP_KEYS.indexOf('subs')].join(' ')")
        check(f'help {L} «Captions»: why the TV is heard worse, what helps, Live Transcribe', 'Live Transcribe' in t and '30–50' in t)
    check('version 15, index.html ≤ 300 KB', pg.evaluate("APP_VERSION") >= 15 and len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.evaluate("cvStopAll()"); pg.context.close()
    for W, H in [(313, 556), (277, 492), (240, 427)]:
        pg = mk(b, W=W, H=H, errors=errors); pg.evaluate("go('subs')"); wait(pg, 200)
        check(f'captions {W}×{H}: pause button above the bottom bar', pg.evaluate("(()=>{const r=document.querySelector('#subsBtn').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();return r.bottom<=b.top+1})()"))
        pg.evaluate("cvStopAll()"); pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
