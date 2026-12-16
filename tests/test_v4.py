# v4 = этап 3: 🎧 Підсилювач — граф Web Audio (узлы и параметры), пресеты, ползунки, ограничитель, шумоподавление и
# автоусиление (перезапуск микрофона с нужными параметрами), наушники (по названиям устройств; отключили — выключается),
# таймер, микрофон один (звуки на паузе, «Розмова» выключает усилитель), плитка и перенос настроек, справка; вёрстка.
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
N = "(()=>{const n=AMP.n;return {hp:n.hp.type+':'+n.hp.frequency.value,sh:n.sh.type+':'+n.sh.frequency.value+':'+Math.round(n.sh.gain.value*10)/10,pk:n.pk.type+':'+n.pk.gain.value,cmp:n.cmp.threshold.value+':'+n.cmp.ratio.value,vol:Math.round(n.vol.gain.value*100)/100,lim:n.lim.threshold.value+':'+n.lim.ratio.value+':'+n.lim.attack.value.toFixed(3)}})()"
HP = "window.__devs=[{kind:'audiooutput',label:'Speaker'},{kind:'audiooutput',label:'Wired headphones'}];0"

with sync_playwright() as p:
    b = p.chromium.launch()
    # ===== 1. Плитка и перенос настроек =====
    pg = mk(b, errors=errors)
    check('«hard of hearing»: 🎧 tile right after «Розмова»', pg.evaluate("[...document.querySelectorAll('.tile')].map(e=>e.dataset.t).filter(t=>['conv','amp','snd','say','freq','yn','card','today','sos'].includes(t)).slice(0,2).join()") == 'conv,amp')
    pg.context.close()
    for prof in ('deaf', 'both', 'mute', 'simple'):
        pg = mk(b, ls={'ss.settings': json.dumps({'profile': prof})}, errors=errors)
        check(f'{prof}: no 🎧 tile', pg.locator('.tile.t-amp').count() == 0)
        pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'tiles': {'conv': 1, 'snd': 1, 'say': 1, 'freq': 1, 'card': 1, 'today': 1, 'yn': 0, 'sos': 0}, 'order': ['conv', 'snd', 'today', 'say', 'freq', 'card', 'yn', 'sos']})}, errors=errors)
    check('v3 user «hard of hearing»: 🎧 appears after «Розмова»', pg.evaluate("[...document.querySelectorAll('.tile')].map(e=>e.dataset.t).filter(t=>['conv','amp','snd','say','freq','yn','card','today','sos'].includes(t)).join()") == 'conv,amp,snd,today,say,freq,card')
    pg.context.close()

    # ===== 2. Граф и параметры =====
    pg = mk(b, errors=errors)
    pg.click('.tile.t-amp'); wait(pg)
    check('off at start; headphones warning shown', 'Вимкнено' in pg.inner_text('.sst') and ('Лише з навушниками' in pg.inner_text('.amw') or 'Навушників не видно' in pg.inner_text('.amw')))  # с v7 устройства читаются и до включения
    pg.evaluate(HP); pg.click('#ampBtn'); wait(pg, 500)
    c = pg.evaluate("__gumC.audio")
    check('microphone without echo cancel / noise suppression / auto gain (no latency demand since v6)', c == {'echoCancellation': False, 'noiseSuppression': False, 'autoGainControl': False})
    n = pg.evaluate(N)
    check('graph «Голос»: highpass 250 Hz, high shelf 3 kHz +13.6 dB, presence +6, compressor −35/4, volume ×2, limiter −6 dB 20:1 fast',
          n == {'hp': 'highpass:250', 'sh': 'highshelf:3000:13.6', 'pk': 'peaking:6', 'cmp': '-35:4', 'vol': 2, 'lim': '-6:20:0.001'})
    check('status, header 🎧, Wake Lock, headphones seen', 'Підсилюю' in pg.inner_text('.sst') and pg.inner_text('#micDot') == '● 🎧' and pg.evaluate("window.__wl") >= 1 and 'Навушники підключено' in pg.inner_text('.amw'))
    pg.evaluate("__play('noise',0.5)")
    lv = False
    for _ in range(15):
        wait(pg, 100)
        if float(pg.evaluate("parseFloat(document.querySelector('#ampBar').style.width)||0")) > 40: lv = True; break
    check('output level bar moves', lv)
    pg.click('.ap-tv'); wait(pg)
    n = pg.evaluate(N); check('«Телевізор» applied at once: 150 Hz, shelf +9.6, compressor −28/3', n['hp'] == 'highpass:150' and n['sh'].endswith(':9.6') and n['cmp'] == '-28:3' and ST(pg)['ampPreset'] == 'tv')
    pg.click('.ap-quiet'); wait(pg)
    n = pg.evaluate(N); check('«Тихо навколо»: 120 Hz, compressor −45/2', n['hp'] == 'highpass:120' and n['cmp'] == '-45:2' and pg.locator('.ap-quiet.on').count() == 1)
    pg.fill('#ampVol', '100'); wait(pg)
    check('volume 100 → ×7.96 (+18 dB), saved', pg.evaluate(N)['vol'] == 7.96 and ST(pg)['ampVol'] == 100)
    pg.fill('#ampVol', '0'); wait(pg); check('volume 0 → ×0.5 (−6 dB)', pg.evaluate(N)['vol'] == 0.5)
    pg.fill('#ampTre', '100'); wait(pg); check('high sounds 100 → shelf +16 dB (preset +4 +12)', pg.evaluate(N)['sh'].endswith(':16'))
    check('limiter never changes with volume', pg.evaluate(N)['lim'] == '-6:20:0.001')
    g0 = pg.evaluate("__gum"); pg.check('#ampNs'); wait(pg, 500)
    check('noise suppression on → microphone reopened with it', pg.evaluate("__gum") == g0 + 1 and pg.evaluate("__gumC.audio.noiseSuppression") is True and pg.evaluate("AMP.on"))
    pg.check('#ampAgc'); wait(pg, 500); check('auto gain on → reopened with it', pg.evaluate("__gumC.audio.autoGainControl") is True)
    # наушники отключили
    pg.evaluate("window.__devs=[{kind:'audiooutput',label:'Speaker'}];__devchange()"); wait(pg, 400)
    check('headphones unplugged → amplifier off with a message', pg.evaluate("!AMP.on&&!AMP.ctx") and 'Навушники відключено' in pg.inner_text('.sst') and '⚠️' in pg.inner_text('.amw'))
    check('Wake Lock released, header icon gone', pg.evaluate("window.__wlRel") >= 1 and pg.locator('#micDot').is_hidden())
    pg.context.close()
    # неизвестно (нет названий устройств) — не выключается само
    pg = mk(b, errors=errors); pg.evaluate("window.__devs=[{kind:'audiooutput',label:''}];0")
    pg.click('.tile.t-amp'); pg.click('#ampBtn'); wait(pg, 500); pg.evaluate("__devchange()"); wait(pg, 300)
    check('device names unknown → keeps working, warning stays', pg.evaluate("AMP.on") and 'Лише з навушниками' in pg.inner_text('.amw'))
    # таймер
    pg.select_option('#ampTimer', '15'); wait(pg)
    check('timer 15 min: «turns off at …»', 'Вимкнеться о' in pg.inner_text('.sst') and ST(pg)['ampTimer'] == 15)
    pg.evaluate("AMP.end=Date.now()+200"); wait(pg, 700)
    check('timer runs out → off', pg.evaluate("!AMP.on"))
    pg.context.close()

    # ===== 3. Один микрофон =====
    pg = mk(b, settings={'tiles': {'conv': 1, 'amp': 1, 'snd': 1}}, errors=errors); pg.evaluate(HP)
    pg.click('.tile.t-snd'); pg.click('#sndBtn'); wait(pg, 500)
    pg.click('#homeBtn'); pg.click('.tile.t-amp'); pg.click('#ampBtn'); wait(pg, 900)
    check('amplifier on → sounds paused, their mic released', pg.evaluate("SND.paused&&!SND.stream&&AMP.on"))
    pg.click('#ampBtn'); wait(pg, 900)
    check('amplifier off → sounds listen again', pg.evaluate("!SND.paused&&!!SND.stream"))
    pg.click('#ampBtn'); wait(pg, 400); pg.click('#homeBtn'); wait(pg)
    check('tile shows «● Підсилюю»', 'Підсилюю' in pg.inner_text('.tile.t-amp'))
    pg.click('.tile.t-conv'); pg.click('#cvLis'); wait(pg, 300)
    check('conversation listening turns the amplifier off', pg.evaluate("!AMP.on&&CV.on"))
    pg.click('#cvLis'); pg.click('#homeBtn'); pg.click('.tile.t-amp'); pg.click('#ampBtn'); wait(pg, 400)
    check('starting the amplifier stops conversation listening', pg.evaluate("AMP.on&&!CV.on"))
    pg.context.close()
    pg = mk(b, errors=errors); pg.evaluate("window.__noMic=true")
    pg.click('.tile.t-amp'); pg.click('#ampBtn'); wait(pg, 300)
    check('no microphone → message, off', pg.evaluate("!AMP.on") and 'Немає доступу до мікрофона' in pg.inner_text('.sst'))
    pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'ampPreset': 'xx', 'ampVol': 'a', 'ampTimer': 7})}, errors=errors)
    check('broken amplifier settings → defaults', pg.evaluate("[settings.ampPreset,settings.ampVol,settings.ampTimer].join()") == 'voice,50,0')
    pg.click('.tile.t-amp'); pg.click('#helpBtn'); wait(pg)
    check('help on the screen: its item, «not a hearing aid»', pg.locator('#help details.hi[open]').count() == 1 and 'не слуховий апарат' in pg.inner_text('#help'))
    for L in ('uk', 'ru', 'en'): check(f'help {L}: items = HELP_KEYS, «amp» after «snd»', pg.evaluate(f"HELP['{L}'].length===HELP_KEYS.length&&HELP['{L}'][HELP_KEYS.indexOf('amp')][0].startsWith('🎧')&&HELP_KEYS.indexOf('amp')===HELP_KEYS.indexOf('snd')+1"))
    check('index.html ≤ 300 KB (limit raised in v5)', len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()

    # ===== 4. Вёрстка и тёмная тема =====
    SC = [('amp_off', "go('amp')"), ('amp_on', "AMP.on=true;AMP.end=Date.now()+900000;AMP.hp=true;render()"), ('amp_lost', "AMP.on=false;AMP.end=0;AMP.hp=false;AMP.err='am_lost';render()"),
          ('home', "AMP.on=true;go('home')"), ('help', "AMP.on=false;drawHelp('amp')")]
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors)
            over, dark = [], []
            for name, js in SC:
                pg.evaluate(js); wait(pg, 60)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v4_{name}_{L}_{W}.png'))
            pg.evaluate("closeHelp();go('amp')"); wait(pg, 60)
            vis = pg.evaluate("(()=>{const r=document.querySelector('#ampBtn').getBoundingClientRect();return r.bottom<=document.querySelector('#bar').getBoundingClientRect().top})()")
            check(f'layout v4 {W}×{H} {L}: no overflow, «Turn on» visible at entry' + ('' if not over else f' {over[:2]}'), not over and vis)
            check(f'dark theme v4 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
print('screens:', OUT)
sys.exit(0 if check.done() else 1)
