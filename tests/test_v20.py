# v20 = замечание пользователя: в «Розмові» после «✔ Готово» у собеседника написанный им текст почти не виден на небольшом
# экране. Теперь: своя клавиатура ответа сворачивается, текст показывается с начала и подсвечивается; ~20 с субтитры
# не уезжают от него вниз, даже если приходит распознанная речь; потом — как обычно.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
check = Res(); errors = []
def wait(pg, ms=200): pg.wait_for_timeout(ms)
LONG = 'Добрий день! Вам потрібно пройти до кабінету номер дванадцять на другому поверсі, там лікар вас прийме о десятій'
VIS = "(()=>{const s=document.querySelector('#cvSub'),w=s.querySelector('.wrnew');if(!w)return null;const a=s.getBoundingClientRect(),c=w.getBoundingClientRect();return c.top>=a.top-1&&c.top<a.bottom-20})()"
with sync_playwright() as p:
    b = p.chromium.launch()
    for W, H, L in ((313, 556, 'uk'), (360, 640, 'ru'), (240, 427, 'en'), (800, 1280, 'uk')):
        pg = mk(b, W=W, H=H, L=L, ls={'ss.settings': json.dumps({'profile': 'both'})}, errors=errors); pg.evaluate("go('conv')"); wait(pg)
        pg.evaluate("writeClose();for(let i=0;i<8;i++)cvAdd('Раніше сказане речення номер '+i,'them');KB.conv.open=true;render()"); wait(pg)
        check(f'{W}×{H}: before — my reply keyboard open', pg.locator('#main .kbw').count() == 1)
        pg.evaluate("writeOpen()"); wait(pg); pg.evaluate(f"writeDone({json.dumps(LONG)})"); wait(pg, 300)
        check(f'{W}×{H} {L}: after «Done» — my keyboard folded, the written text shown from its start and highlighted', not pg.evaluate("KB.conv.open") and pg.evaluate(VIS) is True and pg.inner_text('#cvSub .wrnew').startswith('✍️ Добрий день!'))
        check(f'{W}×{H}: subtitles box on screen', pg.evaluate("(()=>{const r=document.querySelector('#cvSub').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();return r.top>=0&&r.top<b.top-60})()"))
        f = pg.evaluate(AUDIT); check(f'{W}×{H}: dark theme 0 findings' + (f' {f[:2]}' if f else ''), not f)
        if W in (313, 240): pg.screenshot(path=os.path.join(OUT, f'v20_done_{L}_{W}.png'))
        pg.context.close()
    pg = mk(b, W=313, H=556, ls={'ss.settings': json.dumps({'profile': 'hoh'})}, errors=errors); pg.evaluate("go('conv')"); wait(pg)
    pg.evaluate("for(let i=0;i<8;i++)cvAdd('Раніше сказане речення номер '+i,'them')"); pg.evaluate("writeOpen()"); wait(pg); pg.evaluate(f"writeDone({json.dumps(LONG)})"); wait(pg)
    for i in range(3): pg.evaluate(f"cvAdd('Нова розпізнана фраза {i}','them')"); wait(pg, 100)
    check('recognised speech right after — the written text stays in view (pinned)', pg.evaluate(VIS) is True)
    pg.evaluate("CV.pin=Date.now()-1;cvAdd('Ще одна фраза','them')"); wait(pg)
    check('after the pin time — subtitles go to the newest as usual, highlight gone', pg.evaluate("(()=>{const s=document.querySelector('#cvSub');return s.scrollTop+s.clientHeight>=s.scrollHeight-2})()") and pg.locator('#cvSub .wrnew').count() == 0)
    pg.evaluate("writeOpen()"); wait(pg); pg.evaluate("writeDone('   ')"); wait(pg)
    check('empty «Done» changes nothing', pg.evaluate("CV.lines.filter(l=>l.w==='wr').length") == 1)
    check('version 20, index.html ≤ 300 KB', pg.evaluate("APP_VERSION") >= 20 and len(SRC.encode('utf-8')) <= 300 * 1024)
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
