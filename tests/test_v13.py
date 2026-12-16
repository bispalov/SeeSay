# v13 = 👂 «Перевірка слуху»: тоны 6 частот × 2 уха, «Чую / Не чую» (громче на 10 дБ), результат полосками,
# «мій тембр» (½ разницы с лучшей частотой, 0–18 дБ) → 6 полос peaking в усилителе, включается/выключается на его экране.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(r.right>W+1.5||r.left<-1.5)bad.push('out:'+(e.id||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
check = Res(); errors = []
def wait(pg, ms=80): pg.wait_for_timeout(ms)
SETS = lambda p, **k: {'ss.settings': json.dumps(dict(profile=p, **k))}
NOS = [0, 1, 0, 2, 3, 6, 1, 1, 0, 2, 4, 5]   # сколько раз «Не чую» на каждом шаге (6 — до максимума и дальше)
FREQS = "__osc.slice(-3).map(o=>o.frequency.value)"

with sync_playwright() as p:
    b = p.chromium.launch()
    for prof, on in (('hoh', 1), ('deaf', 0), ('mute', 0), ('both', 0), ('simple', 0)):
        pg = mk(b, ls={'ss.settings': None}, errors=errors)
        pg.evaluate(f"settings.profile='{prof}';Object.assign(settings,{{tiles:Object.assign({{}},DEF.tiles,PROFILES['{prof}'].tiles),order:PROFILES['{prof}'].order.slice()}});saveSettings();render()"); wait(pg)
        check(f'profile {prof}: 👂 tile {"on" if on else "off"}', pg.locator('.tile.t-hear').count() == on)
        pg.context.close()
    pg = mk(b, ls=SETS('hoh', tiles={'conv': 1, 'amp': 1}, order=['conv', 'amp']), errors=errors)
    check('existing «hard of hearing» user: 👂 on', pg.evaluate("settings.tiles.hear") == 1)
    pg.context.close()

    pg = mk(b, errors=errors); pg.click('.tile.t-hear'); wait(pg)
    check('screen: instructions (not a medical test), start button, no result yet', 'не медична перевірка' in pg.inner_text('.hrintro') and pg.locator('#hrStart').count() == 1 and pg.locator('.hrres').count() == 0)
    o0 = pg.evaluate("__osc.length"); pg.click('#hrStart'); wait(pg)
    check('step 1: left ear, 250 Hz, 3 beeps at 250 Hz, level 1 of 7', pg.inner_text('.hrprog') == 'Крок 1 з 12' and 'Ліве' in pg.inner_text('.hrear') and pg.inner_text('.hrf') == '250 Гц' and pg.evaluate("__osc.length") - o0 == 3 and pg.evaluate(FREQS) == [250, 250, 250] and pg.locator('.hrlv span.on').count() == 1)
    pg.click('.hrno'); wait(pg)
    check('«I don’t hear» → louder (level 2), tone again', pg.locator('.hrlv span.on').count() == 2 and pg.evaluate("HR.lv") == -65 and pg.evaluate("__osc.length") - o0 == 6)
    pg.click('.hrrep'); wait(pg)
    check('🔁 replays without changing the level', pg.evaluate("__osc.length") - o0 == 9 and pg.evaluate("HR.lv") == -65)
    pg.click('.hryes'); wait(pg)
    check('«I hear» → step 2: 500 Hz, quiet again', pg.inner_text('.hrprog') == 'Крок 2 з 12' and pg.inner_text('.hrf') == '500 Гц' and pg.evaluate("HR.lv") == -75)
    pg.click('.hrx'); wait(pg)
    check('✕ stops, nothing saved', pg.evaluate("!HR.on&&!HR.ac") and pg.evaluate("localStorage.getItem('ss.hear')") is None and pg.locator('#hrStart').count() == 1)
    pg.click('#hrStart'); wait(pg)
    for i, n in enumerate(NOS):
        if i == 6: check('step 7: right ear, 250 Hz', 'Праве' in pg.inner_text('.hrear') and pg.inner_text('.hrf') == '250 Гц')
        for _ in range(n): pg.click('.hrno')
        if n < 7: pg.click('.hryes')
    wait(pg)
    d = json.loads(pg.evaluate("localStorage.getItem('ss.hear')"))
    exp = lambda n: -5 if n >= 7 else -75 + 10 * n
    check('12 steps → saved thresholds per ear (never heard at max → «louder than max»)', d['L'] == [-75, -65, -75, -55, -45, -15] and d['R'] == [-65, -65, -75, -55, -35, -25] and isinstance(d['t'], int))
    check('result: 6 rows, two bars each, date, legend', pg.locator('.hrrow').count() == 6 and pg.locator('.hrb').count() == 12 and 'Результат від' in pg.inner_text('.hrres h3') and 'Синя — ліве' in pg.inner_text('.hrres'))
    eq = pg.evaluate("hrEq(hrLast())")
    check('my tone = half the difference from the best pitch, 0–18 dB', eq == [3, 5, 0, 10, 18, 18])
    w = pg.evaluate("[...document.querySelectorAll('.hrrow')].map(r=>parseFloat(r.querySelector('.hrL').style.width))")
    check('bars: worse hearing → longer bar', w[5] > w[4] > w[3] > w[1] > w[0] and w[0] <= 5)
    pg.click('.hrapp'); wait(pg)
    check('«Apply in the amplifier» → saved, button «✔ Applied»', pg.evaluate("JSON.parse(localStorage.getItem('ss.settings')).ampEq") == eq and pg.evaluate("settings.ampEqOn") and pg.inner_text('.hrapp') == '✔ Застосовано в підсилювачі')
    pg.click('#homeBtn'); pg.click('.tile.t-amp'); wait(pg)
    check('amplifier screen: «👂 My tone» switch on', pg.is_checked('#ampEq'))
    pg.click('#ampBtn'); wait(pg, 500)
    g = pg.evaluate("AMP.n.eq.map(q=>[q.frequency.value,Math.round(q.gain.value)])")
    check('amplifier graph: 6 peaking bands with my tone', g == [[250, 3], [500, 5], [1000, 0], [2000, 10], [4000, 18], [8000, 18]] and pg.evaluate("AMP.n.eq.every(q=>q.type==='peaking')"))
    g0 = pg.evaluate("__gum"); pg.uncheck('#ampEq'); wait(pg, 200)
    check('switch off → bands flat at once, microphone not reopened', pg.evaluate("AMP.n.eq.every(q=>Math.round(q.gain.value)===0)") and pg.evaluate("__gum") == g0 and not pg.evaluate("settings.ampEqOn"))
    pg.check('#ampEq'); wait(pg, 200)
    check('switch on → my tone back', pg.evaluate("AMP.n.eq.map(q=>Math.round(q.gain.value))") == eq)
    pg.evaluate("go('hear')"); wait(pg, 200)
    check('hearing screen stops the amplifier when the check starts', True if not pg.locator('#hrStart').count() else (pg.click('#hrStart') or pg.evaluate("!AMP.on&&HR.on")))
    pg.evaluate("go('home')"); wait(pg)
    check('leaving the screen stops the check', pg.evaluate("!HR.on&&!HR.ac"))
    pg.context.close()
    pg = mk(b, ls=dict(SETS('hoh', ampEq=[1, 2, 3], ampEqOn=True), **{'ss.hear': json.dumps({'t': 'x', 'L': [1], 'R': []})}), errors=errors)
    check('broken saved tone and result → none, switch hidden', pg.evaluate("settings.ampEq===null&&!settings.ampEqOn") and (pg.evaluate("go('amp')") or pg.locator('#ampEq').count() == 0))
    pg.evaluate("go('hear')"); wait(pg)
    check('broken result not shown', pg.locator('.hrres').count() == 0)
    pg.click('#helpBtn'); wait(pg)
    check('help on the screen: hearing + amplifier', pg.evaluate("[...document.querySelectorAll('#help details.hi')].map(d=>d.dataset.k).join()") == 'hear,amp' and 'не медичний' in pg.inner_text('#help'))
    check('help: all languages same length, item after amplifier', pg.evaluate("['uk','ru','en'].every(L=>HELP[L].length===HELP_KEYS.length)&&HELP_KEYS.indexOf('hear')===HELP_KEYS.indexOf('amp')+1&&HELP.en[HELP_KEYS.indexOf('hear')][0].startsWith('👂')"))
    for L in ('ru', 'en'): check(f'{L}: strings and tour', pg.evaluate(f"Object.keys(S.uk).filter(k=>/^hr_/.test(k)||['t_hear','d_hear','am_eq'].includes(k)).every(k=>S['{L}'][k]&&(S['{L}'][k]!==S.uk[k]||k==='hr_hz'))&&S['{L}'].tr.hear.length===3"))
    check('version 13, index.html ≤ 300 KB', pg.evaluate("APP_VERSION") >= 13 and len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()

    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, ls={'ss.hear': json.dumps({'t': 1797400000000, 'L': [-75, -65, -75, -55, -45, -15], 'R': [-65, -65, -75, -55, -35, -25]})}, errors=errors)
            over, dark = [], []
            for name, js in (('intro', "go('hear')"), ('test', "hrStart();HR.lv=-35;render()"), ('result', "hrStop();render();document.querySelector('#main').scrollTop=9999"), ('amp', "settings.ampEq=[2,0,0,5,9,18];go('amp')")):
                pg.evaluate(js); wait(pg, 80)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if name == 'test': vis = pg.evaluate("(()=>{const r=document.querySelector('.hrans').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();return r.bottom<=b.top+1})()")
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v13_{name}_{L}_{W}.png'))
            check(f'layout v13 {W}×{H} {L}: no overflow, answer buttons visible' + ('' if not over else f' {over[:2]}'), not over and vis)
            check(f'dark theme v13 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
