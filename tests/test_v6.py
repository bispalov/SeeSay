# v6 = замечание пользователя по v4: усилитель не видел и не усиливал Bluetooth-наушники.
# Проверяется: звук создаётся до запроса микрофона (в том же нажатии), «пауза» звука снимается сама, без latency:0;
# наушники видны по микрофонам Chrome на Android («Bluetooth headset»), «Headset earpiece» — не наушники;
# выбор микрофона (deviceId), пропавший микрофон → автоматический; отключили Bluetooth → выключение;
# «🔈 Перевірити звук»; «ℹ️ Що бачить телефон»; справка; испорченная настройка; вёрстка и тёмная тема.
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
# микрофоны, как их называет Chrome на Android
BT = "window.__devs=[{kind:'audioinput',label:'Default',deviceId:'default'},{kind:'audioinput',label:'Speakerphone',deviceId:'sp'},{kind:'audioinput',label:'Headset earpiece',deviceId:'ep'},{kind:'audioinput',label:'Bluetooth headset',deviceId:'bt'}];0"
NOBT = "window.__devs=[{kind:'audioinput',label:'Default',deviceId:'default'},{kind:'audioinput',label:'Speakerphone',deviceId:'sp'},{kind:'audioinput',label:'Headset earpiece',deviceId:'ep'}];0"
ORDER = """(()=>{window.__ord=[];const A=window.AudioContext;window.AudioContext=function(o){__ord.push('ctx');return new A(o)};window.AudioContext.prototype=A.prototype;
 const g=navigator.mediaDevices.getUserMedia;navigator.mediaDevices.getUserMedia=c=>{__ord.push('gum');return g(c)};return 0})()"""

with sync_playwright() as p:
    b = p.chromium.launch()
    # ===== 1. Звук до микрофона, без latency, снятие паузы =====
    pg = mk(b, errors=errors); pg.click('.tile.t-amp'); wait(pg)
    check('unknown headphones: warning + hint under the test button', ('Лише з навушниками' in pg.inner_text('.amw') or 'Навушників не видно' in pg.inner_text('.amw')) and 'Перевірити звук' in pg.inner_text('.sst .amq'))
    check('no microphone choice while the phone shows no microphones', pg.locator('#ampIn').count() == 0)
    o0 = pg.evaluate("__osc.length"); pg.click('#ampTest'); wait(pg, 200)
    check('«🔈 Test sound» plays 3 tones without the microphone', pg.evaluate("__osc.length") - o0 == 3 and pg.evaluate("__gum") == 0 and not pg.evaluate("AMP.on"))
    pg.evaluate(ORDER); pg.click('#ampBtn'); wait(pg, 500)
    check('sound is created before the microphone request (same tap)', pg.evaluate("__ord.slice(0,2).join()") == 'ctx,gum' and pg.evaluate("AMP.on"))
    check('no «latency» demand in the microphone request', 'latency' not in pg.evaluate("__gumC.audio") and pg.evaluate("__gumC.audio.echoCancellation") is False)
    pg.evaluate("AMP.ctx.suspend()"); wait(pg, 300); pg.wait_for_function("AMP.ctx.state==='running'", timeout=3000)
    check('sound «paused» by the phone → resumed by itself', pg.evaluate("AMP.ctx.state") == 'running')
    o0 = pg.evaluate("__osc.length"); pg.click('#ampTest'); wait(pg, 200)
    check('test sound while on → through the same sound, amplifier keeps working', pg.evaluate("__osc.length") - o0 == 3 and pg.evaluate("AMP.on&&AMP.ctx.state!=='closed'"))
    pg.click('.amd summary'); wait(pg)
    d = pg.inner_text('.amd')
    check('«ℹ️ What the phone sees»: microphone, sound state, headphones, devices', all(x in d for x in ('Мікрофон', 'Звук: running', 'Навушники: ✖', 'Пристрої'))  and 'Hz' in d)
    check('header: 🎧 dot shown → the title emoji is hidden (no doubled 🎧, title on one line)', pg.evaluate("getComputedStyle(document.querySelector('#ttl .te')).display") == 'none' and pg.evaluate("(()=>{const e=document.querySelector('#ttl .tt');return e.getBoundingClientRect().height<32&&e.scrollWidth<=e.clientWidth+1})()"))
    pg.click('#ampBtn'); wait(pg, 200)
    check('turned off → sound closed', pg.evaluate("!AMP.on&&!AMP.ctx"))
    pg.evaluate("window.__noMic=true"); pg.evaluate(ORDER); pg.click('#ampBtn'); wait(pg, 300)
    check('no microphone → message, the sound created in advance is closed', pg.evaluate("!AMP.on&&!AMP.ctx") and 'Немає доступу до мікрофона' in pg.inner_text('.sst'))
    pg.context.close()

    # ===== 2. Bluetooth по микрофонам Chrome на Android =====
    pg = mk(b, errors=errors); pg.evaluate(BT); pg.click('.tile.t-amp'); pg.click('#ampBtn'); wait(pg, 500)
    check('«Bluetooth headset» microphone → headphones seen', pg.evaluate("AMP.hp") is True and 'Навушники підключено' in pg.inner_text('.amw') and pg.locator('.amq').count() == 0)
    opts = pg.evaluate("[...document.querySelectorAll('#ampIn option')].map(o=>o.value+'='+o.textContent)")
    check('microphone choice: automatic + 3 (no «Default» twice), names in plain words', len(opts) == 4 and opts[0].startswith('=Автоматично') and any('bt=🎧 Bluetooth-навушники' in o for o in opts) and any('sp=📱 Мікрофон телефона (гучний' in o for o in opts) and any('ep=📱 Мікрофон телефона (як у дзвінку)' in o for o in opts))
    check('hint: on Android the choice also changes where the sound goes', 'змінює й те, куди йде звук' in pg.inner_text('#scr') if pg.locator('#scr').count() else 'змінює й те, куди йде звук' in pg.inner_text('body'))
    g0 = pg.evaluate("__gum"); pg.select_option('#ampIn', 'bt'); wait(pg, 500)
    check('choose Bluetooth → microphone reopened with that device, saved', pg.evaluate("__gum") == g0 + 1 and pg.evaluate("__gumC.audio.deviceId.exact") == 'bt' and ST(pg)['ampIn'] == 'bt' and pg.evaluate("AMP.on"))
    pg.select_option('#ampIn', ''); wait(pg, 500)
    check('back to automatic → with Bluetooth the phone microphone (v7)', pg.evaluate("__gumC.audio.deviceId.exact") == 'sp' and ST(pg)['ampIn'] == '')
    pg.evaluate(NOBT + ";__devchange()"); wait(pg, 400)
    check('Bluetooth headphones gone during work → amplifier off with a message', pg.evaluate("!AMP.on") and 'Навушники відключено' in pg.inner_text('.sst'))
    pg.context.close()

    pg = mk(b, errors=errors); pg.evaluate(NOBT); pg.click('.tile.t-amp'); pg.click('#ampBtn'); wait(pg, 500)
    check('only «Headset earpiece» (phone earpiece) → not headphones, unknown', pg.evaluate("AMP.hp") is None and 'Лише з навушниками' in pg.inner_text('.amw'))
    pg.click('.amd summary'); wait(pg)
    check('devices listed in «What the phone sees»', 'Headset earpiece' in pg.inner_text('.amd') and 'Speakerphone' in pg.inner_text('.amd'))
    pg.context.close()

    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'ampIn': 'bt'})}, errors=errors)
    pg.evaluate(NOBT + """;(()=>{const g=navigator.mediaDevices.getUserMedia;navigator.mediaDevices.getUserMedia=c=>c.audio&&c.audio.deviceId?Promise.reject(new DOMException('gone','OverconstrainedError')):g(c)})()""")
    pg.click('.tile.t-amp'); pg.click('#ampBtn'); wait(pg, 500)
    check('saved microphone gone → automatic, works, message', pg.evaluate("AMP.on") and ST(pg)['ampIn'] == '' and 'немає — увімкнено автоматичний' in pg.inner_text('.sst'))
    pg.context.close()

    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'ampIn': 5})}, errors=errors)
    check('broken microphone setting → automatic', pg.evaluate("settings.ampIn") == '')
    pg.click('.tile.t-amp'); pg.click('#helpBtn'); wait(pg)
    check('help: what to do without sound in Bluetooth headphones', 'Немає звуку в Bluetooth-навушниках' in pg.inner_text('#help'))
    for L in ('uk', 'ru', 'en'): check(f'help {L}: amplifier item has the Bluetooth paragraph', pg.evaluate(f"HELP['{L}'][HELP_KEYS.indexOf('amp')].length===4&&/Bluetooth/.test(HELP['{L}'][HELP_KEYS.indexOf('amp')][3])"))
    for L in ('ru', 'en'): check(f'{L}: all new strings present', pg.evaluate(f"['am_hpq','am_test','am_in','am_in0','am_in_n','am_inlost','am_ibt','am_iwr','am_isp','am_iep','am_diag','am_dmic','am_dlat','am_dhp','am_ddev','am_dnone'].every(k=>S['{L}'][k]&&S['{L}'][k]!==S.uk[k])"))
    check('version ≥ 6', pg.evaluate("APP_VERSION") >= 6 and "seesay-v" in open(os.path.join(APP, 'sw.js'), encoding='utf-8').read())
    pg.context.close()

    # ===== Шапка: название экрана помещается (шрифт уменьшается, при нехватке — перенос по словам) =====
    bad = []
    for L, W in (('uk', 360), ('ru', 313), ('en', 277), ('en', 240), ('uk', 800)):
        pg = mk(b, L=L, W=W, H=640 if W < 800 else 1280, errors=errors)
        for t in ('amp', 'snd', 'conv', 'freq', 'today', 'cards', 'say', 'ev'):
            pg.evaluate(f"go('{t}')"); wait(pg, 40)
            r = pg.evaluate("(()=>{const e=document.querySelector('#ttl .tt');return [e.textContent,e.scrollWidth<=e.clientWidth+1,e.style.whiteSpace!=='normal',parseFloat(getComputedStyle(e).fontSize)]})()")
            if not r[1] or (W >= 313 and not r[2]) or r[3] < 13: bad.append((L, W, t, r))
        pg.context.close()
    check('screen titles fit: one line from 313 px, never cut, font ≥ 13 px' + ('' if not bad else f' {bad[:3]}'), not bad)

    # ===== 3. Вёрстка и тёмная тема =====
    SC = [('off', "go('amp')"), ('bt_on', "AMP.on=true;AMP.hp=true;render();document.querySelector('.amd').open=true"),
          ('unk', "AMP.on=false;AMP.hp=null;AMP.err='am_inlost';render();document.querySelector('.amd').open=true")]
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors); pg.evaluate(BT); pg.click('.tile.t-amp'); pg.evaluate("ampHp()"); wait(pg, 200)
            over, dark = [], []
            for name, js in SC:
                pg.evaluate(js); wait(pg, 60)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v6_{name}_{L}_{W}.png'), full_page=True)
            pg.evaluate("AMP.err='';AMP.hp=null;go('amp')"); wait(pg, 60)
            vis = pg.evaluate("(()=>{const r=document.querySelector('#ampBtn').getBoundingClientRect();return r.bottom<=document.querySelector('#bar').getBoundingClientRect().top})()")
            check(f'layout v6 {W}×{H} {L}: no overflow, «Turn on» visible at entry' + ('' if not over else f' {over[:2]}'), not over and vis)
            check(f'dark theme v6 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
print('screens:', OUT)
sys.exit(0 if check.done() else 1)
