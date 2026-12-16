# v3: замечания пользователя по v2.
# 1) Размер клавиатуры «Дрібніше / Крупніше» не менялся (в «Розмові» и «Напишіть тут» правило перекрывалось, шрифт не менялся
#    нигде) → 3 ступени (kbSize 0/1/2): высота, ширина и шрифт клавиш на всех трёх клавиатурах; перенос kbSmall.
# 2) 📊 «Часті фрази»: счёт сказанного в «Розмові» и «Сказати», плитка, сортировка за частотою / за назвою, своя фраза,
#    изменение списка, сколько запоминать и показывать, сортировка по умолчанию, частые в начале полосы реплик.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]')||e.closest('.qs'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(!e.closest('#write.flip')&&(r.right>W+1.5||r.left<-1.5))bad.push('out:'+(e.id||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&!e.closest('.kbsug')&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
check = Res(); errors = []
def wait(pg, ms=120): pg.wait_for_timeout(ms)
ST = lambda pg: pg.evaluate("JSON.parse(localStorage.getItem('ss.settings'))")
FQ = lambda pg, L='uk': pg.evaluate(f"JSON.parse(localStorage.getItem('ss.freq.{L}')||'[]')")
KEY = "(s=>{const b=document.querySelector(s+' .kb button[data-ch]');const r=b.getBoundingClientRect();return [r.height,r.width,parseFloat(getComputedStyle(b).fontSize)]})"

with sync_playwright() as p:
    b = p.chromium.launch()

    # ===== 1. Размер клавиатуры =====
    pg = mk(b, errors=errors)
    pg.click('.tile.t-say'); wait(pg)
    sz = []
    for k in (0, 1, 2):
        pg.evaluate(f"settings.kbSize={k};render()"); wait(pg, 60); sz.append(pg.evaluate(KEY + "('.saykb')"))
    check('«Сказати»: 3 sizes — height, width and font grow', sz[0][0] < sz[1][0] < sz[2][0] and sz[0][2] < sz[1][2] < sz[2][2] and sz[0][1] < sz[2][1])
    pg.evaluate("settings.kbSize=1;saveSettings();render()")
    pg.click('.saykb .kbact .op'); h0 = pg.evaluate(KEY + "('.saykb')")[0]
    pg.click('.saykb .o-big'); wait(pg); h1 = pg.evaluate(KEY + "('.saykb')")[0]
    check('⋯ → «Крупніше» makes keys bigger at once, options stay open', h1 > h0 + 6 and pg.locator('.saykb .kbopts').count() == 1 and ST(pg)['kbSize'] == 2)
    check('at the largest size «Крупніше» is disabled', pg.locator('.saykb .o-big').is_disabled() and not pg.locator('.saykb .o-small').is_disabled())
    pg.click('.saykb .o-small'); pg.click('.saykb .o-small'); wait(pg); h2 = pg.evaluate(KEY + "('.saykb')")[0]
    check('«Дрібніше» twice → smallest, disabled', h2 < h0 - 6 and pg.locator('.saykb .o-small').is_disabled() and ST(pg)['kbSize'] == 0)
    pg.click('#homeBtn'); pg.click('.tile.t-conv'); pg.click('#main .kbt'); wait(pg)
    c = []
    for k in (0, 1, 2):
        pg.evaluate(f"settings.kbSize={k};render()"); wait(pg, 60); c.append(pg.evaluate(KEY + "('.cvkb')"))
    check('«Розмова»: sizes differ (was not before)', c[0][0] < c[1][0] < c[2][0] and c[0][2] < c[1][2] < c[2][2])
    w = []
    pg.evaluate("writeOpen()")
    for k in (0, 1, 2):
        pg.evaluate(f"settings.kbSize={k};kbDraw(KB.wr)"); wait(pg, 60); w.append(pg.evaluate(KEY + "('#write')"))
    check('«Напишіть тут»: sizes differ (was not before)', w[0][0] < w[1][0] < w[2][0] and w[0][2] < w[1][2] < w[2][2])
    pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'hoh', 'kbSmall': True})}, errors=errors)
    check('v2 «smaller» flag → smallest size', pg.evaluate("settings.kbSize") == 0 and pg.evaluate("'kbSmall' in settings") is False)
    pg.context.close()

    # ===== 2. Часті фрази =====
    pg = mk(b, settings={'tiles': None}, errors=errors)
    check('tile 📊 right after «Сказати»', pg.evaluate("[...document.querySelectorAll('.tile')].map(e=>e.dataset.t).filter(t=>['conv','amp','snd','say','freq','yn','card','today','sos'].includes(t)).join()").find('say,freq') >= 0)
    pg.click('.tile.t-freq'); wait(pg)
    check('empty list explains itself', 'Тут з’являться фрази' in pg.inner_text('#main'))
    pg.click('#homeBtn'); pg.click('.tile.t-conv')
    for q in ('Дякую', 'Дякую', 'Дякую', 'Так', 'Так'): pg.click(f'.qs .q:text-is("{q}"), .qs .q:text-is("★ {q}")'); wait(pg, 60)
    pg.click('#main .kbt'); pg.evaluate("DRAFT.conv='Мені треба до лікаря';kbRefresh(KB.conv)"); pg.click('.cvkb .kbsay'); wait(pg)
    f = {x['s']: x['n'] for x in FQ(pg)}
    check('conversation phrases counted (quick replies and typed)', f == {'Дякую': 3, 'Так': 2, 'Мені треба до лікаря': 1})
    pg.click('#homeBtn'); pg.click('.tile.t-say'); pg.evaluate("DRAFT.say='Мені треба до лікаря';kbRefresh(KB.say)"); pg.click('.saykb .kbsay'); pg.click('#said .done'); wait(pg)
    check('«Сказати» counts too, same phrase case-insensitive', {x['s']: x['n'] for x in FQ(pg)}['Мені треба до лікаря'] == 2)
    pg.click('#homeBtn'); pg.click('.tile.t-say'); wait(pg)   # полоса обновляется при входе (не прыгает под пальцем)
    strip = pg.evaluate("[...document.querySelectorAll('.qs .q')].map(e=>e.textContent)")
    check('strip: frequent phrases first with ★, no duplicates', strip[:3] == ['★ Дякую', '★ Мені треба до лікаря', '★ Так'] and 'Дякую' not in strip and 'Так' not in strip)
    pg.click('#homeBtn'); pg.click('.tile.t-freq'); wait(pg)
    lst = pg.evaluate("[...document.querySelectorAll('.fqi .t')].map(e=>e.textContent)")
    check('list by frequency (default; equal — more recent first)', lst == ['Дякую', 'Мені треба до лікаря', 'Так'] and pg.locator('.fq-n.on').count() == 1 and pg.inner_text('.fqi .c >> nth=0') == '×3')
    pg.click('.fq-a'); wait(pg)
    check('«🔤 За назвою» sorts alphabetically', pg.evaluate("[...document.querySelectorAll('.fqi .t')].map(e=>e.textContent)") == ['Дякую', 'Мені треба до лікаря', 'Так'])
    pg.evaluate("window.__spoken=[]"); pg.click('.fqi .p >> nth=2'); wait(pg)
    check('tap a phrase → said aloud and counted', pg.evaluate("__spoken") == ['Так'] and {x['s']: x['n'] for x in FQ(pg)}['Так'] == 3)
    pg.click('#said .done'); pg.fill('#fqIn', 'Я втомився'); pg.click('.fqgo'); wait(pg)
    check('own phrase added', 'Я втомився' in pg.inner_text('.fql'))
    pg.fill('#fqIn', 'дякую'); pg.press('#fqIn', 'Enter'); wait(pg)
    check('adding an existing phrase does not count it again', {x['s']: x['n'] for x in FQ(pg)}['Дякую'] == 3 and len(FQ(pg)) == 4)
    pg.click('.fqed'); wait(pg)
    check('«Змінити список» shows ✖', pg.locator('.fqi .del').count() == 4)
    pg.evaluate("window.__spoken=[]"); pg.click('.fqi .p >> nth=0'); wait(pg)
    check('in edit mode a tap does not speak', pg.evaluate("__spoken") == [])
    pg.click('.fqi:has-text("Я втомився") .del'); wait(pg)
    check('✖ removes the phrase', len(FQ(pg)) == 3 and 'Я втомився' not in pg.inner_text('.fql'))
    pg.evaluate("history.back()"); wait(pg, 250)
    check('Back leaves edit mode first', pg.locator('.fqi .del').count() == 0 and pg.locator('.fql').count() == 1)
    pg.evaluate("history.back()"); wait(pg, 250); check('then home', pg.locator('.tile').count() >= 3)
    pg.click('#setBtn'); pg.click('#sett .sg[data-g="say"] .sgh'); wait(pg)
    check('settings: remember / show / default sorting / strip', all(pg.locator(f'#{i}').count() == 1 for i in ['setFreqKeep', 'setFreqShow', 'setFreqSort', 'setFreqStrip']) and pg.input_value('#setFreqKeep') == '100' and pg.input_value('#setFreqShow') == '20')
    pg.select_option('#setFreqSort', 'a'); pg.uncheck('#setFreqStrip'); pg.click('#sett .x'); wait(pg)
    pg.click('.tile.t-freq'); wait(pg)
    check('default sorting «by name» from settings', pg.locator('.fq-a.on').count() == 1)
    pg.click('#homeBtn'); pg.click('.tile.t-conv'); wait(pg)
    check('strip option off → no ★', pg.locator('.qs .fq').count() == 0)
    pg.click('#setBtn'); pg.click('#sett .sg[data-g="main"] .sgh'); pg.select_option('#setLang', 'ru'); pg.click('#sett .x'); pg.click('#homeBtn'); pg.click('.tile.t-freq'); wait(pg)
    check('each language keeps its own list', pg.locator('.fqi').count() == 0)
    pg.context.close()
    many = [{'s': f'Фраза {i:02d}', 'n': i, 't': i} for i in range(1, 61)]
    pg = mk(b, settings={'freqShow': 10}, ls={'ss.freq.uk': json.dumps(many)}, errors=errors)
    pg.click('.tile.t-freq'); wait(pg)
    check('shows 10 of 60, most frequent first', pg.locator('.fqi').count() == 10 and pg.inner_text('.fqi .t >> nth=0') == 'Фраза 60' and 'Показано 10 з 60' in pg.inner_text('#main'))
    pg.click('#setBtn'); wait(pg); pg.select_option('#setFreqShow', '0'); pg.select_option('#setFreqKeep', '50'); pg.click('#sett .x'); wait(pg)
    st = FQ(pg)
    check('keep 50: the rarest dropped at once; «all» shows 50', len(st) == 50 and min(x['n'] for x in st) == 11 and pg.locator('.fqi').count() == 50)
    pg.click('#homeBtn'); pg.click('.tile.t-say'); pg.click('.qs .q >> nth=0'); wait(pg)
    check('a new phrase still fits (rarest replaced)', len(FQ(pg)) == 50 and any(x['s'] == '★ Фраза 60' or x['s'] == 'Фраза 60' for x in FQ(pg)))
    pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'mute', 'tiles': {'say': 1, 'yn': 1, 'card': 1, 'conv': 1, 'today': 0}, 'order': ['say', 'yn', 'card', 'conv', 'today', 'sos']})}, errors=errors)
    check('v2 user «can’t speak»: 📊 appears right after «Сказати»', pg.evaluate("[...document.querySelectorAll('.tile')].map(e=>e.dataset.t).filter(t=>['conv','amp','snd','say','freq','yn','card','today','sos'].includes(t)).join()") == 'say,freq,yn,card,conv')
    pg.context.close()
    pg = mk(b, ls={'ss.settings': json.dumps({'profile': 'simple'})}, errors=errors)
    check('simple view: no 📊 tile', pg.locator('.tile.t-freq').count() == 0)
    pg.context.close()
    pg = mk(b, ls={'ss.freq.uk': json.dumps([{'s': 'Добре', 'n': 4, 't': 1}])}, errors=errors)
    pg.click('#setBtn'); pg.click('#sett .sg[data-g="data"] .sgh')
    with pg.expect_download() as d: pg.click('#bSave')
    check('backup includes frequent phrases', 'ss.freq.uk' in json.load(open(d.value.path(), encoding='utf-8'))['data'])
    pg.click('#sett .x'); pg.click('.tile.t-freq'); pg.click('#helpBtn'); wait(pg)
    check('help on the screen: its item', '📊 Часті фрази' in pg.inner_text('#help details.hi[open] >> nth=0'))
    for L in ('uk', 'ru', 'en'): check(f'help {L}: items = HELP_KEYS', pg.evaluate(f"HELP['{L}'].length===HELP_KEYS.length&&HELP['{L}'][HELP_KEYS.indexOf('freq')][0].startsWith('📊')"))
    pg.context.close()

    # ===== 3. Вёрстка и тёмная тема =====
    many = json.dumps([{'s': 'Мені потрібна допомога з ліками, будь ласка' if i == 1 else f'Фраза {i}', 'n': 30 - i, 't': i} for i in range(1, 25)])
    SC = [('freq', "go('freq')"), ('freq_a', "FQ.by='a';render()"), ('freq_ed', "FQ.edit=true;render()"),
          ('say_big', "FQ.edit=false;settings.kbSize=2;go('say')"), ('say_small', "settings.kbSize=0;render()"),
          ('conv_big', "settings.kbSize=2;KB.conv.open=true;go('conv')"), ('write_big', "writeOpen()"), ('sett_say', "writeClose();settOpen('say')")]
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, ls={f'ss.freq.{L}': many}, errors=errors)
            over, dark = [], []
            for name, js in SC:
                pg.evaluate(js); wait(pg, 60)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v3_{name}_{L}_{W}.png'))
            check(f'layout v3 {W}×{H} {L}: no overflow in {len(SC)} scenes' + ('' if not over else f' {over[:2]}'), not over)
            check(f'dark theme v3 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
print('screens:', OUT)
sys.exit(0 if check.done() else 1)
