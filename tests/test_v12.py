# v12 = два новых инструмента: 📣 «Покликати» (позвать близкого звоном, вибрацией и фразой вслух до «✔ Іду!») и
# 📺 «Субтитри» (только субтитры крупно на весь экран, тот же движок, что «Розмова»).
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(r.right>W+1.5||r.left<-1.5)bad.push('out:'+(e.id||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
check = Res(); errors = []
def wait(pg, ms=100): pg.wait_for_timeout(ms)
SETS = lambda p, **k: {'ss.settings': json.dumps(dict(profile=p, **k))}
SPOKEN = "(__spoken||[]).slice(-1)[0]"
def tap(pg, sel):   # координатами: pg.click по кнопке, ставшей неактивной рядом, в headless иногда «теряется»
    bb = pg.locator(sel).first.bounding_box(); pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)

with sync_playwright() as p:
    b = p.chromium.launch()
    for prof, call, subs in (('hoh', 0, 1), ('deaf', 0, 1), ('mute', 1, 0), ('both', 1, 1), ('simple', 1, 0)):
        pg = mk(b, ls={'ss.settings': None}, errors=errors)
        pg.evaluate(f"settings.profile='{prof}';Object.assign(settings,{{tiles:Object.assign({{}},DEF.tiles,PROFILES['{prof}'].tiles),order:PROFILES['{prof}'].order.slice()}});saveSettings();render()"); wait(pg)
        check(f'profile {prof}: 📣 {"on" if call else "off"}, 📺 {"on" if subs else "off"}', (pg.locator('.tile.t-call').count() == call) and (pg.locator('.tile.t-subs').count() == subs))
        pg.context.close()
    for prof, call, subs in (('mute', 1, 0), ('deaf', 0, 1)):
        pg = mk(b, ls=SETS(prof, tiles={'conv': 1, 'say': 1, 'pain': 0}, order=['say', 'conv']), errors=errors)
        check(f'existing {prof} user: call={call}, subs={subs}, pain kept as saved', pg.evaluate("[settings.tiles.call,settings.tiles.subs,settings.tiles.pain]") == [call, subs, 0] and pg.evaluate("['call','subs'].every(t=>settings.order.includes(t))"))
        pg.context.close()

    # ===== 📣 Покликати =====
    pg = mk(b, ls=SETS('mute'), errors=errors)
    o0 = pg.evaluate("__osc.length"); pg.click('.tile.t-call'); wait(pg, 200)
    check('tile → full screen call: 📣, phrase, «✔ Coming!» big', pg.locator('#callov').count() == 1 and pg.inner_text('#callov .clt') == 'Підійдіть, будь ласка!' and pg.inner_text('.clgo') == '✔ Іду!')
    check('chime (3 tones) at once, screen kept on, vibration', pg.evaluate("__osc.length") - o0 >= 3 and pg.evaluate("window.__wl") and pg.evaluate("(__vib||[]).length") >= 1)
    wait(pg, 1300)
    check('then the phrase aloud', pg.evaluate(SPOKEN) == 'Підійдіть, будь ласка!')
    o1 = pg.evaluate("__osc.length"); wait(pg, 4200)
    check('repeats: chime again after ~5 s', pg.evaluate("__osc.length") - o1 >= 3)
    pg.click('.clc >> nth=2'); wait(pg, 150)
    check('another phrase → title, spoken, saved', pg.inner_text('#callov .clt') == 'Допоможіть встати' and pg.evaluate(SPOKEN) == 'Допоможіть встати' and pg.evaluate("localStorage.getItem('ss.callPh')") == '2')
    pg.click('.clgo'); wait(pg, 200)
    o2 = pg.evaluate("__osc.length"); wait(pg, 5600)
    check('«✔ Coming!» → closed, no more chimes, screen lock released', pg.locator('#callov').count() == 0 and pg.evaluate("__osc.length") == o2 and pg.evaluate("!CALL.on&&!CALL.ac"))
    pg.click('.tile.t-call'); wait(pg, 200)
    check('next time — the last chosen phrase', pg.inner_text('#callov .clt') == 'Допоможіть встати')
    pg.evaluate("history.back()"); wait(pg, 300)
    check('«Back» stops the call', pg.locator('#callov').count() == 0 and pg.evaluate("!CALL.on"))
    pg.click('.tile.t-call'); wait(pg, 100); pg.evaluate("CALL.t0=Date.now()-181000;clearTimeout(CALL.tm);callLoop()"); wait(pg, 100)
    check('after 3 minutes it stops by itself', pg.locator('#callov').count() == 0 and pg.evaluate("!CALL.on"))
    pg.click('.tile.t-call'); wait(pg, 100); pg.click('.clx'); wait(pg)
    check('«✕ Stop» closes too', pg.locator('#callov').count() == 0)
    pg.context.close()
    pg = mk(b, L='en', ls=dict(SETS('simple'), **{'ss.callPh': '9'}), url_q='?open=call', errors=errors); wait(pg, 1400)
    check('shortcut ?open=call; English phrase; broken saved phrase → first', pg.locator('#callov').count() == 1 and pg.inner_text('#callov .clt') == 'Please come here!' and pg.evaluate(SPOKEN) == 'Please come here!')
    pg.evaluate("callClose()"); pg.context.close()

    # ===== 📺 Субтитри =====
    pg = mk(b, errors=errors); s0 = pg.evaluate("__srStarts||0")
    pg.click('.tile.t-subs'); wait(pg, 300)
    check('tile → captions screen, listening at once, 🎤 in the header, screen kept on', pg.evaluate("scr") == 'subs' and pg.evaluate("CV.on&&!!CV.rec") and pg.inner_text('#micDot') == '● 🎤' and pg.evaluate("!!SUBS_WL"))
    pg.evaluate("__srSay('Добрий вечір, у ефірі новини',true)"); wait(pg)
    pg.evaluate("__srSay('Сьогодні тепло',false)"); wait(pg)
    t = pg.inner_text('#cvSub')
    check('final text and fainter interim in the big box', 'Добрий вечір, у ефірі новини' in t and pg.inner_text('#cvSub .im') == 'Сьогодні тепло')
    f0 = pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#cvSub')).fontSize)")
    check('default size 46 px, box fills the screen', f0 == 46 and pg.evaluate("document.querySelector('#cvSub').getBoundingClientRect().height") > 300)
    tap(pg, '.sbp'); tap(pg, '.sbp'); wait(pg)
    check('A+ twice → 72 px, A+ inactive at the top, saved', pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#cvSub')).fontSize)") == 72 and pg.is_disabled('.sbp') and pg.evaluate("JSON.parse(localStorage.getItem('ss.settings')).subsSize") == 4)
    for _ in range(4): tap(pg, '.sbm'); wait(pg, 60)
    check('A− to the bottom → 28 px, A− inactive', pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#cvSub')).fontSize)") == 28 and pg.is_disabled('.sbm'))
    pg.evaluate("__srEnd()"); wait(pg, 600)
    check('recognition ended → restarts by itself on this screen', pg.evaluate("CV.on&&!!CV.rec"))
    tap(pg, '#subsBtn'); wait(pg)
    check('«⏸ Pause» → not listening, screen lock released, button «▶ Listen»', pg.evaluate("!CV.on&&!CV.rec&&!SUBS_WL") and pg.inner_text('#subsBtn') == '▶ Слухати')
    tap(pg, '#subsBtn'); wait(pg)
    check('«▶ Listen» → listening again', pg.evaluate("CV.on&&!!CV.rec"))
    pg.evaluate("()=>{window.__ans=false;window.confirm=()=>window.__ans}"); tap(pg, '.sbx'); wait(pg)
    check('🗑 asks; «no» keeps the text', 'новини' in pg.inner_text('#cvSub'))
    pg.evaluate("()=>{window.__ans=true}"); tap(pg, '.sbx'); wait(pg)
    check('«yes» clears', 'новини' not in pg.inner_text('#cvSub'))
    tap(pg, '#homeBtn'); wait(pg, 200)
    check('leaving the screen stops listening', pg.evaluate("!CV.on&&!CV.rec"))
    pg.evaluate("Object.defineProperty(navigator,'onLine',{configurable:true,get:()=>false})"); pg.click('.tile.t-subs'); wait(pg, 200)
    check('offline: message on the screen, no «write here» window', 'інтернет' in pg.inner_text('#cvSub').lower() and pg.locator('#write').count() == 0)
    pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'subsSize': 9})}, url_q='?open=subs', errors=errors); wait(pg, 300)
    check('shortcut ?open=subs listens; broken size → 46 px', pg.evaluate("scr") == 'subs' and pg.evaluate("CV.on") and pg.evaluate("settings.subsSize") == 2)
    pg.click('#helpBtn'); wait(pg)
    check('help on captions: captions + conversation items', pg.evaluate("[...document.querySelectorAll('#help details.hi')].map(d=>d.dataset.k).join()") == 'subs,conv')
    check('help: 25 items in all languages, call after help, captions after conversation', pg.evaluate("HELP_KEYS.length>=25&&['uk','ru','en'].every(L=>HELP[L].length===HELP_KEYS.length)&&HELP_KEYS.indexOf('call')===HELP_KEYS.indexOf('sos')+1&&HELP_KEYS.indexOf('subs')===HELP_KEYS.indexOf('conv')+1&&HELP.uk[HELP_KEYS.indexOf('call')][0].startsWith('📣')&&HELP.en[HELP_KEYS.indexOf('subs')][0].startsWith('📺')"))
    for L in ('ru', 'en'): check(f'{L}: strings and tour', pg.evaluate(f"Object.keys(S.uk).filter(k=>/^(cl_|sb_)/.test(k)||['t_call','d_call','t_subs','d_subs'].includes(k)).every(k=>S['{L}'][k]&&S['{L}'][k]!==S.uk[k]||/^(sb_stop)$/.test(k))&&S['{L}'].tr.subs.length===4"))
    check('version 12, index.html ≤ 300 KB', pg.evaluate("APP_VERSION") >= 12 and len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()

    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors)
            over, dark = [], []
            for name, js in (('subs', "go('subs');__srSay('Добрий вечір, у ефірі новини. Сьогодні тепло, до плюс п’яти',true)"), ('subs4', "settings.subsSize=4;cvSubDraw()"),
                             ('call', "go('home');callOpen()"), ('call2', "document.querySelectorAll('.clc')[4].click()")):
                pg.evaluate(js); wait(pg, 80)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v12_{name}_{L}_{W}.png'))
            vis = pg.evaluate("(()=>{const r=document.querySelector('.clgo').getBoundingClientRect();return r.bottom<=innerHeight&&r.top>=0})()")
            pg.evaluate("callClose();go('subs')"); wait(pg, 60)
            vis2 = pg.evaluate("(()=>{const r=document.querySelector('#subsBtn').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();return r.bottom<=b.top+1})()")
            check(f'layout v12 {W}×{H} {L}: no overflow, «Coming!» and «Pause» visible' + ('' if not over else f' {over[:2]}'), not over and vis and vis2)
            check(f'dark theme v12 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.evaluate("cvStopAll()"); pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
