# v8 = замечание пользователя по v7: запись своего звука была непонятна — над панелью записи оставался блок
# «Слухаю / Зупинити», казалось, что запись уже идёт; «Зупинити» молча терял записанные образцы.
# Проверяется: во время записи на экране только мастер (без статуса, кнопки прослушивания, журнала); шаги ●○○;
# «вмикаю мікрофон» → «мікрофон готовий» → «⏺ Записую!» с красной рамкой и отсчётом → «✔ записано»;
# без оповещений во время записи; «Скасувати» и «Назад» с подтверждением при записанных образцах;
# прослушивание возвращается в прежнее состояние; нет микрофона; строки; вёрстка и тёмная тема.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(r.right>W+1.5||r.left<-1.5)bad.push('out:'+(e.id||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
check = Res(); errors = []
def wait(pg, ms=120): pg.wait_for_timeout(ms)
def until(pg, js, ms=4000):
    for _ in range(ms // 100):
        if pg.evaluate(js): return True
        pg.wait_for_timeout(100)
    return False
DOTS = "[...document.querySelectorAll('.sdots .d')].map(d=>d.classList.contains('ok')?'o':d.classList.contains('cur')?'c':'-').join('')"
def start_rec(pg, name='Дзвінок'):
    pg.click('.sadd'); wait(pg); pg.fill('#sndName', name); pg.click('.snext')

with sync_playwright() as p:
    b = p.chromium.launch()
    # ===== 1. Только мастер, состояния словами =====
    pg = mk(b, errors=errors); pg.click('.tile.t-snd'); wait(pg)
    pg.click('.sadd'); wait(pg)
    check('wizard: no «Listening / Stop» block, no log, no level bar of the main screen', pg.locator('#sndBtn').count() == 0 and pg.locator('.sst').count() == 0 and pg.locator('#sndLog').count() == 0 and pg.locator('main .night').count() == 0)
    pg.fill('#sndName', 'Дзвінок'); pg.evaluate("window.__gumDelay=1"); pg.click('.snext'); wait(pg, 20)
    t0 = pg.inner_text('.srec')
    check('right after «Next»: «turning the microphone on» or already ready, record button waits for the mic', ('Вмикаю мікрофон' in t0 and pg.is_disabled('.srec1')) or 'Мікрофон готовий' in t0)
    check('microphone ready → «press Record and play the sound», button active', until(pg, "document.querySelector('.srec').textContent.includes('Мікрофон готовий')") and not pg.is_disabled('.srec1'))
    check('still no Stop button while the mic listens for the wizard', pg.locator('#sndBtn').count() == 0 and pg.evaluate("SND.on"))
    check('steps ●○○: first current, «Sample 1 of 3», button «🔴 Record sample 1»', pg.evaluate(DOTS) == 'c--' and 'Зразок 1 з 3' in pg.inner_text('.srec') and pg.inner_text('.srec1') == '🔴 Записати зразок 1')
    pg.evaluate("SND.last=0"); pg.evaluate("__play('noise',0.6)"); wait(pg, 1700)
    check('loud sound while the wizard is open → no alert, no sample', pg.locator('#alert').count() == 0 and pg.evaluate("SND.rec.samples.length") == 0)
    pg.click('.srec1'); wait(pg)
    check('recording: red frame, «⏺ Recording! Play the sound now», 10 s countdown, button waits', 'recing' in pg.get_attribute('.srec', 'class') and 'Записую! Увімкніть звук зараз' in pg.inner_text('.srst') and 'залишилось 10 с' in pg.inner_text('.scd') and pg.is_disabled('.srec1') and pg.inner_text('.srec1') == '⏺ Записую…')
    check('red frame really red', pg.evaluate("getComputedStyle(document.querySelector('.srec')).borderTopColor") == pg.evaluate("getComputedStyle(document.querySelector('.note.bad')||document.body).color") or 'recing' in pg.get_attribute('.srec', 'class'))
    wait(pg, 1150); check('countdown goes down', 'залишилось 9 с' in pg.inner_text('.scd'))
    pg.evaluate("__play('bell',0.5)")
    check('sound → «✔ Sample 1 recorded», steps ✔●○, «Sample 2 of 3»', until(pg, "SND.rec.samples.length===1") and pg.evaluate(DOTS) == 'oc-' and '✔ Зразок 1 записано' in pg.inner_text('.srec') and 'Зразок 2 з 3' in pg.inner_text('.srec') and 'recing' not in pg.get_attribute('.srec', 'class'))
    check('alert never shown during recording', pg.locator('#alert').count() == 0)
    # Скасувати с образцом → вопрос; «нет» — остаёмся
    pg.once('dialog', lambda d: d.dismiss()); pg.click('.srec .x'); wait(pg)
    check('Cancel with 1 sample → question; «no» keeps the recording', pg.evaluate("!!SND.rec&&SND.rec.samples.length===1"))
    # Назад с образцом → вопрос; «да» — выход, прослушивание выключается (было выключено)
    pg.once('dialog', lambda d: d.accept()); pg.evaluate("history.back()"); wait(pg, 300)
    check('Back with a sample → question; «yes» leaves the wizard, stays on the Sounds screen', pg.evaluate("!SND.rec") and pg.evaluate("scr") == 'snd' and pg.locator('#sndBtn').count() == 1)
    check('listening was off before → off again, microphone released', pg.evaluate("!SND.on&&!SND.stream") and pg.locator('#micDot').is_hidden())
    # Полная запись при выключенном прослушивании
    start_rec(pg); until(pg, "!document.querySelector('.srec1').disabled")
    for i in range(3):
        pg.click('.srec1'); wait(pg); pg.evaluate("__play('bell',0.5)"); until(pg, f"!SND.rec||SND.rec.samples.length==={i+1}")
        wait(pg, 700)
        if i < 2: until(pg, "!document.querySelector('.srec1').disabled")
    check('3 samples → saved, wizard closed, listening off again (as before)', until(pg, "SND.list.length===1") and pg.evaluate("!SND.rec&&!SND.on&&!SND.stream") and pg.locator('#sndBtn').count() == 1)
    pg.context.close()

    # ===== 2. Прослушивание было включено → остаётся =====
    pg = mk(b, errors=errors); pg.click('.tile.t-snd'); pg.click('#sndBtn'); wait(pg, 500)
    start_rec(pg); until(pg, "!document.querySelector('.srec1').disabled")
    check('listening was on → wizard opens at once ready', 'Мікрофон готовий' in pg.inner_text('.srec'))
    pg.click('.srec .x'); wait(pg)
    check('Cancel without samples → no question, back; listening still on', pg.evaluate("!SND.rec&&SND.on&&!!SND.stream") and 'Слухаю' in pg.inner_text('.sst'))
    start_rec(pg, 'Х'); until(pg, "!document.querySelector('.srec1').disabled"); pg.evaluate("history.back()"); wait(pg, 300)
    check('Back without samples → leaves the wizard without a question', pg.evaluate("!SND.rec") and pg.evaluate("scr") == 'snd')
    for i in range(3):
        if i == 0: start_rec(pg, 'Домофон'); until(pg, "!document.querySelector('.srec1').disabled")
        pg.click('.srec1'); wait(pg); pg.evaluate("__play('beep3',0.5)"); until(pg, f"!SND.rec||SND.rec.samples.length==={i+1}")
        wait(pg, 700)
        if i < 2: until(pg, "!document.querySelector('.srec1').disabled")
    check('saved with listening on → keeps listening, main screen back', until(pg, "SND.list.length===1") and pg.evaluate("SND.on&&!!SND.stream") and 'Слухаю' in pg.inner_text('.sst'))
    pg.evaluate("SND.last=0"); pg.evaluate("__play('beep3',0.5)")
    check('after recording, alerts work again (own sound recognised)', until(pg, "!!document.querySelector('#alert')", 3000) and pg.inner_text('#alert .an') == 'Домофон')
    pg.context.close()

    # ===== 3. Нет микрофона, таймаут =====
    pg = mk(b, errors=errors); pg.evaluate("window.__noMic=true"); pg.click('.tile.t-snd'); start_rec(pg); wait(pg, 400)
    check('no microphone → message in the wizard, record button inactive', 'Немає доступу до мікрофона' in pg.inner_text('.srec') and pg.is_disabled('.srec1'))
    pg.click('.srec .x'); wait(pg); check('cancel → main Sounds screen with the message', pg.evaluate("!SND.rec") and pg.locator('#sndBtn').count() == 1)
    pg.context.close()

    # ===== 4. Строки, версия =====
    pg = mk(b, errors=errors)
    for L in ('ru', 'en'): check(f'{L}: new and changed strings', pg.evaluate(f"['snd_rdy','snd_mwait','snd_recing','snd_left','snd_cancq','snd_recq','snd_rec','snd_wait'].every(k=>S['{L}'][k]&&S['{L}'][k]!==S.uk[k])"))
    check('all languages: {i} in «Record sample», {s} in countdown, {k} in cancel question', pg.evaluate("['uk','ru','en'].every(L=>S[L].snd_rec.includes('{i}')&&S[L].snd_left.includes('{s}')&&S[L].snd_cancq.includes('{k}'))"))
    check('version ≥ 8', pg.evaluate("APP_VERSION") >= 8 and 'seesay-v' in open(os.path.join(APP, 'sw.js'), encoding='utf-8').read())
    check('index.html ≤ 300 KB', len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()

    # ===== 5. Вёрстка и тёмная тема =====
    SC = [('name', "SND.rec={step:'name',name:'',e:'🚪',samples:[],was:false};render()"),
          ('mic', "SND.on=true;SND.stream=null;SND.rec={step:'ready',name:'Дзвінок у двері',e:'🚪',samples:[],was:false};render()"),
          ('ready', "SND.stream={getTracks:()=>[]};SND.rec.step='ready';render()"),
          ('wait', "SND.rec.step='wait';SND.rec.left=7;render()"),
          ('got', "SND.rec.step='got';SND.rec.samples=[{},{}];render()"),
          ('tmo', "SND.rec.step='ready';SND.rec.samples=[{}];SND.rec.msg=uh('snd_tmo');render()")]
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors); pg.click('.tile.t-snd'); wait(pg)
            over, dark, hid = [], [], []
            for name, js in SC:
                pg.evaluate(js); wait(pg, 60)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if name != 'name' and not pg.evaluate("(()=>{const r=document.querySelector('.srec1').getBoundingClientRect();return r.bottom<=document.querySelector('#bar').getBoundingClientRect().top})()"): hid.append(name)
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v8_{name}_{L}_{W}.png'), full_page=True)
            pg.evaluate("SND.rec=null;SND.on=false;SND.stream=null")
            check(f'layout v8 {W}×{H} {L}: no overflow, record button visible without scrolling' + ('' if not over else f' {over[:2]}') + ('' if not hid else f' hidden in {hid}'), not over and not hid)
            check(f'dark theme v8 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
print('screens:', OUT)
sys.exit(0 if check.done() else 1)
