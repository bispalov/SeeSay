# v23 = решение пользователя по «уроку второго десятка» (делай все) + вынос инструментов v11–v16 в tools.js (index.html
# был на пределе). Простой вид: обучение само не предлагается; «Що болить» — фигура, сила, «Показати лікарю» и «Ще…»;
# «Розмова» — без A−/A+ и ⋯ (размеры — в ⚙️ у помощника). Остальные профили — как раньше.
import os, sys, json, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
check = Res(); errors = []
def wait(pg, ms=150): pg.wait_for_timeout(ms)
TJ = open(os.path.join(APP, 'tools.js'), encoding='utf-8').read()
check(f'index.html {len(SRC.encode())//1024} KB (room again), tools.js {len(TJ.encode())//1024} KB with pain/call/subs/hearing/magnifier', len(SRC.encode()) <= 270 * 1024 and all(f in TJ for f in ('function drawPain', 'function callOpen', 'function drawSubs', 'function drawHear', 'function drawMag')) and 'function drawPain' not in SRC)
check('index.html: <script src="tools.js"> between its two code parts (not defer)', re.search(r'</script>\s*<script src="tools.js"></script>\s*<script>', SRC) is not None)
SIMPLE = {'ss.settings': json.dumps({'profile': 'simple'}), 'ss.tour.seen': None}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = mk(b, ls=SIMPLE, errors=errors); wait(pg, 1200)
    check('simple view: no tutorial offer on home', pg.locator('#tourBox').count() == 0 and pg.locator('.tour').count() == 0)
    pg.click('.tile.t-pain'); wait(pg, 1200)
    check('simple view: no tutorial offer on a tool screen either', pg.locator('#tourBox').count() == 0)
    check('simple «Where it hurts»: figure, strength 0–10, «Show the doctor», «More…» — nothing else', pg.locator('.pnbody').count() == 1 and pg.locator('.pnn').count() == 11 and pg.locator('.pnshow').count() == 1 and pg.inner_text('.pnmore') == 'Ще…' and pg.locator('.pno,.pnk,.pns,.pnp,.pnsel,.pnsec h3').count() == 0)
    pg.click('[data-z=chest]'); pg.click('.pnn >> nth=6'); wait(pg)
    check('… still works: text for the doctor', pg.evaluate("pnText()") == 'Болить: груди. Сила болю — 6 з 10.')
    pg.click('.pnmore'); wait(pg)
    check('«More…» → all questions appear on the same screen', pg.locator('.pno').count() == 1 and pg.locator('.pnk').count() == 1 and pg.locator('.pns').count() == 1 and pg.locator('.pnp').count() == 1 and pg.locator('.pnmore').count() == 0)
    pg.evaluate("go('conv')"); wait(pg, 300)
    check('simple «Conversation»: no A−/A+ and no ⋯; «Write here» still there', pg.locator('#cvTop .ta,#cvTop .tb,.sa,.sb,.mo').count() == 0 and pg.locator('#cvTop .wr').count() == 1)
    pg.click('#helpBtn'); wait(pg)
    check('help «?» still opens for the helper', pg.locator('#help').count() == 1)
    pg.click('#help .x'); pg.evaluate("tourStart&&tourStart('conv')"); wait(pg, 300)
    check('tutorial can still be started by hand', pg.locator('#tourBox').count() == 1)
    pg.evaluate("tourEnd()"); pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh'}), 'ss.tour.seen': None}, errors=errors); wait(pg, 1200)
    check('other profiles: tutorial offered as before', pg.locator('#tourBox').count() == 1)
    pg.evaluate("tourEnd()"); pg.evaluate("go('pain')"); wait(pg, 300); pg.evaluate("tourEnd()")
    check('other profiles: «Where it hurts» complete, no «More…»', pg.locator('.pno').count() == 1 and pg.locator('.pnmore').count() == 0)
    pg.evaluate("go('conv')"); wait(pg, 300); pg.evaluate("tourEnd()")
    check('other profiles: conversation keeps A−/A+ and ⋯', pg.locator('.sa').count() == 1 and pg.locator('.mo').count() == 1)
    check('version 23', pg.evaluate("APP_VERSION") >= 23)
    pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
