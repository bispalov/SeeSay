# Общая часть тестов SeeSay: где лежит приложение, по какому адресу его открывать, заглушки сети.
#
# Приложение — папка над tests/ (корень репозитория). Адрес выбирается так:
#   1) аргумент --url=http://…/  или переменная окружения SEESAY_URL;
#   2) иначе http://localhost:8765/SeeSay/ — если там уже запущен сервер и он отдаёт ЭТОТ index.html
#      (например: cd <папка над SeeSay>; python3 -m http.server 8765);
#   3) иначе тест сам поднимает временный сервер (свободный порт), где /SeeSay/ — эта папка.
# Снимки экрана пишутся во временную папку OUT (или SEESAY_OUT).
import os, sys, re, json, socket, tempfile, threading, functools, http.server, urllib.request

TESTS = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(TESTS)
APP_INDEX = os.path.join(APP, 'index.html')
SRC = open(APP_INDEX, encoding='utf-8').read()
VER = int(re.search(r'const APP_VERSION\s*=\s*(\d+)', SRC).group(1))
OUT = os.environ.get('SEESAY_OUT') or tempfile.mkdtemp(prefix='seesay-shots-')
os.makedirs(OUT, exist_ok=True)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_head(self):
        # Без ответа 304 по If-Modified-Since: он сравнивает время файла с точностью до секунды, и файл,
        # заменённый в ту же секунду (тест обновления service worker), сервер считал неизменённым —
        # браузер так и не видел новый sw.js. GitHub Pages сравнивает по содержимому (ETag).
        if 'If-Modified-Since' in self.headers: del self.headers['If-Modified-Since']
        return super().send_head()
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache'); super().end_headers()


def serve(root, port=0):
    """Статический сервер папки root на 127.0.0.1; возвращает (сервер, порт)."""
    s = http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Q, directory=root))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, s.server_address[1]


def _arg_url():
    a = sys.argv[1:]
    for i, x in enumerate(a):
        if x.startswith('--url='): return x[6:]
        if x == '--url' and i + 1 < len(a): return a[i + 1]
    return os.environ.get('SEESAY_URL')


def _same_app(base):
    try:
        return urllib.request.urlopen(base + 'index.html', timeout=2).read().decode('utf-8') == SRC
    except Exception:
        return False


class _NoServer:
    def shutdown(self): pass


BASE = _arg_url()
srv = _NoServer()
if BASE:
    if not BASE.endswith('/'): BASE += '/'
elif _same_app('http://localhost:8765/SeeSay/'):
    BASE = 'http://localhost:8765/SeeSay/'
else:
    _root = tempfile.mkdtemp(prefix='seesay-site-')
    os.symlink(APP, os.path.join(_root, 'SeeSay'))
    srv, _port = serve(_root)
    BASE = f'http://127.0.0.1:{_port}/SeeSay/'
URL = BASE + 'index.html'
ORIGIN = re.match(r'^[a-z]+://[^/]+', BASE).group(0)
print(f'SeeSay v{VER}: {URL}')


def local_only(ctx):
    """Интернет закрыт: пропускаются только запросы к самому приложению."""
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(ORIGIN) else r.abort())


# ---------- Подмены для тестов (сеть закрыта, микрофона и голоса нет) ----------
# SpeechRecognition: window.__srSay(текст, окончательный), __srEnd(), __srErr(код), __srStarts, __sr (текущий);
# speechSynthesis: сказанное копится в window.__spoken; getUserMedia, vibrate (__vib), AudioContext (__osc — щелчки).
MOCKS = r"""
(()=>{
  window.__spoken=[];window.__vib=[];window.__osc=[];window.__srStarts=0;window.__srAll=[];
  class FakeSR{constructor(){this.lang='';this.continuous=false;this.interimResults=false;window.__srAll.push(this)}
    start(){if(this.started)throw new Error('already');this.started=true;window.__sr=this;window.__srStarts++}
    stop(){const s=this;setTimeout(()=>{if(s.onend)s.onend()},0)}
    abort(){this.aborted=true;const s=this;setTimeout(()=>{if(s.onend)s.onend()},0)}}
  window.SpeechRecognition=undefined;window.webkitSpeechRecognition=FakeSR;
  const ev=(t,fin)=>({resultIndex:0,results:[Object.assign([{transcript:t}],{isFinal:fin})]});
  window.__srSay=(t,fin=true)=>{const r=window.__sr;if(r&&r.onresult)r.onresult(ev(t,fin))};
  window.__srEnd=()=>{const r=window.__sr;window.__sr=null;if(r&&r.onend)r.onend()};
  window.__srErr=e=>{const r=window.__sr;if(r&&r.onerror)r.onerror({error:e})};
  window.__srNomatch=t=>{const r=window.__sr;if(r&&r.onnomatch)r.onnomatch(t?ev(t,false):{results:[]})};
  const vs=[{lang:'uk-UA',name:'uk',voiceURI:'uk',localService:true},{lang:'ru-RU',name:'ru',voiceURI:'ru',localService:true},{lang:'en-US',name:'en',voiceURI:'en',localService:true}];
  try{speechSynthesis.getVoices=()=>vs;speechSynthesis.speak=u=>{window.__spoken.push(u.text);setTimeout(()=>{try{u.onend&&u.onend();u.dispatchEvent(new Event('end'))}catch(e){}},30)};speechSynthesis.cancel=()=>{}}catch(e){}
  try{navigator.vibrate=p=>{window.__vib.push(p);return true}}catch(e){}
  // Синтетический микрофон: __play('bell'|'bell2'|'hum'|'noise'|'beep3'|'quiet', громкость) играет звук в поток «микрофона»;
  // __noMic=true — отказ в доступе; камера (фонарик) — всегда отказ; __gum — сколько раз просили микрофон.
  window.__gum=0;window.__ampRd=window.__ampRd||60;   // v7: пауза перезапуска микрофона усилителя в тестах (в приложении 1500 мс)
  try{navigator.mediaDevices.getUserMedia=async c=>{
    if(c&&c.video)throw new DOMException('no camera','NotFoundError');
    if(window.__noMic)throw new DOMException('denied','NotAllowedError');
    window.__gum++;window.__gumC=c;
    if(!window.__micAC){const ac=new AudioContext();window.__micAC=ac;window.__micDst=ac.createMediaStreamDestination()}
    try{window.__micAC.resume().catch(()=>{})}catch(e){}
    // v8: каждый раз новый поток (копии дорожки) — как на телефоне; иначе после остановки приложения дорожка мертва навсегда
    return new MediaStream(window.__micDst.stream.getAudioTracks().map(t=>t.clone()));
  }}catch(e){}
  try{Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request:async t=>{window.__wl=(window.__wl||0)+1;return {release(){window.__wlRel=(window.__wlRel||0)+1},addEventListener(){}}}}})}catch(e){}
  // устройства вывода: __devs (по умолчанию динамик); смена — __devs=[…] и __devchange()
  try{navigator.mediaDevices.enumerateDevices=async()=>(window.__devs||[{kind:'audiooutput',label:'Speaker',deviceId:'s'}]).map(d=>Object.assign({deviceId:'x',groupId:'g'},d));window.__devchange=()=>navigator.mediaDevices.dispatchEvent(new Event('devicechange'))}catch(e){}
  window.__play=(kind,vol=0.6)=>{
    const ac=window.__micAC;if(!ac)return 0;const t=ac.currentTime+0.05,dst=window.__micDst;
    const tone=(f,t0,d,type='sine')=>{const o=ac.createOscillator(),g=ac.createGain();o.type=type;o.frequency.value=f;g.gain.setValueAtTime(0,t0);g.gain.linearRampToValueAtTime(vol,t0+0.01);g.gain.setValueAtTime(vol,t0+d-0.02);g.gain.linearRampToValueAtTime(0,t0+d);o.connect(g);g.connect(dst);o.start(t0);o.stop(t0+d+0.02)};
    if(kind==='bell'){tone(880,t,0.3);tone(660,t+0.42,0.45);return 1000}
    if(kind==='bell2'){tone(900,t,0.32);tone(645,t+0.43,0.45);return 1000}
    if(kind==='hum'){tone(140,t,1.4,'sawtooth');return 1500}
    if(kind==='beep3'){for(let i=0;i<3;i++)tone(2400,t+i*0.24,0.12,'square');return 900}
    if(kind==='noise'){const n=ac.sampleRate*0.9,b=ac.createBuffer(1,n,ac.sampleRate),d=b.getChannelData(0);for(let i=0;i<n;i++)d[i]=(Math.random()*2-1)*vol;const s=ac.createBufferSource();s.buffer=b;s.connect(dst);s.start(t);return 1000}
    if(kind==='beep1'){tone(2400,t,0.25,'square');return 500}
    if(kind==='soft'){tone(880,t,0.8,'sine');return 900}
    return 0};
  const AC=window.AudioContext;if(AC){const co=AC.prototype.createOscillator,cg=AC.prototype.createGain;
    AC.prototype.createOscillator=function(){const o=co.call(this);window.__osc.push(o);return o};}
})();
"""
ALLSEEN = None


def mk(b, L='uk', W=360, H=640, settings=None, ls=None, theme='dark', url_q='', ua=None, mocks=True, sw=False, errors=None):
    """Новая страница с подменами; settings — поля ss.settings (по умолчанию профиль hoh уже выбран)."""
    kw = dict(viewport={'width': W, 'height': H}, service_workers='allow' if sw else 'block')
    if ua: kw['user_agent'] = ua
    ctx = b.new_context(**kw); local_only(ctx)
    pg = ctx.new_page()
    if errors is not None: pg.on('pageerror', lambda e: errors.append(str(e)))
    s = {'profile': 'hoh', 'theme': theme}
    if settings is not None: s.update(settings)
    # обучение уже предлагалось на всех экранах — иначе его окно перекрывает нажатия (test_v5 проверяет его отдельно)
    data = {'ss.lang': L, 'ss.settings': json.dumps(s), 'ss.brw.seen': '', 'ss.tour.seen': json.dumps({k: 1 for k in ['home', 'conv', 'snd', 'amp', 'say', 'freq', 'today', 'cards', 'pain', 'subs', 'hear', 'mag']})}   # v12: и новые экраны (иначе обучение перехватывает нажатия)
    if settings is not None and settings.get('profile', 1) is None: data['ss.settings'] = json.dumps({k: v for k, v in s.items() if k != 'profile'})
    data.update(ls or {})
    init = (MOCKS if mocks else '') + ";if(!sessionStorage.__i){" + ''.join(
        f"localStorage.setItem({json.dumps(k)},{json.dumps(v)});" for k, v in data.items() if v is not None) + "}sessionStorage.__i=1;"
    pg.add_init_script(init)
    pg.goto(URL + url_q); pg.wait_for_timeout(350)
    return pg


class Res:
    def __init__(self): self.r = []
    def __call__(self, name, ok):
        self.r.append((name, bool(ok))); print(('PASS ' if ok else 'FAIL ') + name); return ok
    def done(self):
        p = sum(1 for _, o in self.r if o); print(f'\n{p} / {len(self.r)} passed'); return p == len(self.r)


# ---------- Настройки (sett.js) и первая настройка ----------
def wizard(pg, profile, home):
    """Вся первая настройка: украинский, вид как есть, вариант, что открывать, «Почать»."""
    n = lambda: pg.click('#suNext')
    pg.click('#suLang [data-v=uk]'); n(); n(); pg.click(f'#suPf [data-v={profile}]'); n(); pg.click(f'#suHm [data-v={home}]'); n(); n(); pg.wait_for_timeout(300)


def load(pg, path):
    """«📂 Загрузить копию данных» с выбором файла."""
    with pg.expect_file_chooser() as fc: pg.click('#bLoad')
    fc.value.set_files(path); pg.wait_for_timeout(250)
