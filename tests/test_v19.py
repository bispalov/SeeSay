# v19 = «сторож тишины» распознавания (отзыв: ТВ то распознаётся почти идеально, то совсем нет): если 9 с нет ни одного
# слова и ничего не распознаётся прямо сейчас — приём тихо перезапускается. В «Субтитрах» и «Розмові»; не во время паузы,
# не во время речи (промежуточный текст), не на других экранах.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
check = Res(); errors = []
def wait(pg, ms): pg.wait_for_timeout(ms)
ST = "(window.__srStarts||0)"
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = mk(b, errors=errors); pg.evaluate("go('subs')"); wait(pg, 400)
    s0 = pg.evaluate(ST)
    wait(pg, 7000)
    check('captions: no restart before 9 s of silence', pg.evaluate(ST) == s0 and pg.evaluate("CV.wd") == 0)
    wait(pg, 3500)
    check('… after 9 s without a word → listening restarted quietly, still on', pg.evaluate(ST) == s0 + 1 and pg.evaluate("CV.wd") == 1 and pg.evaluate("CV.on&&!!CV.rec") and pg.inner_text('#subsBtn') == '⏸ Пауза')
    s1 = pg.evaluate(ST)
    for _ in range(4):
        pg.evaluate("__srSay('Новини дня',true)"); wait(pg, 3000)
    check('words keep coming every 3 s → no restart', pg.evaluate(ST) == s1 and 'Новини дня' in pg.inner_text('#cvSub'))
    pg.evaluate("__srSay('довге речення яке ще триває',false)"); wait(pg, 11000)
    check('speech in progress (interim text) → no restart', pg.evaluate(ST) == s1)
    pg.evaluate("__srSay('довге речення яке ще триває',true)")
    pg.click('#subsBtn'); wait(pg, 11000)
    check('paused → no restart', pg.evaluate(ST) == s1 and not pg.evaluate("CV.on"))
    pg.evaluate("go('home')"); wait(pg, 300)
    pg.evaluate("go('conv');cvStart()"); wait(pg, 400); s2 = pg.evaluate(ST)
    wait(pg, 10500)
    check('conversation: the same restart after 9 s of silence', pg.evaluate(ST) == s2 + 1 and pg.evaluate("CV.on&&!!CV.rec"))
    pg.evaluate("go('home')"); wait(pg, 10500)
    check('other screens: nothing listens, nothing restarts', pg.evaluate("!CV.on&&!CV.rec") and pg.evaluate(ST) == s2 + 1)
    check('help «Captions» explains the quiet restart (3 languages)', pg.evaluate("['uk','ru','en'].every(L=>/9/.test(HELP[L][HELP_KEYS.indexOf('subs')].slice(-1)[0]))"))
    check('version 19, index.html ≤ 300 KB', pg.evaluate("APP_VERSION") >= 19 and len(SRC.encode('utf-8')) <= 300 * 1024)
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
