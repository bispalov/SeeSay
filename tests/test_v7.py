# v7 = замечания пользователя по v6 (Bluetooth-наушники): лучше всего — микрофон телефона (громкая связь) + автоусиление;
# хуже всего — «Автоматично» (Chrome берёт микрофон наушников → режим звонка); после выключения флажков звук не возвращался.
# Проверяется: «Автоматично» при Bluetooth = микрофон телефона; если всё же открылся Bluetooth — сам переходит; перезапуск
# с паузой (не сразу); выбор запоминается и восстанавливается после перезапуска приложения, в т.ч. по названию при смене id;
# выбор виден до включения; режим звонка (≤ 16 кГц) — предупреждение; обработка браузера в «Що бачить телефон»; строки; вёрстка.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]')||e.closest('.qs'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(r.right>W+1.5||r.left<-1.5)bad.push('out:'+(e.id||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
check = Res(); errors = []
def wait(pg, ms=120): pg.wait_for_timeout(ms)
ST = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('ss.settings'))")
DEV = lambda sp='sp', bt='bt': f"window.__devs=[{{kind:'audioinput',label:'Default',deviceId:'default'}},{{kind:'audioinput',label:'Speakerphone',deviceId:'{sp}'}},{{kind:'audioinput',label:'Headset earpiece',deviceId:'ep'}},{{kind:'audioinput',label:'Bluetooth headset',deviceId:'{bt}'}}];0"
# дорожка микрофона с названием (как на телефоне) и настройками обработки по запросу
TRK = """(()=>{const g=navigator.mediaDevices.getUserMedia;navigator.mediaDevices.getUserMedia=async c=>{const s=await g(c);const t=s.getAudioTracks()[0];const id=c.audio&&c.audio.deviceId&&c.audio.deviceId.exact;
 const lab=id==='bt'?'Bluetooth headset':id==='sp'||id==='sp2'?'Speakerphone':id==='ep'?'Headset earpiece':(window.__autoLab||'Bluetooth headset');
 try{Object.defineProperty(t,'label',{configurable:true,get:()=>lab});const a=c.audio;t.getSettings=()=>({noiseSuppression:!!a.noiseSuppression,autoGainControl:!!a.autoGainControl})}catch(e){}return s}})()"""

with sync_playwright() as p:
    b = p.chromium.launch()
    # ===== 1. «Автоматично» при Bluetooth — микрофон телефона =====
    pg = mk(b, errors=errors); pg.evaluate(DEV()); pg.evaluate(TRK); pg.click('.tile.t-amp'); wait(pg, 300)
    check('microphone choice visible before turning on (names known)', pg.locator('#ampIn option').count() == 4 and 'мікрофон телефона' in pg.inner_text('#ampIn option >> nth=0'))
    pg.click('#ampBtn'); wait(pg, 500); pg.click('.amd summary'); wait(pg)
    check('automatic + Bluetooth headphones → phone microphone (speakerphone)', pg.evaluate("__gumC.audio.deviceId.exact") == 'sp' and pg.evaluate("AMP.on") and 'гучний' in pg.inner_text('.amd'))
    pg.click('#ampBtn'); wait(pg, 200); pg.context.close()

    pg = mk(b, errors=errors); pg.evaluate("window.__devs=[{kind:'audioinput',label:'',deviceId:'x'}];0"); pg.evaluate(TRK); pg.click('.tile.t-amp'); wait(pg, 200)
    g0 = pg.evaluate("__gum"); pg.evaluate(DEV()); pg.click('#ampBtn'); wait(pg, 120)
    # имена ещё не были видны при открытии экрана, но ampStart сам перечитывает список → сразу микрофон телефона
    check('names appear only now → still the phone microphone', pg.evaluate("__gumC.audio.deviceId&&__gumC.audio.deviceId.exact") == 'sp')
    pg.context.close()

    pg = mk(b, errors=errors); pg.evaluate("window.__devs=[{kind:'audioinput',label:'',deviceId:'x'}];0"); pg.evaluate(TRK); pg.click('.tile.t-amp'); wait(pg, 200)
    pg.evaluate("window.__devs=[{kind:'audioinput',label:'',deviceId:'x'}];navigator.mediaDevices.__e=navigator.mediaDevices.enumerateDevices;let n=0;navigator.mediaDevices.enumerateDevices=async()=>{n++;if(n>1)window.__devs="+json.dumps([{'kind':'audioinput','label':'Speakerphone','deviceId':'sp'},{'kind':'audioinput','label':'Bluetooth headset','deviceId':'bt'}])+";return navigator.mediaDevices.__e()};0")
    g0 = pg.evaluate("__gum"); pg.click('#ampBtn'); wait(pg, 600)
    check('Chrome opened the Bluetooth microphone anyway → switches to the phone microphone by itself, once', pg.evaluate("__gum") == g0 + 2 and pg.evaluate("__gumC.audio.deviceId.exact") == 'sp' and pg.evaluate("AMP.on"))
    pg.context.close()

    # ===== 2. Перезапуск с паузой (флажки и выбор) =====
    pg = mk(b, errors=errors); pg.evaluate(DEV()); pg.evaluate(TRK); pg.click('.tile.t-amp'); wait(pg, 200); pg.click('#ampBtn'); wait(pg, 400)
    pg.evaluate("AMP.rd=800"); g0 = pg.evaluate("__gum"); pg.check('#ampAgc'); wait(pg, 150)
    check('flag changed → microphone closed, pause «Switching…», button waits', pg.evaluate("!AMP.on&&!AMP.ctx&&AMP.rs") and 'Перемикаю мікрофон' in pg.inner_text('.sst') and pg.is_disabled('#ampBtn') and pg.evaluate("__gum") == g0)
    wait(pg, 1000)
    check('after the pause → reopened with auto gain, same phone microphone', pg.evaluate("AMP.on") and pg.evaluate("__gum") == g0 + 1 and pg.evaluate("__gumC.audio.autoGainControl") is True and pg.evaluate("__gumC.audio.deviceId.exact") == 'sp')
    pg.click('.amd summary'); wait(pg)
    check('«What the phone sees»: browser processing as the track reports it', 'Обробка браузера' in pg.inner_text('.amd') and '✔' in pg.inner_text('.amd').split('Обробка браузера')[1].split('\n')[0])
    pg.evaluate("AMP.rd=300"); pg.uncheck('#ampAgc'); wait(pg, 600)
    check('flag off → after the pause reopened without it', pg.evaluate("AMP.on") and pg.evaluate("__gumC.audio.autoGainControl") is False)
    pg.select_option('#ampIn', 'bt'); wait(pg, 100)
    check('microphone choice also restarts with a pause', pg.evaluate("AMP.rs") and not pg.evaluate("AMP.on"))
    wait(pg, 500)
    check('… then opens the chosen one', pg.evaluate("AMP.on") and pg.evaluate("__gumC.audio.deviceId.exact") == 'bt')
    pg.evaluate("AMP.rd=60"); pg.select_option('#ampIn', 'sp'); wait(pg, 400)
    s = ST(pg); check('choice saved with its name', s['ampIn'] == 'sp' and s['ampInL'] == 'Speakerphone')
    pg.check('#ampAgc'); wait(pg, 400)
    ls = {k: pg.evaluate(f"localStorage.getItem('{k}')") for k in ('ss.settings',)}
    pg.context.close()

    # ===== 3. Восстановление после перезапуска приложения =====
    pg = mk(b, ls=ls, errors=errors); pg.evaluate(DEV()); pg.evaluate(TRK); pg.click('.tile.t-amp'); wait(pg, 300)
    check('reopened app: the chosen microphone and auto gain shown', pg.evaluate("document.querySelector('#ampIn').value") == 'sp' and pg.is_checked('#ampAgc'))
    pg.click('#ampBtn'); wait(pg, 400)
    check('turned on → same microphone, same processing', pg.evaluate("__gumC.audio.deviceId.exact") == 'sp' and pg.evaluate("__gumC.audio.autoGainControl") is True)
    pg.context.close()
    pg = mk(b, ls=ls, errors=errors); pg.evaluate(DEV(sp='sp2')); pg.evaluate(TRK); pg.click('.tile.t-amp'); wait(pg, 300)
    pg.click('#ampBtn'); wait(pg, 400)
    check('phone changed the microphone id → found by its name', pg.evaluate("__gumC.audio.deviceId.exact") == 'sp2' and pg.evaluate("document.querySelector('#ampIn').value") == 'sp2' and 'немає' not in pg.inner_text('.sst'))
    pg.context.close()

    # ===== 4. Режим звонка, строки, справка =====
    pg = mk(b, errors=errors); pg.evaluate(DEV()); pg.evaluate(TRK); pg.click('.tile.t-amp'); wait(pg, 200); pg.click('#ampBtn'); wait(pg, 400)
    check('normal sample rate → no «as in a call» warning', pg.locator('.amcall').count() == 0)
    pg.evaluate("Object.defineProperty(AMP.ctx,'sampleRate',{value:16000});render()"); wait(pg)
    check('16 kHz (call mode) → warning with what to do', 'як у телефонній розмові' in pg.inner_text('.amcall') and 'Мікрофон телефона' in pg.inner_text('.amcall'))
    check('note under the switches', 'спотворює звук' in pg.inner_text('#scr') if pg.locator('#scr').count() else 'спотворює звук' in pg.inner_text('body'))
    for L in ('ru', 'en'): check(f'{L}: new strings', pg.evaluate(f"['am_rs','am_call','am_nsn','am_dproc'].every(k=>S['{L}'][k]&&S['{L}'][k]!==S.uk[k])&&S['{L}'].am_in0!==S.uk.am_in0"))
    pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'ampInL': 7})}, errors=errors)
    check('broken saved name → empty', pg.evaluate("settings.ampInL") == '')
    check('version ≥ 7', pg.evaluate("APP_VERSION") >= 7 and 'seesay-v' in open(os.path.join(APP, 'sw.js'), encoding='utf-8').read())
    check('index.html ≤ 300 KB', len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()

    # ===== 5. Вёрстка и тёмная тема =====
    SC = [('off', "go('amp')"), ('rs', "AMP.rs=true;render()"), ('call', "AMP.rs=false;AMP.on=true;AMP.ctx={sampleRate:16000,state:'running',currentTime:0};AMP.proc={ns:true,agc:true};render();document.querySelector('.amd').open=true")]
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors); pg.evaluate(DEV()); pg.click('.tile.t-amp'); wait(pg, 200)
            over, dark = [], []
            for name, js in SC:
                pg.evaluate(js); wait(pg, 60)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v7_{name}_{L}_{W}.png'), full_page=True)
            pg.evaluate("AMP.on=false;AMP.ctx=null;AMP.proc=null;go('amp')"); wait(pg, 60)
            vis = pg.evaluate("(()=>{const r=document.querySelector('#ampBtn').getBoundingClientRect();return r.bottom<=document.querySelector('#bar').getBoundingClientRect().top})()")
            check(f'layout v7 {W}×{H} {L}: no overflow, «Turn on» visible at entry' + ('' if not over else f' {over[:2]}'), not over and vis)
            check(f'dark theme v7 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
print('screens:', OUT)
sys.exit(0 if check.done() else 1)
