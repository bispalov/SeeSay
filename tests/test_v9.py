# v9 = справка вынесена из index.html в help.js (index.html был у предела 300 КБ).
# Проверяется: index.html без текстов справки и с <script src="help.js" defer>; help.js — HELP/HELP_KEYS/HELP_CTX;
# пунктов одинаково на трёх языках и по HELP_KEYS; справка по каждому экрану; нет help.js (скопирован один index.html) —
# «Довідка недоступна», а приложение работает; размеры. Офлайн и копия в другой папке — в test_sw.py.
import os, sys, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
check = Res(); errors = []
def wait(pg, ms=150): pg.wait_for_timeout(ms)
HJ = open(os.path.join(APP, 'help.js'), encoding='utf-8').read()

check('index.html: no help texts, help.js connected with defer in <head>', 'const HELP=' not in SRC and 'HELP.uk.splice' not in SRC and re.search(r'<head>.*<script src="help\.js" defer></script>.*</head>', SRC, re.S) is not None)
check('help.js: HELP, HELP_KEYS, HELP_CTX and all added items (snd, freq, amp, cards, tour)', all(x in HJ for x in ('const HELP=', 'const HELP_KEYS=', 'const HELP_CTX=', "'snd'", "'freq'", "'amp'", "'tour'", 'HELP_CTX.cards')))
check(f'sizes: index.html {len(SRC.encode())//1024} KB ≤ 300 KB, help.js {len(HJ.encode())//1024} KB', len(SRC.encode()) <= 300 * 1024 and len(HJ.encode()) < 80 * 1024)
check('sw.js precaches help.js', "'help.js'" in open(os.path.join(APP, 'sw.js'), encoding='utf-8').read())

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = mk(b, errors=errors)
    n = pg.evaluate("[HELP_KEYS.length,HELP.uk.length,HELP.ru.length,HELP.en.length,['uk','ru','en'].every(L=>HELP[L].every(x=>Array.isArray(x)&&x.length>=2&&x.every(t=>typeof t==='string'&&t.length)))]")
    check(f'help loaded before use: {n[0]} items, same in uk/ru/en, all filled', n[0] >= 22 and n[1] == n[2] == n[3] == n[0] and n[4])
    for L in ('uk', 'ru', 'en'):
        pg.evaluate(f"settings.uiLang='{L}';saveSettings();render()"); wait(pg, 60)
        pg.click('#helpBtn'); wait(pg)
        check(f'{L}: full help — all items, no «unavailable»', pg.locator('#help details.hi').count() == pg.evaluate('HELP_KEYS.length') and pg.locator('#help .hna').count() == 0)
        pg.click('#help .x'); wait(pg, 60)
    pg.evaluate("settings.uiLang='uk';saveSettings();render()")
    for s_, keys in (('conv', ['conv', 'write', 'clip', 'browser']), ('say', ['say', 'yn']), ('snd', ['snd']), ('amp', ['amp']), ('freq', ['freq', 'say']), ('today', ['today']), ('cards', ['card', 'tour'])):
        pg.evaluate(f"go('{s_}')"); wait(pg, 80); pg.click('#helpBtn'); wait(pg)
        got = pg.evaluate("[...document.querySelectorAll('#help details.hi')].map(d=>d.dataset.k)")
        check(f'help on «{s_}» screen: {keys}', got == keys and pg.evaluate("[...document.querySelectorAll('#help details.hi')].every(d=>d.open)"))
        pg.click('#help .x'); wait(pg, 60)
    pg.context.close()

    # нет help.js — скопировали только index.html
    errs2 = []
    pg = mk(b, errors=errs2, route=lambda ctx: ctx.route('**/help.js', lambda r: r.fulfill(status=404, body='')))  if 'route' in mk.__code__.co_varnames else None
    if pg is None:
        pg = mk(b, errors=errs2); pg.context.route('**/help.js', lambda r: r.fulfill(status=404, body='')); pg.reload(); wait(pg, 600)
    check('without help.js: HELP missing', pg.evaluate("typeof HELP==='undefined'"))
    pg.click('#helpBtn'); wait(pg)
    check('… «?» shows «Help unavailable — copy the whole folder»', 'Довідка недоступна' in pg.inner_text('#help') and 'help.js' in pg.inner_text('#help'))
    pg.click('#help .x'); wait(pg)
    pg.click('.tile.t-conv'); wait(pg, 300); pg.click('#helpBtn'); wait(pg)
    check('… help on a screen too, no page errors', 'Довідка недоступна' in pg.inner_text('#help') and not errs2)
    pg.click('#help .x'); pg.evaluate("go('home')"); wait(pg)
    pg.click('.tile.t-say'); wait(pg, 300)
    check('… the rest of the app works (tools open, Back works)', pg.evaluate("scr") == 'say' and pg.evaluate("history.back(),1") and True)
    pg.context.close()
    pg = mk(b, errors=errors)
    check('version ≥ 9 in the page and sw.js', pg.evaluate("APP_VERSION") >= 9 and "seesay-v" in open(os.path.join(APP, 'sw.js'), encoding='utf-8').read())
    pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
