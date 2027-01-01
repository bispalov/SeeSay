# v10 = просьба пользователя: свой порядок плиток и их «важность».
# Проверяется: кнопка «✏️ Налаштувати плитки» (нет в простом виде), режим правки — все инструменты, скрытые бледные;
# ◀ ▶ двигают и сохраняют; ⭐ — первой и во всю ширину, двигается только среди важных; 👁 — скрыть/показать;
# «↺ Як було у профілі» с вопросом; «Назад» и «Готово»; ⚙️ — список в том же порядке с ⭐, вход в правку, сброс;
# перенос испорченных ⭐; справка; вёрстка и тёмная тема.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(r.right>W+1.5||r.left<-1.5)bad.push('out:'+(e.id||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
check = Res(); errors = []
def wait(pg, ms=100): pg.wait_for_timeout(ms)
ST = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('ss.settings'))")
HOME = "[...document.querySelectorAll('.tg:not(.tgedit) .tile')].map(b=>b.dataset.t).filter(t=>['conv','amp','snd','say','freq','yn','card','today','sos'].includes(t)).join()"
EDIT = "[...document.querySelectorAll('.tgedit .tile')].filter(b=>['conv','amp','snd','say','freq','yn','card','today','sos'].includes(b.dataset.t)).map(b=>b.dataset.t+(b.classList.contains('off')?'-':'')+(b.classList.contains('big')?'*':'')).join()"

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = mk(b, errors=errors)
    order0 = pg.evaluate("settings.order.join()")
    check('home: visible tiles in the saved order, button «✏️ Arrange tiles» below', pg.evaluate(HOME) == 'conv,amp,snd,say,freq,card,today' and pg.inner_text('#tileEdit') == '✏️ Налаштувати плитки')
    pg.click('#tileEdit'); wait(pg)
    check('edit mode: all tools, hidden pale, note with ◀ ▶', pg.evaluate(EDIT) == 'conv,amp,snd,say,freq,yn-,card,today,sos-' and '◀ ▶' in pg.inner_text('.tenote') and pg.locator('.tg:not(.tgedit)').count() == 0)
    check('first «earlier» and last «later» inactive', pg.is_disabled('.tile.t-conv .tmp') and pg.evaluate("(()=>{const a=[...document.querySelectorAll('.tgedit .tmn')];return a[a.length-1].disabled})()") and not pg.is_disabled('.tile.t-conv .tmn'))
    pg.click('.tile.t-conv .tmn'); wait(pg)
    check('▶ on «Conversation» → after «Amplifier», saved', pg.evaluate(EDIT).startswith('amp,conv,snd') and ST(pg)['order'][:3] == ['amp', 'conv', 'snd'])
    pg.click('.tile.t-card .tmp'); wait(pg); pg.click('.tile.t-card .tmp'); wait(pg)
    check('◀ twice on «Cards» → two places earlier', pg.evaluate(EDIT).startswith('amp,conv,snd,say,card,freq,yn-,today'))
    pg.click('.tile.t-yn .tmv'); wait(pg)
    check('👁 on hidden «Yes/No» → shown', 'yn,' in pg.evaluate(EDIT) + ',' and ST(pg)['tiles']['yn'] == 1)
    pg.click('.tile.t-amp .tmv'); wait(pg)
    check('👁 on «Amplifier» → hidden (pale)', 'amp-' in pg.evaluate(EDIT) and ST(pg)['tiles']['amp'] == 0)
    pg.click('.tile.t-say .tms'); wait(pg)
    check('⭐ on «Say» → first, big, saved', pg.evaluate(EDIT).startswith('say*,') and ST(pg)['star'] == {'say': 1})
    pg.click('.tile.t-sos .tms'); wait(pg)
    check('⭐ on hidden «Help» → shown and important, second among important', pg.evaluate(EDIT).startswith('say*,sos*,') and ST(pg)['tiles']['sos'] == 1)
    check('important ones move only among themselves', pg.is_disabled('.tile.t-sos .tmn') and not pg.is_disabled('.tile.t-sos .tmp') and pg.is_disabled('.tile.t-amp .tmp'))
    pg.click('.tile.t-sos .tmp'); wait(pg)
    check('◀ on important «Help» → first', pg.evaluate(EDIT).startswith('sos*,say*,'))
    pg.click('.tedone'); wait(pg)
    order = pg.evaluate(HOME)
    check('«✔ Done» → home: important first, hidden gone, my order', order == 'sos,say,conv,snd,card,freq,yn,today')
    w = pg.evaluate("[document.querySelector('.tile.t-sos').getBoundingClientRect().width,document.querySelector('.tg').getBoundingClientRect().width,document.querySelector('.tile.t-conv').getBoundingClientRect().width]")
    check('important tile — full width; others two per row', abs(w[0] - w[1]) < 2 and w[2] < w[1] * 0.6)
    pg.click('.tile.t-sos'); wait(pg)
    check('important tile opens its tool', pg.locator('#sos').count() == 1)
    pg.evaluate("sosClose()"); wait(pg)
    pg.reload(); wait(pg, 400)
    check('after restart — same order and ⭐', pg.evaluate(HOME) == order)
    pg.click('#tileEdit'); wait(pg); pg.evaluate("history.back()"); wait(pg, 300)
    check('«Back» leaves the edit mode, stays on home', pg.locator('.tgedit').count() == 0 and pg.evaluate("scr") == 'home')
    pg.click('#tileEdit'); wait(pg)
    pg.click('.tereset'); pg.click('#stNo'); wait(pg)
    check('«As in the profile» → question; «no» keeps', pg.evaluate("settings.star.sos===1"))
    pg.click('.tereset'); pg.click('#stYes'); wait(pg)
    check('«yes» → profile order, no ⭐, profile tiles', pg.evaluate("settings.order.join()") == pg.evaluate("PROFILES.hoh.order.join()") and ST(pg)['star'] == {} and pg.evaluate(EDIT) == 'conv,amp,snd,today,say,freq,card,yn-,sos-')
    pg.click('.tedone'); wait(pg)
    # ⚙️
    pg.evaluate("settings.star={card:1};settings.order=['conv','amp','snd','today','say','freq','card','yn','sos'];saveSettings();render()")
    pg.click('#setBtn'); wait(pg); pg.click('.st-gr[data-g=scr]'); pg.click('[data-p=home]'); wait(pg)
    lab = pg.evaluate("[...document.querySelectorAll('[id^=setTile_]')].map(i=>i.id.replace('setTile_',''))")
    check('⚙️: tile list in the home order, ⭐ mark', lab[0] == 'card' and '⭐' in pg.inner_text('label:has(#setTile_card)') and pg.locator('#setTileEdit').count() == 1 and pg.locator('#setTileReset').count() == 1)
    pg.uncheck('#setTile_card'); wait(pg)
    check('⚙️: hiding an important tile removes ⭐', 'card' not in ST(pg)['star'])
    pg.click('#setTileEdit'); wait(pg, 200)
    check('⚙️ «Arrange tiles» → settings closed, edit mode on home', pg.locator('#sett').count() == 0 and pg.locator('.tgedit').count() == 1)
    pg.click('.tedone'); pg.context.close()
    # вид «Одразу розмова» → из ⚙️ в правку на экране инструментов
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'home': 'conv'})}, errors=errors)
    pg.click('#setBtn'); wait(pg); pg.click('#stClose'); pg.click('.st-gr[data-g=scr]'); pg.click('[data-p=home]'); wait(pg)
    pg.click('#setTileEdit'); wait(pg, 200)
    check('«Conversation at once» view: edit opens on the tools screen', pg.evaluate("scr") == 'home' and pg.locator('.tgedit').count() == 1)
    pg.context.close()
    # простой вид — без кнопки; испорченные ⭐
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'simple', 'star': ['x']})}, errors=errors)
    check('simple view: no «Arrange tiles» on home', pg.locator('#tileEdit').count() == 0)
    check('broken ⭐ (array) → none', pg.evaluate("JSON.stringify(settings.star)") == '{}')
    pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'star': {'say': 1, 'zzz': 1, 'card': 0}})}, errors=errors)
    check('⭐ of unknown tool and zero dropped', pg.evaluate("JSON.stringify(settings.star)") == '{"say":1}' and pg.evaluate(HOME).startswith('say,'))
    check('help «Home screen» explains arranging tiles', 'Налаштувати плитки' in pg.evaluate("HELP.uk[HELP_KEYS.indexOf('home')].join(' ')"))
    for L in ('ru', 'en'): check(f'{L}: help and strings', pg.evaluate(f"/✏️/.test(HELP['{L}'][HELP_KEYS.indexOf('home')].join(' '))&&['te_open','te_note','te_reset','te_resetq','te_star','te_hide'].every(k=>S['{L}'][k]&&S['{L}'][k]!==S.uk[k])"))
    check('version 10', pg.evaluate("APP_VERSION") >= 10 and 'seesay-v' in open(os.path.join(APP, 'sw.js'), encoding='utf-8').read())
    check('index.html ≤ 300 KB', len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()
    # вёрстка
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors)
            over, dark = [], []
            for sz in ('s', 'm', 'l', 'xl'):
                pg.evaluate(f"settings.size='{sz}';settings.star={{conv:1,say:1}};TE.on=false;render()"); wait(pg, 50)
                for mode in ('home', 'edit'):
                    if mode == 'edit': pg.evaluate("TE.on=true;render()"); wait(pg, 50)
                    o = pg.evaluate(OVER)
                    if o['sw'] > W or o['bad']: over.append((sz, mode, o['bad']))
                    f = pg.evaluate(AUDIT)
                    if f: dark.append((sz, mode, f[:2]))
                    if L == 'uk' and sz in ('m', 'xl') or (W == 240 and sz == 'm'): pg.screenshot(path=os.path.join(OUT, f'v10_{mode}_{sz}_{L}_{W}.png'), full_page=True)
            check(f'layout v10 {W}×{H} {L}: home and edit, sizes s–xl, no overflow' + ('' if not over else f' {over[:2]}'), not over)
            check(f'dark theme v10 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
