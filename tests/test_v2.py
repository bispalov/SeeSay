# v2: замечания пользователя по v1 + этап 2 «🔔 Звуки поруч».
# 1) «Напишіть тут» — клавиатура приложения, переворачивается вместе с окном; наверху мой последний ответ.
# 2) «При вході в «Розмову»»: слушать / «Напишіть тут» / ничего; «Не чую й не говорю» → сразу переписка; перенос старой настройки.
# 3) Звуки поруч: синтетический микрофон (__play: bell, bell2, hum, noise, beep3, soft) — громкость, порог, длительность,
#    пауза, свои звуки (запись 3 образцов, IndexedDB, проверка «впізнаю?», узнавание), оповещение, журнал, пауза во время
#    разговора, ночной режим, Wake Lock, копия данных, настройки, справка, ярлык; вёрстка и тёмная тема.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]')||e.closest('.qs'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(!e.closest('#write.flip')&&(r.right>W+1.5||r.left<-1.5))bad.push('out:'+(e.id||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&!e.closest('.kbsug')&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
check = Res(); errors = []
def wait(pg, ms=120): pg.wait_for_timeout(ms)
ST = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('ss.settings'))")
def until(pg, js, ms=4000):
    for _ in range(ms // 100):
        if pg.evaluate(js): return True
        pg.wait_for_timeout(100)
    return False
def play(pg, k, vol=0.6, after=1700):
    pg.evaluate(f"__play('{k}',{vol})"); pg.wait_for_timeout(after)
IDB = "sndTx('readonly',st=>st.getAll())"

with sync_playwright() as p:
    b = p.chromium.launch()

    # ===== 1. «Напишіть тут» с клавиатурой приложения =====
    pg = mk(b, settings={'hist': 50}, errors=errors)
    pg.click('.tile.t-conv'); pg.click('.qs .q >> nth=4'); wait(pg)   # мой ответ «Так»
    pg.click('#cvTop .wr'); wait(pg)
    check('write: app keyboard, no phone textarea', pg.locator('#write .kbw').count() == 1 and pg.locator('#write .kb button').count() > 30 and pg.locator('#write textarea').count() == 0)
    check('write: my last reply on top for the other person', pg.inner_text('#write .wme') == 'Я: Так')
    check('write: no ⭐/📃 for the other person, «✔ Готово» instead of «Сказати»', pg.locator('#write .kbact .st, #write .kbact .my').count() == 0 and 'Готово' in pg.inner_text('#write .kbsay'))
    for ch in 'лі': pg.click(f'#write .kb button[data-ch="{ch}"]')
    sug = pg.evaluate("[...document.querySelectorAll('#write .kbsug .sw')].map(e=>e.textContent)")
    for ch in 'ки': pg.click(f'#write .kb button[data-ch="{ch}"]')
    pg.click('#write .kbr .sp')
    for ch in 'тут': pg.click(f'#write .kb button[data-ch="{ch}"]')
    check('write: typed with the keyboard (capital at start)', pg.inner_text('#write .kbf') == 'Ліки тут')
    check('write: word suggestions work', len(sug) >= 1 and all(w.startswith('лі') for w in sug))
    pg.click('#write .flip'); wait(pg)
    tr = pg.evaluate("getComputedStyle(document.querySelector('#write')).transform")
    check('⟳ turns the whole window with the keyboard', 'flip' in pg.get_attribute('#write', 'class') and tr.startswith('matrix(-1') and pg.evaluate("document.querySelector('#write').contains(document.querySelector('#write .kb'))"))
    check('flip remembered in settings', ST(pg)['wrFlip'] is True)
    tw0 = pg.evaluate("localStorage.getItem('ss.tw.uk')")
    pg.click('#write .kbsay'); wait(pg)
    check('«Готово» → text in captions, window closed', pg.locator('#write').count() == 0 and 'Ліки тут' in pg.inner_text('#cvSub .wr'))
    check('the other person’s text does not train my suggestions', pg.evaluate("localStorage.getItem('ss.tw.uk')") == tw0)
    pg.click('#cvTop .wr'); wait(pg)
    check('next time the window opens turned over', 'flip' in pg.get_attribute('#write', 'class') and pg.evaluate("DRAFT.wr") == '')
    pg.evaluate("history.back()"); wait(pg, 250); check('Back closes the window', pg.locator('#write').count() == 0)
    pg.click('#cvTop .wr'); pg.click('#write .kbact .op'); pg.click('#write .o-sys'); wait(pg)
    check('⋯ → phone keyboard still possible', pg.locator('#write textarea.kbf').count() == 1)
    pg.fill('#write textarea.kbf', 'Добре'); pg.click('#write .kbsay'); wait(pg)
    check('phone keyboard text goes in too', 'Добре' in pg.inner_text('#cvSub'))
    pg.context.close()
    for W, H in ((360, 640), (313, 556)):
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors)
            pg.evaluate("go('conv');CV.top='Так';writeOpen()"); wait(pg)
            fit = pg.evaluate("(()=>{const d=document.querySelector('#write');return d.scrollHeight<=d.clientHeight+1})()")
            pg.evaluate("document.querySelector('#write .flip').click()"); wait(pg)
            fit2 = pg.evaluate("(()=>{const d=document.querySelector('#write');return d.scrollHeight<=d.clientHeight+1})()")
            check(f'write {W}×{H} {L}: whole window fits, also turned over', fit and fit2)
            pg.context.close()

    # ===== 2. Начало «Розмови» =====
    pg = mk(b, settings={'profile': None}, errors=errors)
    pg.click('#setup .lg-uk'); pg.click('#setup .pf-both'); pg.click('#setup .hm-tools'); wait(pg, 300)
    pg.click('.tile.t-conv'); wait(pg)
    check('«can’t hear or speak»: conversation opens «Write here» at once', pg.locator('#write .kbw').count() == 1 and pg.evaluate("__srStarts") == 0)
    pg.evaluate("DRAFT.wr='Привіт';kbRefresh(KB.wr)"); pg.click('#write .kbsay'); wait(pg)
    check('…then the written text is shown, my keyboard folded (v20: the text must be visible)', pg.locator('.cvkb .kbw').count() == 0 and 'Привіт' in pg.inner_text('#cvSub .wrnew'))
    pg.click('#setBtn'); wait(pg)
    opts = pg.evaluate("[...document.querySelectorAll('#setCvStart option')].map(o=>o.value)")
    check('setting «When Conversation opens»: listen / write / none', opts == ['listen', 'write', 'none'] and pg.input_value('#setCvStart') == 'write')
    pg.select_option('#setCvStart', 'listen'); pg.click('#sett .x'); pg.click('#homeBtn'); pg.click('.tile.t-conv'); wait(pg)
    check('«listen» starts the microphone', pg.evaluate("__srStarts") == 1 and pg.locator('#write').count() == 0)
    pg.click('#setBtn'); pg.select_option('#setCvStart', 'none'); pg.click('#sett .x'); pg.click('#homeBtn'); n = pg.evaluate("__srStarts"); pg.click('.tile.t-conv'); wait(pg)
    check('«none» starts nothing', pg.evaluate("__srStarts") == n and pg.locator('#write').count() == 0)
    pg.context.close()
    for old, want in (({'profile': 'both', 'autoListen': True}, 'write'), ({'profile': 'hoh', 'autoListen': True}, 'listen'), ({'profile': 'mute', 'autoListen': False}, 'none')):
        pg = mk(b, ls={'ss.settings': json.dumps(old)}, errors=errors)
        check(f'v1 setting {old} → cvStart {want}', pg.evaluate("settings.cvStart") == want and pg.evaluate("'autoListen' in settings") is False)
        pg.context.close()

    # ===== 3. Звуки поруч: плитка, вкладка, перенос =====
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'tiles': {'conv': 1, 'say': 1, 'yn': 0, 'card': 1, 'today': 1, 'sos': 0}, 'order': ['conv', 'today', 'say', 'card', 'yn', 'sos']})}, errors=errors)
    got = pg.evaluate("[...document.querySelectorAll('.tile')].map(e=>e.dataset.t).filter(t=>['conv','amp','snd','say','freq','yn','card','today','sos'].includes(t))")
    check('v1 user «hard of hearing»: 🔔 tile appears right after Conversation', got == ['conv', 'amp', 'snd', 'today', 'say', 'freq', 'card'])
    pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'mute'})}, errors=errors)
    check('«can’t speak»: no 🔔 tile', pg.locator('.tile.t-snd').count() == 0)
    pg.context.close()
    pg = mk(b, settings={'home': 'conv'}, errors=errors)
    check('«conversation at once» tabs: 🔔 instead of ✋', pg.locator('#tabs button.tb-snd').count() == 1 and pg.locator('#tabs button.tb-yn').count() == 0)
    pg.click('#tabs button.tb-snd'); wait(pg); check('tab opens Sounds', pg.locator('#sndBtn').count() == 1)
    pg.context.close()

    # ===== 4. Громкость, порог, длительность, пауза =====
    pg = mk(b, settings={'sndPause': 5}, errors=errors)
    pg.click('.tile.t-snd'); wait(pg)
    check('off at start, honest note about background', 'Вимкнено' in pg.inner_text('.sst') and 'лише поки застосунок відкритий' in pg.inner_text('#main'))
    pg.click('#sndBtn'); wait(pg, 600)
    check('start: microphone, «● Слухаю», header icon, Wake Lock', pg.evaluate("__gum") == 1 and 'Слухаю' in pg.inner_text('.sst') and pg.inner_text('#micDot') == '● 🔔' and pg.evaluate("window.__wl") == 1)
    pg.evaluate("__play('noise',0.6)");
    lvl = until(pg, "parseFloat(document.querySelector('#sndBar').style.width)>50", 1500)
    check('level bar moves with the sound', lvl)
    check('loud sound → alert «Гучний звук»', until(pg, "!!document.querySelector('#alert')", 3000) and 'Гучний звук' in pg.inner_text('#alert'))
    check('alert: vibration, no white flash by default', len(pg.evaluate("__vib")) >= 1 and 'flash' not in pg.get_attribute('#alert', 'class'))
    check('log «What sounded»', pg.evaluate("JSON.parse(localStorage.getItem('ss.snd.log')).pop().n") == 'Гучний звук')
    pg.click('#alert .aok'); wait(pg)
    play(pg, 'noise'); check('pause after an alert: no second alert', pg.locator('#alert').count() == 0)
    pg.evaluate("SND.last=0"); play(pg, 'beep1', 0.6)
    check('short loud sound (< 0.5 s loud) → no alert', pg.locator('#alert').count() == 0)
    pg.evaluate("SND.last=0;settings.sndMin=0.2"); play(pg, 'beep1', 0.6)
    check('…with 0.2 s minimum → alert', pg.locator('#alert').count() == 1)
    pg.click('#alert .aok'); pg.evaluate("SND.last=0;settings.sndThr=95"); play(pg, 'noise', 0.3)
    check('below the threshold → no alert', pg.locator('#alert').count() == 0)
    pg.evaluate("SND.last=0;settings.sndThr=65;settings.sndLoud=false"); play(pg, 'noise')
    check('loud alerts off → no alert', pg.locator('#alert').count() == 0)
    pg.evaluate("settings.sndLoud=true")
    pg.click('main .night'); wait(pg)
    check('🌙 night mode: black screen', pg.locator('#night').is_visible() and pg.evaluate("getComputedStyle(document.querySelector('#night')).backgroundColor") == 'rgb(0, 0, 0)')
    pg.evaluate("SND.last=0"); pg.evaluate("__play('noise',0.6)")
    check('alert shows over night mode', until(pg, "!!document.querySelector('#alert')", 3000) and pg.evaluate("+getComputedStyle(document.querySelector('#alert')).zIndex > +getComputedStyle(document.querySelector('#night')).zIndex"))
    pg.evaluate("history.back()"); wait(pg, 250); check('Back closes the alert', pg.locator('#alert').count() == 0 and pg.locator('#night').count() == 1)
    pg.click('#night'); wait(pg); check('touch leaves night mode', pg.locator('#night').count() == 0)

    # ===== 5. Свои звуки =====
    pg.click('.sadd'); wait(pg); pg.click('.snext'); wait(pg)
    check('record: empty name → message', 'Напишіть назву' in pg.inner_text('.srec'))
    pg.fill('#sndName', 'Дзвінок'); pg.click('.semo .se >> nth=1'); pg.click('.snext'); wait(pg)
    check('record: «sample 1 of 3»', 'зразок 1 з 3' in pg.inner_text('.srec').lower())
    for i in range(3):
        pg.click('.srec1'); wait(pg)
        check(f'sample {i+1}: waiting', 'Записую' in pg.inner_text('.srec1') and pg.locator('.srec1').is_disabled())
        play(pg, 'bell', 0.5, 1600)
    check('3 samples → saved to IndexedDB', until(pg, "SND.list.length===1") and pg.evaluate(f"{IDB}.then(a=>a.length===1&&a[0].name==='Дзвінок'&&a[0].e==='🚪'&&a[0].samples.length===3)"))
    check('my sound listed', '🚪' in pg.inner_text('.sndi') and 'Дзвінок' in pg.inner_text('.sndi'))
    pg.click('.stest'); wait(pg); check('🎯 test mode prompt', 'Відтворіть звук' in pg.inner_text('.sres'))
    pg.evaluate("__play('bell2',0.5)"); check('test: similar bell recognised', until(pg, "document.querySelector('.sres').textContent.includes('Впізнав: 🚪 Дзвінок')", 3000))
    pg.evaluate("__play('hum',0.5)"); check('test: hum not recognised (shows closest %)', until(pg, "document.querySelector('.sres').textContent.startsWith('Не впізнав')", 3000) and '%' in pg.inner_text('.sres'))
    wait(pg, 600); pg.click('.stest'); wait(pg)
    pg.evaluate("SND.last=0"); pg.evaluate("__play('bell',0.5)")
    check('own sound → alert with its name and icon', until(pg, "!!document.querySelector('#alert')", 3000) and pg.inner_text('#alert .an') == 'Дзвінок' and pg.inner_text('#alert .ae') == '🚪')
    pg.click('#alert .aok')
    pg.evaluate("SND.last=0"); pg.evaluate("__play('hum',0.6)")
    check('other loud sound → «Гучний звук», not my sound', until(pg, "!!document.querySelector('#alert')", 3000) and pg.inner_text('#alert .an') == 'Гучний звук')
    pg.click('#alert .aok')
    # пауза во время разговора
    g0 = pg.evaluate("__gum")
    pg.click('#homeBtn'); pg.click('.tile.t-conv'); pg.click('#cvLis'); wait(pg, 800)
    check('conversation listening → sounds paused, mic released', pg.evaluate("SND.paused&&!SND.stream") and pg.inner_text('#micDot') == '● 🎤')
    pg.click('#cvLis'); wait(pg, 900)
    check('conversation stopped → sounds listen again', pg.evaluate("!SND.paused&&!!SND.stream") and pg.evaluate("__gum") == g0 + 1 and pg.inner_text('#micDot') == '● 🔔')
    pg.click('#homeBtn'); wait(pg)
    check('tile shows status «● Слухаю»', 'Слухаю' in pg.inner_text('.tile.t-snd'))
    # копия данных со своими звуками
    pg.click('#setBtn'); pg.click('#sett .sg[data-g="data"] .sgh')
    with pg.expect_download() as d: pg.click('#bSave')
    bk = json.load(open(d.value.path(), encoding='utf-8'))
    check('backup includes my sounds', len(json.loads(bk['data']['idb:ss-snd'])) == 1)
    pg.evaluate("sndReplace([])"); wait(pg, 200)
    pth = os.path.join(OUT, 'bk2.json'); json.dump(bk, open(pth, 'w', encoding='utf-8'))
    pg.set_input_files('#bFile', pth); wait(pg, 500)
    check('backup restores my sounds', until(pg, "SND.list.length===1&&SND.list[0].name==='Дзвінок'"))
    pg.click('#sett .x'); pg.click('.tile.t-snd'); wait(pg)
    pg.on('dialog', lambda dg: dg.accept()); pg.click('.sndi .del'); wait(pg, 300)
    check('delete my sound', until(pg, "SND.list.length===0") and pg.evaluate(f"{IDB}.then(a=>a.length)") == 0)
    pg.click('#sndBtn'); wait(pg)
    check('stop: mic off, Wake Lock released, status off', pg.evaluate("!SND.on&&!SND.stream") and pg.evaluate("window.__wlRel") >= 1 and pg.locator('#micDot').is_hidden())
    pg.context.close()

    # ===== 6. Варианты оповещения, нет микрофона, автозапуск, ярлык, таймаут =====
    pg = mk(b, settings={'sndFlash': True, 'sndTorch': True, 'sndVib': False}, errors=errors)
    pg.click('.tile.t-snd'); pg.click('#sndBtn'); wait(pg, 500); pg.evaluate("__play('noise',0.6)")
    check('flash on: white flash class; torch without camera — no error', until(pg, "!!document.querySelector('#alert')", 3000) and 'flash' in pg.get_attribute('#alert', 'class'))
    check('vibration off: no vibration pattern', pg.evaluate("__vib.filter(v=>Array.isArray(v)).length") == 0)
    pg.context.close()
    pg = mk(b, errors=errors); pg.evaluate("window.__noMic=true")
    pg.click('.tile.t-snd'); pg.click('#sndBtn'); wait(pg, 400)
    check('no microphone access → message, stays off', 'Немає доступу до мікрофона' in pg.inner_text('.sst') and pg.evaluate("!SND.on"))
    pg.context.close()
    pg = mk(b, settings={'sndAuto': True}, errors=errors); wait(pg, 500)
    check('«start listening when the app opens»', pg.evaluate("SND.on&&!!SND.stream") and pg.evaluate("__gum") == 1)
    pg.context.close()
    pg = mk(b, url_q='?open=snd', errors=errors)
    check('shortcut ?open=snd', pg.locator('#sndBtn').count() == 1)
    pg.click('.sadd'); pg.fill('#sndName', 'Х'); pg.click('.snext'); wait(pg, 500); pg.click('.srec1'); wait(pg, 10600)
    check('no sound for 10 s → «try again»', 'спробуйте ще раз' in pg.inner_text('.srec') and not pg.locator('.srec1').is_disabled())
    pg.context.close()

    # ===== 7. Настройки и справка =====
    pg = mk(b, errors=errors)
    pg.click('#setBtn'); pg.click('#sett .sg[data-g="snd"] .sgh'); wait(pg)
    check('settings group «🔔 Звуки поруч» with all items', all(pg.locator(f'#{i}').count() == 1 for i in ['setSndLoud', 'setSndThr', 'setSndMin', 'setSndPause', 'setSndSens', 'setSndVib', 'setSndTorch', 'setSndFlash', 'setSndWake', 'setSndAuto']))
    pg.fill('#setSndThr', '80'); wait(pg)
    check('threshold slider saved at once, summary updates', ST(pg)['sndThr'] == 80 and '80' in pg.inner_text('#sett .sg[data-g="snd"] .sgh .s'))
    check('defaults: flash and torch off, vibration on', ST(pg).get('sndFlash') in (None, False) and pg.is_checked('#setSndVib') and not pg.is_checked('#setSndFlash') and not pg.is_checked('#setSndTorch'))
    pg.click('#sett .x'); pg.click('.tile.t-snd'); pg.click('#helpBtn'); wait(pg)
    check('help on Sounds: its item', pg.locator('#help details.hi[open]').count() == 1 and 'Live Transcribe' in pg.inner_text('#help'))
    for L in ('uk', 'ru', 'en'): check(f'help {L}: {pg.evaluate("HELP_KEYS.length")} items, «snd» in place', pg.evaluate(f"HELP['{L}'].length===HELP_KEYS.length&&HELP['{L}'][HELP_KEYS.indexOf('snd')][0].startsWith('🔔')"))
    pg.context.close()

    # ===== 8. Вёрстка и тёмная тема =====
    SC = [('snd_off', "go('snd')"), ('snd_on', "SND.on=true;SND.list=[{id:'a',t:1,name:'Дзвінок у двері під’їзду',e:'🚪',samples:[1,2,3]},{id:'b',t:2,name:'Телефон',e:'📞',samples:[1,2,3]}];sv('ss.snd.log',[{t:Date.now(),n:'Гучний звук',e:'🔊'}]);render()"),
          ('snd_test', "SND.test={res:'Впізнав: 🚪 Дзвінок (93%)',ok:true};render()"), ('snd_rec1', "SND.test=null;SND.rec={step:'name',name:'',e:'🔔',samples:[]};render()"),
          ('snd_rec2', "SND.rec={step:'got',name:'Домофон',e:'🔔',samples:[{}]};render()"), ('alert', "SND.rec=null;render();sndAlert('Дзвінок у двері під’їзду','🚪','#5AB8F0',[1])"),
          ('night', "closeEl('#alert');sndNight()"), ('write', "closeEl('#night');go('conv');CV.top='Так, дякую';writeOpen()"), ('writeflip', "settings.wrFlip=true;writeOpen()"),
          ('sett_snd', "writeClose();settOpen('snd')"), ('sett_conv', "settOpen('conv')"), ('tabs', "closeSett();settings.home='conv';SND.on=false;go('conv')")]
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors)
            over, dark = [], []
            for name, js in SC:
                pg.evaluate(js); wait(pg, 60)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f and name != 'night': dark.append((name, f[:2]))
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v2_{name}_{L}_{W}.png'))
            check(f'layout v2 {W}×{H} {L}: no overflow in {len(SC)} scenes' + ('' if not over else f' {over[:2]}'), not over)
            check(f'dark theme v2 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
print('screens:', OUT)
sys.exit(0 if check.done() else 1)
