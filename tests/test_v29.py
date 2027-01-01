# v29 = «Лупа» такая же, как в SeeColor (mag.js): касание → фокус и самый чёткий стоп-кадр, сдвиг кадра пальцем, 🖼 снимок из галереи,
# 📖 чтение текста (рамка, настоящий Tesseract), настройки ⚙️ → «Лупа», ручной фокус, выбор камеры. Камера — холст с текстом.
import os, sys, json, io; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
from PIL import Image
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
CAM = """()=>{const g=navigator.mediaDevices.getUserMedia;window.__cam=0;window.__camC=[];window.__camQ=[];navigator.mediaDevices.getUserMedia=async c=>{if(!c.video)return g(c);window.__cam++;__camQ.push(c.video);
 await new Promise(r=>setTimeout(r,20));if(window.__camDeny||c.video.deviceId)throw new DOMException('no',window.__camDeny?'NotAllowedError':'OverconstrainedError');
 const cv=document.createElement('canvas');cv.width=720;cv.height=960;const x=cv.getContext('2d');const d=()=>{x.fillStyle='#f4efe4';x.fillRect(0,0,720,960);x.fillStyle='#222';x.font='bold 54px sans-serif';x.textAlign='center';x.fillText('МОЛОКО СВІЖЕ',360,450);x.fillText('Їжак і гудзик',360,540)};d();const iv=setInterval(d,60);
 const st=cv.captureStream(15),t=st.getVideoTracks()[0],sp=t.stop.bind(t);t.stop=()=>{clearInterval(iv);sp()};
 t.getCapabilities=()=>({torch:true,focusMode:['continuous','single-shot','manual'],focusDistance:{min:.05,max:2,step:.01}});t.getSettings=()=>({focusDistance:1});t.applyConstraints=async c=>{__camC.push(c.advanced[0])};return st};
 navigator.mediaDevices.enumerateDevices=async()=>[{kind:'videoinput',deviceId:'main',label:'camera 0, facing back'},{kind:'videoinput',deviceId:'macro',label:'camera 2, facing back'},{kind:'videoinput',deviceId:'f',label:'camera 1, facing front'}]}"""
TESS = """()=>{window.Tesseract={createWorker:async()=>({setParameters:async()=>{},terminate:async()=>{},recognize:async()=>({data:{blocks:[{paragraphs:[{lines:[{text:'Молоко свіже, 2,5 % жиру',confidence:95,bbox:{x0:0,y0:0,x1:500,y1:40}}]}]}]}})})}}"""
HAVE = {'ss.ocr': json.dumps({'core': True, 'l': ['uk', 'ru', 'en']})}
check = Res(); errors = []
def wait(pg, ms=200): pg.wait_for_timeout(ms)
def opened(b, **k):
    pg = mk(b, errors=errors, **k); pg.evaluate(CAM); pg.evaluate("go('mag')"); wait(pg, 500); return pg
box = lambda pg: pg.evaluate("(()=>{const r=document.querySelector('.magw').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
with sync_playwright() as p:
    b = p.chromium.launch()
    # касание → фокус → серия → стоп-кадр
    pg = opened(b); B = box(pg)
    check('continuous autofocus asked; new user starts at 2×', pg.evaluate("__camC.some(c=>c.focusMode==='continuous')") and pg.inner_text('.mgzt') == '2×')
    pg.mouse.click(B[0] + B[2] * .4, B[1] + B[3] * .5); wait(pg, 300)
    check('tap → focus there, ring', pg.evaluate("__camC.some(c=>c.focusMode==='single-shot')") and pg.locator('.fring.hold').count() == 1 and not pg.evaluate('MAG.fr'))
    wait(pg, 1700)
    check('… then the sharpest of several frames is frozen, camera off', pg.evaluate("MAG.fr&&MAG.bn>=5&&document.querySelector('#magV').tagName==='CANVAS'&&!CAM.st"))
    # сдвиг увеличенного кадра
    pg.click('.mgp'); wait(pg); pg.mouse.move(B[0] + 200, B[1] + 200); pg.mouse.down(); pg.mouse.move(B[0] + 160, B[1] + 170, steps=4); pg.mouse.up()
    check('enlarged still frame follows the finger', pg.evaluate("[MAG.px,MAG.py]") == [-40, -30] and pg.evaluate("document.querySelector('#magV').style.transform") == 'translate(-40px, -30px) scale(3)')
    pg.mouse.move(B[0] + 20, B[1] + 20); pg.mouse.down(); pg.mouse.move(B[0] + 2000, B[1] + 2000, steps=4); pg.mouse.up()
    check('… not beyond its edges', abs(pg.evaluate("MAG.px") - B[2]) < 1 and pg.evaluate("Math.round(ocrVis().x)") >= 0)
    check('page zoom guard does not take the drag away (touch-action none)', pg.evaluate("getComputedStyle(document.querySelector('#magV')).touchAction") == 'none')
    pg.click('.mgf'); wait(pg, 500)
    check('▶ Camera → live again', pg.evaluate("!!CAM.st&&document.querySelector('#magV').tagName==='VIDEO'"))
    # первое чтение: рамка → вопрос о загрузке
    pg.click('#magOcr'); wait(pg)
    check('📖 → frame to mark the text', pg.locator('#selBox').count() == 1 and pg.locator('#olSel button').count() == 4)
    pg.evaluate("history.back()"); wait(pg)
    check('«Back» → out of the frame, still the magnifier', pg.locator('#selBox').count() == 0 and pg.evaluate("scr") == 'mag')
    pg.click('#magOcr'); wait(pg); pg.click('#selRead'); wait(pg)
    check('first time: asks before downloading, with the size', pg.locator('#ocrGo').count() == 1 and '11,8' in pg.inner_text('#ocrM') and pg.evaluate("!window.Tesseract"))
    pg.evaluate("history.back()"); wait(pg)
    check('«Back» closes the window', pg.locator('#ocrM').count() == 0 and pg.evaluate("scr") == 'mag')
    # само чтение
    pg.click('.mgm'); pg.click('.mgm'); pg.click('.mgf'); wait(pg, 500); pg.click('#magOcr'); wait(pg); pg.click('#selAll'); wait(pg); pg.evaluate("window.__spoken=[]"); pg.click('#ocrGo'); pg.wait_for_selector('#ocrTx, .ocrnone', timeout=90000)
    tx = pg.evaluate('OCR.text'); check(f'text read: {tx!r}', 'МОЛОКО' in tx.upper() and 'ґудзик' in tx.lower().replace('гудзик', 'ґудзик'))
    wait(pg); check('… aloud by itself', any('МОЛОКО' in x.upper() for x in pg.evaluate('__spoken')))
    pg.click('#ocrM .ocrbar button:has-text("A+")'); check('A+ → larger, saved', pg.evaluate("settings.ocrFs") == 32)
    pg.screenshot(path=os.path.join(OUT, 'v29_text.png'))
    pg.evaluate("history.back()"); wait(pg)
    pg.evaluate("OCR.speaking=true;window.__c=0;speechSynthesis.cancel=()=>{__c++};go('home')"); check('leaving → voice stopped, camera off, frame dropped', pg.evaluate("__c>0&&!OCR.speaking&&!CAM.st&&!MAG.snap"))
    # копия данных не переносит отметку о загрузке
    pg.evaluate("()=>{const o=URL.createObjectURL.bind(URL);URL.createObjectURL=x=>{window.__b=x;return o(x)}}"); pg.evaluate('backupSave()'); wait(pg)
    check('backup has no «downloaded» mark', pg.evaluate("__b.text().then(t=>!('ss.ocr' in JSON.parse(t).data)&&'ss.settings' in JSON.parse(t).data)") and pg.evaluate("!!localStorage.getItem('ss.ocr')"))
    pg.evaluate("settOpen('mag')"); wait(pg); pg.click('#ocrDel'); pg.click('#stYes'); wait(pg, 400)
    check('⚙️ → Magnifier: delete the reading data', pg.locator('#ocrDel').count() == 0 and pg.evaluate("JSON.parse(localStorage.getItem('ss.ocr')).core") is False)
    pg.context.close()
    # рамка на части кадра
    pg = opened(b, ls=HAVE, settings={'magZ': 1, 'ocrAuto': False}); pg.click('.mgf'); wait(pg); pg.click('#magOcr'); wait(pg)
    q = pg.evaluate("(()=>{const V=ocrVis().win,r=document.querySelector('#selOv').getBoundingClientRect(),f=(x,y)=>[r.x+(x-V.x)/V.w*r.width,r.y+(y-V.y)/V.h*r.height];return [f(130,490),f(590,565)]})()")
    pg.evaluate("MAG.sel={x:.02,y:.02,w:.1,h:.1}"); pg.mouse.move(*q[0]); pg.mouse.down(); pg.mouse.move(*q[1], steps=5); pg.mouse.up(); pg.click('#selRead'); pg.wait_for_selector('#ocrTx, .ocrnone', timeout=90000)
    tx = pg.evaluate('OCR.text'); check(f'marked area only: {tx!r}', 'зик' in tx and 'МОЛОКО' not in tx.upper())
    check('reading aloud off → silent, button «🔊 Прочитати»', pg.evaluate('!OCR.speaking') and pg.inner_text('#ocrSay') == '🔊 Прочитати')
    pg.click('#ocrM .mh .x'); wait(pg)
    # снимок из галереи
    im = io.BytesIO(); Image.new('RGB', (900, 300), '#eee').save(im, 'PNG')
    with pg.expect_file_chooser() as fc: pg.click('#magOpen')
    fc.value.set_files({'name': 'a.png', 'mimeType': 'image/png', 'buffer': im.getvalue()}); wait(pg, 500)
    check('🖼 picture → still frame, whole picture visible, 1×', pg.evaluate("MAG.fr&&MAG.fit&&MAG.snap.width===900&&Math.round(ocrVis().w)===900&&Math.round(ocrVis().h)===300") and pg.inner_text('.mgzt') == '1×')
    pg.context.close()
    # отказ в камере: сообщение и никаких повторов по кругу
    pg = mk(b, errors=errors); pg.evaluate(CAM); pg.evaluate("window.__camDeny=true;go('mag')"); wait(pg, 700)
    check('camera denied → message, asked once', 'Немає дозволу' in pg.inner_text('.magw') and pg.evaluate('__cam') == 1 and pg.is_disabled('#magOcr'))
    pg.evaluate("window.__camDeny=false;go('home');go('mag')"); wait(pg, 500); check('… allowed later → works on the next visit', pg.evaluate("!!CAM.st&&!CAM.err"))
    pg.evaluate("window.__camDeny=true;go('home');go('mag')"); wait(pg, 300); pg.evaluate("window.__camDeny=false;document.dispatchEvent(new Event('visibilitychange'))"); wait(pg, 500); check('… allowed in the phone settings, back to the app → works', pg.evaluate("!!CAM.st&&!CAM.err")); pg.context.close()
    # настройки
    pg = opened(b); pg.click('#setBtn'); wait(pg, 300)
    check('⚙️ from the magnifier opens «Лупа»', pg.locator('#sett .st-b[data-p=mag]').count() == 1 and pg.evaluate("[...document.querySelector('#setMagCam').options].map(o=>o.value).join()") == ',main,macro')
    pg.check('#setMagMF'); pg.uncheck('#setMagTap'); pg.select_option('#setMagCam', 'macro'); pg.uncheck('#setOcrSel'); pg.evaluate("history.back()"); wait(pg, 250); pg.evaluate("history.back()"); wait(pg, 700)
    check('chosen camera unavailable → the main one, no error', pg.evaluate("__camQ.some(v=>v.deviceId&&v.deviceId.exact==='macro')&&!!CAM.st&&!CAM.err"))
    pg.evaluate("window.__camC=[];const r=document.querySelector('#magFocus input');r.value=.1;r.dispatchEvent(new Event('input'))")
    check('manual focus slider', pg.evaluate("__camC.some(c=>c.focusMode==='manual'&&Math.abs(c.focusDistance-.1)<.011)"))
    B = box(pg); pg.mouse.click(B[0] + 50, B[1] + 50); wait(pg, 1800); check('tap only focuses when switched so', not pg.evaluate('MAG.fr')); pg.context.close()
    for prof, v in (('hoh', True), ('deaf', False), ('mute', True), ('both', False), ('simple', True)):
        pg = mk(b, ls={'ss.settings': json.dumps({'profile': prof})}, errors=errors); check(f'{prof}: read aloud right away = {v}', pg.evaluate("settings.ocrAuto") is v); pg.context.close()
    # раскладка
    for W, H, L, ts, th in ((360, 640, 'uk', 'm', 'dark'), (360, 640, 'ru', 'xl', 'light'), (240, 427, 'uk', 'xl', 'dark'), (240, 427, 'ru', 'xl', 'dark'), (240, 427, 'en', 'm', 'light'), (240, 560, 'uk', 'xl', 'light'), (640, 360, 'uk', 'm', 'dark')):
        pg = opened(b, L=L, W=W, H=H, theme=th, ls=HAVE | {'ss.settings': json.dumps({'profile': 'hoh', 'txt': ts, 'theme': th, 'magMF': True, 'ocrAuto': False})}); bad = []; pg.evaluate(TESS)
        for name, js in (('live', '1'), ('sel', "document.querySelector('#magOcr').click()"), ('text', "document.querySelector('#magOcr').click()"), ('sett', "document.querySelectorAll('.modal').forEach(x=>x.remove());settOpen('mag')")):
            if name == 'text': pg.evaluate('()=>{magBack();settings.ocrSel=false}')
            pg.evaluate(js); wait(pg, 600)
            o = pg.evaluate("(()=>{const W=innerWidth,b=[];document.querySelectorAll('.magbox button,.magbox input,.modal button,.modal select,.modal .ocrtx').forEach(e=>{const r=e.getBoundingClientRect();if(!r.width)return;if(r.left<-1||r.right>W+1||(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2))b.push((e.id||e.className)+':'+e.textContent.slice(0,14))});if(document.documentElement.scrollWidth>W)b.push('scroll');return b.slice(0,4)})()")
            if o: bad.append((name, o))
            if th == 'dark' and (f := pg.evaluate(AUDIT)): bad.append((name, 'dark', f[:2]))
            if name == 'text' and pg.locator('#ocrTx').count() != 1: bad.append('no text')
            if name in ('live', 'sel') and box(pg)[3] < 80: bad.append((name, 'picture', box(pg)[3]))
            pg.screenshot(path=os.path.join(OUT, f'v29_{name}_{L}_{W}x{H}_{ts}.png'))
        check(f'layout {W}×{H} {L} {ts} {th}' + (f' {bad}' if bad else ''), not bad); pg.context.close()
    MJ = open(os.path.join(APP, 'mag.js'), encoding='utf-8').read(); KS = [set(re.findall(r'(?<=[{,])(\w+):(?=["\[])', re.search(r'^' + L + r':\{.*$', MJ, re.M).group(0))) for L in ('uk', 'ru', 'en')]
    check(f'mag.js: the same {len(KS[0])} strings in three languages', len(KS[0]) > 60 and KS[0] == KS[1] == KS[2])
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
