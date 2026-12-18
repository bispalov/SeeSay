# v21 = просьба пользователя: запретить масштабирование окна двумя пальцами (и двойным касанием), чтобы интерфейс не
# «портился» случайно. viewport: maximum-scale=1, user-scalable=no; html: touch-action pan-x pan-y (прокрутка остаётся).
import os, sys, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
check = Res(); errors = []
m = re.search(r'<meta name="viewport" content="([^"]*)">', SRC)
check('viewport: no zoom (maximum-scale=1, user-scalable=no), keeps width, scale 1, notch area', m and all(x in m.group(1).split(',') for x in ('width=device-width', 'initial-scale=1', 'maximum-scale=1', 'user-scalable=no', 'viewport-fit=cover')))
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = mk(b, errors=errors)
    check('page: pinch gestures off, scrolling on (touch-action pan-x pan-y)', pg.evaluate("getComputedStyle(document.documentElement).touchAction") == 'pan-x pan-y')
    pg.evaluate("go('pain')"); pg.wait_for_timeout(200)
    check('screens still scroll (pain screen longer than the window)', pg.evaluate("(()=>{const m=document.querySelector('#main');const a=m.scrollTop;m.scrollTop=300;return m.scrollTop>a||document.scrollingElement.scrollHeight>innerHeight})()"))
    check('version 21', pg.evaluate("APP_VERSION") >= 21)
    check('no page errors', not errors)
    b.close()
sys.exit(0 if check.done() else 1)
