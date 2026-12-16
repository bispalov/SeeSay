# v11 = новый инструмент 🩺 «Що болить»: схема тела спереду/ззаду, «ще турбує», сила 0–10, який біль, відколи, як часто →
# готовый текст для врача (большая карточка с ответами, озвучка). Проверяется плитка по профилям и перенос, выбор и текст,
# стороны сзади, сохранение, очистка, язык фраз, испорченные данные, ярлык, обучение, справка, вёрстка и тёмная тема.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
AUDIT = open(os.path.join(TESTS, 'audit_dark.js'), encoding='utf-8').read()
OVER = r"""(()=>{const W=innerWidth,bad=[];document.querySelectorAll('body *').forEach(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden]'))return;
 const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return;if(r.right>W+1.5||r.left<-1.5)bad.push('out:'+(e.id||e.className.baseVal||e.className||e.tagName));
 if(e.tagName==='BUTTON'&&e.scrollWidth>e.clientWidth+2)bad.push('text:'+(e.id||e.className)+' '+e.textContent.slice(0,16))});return {sw:document.documentElement.scrollWidth,bad:bad.slice(0,6)}})()"""
check = Res(); errors = []
def wait(pg, ms=100): pg.wait_for_timeout(ms)
RES = lambda pg: pg.inner_text('.pnres')
SETS = lambda p, **k: {'ss.settings': json.dumps(dict(profile=p, **k))}

with sync_playwright() as p:
    b = p.chromium.launch()
    # плитка по профилям (новые пользователи — по PROFILES)
    for prof, on in (('hoh', 0), ('deaf', 0), ('mute', 1), ('both', 1), ('simple', 1)):
        pg = mk(b, ls={'ss.settings': None}, errors=errors)
        pg.evaluate(f"applyProfile?applyProfile('{prof}'):0") if pg.evaluate("typeof applyProfile==='function'") else pg.evaluate(f"settings.profile='{prof}';Object.assign(settings,{{tiles:Object.assign({{}},DEF.tiles,PROFILES['{prof}'].tiles),order:PROFILES['{prof}'].order.slice()}});saveSettings();render()")
        wait(pg)
        check(f'profile {prof}: «Where it hurts» tile {"shown" if on else "hidden"}', (pg.locator('.tile.t-pain').count() == 1) == bool(on) and 'pain' in pg.evaluate("settings.order"))
        pg.context.close()
    # перенос: сохранённые плитки без pain
    for prof, on in (('mute', 1), ('hoh', 0), ('simple', 1)):
        pg = mk(b, ls=SETS(prof, tiles={'conv': 1, 'say': 1}, order=['say', 'conv']), errors=errors)
        check(f'existing {prof} user: pain tile {"on" if on else "off"}, appended to the order', pg.evaluate("settings.tiles.pain") == on and pg.evaluate("settings.order.includes('pain')"))
        pg.context.close()

    pg = mk(b, ls=SETS('mute'), errors=errors); pg.click('.tile.t-pain'); wait(pg)
    check('tile opens the screen: title, figure front, hint', pg.inner_text('#ttl .tt') == 'Що болить' and pg.locator('.pnbody .pzn').count() == 19 and 'Торкніться місця' in pg.inner_text('.pnsel') and pg.get_attribute('.pnv button >> nth=0', 'aria-pressed') == 'true')
    check('nothing chosen: text hint, «Show»/«Say» inactive', 'тут з’явиться текст' in RES(pg) and pg.is_disabled('.pnshow') and pg.is_disabled('.pnsay'))
    pg.click('[data-z=chest]'); pg.click('[data-z=arm_l]'); wait(pg)
    check('chest + left arm → chips and text', pg.inner_text('.pnsel').count('✕') == 2 and RES(pg).startswith('Болить: груди, ліва рука.') and not pg.is_disabled('.pnshow'))
    xs = pg.evaluate("[document.querySelector('[data-z=arm_l]').getAttribute('x'),document.querySelector('[data-z=arm_r]').getAttribute('x')]")
    check('front: person’s left arm on the right of the screen', xs == ['140', '40'])
    pg.click('.pnv button >> nth=1'); wait(pg)
    zb = pg.evaluate("[...document.querySelectorAll('.pzn')].map(e=>e.dataset.z)")
    check('back view: nape, upper/lower back, buttocks; sides swapped', all(z in zb for z in ('nape', 'back_u', 'back_l', 'butt')) and 'chest' not in zb and pg.evaluate("document.querySelector('[data-z=arm_l]').getAttribute('x')") == '40')
    check('back view keeps chosen limbs highlighted', 'on' in pg.get_attribute('[data-z=arm_l]', 'class'))
    pg.click('[data-z=back_l]'); wait(pg)
    check('lower back added', RES(pg).startswith('Болить: груди, ліва рука, поперек.'))
    pg.click('.pnsel button:has-text("груди")'); wait(pg)
    check('chip ✕ removes a place', RES(pg).startswith('Болить: ліва рука, поперек.'))
    pg.click('.pno .pnc:has-text("нудота")'); pg.click('.pnlvl .pnn >> nth=7'); pg.click('.pnk .pnc:has-text("тисне")'); pg.click('.pnk .pnc:has-text("пекучий")')
    pg.click('.pns .pnc:has-text("щойно")'); pg.click('.pns .pnc:has-text("з учора")'); pg.click('.pnp .pnc:has-text("при русі")'); wait(pg)
    T = 'Болить: ліва рука, поперек. Ще турбує: нудота. Сила болю — 7 з 10. Біль тисне, пекучий. Почалося вчора. Болить, коли рухаюся.'
    check('full text: also, level, kinds (several), since (one), how often', RES(pg) == T)
    pg.click('.pnlvl .pnn >> nth=7'); wait(pg)
    check('tap the same level again → removed', 'Сила болю' not in RES(pg) and pg.locator('.pnn.on').count() == 0)
    pg.click('.pnlvl .pnn >> nth=10'); wait(pg)
    check('level 10 with face 😭', 'Сила болю — 10 з 10.' in RES(pg) and '😭' in pg.inner_text('.pnn.on'))
    t = pg.evaluate("pnText()")
    pg.click('.pnshow'); wait(pg, 300)
    check('«👁 Show the doctor» → big card with the text and answers Yes/No/Write', pg.locator('#scard').count() == 1 and pg.inner_text('#scard .sct') == t and pg.locator('#scard .sy').count() == 1 and pg.locator('#scard .sw').count() == 1)
    pg.click('#scard .x'); wait(pg)
    pg.click('.pnsay'); wait(pg, 200)
    check('🔊 says the text', pg.evaluate("(__spoken||[]).slice(-1)[0]") == t)
    check('action bar visible without scrolling (sticky)', pg.evaluate("(()=>{const r=document.querySelector('.pnact').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();return r.bottom<=b.top+1&&r.top>0})()"))
    pg.reload(); wait(pg, 500)
    check('after restart: same screen and text', pg.evaluate("scr") == 'pain' and pg.evaluate("pnText()") == t)
    pg.evaluate("()=>{window.__q=[];window.__ans=false;window.confirm=m=>{__q.push(m);return window.__ans}}")
    def tap(sel):
        r = pg.evaluate(f"(()=>{{const r=document.querySelector('{sel}').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}})()"); pg.mouse.click(r[0], r[1])
    tap('.pnclr'); wait(pg)
    check('🗑 asks; «no» keeps', pg.evaluate("pnText()") == t and pg.evaluate("__q.length") == 1)
    pg.evaluate("()=>{window.__ans=true}"); tap('.pnclr'); wait(pg)
    check('«yes» clears everything, view stays', pg.evaluate("pnText()") == '' and pg.evaluate("PN.v") == 'b' and json.loads(pg.evaluate("localStorage.getItem('ss.pain')"))['z'] == [])
    pg.evaluate("settings.voiceHint=true"); pg.click('[data-z=nape]'); wait(pg, 150)
    check('voice hints on → the place is named aloud', pg.evaluate("(__spoken||[]).slice(-1)[0]") == 'потилиця')
    pg.context.close()
    pg = mk(b, L='en', ls=dict(SETS('both'), **{'ss.pain': json.dumps({'z': ['head', 'knee_r', 'zzz', 'head'], 'n': 15, 'k': 'x', 's': 'yday', 'v': 'q'})}), url_q='?open=pain', errors=errors)
    check('shortcut ?open=pain opens the screen', pg.evaluate("scr") == 'pain')
    check('broken saved data cleaned; text in English', pg.evaluate("pnText()") == 'It hurts: head, right knee. It started yesterday.' and pg.evaluate("PN.v") == 'f')
    pg.context.close()
    pg = mk(b, ls=dict(SETS('mute'), **{'ss.tour.seen': None}), errors=errors)
    pg.evaluate("go('pain')"); wait(pg, 1000)
    check('tutorial offered on the new screen, 4 steps', pg.locator('#tourBox').count() == 1 and pg.evaluate("(TOUR_S.pain||[]).length") == 4)
    pg.context.close()
    pg = mk(b, ls=SETS('mute'), errors=errors); pg.evaluate("go('pain')"); wait(pg); pg.click('#helpBtn'); wait(pg)
    check('help on the screen: «Where it hurts» item', pg.evaluate("[...document.querySelectorAll('#help details.hi')].map(d=>d.dataset.k).join()") == 'pain' and 'не діагноз' in pg.inner_text('#help'))
    check('help: one more item, same in all languages', pg.evaluate("HELP_KEYS.length>=23&&['uk','ru','en'].every(L=>HELP[L].length===HELP_KEYS.length)&&HELP.uk[HELP_KEYS.indexOf('pain')][0].startsWith('🩺')"))
    for L in ('ru', 'en'): check(f'{L}: all pain strings and tour', pg.evaluate(f"Object.keys(S.uk).filter(k=>/^(pn_|pz_|po_|pk_|pss_|ps_|pps_|pp_)/.test(k)).every(k=>S['{L}'][k])&&S['{L}'].tr.pain.length===4&&S['{L}'].t_pain!==S.uk.t_pain"))
    check('version 11, index.html ≤ 300 KB', pg.evaluate("APP_VERSION") >= 11 and len(SRC.encode('utf-8')) <= 300 * 1024)
    pg.context.close()
    SC = [('empty', "PN={z:[],o:[],n:null,k:[],s:null,p:null,v:'f'};render()"),
          ('full', "PN={z:['chest','arm_l','knee_r'],o:['nausea','dizzy','breath'],n:8,k:['stab','burn','pulse'],s:'week',p:'come',v:'f'};render()"),
          ('back', "PN.v='b';render()"), ('end', "document.querySelector('#main').scrollTop=99999;window.scrollTo(0,99999)")]
    for W, H in [(360, 640), (313, 556), (277, 492), (240, 427), (800, 1280)]:
        for L in ('uk', 'ru', 'en'):
            pg = mk(b, L=L, W=W, H=H, ls=SETS('mute'), errors=errors); pg.evaluate("go('pain')"); wait(pg)
            over, dark = [], []
            for name, js in SC:
                pg.evaluate(js); wait(pg, 60)
                o = pg.evaluate(OVER)
                if o['sw'] > W or o['bad']: over.append((name, o['bad']))
                f = pg.evaluate(AUDIT)
                if f: dark.append((name, f[:2]))
                if L == 'uk' or W == 240: pg.screenshot(path=os.path.join(OUT, f'v11_{name}_{L}_{W}.png'))
            vis = pg.evaluate("(()=>{const r=document.querySelector('.pnact').getBoundingClientRect(),b=document.querySelector('#bar').getBoundingClientRect();return r.bottom<=b.top+1})()")
            check(f'layout v11 {W}×{H} {L}: no overflow, actions visible' + ('' if not over else f' {over[:2]}'), not over and vis)
            check(f'dark theme v11 {W}×{H} {L}: 0 findings' + ('' if not dark else f' {dark[:2]}'), not dark)
            pg.context.close()
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
