# v5 = этап 4: картки для незнайомих (короткі, сценарії, свої; картка на весь екран з відповіддю співрозмовника),
# «Взяти з «Мій голос» / «Говоримо разом»» (ключі mv./aac. на тому ж сайті), навчання по кроках на всіх екранах
# (пропозиція, кроки, блокування натискань, голос мовою меню, «Назад», налаштування, довідка, геометрія на 4 розмірах).
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]')||e.closest('.qs')||e.closest('.scw.flip'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(e.id!=='tourHole'&&(r.right>W+1.5||r.left<-1.5))bad.push('out:'+(e.id||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
GEO = r"""(()=>{const b=document.querySelector('#tourBox').getBoundingClientRect(),h=document.querySelector('#tourHole').getBoundingClientRect(),H=innerHeight,W=innerWidth;
 const inside=b.top>=0&&b.bottom<=H+1&&b.left>=0&&b.right<=W+1;const fit=h.height+b.height+24<=H;const over=!(b.bottom<=h.top+1||b.top>=h.bottom-1);
 const low=b.bottom>=H-12&&b.top-h.top>=40;   // высокий элемент: окно внизу поверх его низа, верх открыт (правило Govorim)
 return {inside,ok:!fit||!over||low,hole:h.height>4}})()"""
check = Res(); errors = []
def wait(pg, ms=120): pg.wait_for_timeout(ms)
ST = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('ss.settings'))")
NOSEEN = {'ss.tour.seen': None}

with sync_playwright() as p:
    b = p.chromium.launch()
    # ===== 1. Картки =====
    pg = mk(b, errors=errors)
    check('tile «Картки»', pg.inner_text('.tile.t-card .l') == 'Картки')
    pg.click('.tile.t-card'); wait(pg)
    check('cards screen: emergency, 3 short, 6 situations, my cards', pg.inner_text('#ttl .tt') == 'Картки' and pg.inner_text('#ttl .te') == '🪪' and pg.locator('.cdl0').count() == 1 and pg.locator('.cstd .cdi').count() == 3 and pg.locator('.cscn .cdsc').count() == 6 and pg.locator('#cdIn').count() == 1)
    pg.click('.cdl0'); wait(pg); check('emergency card opens from here', pg.locator('#card').count() == 1)
    pg.click('#card .x'); pg.click('.sc-pharm'); wait(pg)
    check('situation «Аптека»: 4 requests', pg.locator('.cdl .cdi').count() == 4 and 'Аптека' in pg.inner_text('#main'))
    pg.click('.cdi >> nth=2'); wait(pg)
    check('card full screen: text, turned over for the person opposite', pg.inner_text('#scard .sct') == 'Скільки це коштує?' and 'flip' in pg.get_attribute('#scard .scw', 'class'))
    fs = float(pg.evaluate("parseFloat(document.querySelector('#scard .sct').style.fontSize)"))
    check('text big (≥ 30 px) and reply buttons visible', fs >= 30 and all(pg.locator(f'#scard .{c}').is_visible() for c in ('sy', 'sn', 'sw')))
    pg.click('#scard .sy'); wait(pg)
    check('«✔ Так» → answer big for me, not turned over', 'Так' in pg.inner_text('#scard .sca') and 'y' in pg.get_attribute('#scard .sca', 'class') and len(pg.evaluate("__vib")) >= 1 and not pg.evaluate("!!document.querySelector('#scard .sca').closest('.flip')"))
    pg.click('#scard .sn'); wait(pg); check('«✖ Ні» → answer «Ні»', 'Ні' in pg.inner_text('#scard .sca') and 'n' in pg.get_attribute('#scard .sca', 'class'))
    pg.evaluate("window.__spoken=[]"); pg.click('#scard .rd'); wait(pg); check('🔊 reads the card aloud', pg.evaluate("__spoken") == ['Скільки це коштує?'])
    pg.click('#scard .flp'); wait(pg); check('⟳ turns it back', 'flip' not in pg.get_attribute('#scard .scw', 'class'))
    check('shown card counted in frequent phrases', any(x['s'] == 'Скільки це коштує?' for x in json.loads(pg.evaluate("localStorage.getItem('ss.freq.uk')") or '[]')))
    pg.evaluate("history.back()"); wait(pg, 250); check('Back closes the card', pg.locator('#scard').count() == 0 and pg.locator('.cdl .cdi').count() == 4)
    pg.click('.cdi >> nth=0'); pg.click('#scard .sw'); wait(pg)
    check('«✍️ Напишіть» → «Write here»', pg.locator('#scard').count() == 0 and pg.locator('#write .kbw').count() == 1)
    pg.evaluate("writeClose()"); pg.evaluate("history.back()"); wait(pg, 250)
    check('Back from a situation → all cards', pg.locator('.cscn').count() == 1)
    pg.fill('#cdIn', 'Я з собакою-поводирем'); pg.click('.cdgo'); wait(pg)
    pg.fill('#cdIn', 'Я з собакою-поводирем'); pg.press('#cdIn', 'Enter'); wait(pg)
    check('own card added once', pg.evaluate("JSON.parse(localStorage.getItem('ss.cards.uk'))") == ['Я з собакою-поводирем'])
    pg.click('.cmy .cdi'); wait(pg); check('own card opens full screen', pg.inner_text('#scard .sct') == 'Я з собакою-поводирем')
    pg.click('#scard .x'); pg.click('.cmy .fqed'); pg.click('.cmy .del'); wait(pg)
    check('edit → ✖ removes it', pg.evaluate("JSON.parse(localStorage.getItem('ss.cards.uk'))") == [])
    pg.click('#homeBtn'); wait(pg)
    hd = pg.evaluate("(()=>{const l=document.querySelector('#ttl .logo'),a=document.querySelector('#ttl .apt'),cs=getComputedStyle(a);return {src:l&&l.getAttribute('src'),w:l&&l.getBoundingClientRect().width,t:a.textContent,ser:/Georgia|Serif/.test(cs.fontFamily),fs:parseFloat(cs.fontSize),grad:cs.backgroundImage.startsWith('linear-gradient'),line:getComputedStyle(document.querySelector('header')).borderBottomWidth}})()")
    check('header on home: logo, title in a serif font, gradient, yellow line under the header', hd['src'] == 'icon-192.png' and hd['w'] >= 30 and hd['t'] == 'Бачу і кажу' and hd['ser'] and hd['fs'] >= 22 and hd['grad'] and hd['line'] == '3px')
    check('header on a screen: its icon and name, no logo', pg.evaluate("go('snd');[document.querySelector('#ttl .te').textContent,document.querySelector('#ttl .tt').textContent,!!document.querySelector('#ttl .logo')].join('|')") == '🔔|Звуки поруч|false')
    pg.context.close()
    pg = mk(b, url_q='?open=card', errors=errors)
    check('shortcut ?open=card still opens the emergency card', pg.locator('#card').count() == 1)
    pg.context.close()

    # ===== 2. Імпорт =====
    mv = {'sos': [{'n': 'Оля', 't': '+380501112233'}, {'n': '', 't': ''}], 'msg': 'wa', 'card': {'name': 'Іван', 'meds': 'Аспірин', 'dx': '', 'allergy': '', 'notes': ''}}
    aac = {'sos': [{'n': 'Тато', 't': '+380671234567'}, {'n': 'Оля', 't': '+380501112233'}]}
    pg = mk(b, settings={'card': {'name': 'Петро', 'allergy': 'Пеніцилін'}}, ls={'mv.myph.uk': json.dumps(['Хочу пити', 'Дякую']), 'mv.myph.ru': json.dumps(['Хочу пить']), 'ss.myph.uk': json.dumps(['Дякую']),
            'mv.settings': json.dumps(mv), 'aac.settings': json.dumps(aac)}, errors=errors)
    pg.click('#setBtn'); pg.click('#sett .sg[data-g="data"] .sgh'); wait(pg)
    check('import button and note in «Дані»', 'Мій голос' in pg.inner_text('#bImp') and 'не перезаписується' in pg.inner_text('#sett'))
    pg.click('#bImp'); wait(pg)
    s = ST(pg)
    check('phrases merged without duplicates, both languages', pg.evaluate("JSON.parse(localStorage.getItem('ss.myph.uk'))") == ['Дякую', 'Хочу пити'] and pg.evaluate("JSON.parse(localStorage.getItem('ss.myph.ru'))") == ['Хочу пить'])
    check('contacts from both apps, no duplicate', [(c['n'], c['t']) for c in s['sos']] == [('Оля', '+380501112233'), ('Тато', '+380671234567')])
    check('message mode taken (was off)', s['msg'] == 'wa')
    check('card: filled fields kept, empty ones taken', s['card']['name'] == 'Петро' and s['card']['allergy'] == 'Пеніцилін' and s['card']['meds'] == 'Аспірин')
    check('summary message', 'фраз — 2, контактів — 2, полів картки — 1' in pg.inner_text('.toast'))
    pg.evaluate("document.querySelector('.toast').remove()"); pg.click('#bImp'); wait(pg)
    check('second time: nothing new', 'Нічого нового' in pg.inner_text('.toast'))
    pg.context.close()
    pg = mk(b, ls={'mv.settings': '{broken', 'mv.myph.uk': '"x"'}, errors=errors)
    pg.click('#setBtn'); pg.click('#sett .sg[data-g="data"] .sgh'); pg.click('#bImp'); wait(pg)
    check('broken data of other apps: no error, nothing new', 'Нічого нового' in pg.inner_text('.toast'))
    pg.context.close()

    # ===== 3. Навчання =====
    pg = mk(b, ls=NOSEEN, errors=errors); wait(pg, 900)
    check('first time on home: offer «Показати, як тут користуватися?»', pg.locator('#tourBox .tyes').count() == 1)
    pg.click('#tourBox .tno'); wait(pg)
    check('«Не зараз» closes and is remembered', pg.locator('#tourBox').count() == 0 and pg.evaluate("JSON.parse(localStorage.getItem('ss.tour.seen')).home") == 1)
    pg.reload(); wait(pg, 1000); check('not offered again on home', pg.locator('#tourBox').count() == 0)
    pg.click('.tile.t-today'); wait(pg, 1000)
    check('offered on another new screen', pg.locator('#tourBox .tyes').count() == 1)
    pg.evaluate("window.__spoken=[]"); pg.click('#tourBox .tyes'); wait(pg, 300)
    check('«Так»: step 1/4, frame on the day card, spoken', '1 / 4' in pg.inner_text('#tourBox') and pg.locator('#tourHole').is_visible() and pg.evaluate("__spoken") == ['Який сьогодні день.'])
    pg.click('#tourBox .tnext'); wait(pg, 200)
    check('«Далі» → step 2', '2 / 4' in pg.inner_text('#tourBox') and 'Послухати' in pg.inner_text('#tourBox'))
    pg.evaluate("window.__spoken=[]"); pg.mouse.click(5, 300); pg.evaluate("document.querySelector('.listen').click()"); wait(pg)
    check('taps outside the window are blocked during the tour', pg.evaluate("__spoken") == [] and pg.locator('#tourBox').count() == 1)
    pg.evaluate("history.back()"); wait(pg, 250)
    check('Back ends the tour and stays on the screen', pg.locator('#tourBox').count() == 0 and pg.locator('.dcard').count() == 1)
    pg.click('#helpBtn'); wait(pg)
    check('help has «🎓 Навчання: Сьогодні»', 'Навчання: Сьогодні' in pg.inner_text('#help .htour'))
    pg.click('#help .htour'); wait(pg, 300); check('…which starts the tour', '1 / 4' in pg.inner_text('#tourBox') and pg.locator('#help').count() == 0)
    for _ in range(3): pg.click('#tourBox .tnext'); wait(pg, 100)
    check('last step: «Готово»', 'Готово' in pg.inner_text('#tourBox .tnext'))
    pg.click('#tourBox .tnext'); wait(pg); check('«Готово» ends it', pg.locator('#tourBox,#tourHole').count() == 0)
    pg.click('#setBtn'); wait(pg)
    pg.click('#sett .sg[data-g="main"] .sgh') if not pg.locator('#setTourOffer').count() else None
    pg.click('#tourReset'); wait(pg); check('«Почати навчання знову» forgets', pg.evaluate("localStorage.getItem('ss.tour.seen')") is None)
    pg.uncheck('#setTourOffer'); pg.click('#sett .x'); pg.click('#homeBtn'); wait(pg, 1000)
    check('offer switched off → nothing', pg.locator('#tourBox').count() == 0 and ST(pg)['tourOffer'] is False)
    pg.context.close()
    pg = mk(b, ls=NOSEEN, settings={'uiLang': 'en'}, errors=errors); wait(pg, 900)
    pg.evaluate("window.__spoken=[]"); pg.click('#tourBox .tyes'); wait(pg, 300)
    check('menu in English: tutorial text and voice in English', 'Today. Tap' in pg.inner_text('#tourBox') and pg.evaluate("__spoken") == ['Today. Tap — calendar and events.'])
    pg.evaluate("document.querySelector('.tile.t-conv').click()"); wait(pg)
    check('tile under the dimmed screen does not open', pg.locator('#tourBox').count() == 1 and pg.locator('#cvTop').count() == 0)
    pg.context.close()
    pg = mk(b, settings={'profile': None}, ls=NOSEEN, errors=errors); wait(pg, 1000)
    check('no offer over the first-start wizard', pg.locator('#tourBox').count() == 0)
    pg.click('#setup .lg-uk'); pg.click('#setup .pf-hoh'); pg.click('#setup .hm-tools'); wait(pg, 1000)
    check('after the wizard: offer on home', pg.locator('#tourBox .tyes').count() == 1)
    pg.context.close()
    # кроки всіх екранів і геометрія
    SCR = {'home': "go('home')", 'conv': "go('conv')", 'snd': "go('snd')", 'amp': "go('amp')", 'say': "go('say')", 'freq': "localStorage.setItem('ss.freq.uk',JSON.stringify([{s:'Дякую',n:3,t:1}]));go('freq')", 'today': "go('today')", 'cards': "go('cards')"}
    N = {'home': 5, 'conv': 5, 'snd': 3, 'amp': 4, 'say': 5, 'freq': 3, 'today': 4, 'cards': 4}
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427)]:
        pg = mk(b, W=W, H=H, settings={'tiles': {t: 1 for t in ['conv', 'amp', 'snd', 'say', 'freq', 'yn', 'card', 'today', 'sos']}}, errors=errors)
        bad = []
        for s, js in SCR.items():
            pg.evaluate(js); wait(pg, 80); pg.evaluate(f"tourStart('{s}')"); wait(pg, 120)
            n = pg.evaluate("TOUR?TOUR.st.length:0")
            if n != N[s]: bad.append(f'{s}: {n} steps')
            for i in range(n):
                g = pg.evaluate(GEO)
                if not (g['inside'] and g['ok'] and g['hole']): bad.append(f'{s}#{i+1} {g}')
                if W == 240 and i == 0: pg.screenshot(path=os.path.join(OUT, f'v5_tour_{s}_{W}.png'))
                if i < n - 1: pg.click('#tourBox .tnext'); wait(pg, 120)
            pg.evaluate("tourEnd()")
        check(f'tour {W}×{H}: all screens, all steps, window inside, not over the frame' + ('' if not bad else f' {bad[:3]}'), not bad)
        pg.context.close()
    pg = mk(b, errors=errors)
    pg.evaluate("tourStart('home')"); wait(pg); pg.evaluate("go('today')"); wait(pg)
    check('changing screen ends the tour', pg.evaluate("TOUR===null"))
    for L in ('uk', 'ru', 'en'):
        check(f'{L}: tutorial texts for every step, help items = HELP_KEYS', pg.evaluate(f"Object.entries(TOUR_S).every(([s,a])=>a.every(([q,i])=>S['{L}'].tr[s]&&typeof S['{L}'].tr[s][i]==='string'))&&HELP['{L}'].length===HELP_KEYS.length&&HELP['{L}'][HELP_KEYS.indexOf('tour')][0].startsWith('🎓')"))
    check('index.html ≤ 300 KB', len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()

    # ===== 4. Вёрстка й темна тема =====
    SC = [('cards', "go('cards')"), ('my', "localStorage.setItem('ss.cards.'+lang,JSON.stringify(['Я з собакою-поводирем, будь ласка, пропустіть нас']));CD.edit=true;render()"),
          ('scn', "CD.edit=false;CD.scn='bus';render()"), ('scard', "scardOpen(u('sc_bus')[1])"), ('scard_ans', "document.querySelector('#scard .sy').click()"),
          ('scard_flat', "document.querySelector('#scard .flp').click()"), ('offer', "closeEl('#scard');CD.scn=null;go('cards');tourOffer('cards')"),
          ('tour', "tourStart('cards')"), ('sett_data', "tourEnd();settOpen('data')"), ('sett_main', "settOpen('main')"), ('help', "closeSett();drawHelp('cards')")]
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, errors=errors)
            over, dark = [], []
            for name, js in SC:
                pg.evaluate(js); wait(pg, 60)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v5_{name}_{L}_{W}.png'))
            check(f'layout v5 {W}×{H} {L}: no overflow in {len(SC)} scenes' + ('' if not over else f' {over[:2]}'), not over)
            check(f'dark theme v5 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
print('screens:', OUT)
sys.exit(0 if check.done() else 1)
