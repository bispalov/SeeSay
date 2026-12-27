// Перевірка APK у справжньому Android WebView (емулятор у GitHub Actions) через Chrome DevTools Protocol, без Playwright.
// Рядки « OK » / « FAIL » / « INFO » workflow показує в анотаціях запуску; є FAIL — запуск червоний.
const { execSync } = require('child_process');
const T0 = Date.now(); let fails = 0;
const log = (...a) => console.log(((Date.now() - T0) / 1000).toFixed(0) + 's', ...a);
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function cdp() {
  let t; for (let k = 0; k < 20 && !t; k++) { try { t = (await (await fetch('http://localhost:9222/json')).json()).find(x => x.type === 'page' && /localhost/.test(x.url)) } catch (_) {} if (!t) await sleep(1500) }
  if (!t) throw new Error('no page');
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no });
  let id = 0; const wait = new Map();
  ws.onmessage = ev => { const m = JSON.parse(ev.data); if (m.id && wait.has(m.id)) { wait.get(m.id)(m); wait.delete(m.id) }
    else if (m.method === 'Runtime.exceptionThrown') { fails++; log(' FAIL PAGEERROR', JSON.stringify(m.params.exceptionDetails).slice(0, 400)) } };
  const send = (method, params) => new Promise(ok => { const k = ++id; wait.set(k, ok); ws.send(JSON.stringify({ id: k, method, params })) });
  await send('Runtime.enable', {});
  return async (code, ms) => { const r = await Promise.race([send('Runtime.evaluate', { expression: code, awaitPromise: true, returnByValue: true, userGesture: true }), sleep(ms || 20000).then(() => { throw new Error('TIMEOUT') })]);
    const x = r.result && r.result.exceptionDetails; if (x) throw new Error((x.exception && x.exception.description) || x.text); return r.result && r.result.result && r.result.result.value };
}
const adb = c => execSync('adb shell ' + c).toString();
(async () => {
  const ev = await cdp();
  const step = async (name, code, ok, ms) => { try { const v = await ev(code, ms); const g = !ok || ok(v); if (!g) fails++; log(!ok ? ' INFO ' : g ? ' OK ' : ' FAIL ', name, JSON.stringify(v).slice(0, 420)); return v } catch (e) { fails++; log(' FAIL ', name, e.message.slice(0, 300)) } };
  await ev(`(()=>{const d=${JSON.stringify({"ss.lang": "uk", "ss.settings": "{\"profile\":\"hoh\",\"theme\":\"dark\"}", "ss.brw.seen": "", "ss.tour.seen": "{\"home\":1,\"conv\":1,\"snd\":1,\"amp\":1,\"say\":1,\"freq\":1,\"today\":1,\"cards\":1,\"pain\":1,\"subs\":1,\"hear\":1,\"mag\":1}"})};for(const k in d)localStorage.setItem(k,d[k]);setTimeout(()=>location.reload(),50);return 1})()`); await sleep(5000);
  const X = c => { try { return String(require('child_process').execSync('adb shell ' + JSON.stringify(c), { maxBuffer: 5e7 })).trim() } catch (e) { return 'ERR ' + e.message.slice(0, 80) } };
  const front = () => X('dumpsys activity activities | grep -m1 topResumedActivity').includes('bispalov');
  await step('hook', "(()=>{const b=NATIVE.back;window.__bk=[];NATIVE.back=(...a)=>{const r=b(...a);__bk.push(r);return r};settings.theme='auto';applyTheme();return true})()");
  let night = 0; const sum = {};
  for (const mode of ['plain', 'theme', 'plain', 'theme']) for (let k = 0; k < 12; k++) {
    X('am start -n io.github.bispalov.seesay/.MainActivity'); await sleep(1500);
    if (mode === 'theme') { night ^= 1; X('cmd uimode night ' + (night ? 'yes' : 'no')); await sleep(3000) } else await sleep(1000);
    if (!front()) { log(' INFO ', mode, k, 'not front before'); continue }
    X('logcat -c'); await ev('__bk.length=0'); X('input keyevent 4'); await sleep(2500);
    const bad = front(); sum[mode] = sum[mode] || [0, 0]; sum[mode][bad ? 1 : 0]++;
    if (bad) { log(' FAIL ', mode, k, 'stays; back()=', JSON.stringify(await ev('__bk')));
      log('LOGC\n' + X("logcat -d | grep -iE 'ActivityTaskManager|WindowManager|moveTaskToBack|Transition|seesay|ShellBack|CoreBack' | tail -n 60").slice(0, 9000));
      X('input keyevent 4'); await sleep(2500); log(' INFO ', 'second Back:', front() ? 'STILL in front' : 'minimized') }
  }
  log(' INFO ', 'SUM ok/bad', JSON.stringify(sum));
  log('DONE fails=' + fails); process.exit(fails ? 1 : 0);
})().catch(e => { log(' FAIL FATAL', e.message); process.exit(1) });
