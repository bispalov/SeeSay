# v22 = выполнение seesay-pending.md (2026-12-19):
# 1) защита от масштабирования в три слоя (как MyVoice v16 / SeeColor): viewport, .nozoom * {touch-action}, отмена
#    жестов двумя пальцами в JS — настоящий щипок через CDP (новый headless Chromium): контроль на простой странице
#    увеличивается, приложение — нет, в том числе без viewport-ограничения (как при «Принудительном масштабировании»);
# 2) srWire в «Розмові»/«Субтитрах» по образцу SpeechRehab test26: final, только промежуточный + конец, nomatch с текстом
#    и пустой, «ничего» (пустой конец) — перезапуск, ошибки; недосказанное не теряется при паузе (v22).
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
check = Res(); errors = []
def wait(pg, ms=150): pg.wait_for_timeout(ms)
def pinch(pg):
    c = pg.context.new_cdp_session(pg)
    ev = lambda t, pts: c.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})
    ev('touchStart', [(150, 300), (210, 300)])
    for k in range(1, 15): ev('touchMove', [(150 - 8 * k, 300), (210 + 8 * k, 300)]); pg.wait_for_timeout(16)
    ev('touchEnd', []); pg.wait_for_timeout(400)
    return pg.evaluate('visualViewport.scale')
SUB = lambda pg: pg.inner_text('#cvSub')

with sync_playwright() as p:
    # ===== 1. Щипок =====
    b = p.chromium.launch(channel='chromium')
    mob = dict(viewport={'width': 360, 'height': 640}, is_mobile=True, has_touch=True, device_scale_factor=2)
    ctx = b.new_context(**mob); pg = ctx.new_page(); pg.set_content('<meta name=viewport content="width=device-width,initial-scale=1"><div style="height:2000px">x</div>')
    ctrl = pinch(pg); ctx.close()
    check(f'control page: the pinch gesture really zooms (×{ctrl})', ctrl > 1.5)
    for mode in ('app', 'noviewport'):
        ctx = b.new_context(**mob); local_only(ctx)
        if mode == 'noviewport':
            def h(route):
                r = route.fetch(); t = r.text().replace('maximum-scale=1,user-scalable=no,', '')
                route.fulfill(response=r, body=t, headers={**r.headers, 'content-type': 'text/html'})
            ctx.route('**/SeeSay/index.html*', h)
        ctx.add_init_script("localStorage.setItem('ss.settings',JSON.stringify({profile:'hoh'}))")
        pg = ctx.new_page(); pg.goto(URL); wait(pg, 600)
        vp = pg.evaluate("document.querySelector('meta[name=viewport]').content")
        s1 = pinch(pg)
        pg.evaluate("go('pain')"); wait(pg, 300); s2 = pinch(pg)
        check(f'{mode}: pinch on home and on a long screen → ×1 ({s1}, {s2})' + (' — viewport limit removed, other layers hold' if mode == 'noviewport' else ''), s1 == 1 and s2 == 1 and (('user-scalable=no' in vp) == (mode == 'app')))
        if mode == 'app':
            check('html class nozoom, every element pan-x pan-y (buttons too)', pg.evaluate("document.documentElement.classList.contains('nozoom')&&[...document.querySelectorAll('button,svg *,#main')].every(e=>getComputedStyle(e).touchAction==='pan-x pan-y')"))
            y0 = pg.evaluate("document.querySelector('#main').scrollTop+scrollY")
            c = pg.context.new_cdp_session(pg)
            ev = lambda t, pts: c.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(pts)]})
            ev('touchStart', [(180, 500)])
            for k in range(1, 15): ev('touchMove', [(180, 500 - 20 * k)]); pg.wait_for_timeout(16)
            ev('touchEnd', []); wait(pg, 500)
            check('one finger still scrolls a long screen', pg.evaluate("document.querySelector('#main').scrollTop+scrollY") > y0)
        ctx.close()
    b.close()

    # ===== 2. srWire =====
    b = p.chromium.launch()
    for where in ('conv', 'subs'):
        pg = mk(b, errors=errors); pg.evaluate(f"go('{where}');if(!CV.on)cvStart()"); wait(pg, 300)
        pg.evaluate("__srSay('Добрий день',true)"); wait(pg)
        check(f'{where}: final result shown', 'Добрий день' in SUB(pg))
        pg.evaluate("__srSay('коротке',false)"); wait(pg); pg.evaluate("__srEnd()"); wait(pg, 500)
        check(f'{where}: only interim, then end → kept as said, listening restarted', 'Коротке' in SUB(pg) and pg.evaluate("CV.on&&!!CV.rec") and pg.locator('#cvSub .im').count() == 0)
        pg.evaluate("__srNomatch('так')"); wait(pg)
        check(f'{where}: nomatch with text → shown', 'Так' in SUB(pg))
        pg.evaluate("__srSay('ні',false)"); wait(pg); pg.evaluate("__srNomatch()"); wait(pg)
        check(f'{where}: empty nomatch after interim → the interim kept', 'Ні' in SUB(pg) and pg.locator('#cvSub .im').count() == 0)
        n0 = pg.evaluate("__srStarts"); pg.evaluate("CV.t0=Date.now()-5000;__srEnd()"); wait(pg, 500)
        check(f'{where}: empty end («nothing») → restarted, still listening (status shown)', pg.evaluate("__srStarts") == n0 + 1 and pg.evaluate("CV.on") and ('Слухаю' in SUB(pg) or pg.evaluate("CV.lines.length") > 0))
        pg.evaluate("__srErr('no-speech')"); pg.evaluate("__srEnd()"); wait(pg, 500)
        check(f'{where}: «no-speech» error → keeps listening', pg.evaluate("CV.on&&!!CV.rec"))
        pg.evaluate("__srSay('недоказане речення',false)"); wait(pg)
        if where == 'subs': pg.click('#subsBtn')
        else: pg.evaluate("cvStopAll()")
        wait(pg)
        check(f'{where}: pause in the middle of a phrase → what was heard is kept (v22)', 'Недоказане речення' in SUB(pg) and not pg.evaluate("CV.on"))
        pg.evaluate("cvStart()"); wait(pg, 300); pg.evaluate("__srErr('not-allowed')"); wait(pg)
        check(f'{where}: «not-allowed» → stops with a message', not pg.evaluate("CV.on") and pg.locator('#cvSub .st.bad').count() == 1)
        pg.evaluate("go('home')"); pg.context.close()
    pg = mk(b, errors=errors); pg.evaluate("go('subs')"); wait(pg, 300); pg.evaluate("__srErr('network')"); wait(pg)
    check('subs: «network» error → offline message, no «write here» window', 'інтернет' in SUB(pg).lower() and pg.locator('#write').count() == 0)
    check('version 22, index.html ≤ 300 KB', pg.evaluate("APP_VERSION") >= 22 and len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
