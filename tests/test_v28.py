# v28 — единый стиль (DESIGN.md): шапка в одну строку без названия, «Размер текста», буквы клавиатуры внутри клавиш,
# «✕ Закрыть» справа, «Да, показать» слева, рамка 🆘 не под кнопками, ничего не вылезает на 240 и при +30 %.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
check = Res(); errors = []
def wait(pg, ms=150): pg.wait_for_timeout(ms)
def ST(pg): return json.loads(pg.evaluate("localStorage.getItem('ss.settings')"))
FS = "(q=>parseFloat(getComputedStyle(document.querySelector(q)).fontSize))"
def st(**k): return {'ss.settings': json.dumps({'profile': 'hoh', 'tourOffer': False, 'resume': False, **k})}
# буква целиком внутри клавиши; возвращает [все помещаются, наименьший размер, наибольший, доля высоты]
KEYS = """(()=>{const B=[...document.querySelectorAll('.kbw .k')].filter(b=>b.clientWidth);let ok=B.length>10;const f=[];
 for(const b of B){const r=document.createRange();r.selectNodeContents(b);const t=r.getBoundingClientRect(),q=b.getBoundingClientRect();if(t.left<q.left+.5||t.right>q.right-.5)ok=false;f.push(parseFloat(getComputedStyle(b).fontSize))}
 return [ok,Math.min(...f),Math.max(...f),Math.max(...f)/B[0].clientHeight]})()"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = mk(b, ls=st(), errors=errors); wait(pg)
    check('text size: normal by default, nothing changes', pg.evaluate("settings.txt") == 'm' and pg.evaluate("document.documentElement.style.getPropertyValue('--ts')") == '' and pg.evaluate(FS + "('body')") == 20)
    row = pg.evaluate("[...document.querySelectorAll('header>*')].filter(e=>e.getClientRects().length).map(e=>[e.id,Math.round(e.getBoundingClientRect().left),Math.round(e.getBoundingClientRect().top)])")
    check('header on home: logo → ⚙️ → ❓', [r[0] for r in row] == ['ttl', 'setBtn', 'helpBtn'] and row[0][1] < row[1][1] < row[2][1])
    pg.click('.tile.t-say'); wait(pg)
    check('header on a screen: 🏠 → name → ⚙️ → ❓', pg.evaluate("[...document.querySelectorAll('header>*')].filter(e=>e.getClientRects().length).map(e=>e.id).join()") == 'homeBtn,ttl,setBtn,helpBtn')
    key0 = pg.evaluate(KEYS)
    check(f'keyboard letters: inside the keys, one size, ≈0.6 of the key height {key0}', key0[0] and key0[1] == key0[2] and .5 < key0[3] < .7)
    pg.click('#homeBtn'); pg.click('#setBtn'); wait(pg)
    if not pg.locator('#setText').count(): pg.click('#sett .sg[data-g="home"] .sgh'); wait(pg)
    ids = pg.evaluate("[...document.querySelectorAll('#sett select')].map(e=>e.id)")
    check('«Text size» stands right after «Tile size»', ids.index('setText') == ids.index('setSize') + 1)
    x = pg.locator('#sett .mh .x').bounding_box(); t = pg.locator('#sett .mh h2').bounding_box()
    check('«✕ Закрити» on the right of the title', pg.inner_text('#sett .mh .x') == '✕ Закрити' and x['x'] >= t['x'] + t['width'])
    fl = pg.evaluate(FS + "('#sett .fl')")
    pg.select_option('#setText', 'xl'); wait(pg)
    check('+30 % applies at once, saved, shown in the summary', abs(pg.evaluate(FS + "('#sett .fl')") - fl * 1.3) < .1 and ST(pg)['txt'] == 'xl' and 'Дуже крупний' in pg.inner_text('#sett .sg[data-g="home"] .sgh .s'))
    pg.click('#sett .x'); pg.reload(); wait(pg, 300)
    check('kept after restart', pg.evaluate(FS + "('body')") == 26)
    pg.evaluate("go('conv')"); wait(pg)
    check('captions keep their own A−/A+ size', pg.evaluate("[getComputedStyle(document.querySelector('#cvSub')).fontSize,getComputedStyle(document.querySelector('#cvSub')).getPropertyValue('--sf').trim()]")[0] == pg.evaluate("getComputedStyle(document.querySelector('#cvSub')).getPropertyValue('--sf').trim()"))
    pg.evaluate("go('say')"); wait(pg)
    check('keyboard letters do not depend on the text size', pg.evaluate(KEYS)[2] == key0[2])
    pg.context.close()
    pg = mk(b, ls=st(txt='bad'), errors=errors); wait(pg)
    check('broken saved value → normal', pg.evaluate("settings.txt") == 'm' and pg.evaluate(FS + "('body')") == 20)
    pg.evaluate("tourOffer('home')"); wait(pg)
    check('tutorial question: «Yes, show me» on the left', pg.locator('.tyes').bounding_box()['x'] < pg.locator('.tno').bounding_box()['x'])
    pg.evaluate("tourEnd()"); pg.context.close()
    for w, hgt in ((240, 560), (360, 740)):
        for lay in ('abc', 'qw'):
            for ks in (0, 1, 2):
                pg = mk(b, ls=st(kbLay=lay, kbSize=ks), W=w, H=hgt, errors=errors); pg.evaluate("go('say')"); wait(pg, 80); a = pg.evaluate(KEYS)
                pg.evaluate("KB.conv.open=true;go('conv')"); wait(pg, 80); c = pg.evaluate(KEYS); pg.context.close()
                check(f'{w} px, {lay}, size {ks}: letters inside the keys (Say {a[1]}–{a[2]}, Conversation {c[1]}–{c[2]})', a[0] and c[0])
        pg = mk(b, ls=st(txt='xl', sos=[{'n': 'Олена', 't': '0501112233'}, {'n': '', 't': ''}]), W=w, H=hgt, errors=errors); wait(pg)
        over = []
        for s in ('home', 'conv', 'say', 'today', 'ev', 'cards', 'snd', 'amp', 'freq', 'pain', 'subs', 'hear', 'mag'):
            pg.evaluate(f"go('{s}')"); wait(pg, 60)
            if pg.evaluate("document.documentElement.scrollWidth>innerWidth||document.querySelector('#main').scrollWidth>document.querySelector('#main').clientWidth+1"): over.append(s)
        check(f'{w} px, +30 %: no sideways scroll {over}', not over)
        pg.evaluate("go('home');sosOpen()"); wait(pg)
        pad = pg.evaluate("(()=>{const s=document.querySelector('#sos'),fr=parseFloat(getComputedStyle(s).paddingLeft);return Math.min(...[...s.querySelectorAll('button,a')].map(e=>e.getBoundingClientRect().left))-fr})()")
        check(f'{w} px: 🆘 frame does not reach under the buttons', pad >= -.5 and pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#sos')).paddingLeft)") >= 16)
        pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
