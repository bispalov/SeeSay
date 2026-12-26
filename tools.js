'use strict';
/* «Бачу і кажу» — інструменти v11–v16 (🩺 📣 📺 👂 🔍) окремим файлом з v23: index.html був на межі 300 КБ.
   Підключається звичайним <script> між двома частинами коду index.html (спільні глобальні імена), кешується sw.js. */
/* строки «Що болить» */
Object.assign(S.uk,{pn_more:"Ще…",t_pain:"Що болить",d_pain:"Показати лікарю, де і як болить",pn_front:"Спереду",pn_back:"Ззаду",pn_tap:"Торкніться місця, де болить (можна кілька).",pn_also_t:"Ще турбує",pn_lvl_t:"Наскільки сильно (0 — не болить, 10 — дуже сильно)",pn_kind_t:"Який біль",pn_since_t:"Відколи",pn_pat_t:"Як часто",pn_empty:"Виберіть, що болить, — тут з’явиться текст для лікаря.",pn_show:"👁 Показати лікарю",pn_say:"🔊 Сказати",pn_clr:"🗑 Почати знову",pn_clrq:"Почати знову? Вибране буде стерто.",pn_where:"Болить: {x}.",pn_also:"Ще турбує: {x}.",pn_lvl:"Сила болю — {n} з 10.",pn_kind:"Біль {x}.",pz_head:"голова",pz_nape:"потилиця",pz_neck:"шия",pz_sh_r:"праве плече",pz_sh_l:"ліве плече",pz_chest:"груди",pz_back_u:"верх спини",pz_belly_u:"верх живота",pz_back_l:"поперек",pz_belly_l:"низ живота",pz_butt:"сідниці",pz_arm_r:"права рука",pz_arm_l:"ліва рука",pz_hand_r:"права кисть",pz_hand_l:"ліва кисть",pz_leg_r:"праве стегно",pz_leg_l:"ліве стегно",pz_knee_r:"праве коліно",pz_knee_l:"ліве коліно",pz_shin_r:"права гомілка",pz_shin_l:"ліва гомілка",pz_foot_r:"права стопа",pz_foot_l:"ліва стопа",po_eyes:"очі",po_ears:"вуха",po_teeth:"зуби",po_throat:"горло",po_nausea:"нудота",po_dizzy:"паморочиться голова",po_fever:"температура",po_breath:"важко дихати",po_weak:"слабкість",pk_stab:"колючий",pk_burn:"пекучий",pk_ache:"ниючий",pk_press:"тисне",pk_shoot:"стріляє",pk_pulse:"пульсує",pk_itch:"свербить",pk_numb:"німіє",pss_now:"щойно",pss_hours:"кілька годин",pss_yday:"з учора",pss_days:"кілька днів",pss_week:"тиждень і більше",pss_long:"давно",ps_now:"Почалося щойно.",ps_hours:"Почалося кілька годин тому.",ps_yday:"Почалося вчора.",ps_days:"Почалося кілька днів тому.",ps_week:"Триває тиждень і більше.",ps_long:"Болить давно.",pps_const:"постійно",pps_come:"то болить, то ні",pps_move:"при русі",pp_const:"Болить постійно.",pp_come:"То болить, то ні.",pp_move:"Болить, коли рухаюся."});
Object.assign(S.ru,{pn_more:"Ещё…",t_pain:"Что болит",d_pain:"Показать врачу, где и как болит",pn_front:"Спереди",pn_back:"Сзади",pn_tap:"Коснитесь места, где болит (можно несколько).",pn_also_t:"Ещё беспокоит",pn_lvl_t:"Насколько сильно (0 — не болит, 10 — очень сильно)",pn_kind_t:"Какая боль",pn_since_t:"С какого времени",pn_pat_t:"Как часто",pn_empty:"Выберите, что болит, — здесь появится текст для врача.",pn_show:"👁 Показать врачу",pn_say:"🔊 Сказать",pn_clr:"🗑 Начать заново",pn_clrq:"Начать заново? Выбранное будет стёрто.",pn_where:"Болит: {x}.",pn_also:"Ещё беспокоит: {x}.",pn_lvl:"Сила боли — {n} из 10.",pn_kind:"Боль {x}.",pz_head:"голова",pz_nape:"затылок",pz_neck:"шея",pz_sh_r:"правое плечо",pz_sh_l:"левое плечо",pz_chest:"грудь",pz_back_u:"верх спины",pz_belly_u:"верх живота",pz_back_l:"поясница",pz_belly_l:"низ живота",pz_butt:"ягодицы",pz_arm_r:"правая рука",pz_arm_l:"левая рука",pz_hand_r:"правая кисть",pz_hand_l:"левая кисть",pz_leg_r:"правое бедро",pz_leg_l:"левое бедро",pz_knee_r:"правое колено",pz_knee_l:"левое колено",pz_shin_r:"правая голень",pz_shin_l:"левая голень",pz_foot_r:"правая стопа",pz_foot_l:"левая стопа",po_eyes:"глаза",po_ears:"уши",po_teeth:"зубы",po_throat:"горло",po_nausea:"тошнота",po_dizzy:"кружится голова",po_fever:"температура",po_breath:"трудно дышать",po_weak:"слабость",pk_stab:"колющая",pk_burn:"жгучая",pk_ache:"ноющая",pk_press:"давит",pk_shoot:"стреляет",pk_pulse:"пульсирует",pk_itch:"чешется",pk_numb:"немеет",pss_now:"только что",pss_hours:"несколько часов",pss_yday:"со вчера",pss_days:"несколько дней",pss_week:"неделю и больше",pss_long:"давно",ps_now:"Началось только что.",ps_hours:"Началось несколько часов назад.",ps_yday:"Началось вчера.",ps_days:"Началось несколько дней назад.",ps_week:"Длится неделю и больше.",ps_long:"Болит давно.",pps_const:"постоянно",pps_come:"то болит, то нет",pps_move:"при движении",pp_const:"Болит постоянно.",pp_come:"То болит, то нет.",pp_move:"Болит, когда двигаюсь."});
Object.assign(S.en,{pn_more:"More…",t_pain:"Where it hurts",d_pain:"Show the doctor where and how it hurts",pn_front:"Front",pn_back:"Back",pn_tap:"Touch where it hurts (several places are fine).",pn_also_t:"Also bothering me",pn_lvl_t:"How strong (0 — no pain, 10 — very strong)",pn_kind_t:"What kind of pain",pn_since_t:"Since when",pn_pat_t:"How often",pn_empty:"Choose what hurts — the text for the doctor will appear here.",pn_show:"👁 Show the doctor",pn_say:"🔊 Say",pn_clr:"🗑 Start again",pn_clrq:"Start again? The choices will be erased.",pn_where:"It hurts: {x}.",pn_also:"Also: {x}.",pn_lvl:"Pain level — {n} of 10.",pn_kind:"The pain is {x}.",pz_head:"head",pz_nape:"back of the head",pz_neck:"neck",pz_sh_r:"right shoulder",pz_sh_l:"left shoulder",pz_chest:"chest",pz_back_u:"upper back",pz_belly_u:"upper belly",pz_back_l:"lower back",pz_belly_l:"lower belly",pz_butt:"buttocks",pz_arm_r:"right arm",pz_arm_l:"left arm",pz_hand_r:"right hand",pz_hand_l:"left hand",pz_leg_r:"right thigh",pz_leg_l:"left thigh",pz_knee_r:"right knee",pz_knee_l:"left knee",pz_shin_r:"right shin",pz_shin_l:"left shin",pz_foot_r:"right foot",pz_foot_l:"left foot",po_eyes:"eyes",po_ears:"ears",po_teeth:"teeth",po_throat:"throat",po_nausea:"nausea",po_dizzy:"dizziness",po_fever:"fever",po_breath:"hard to breathe",po_weak:"weakness",pk_stab:"stabbing",pk_burn:"burning",pk_ache:"aching",pk_press:"pressing",pk_shoot:"shooting",pk_pulse:"throbbing",pk_itch:"itching",pk_numb:"numb",pss_now:"just now",pss_hours:"a few hours",pss_yday:"since yesterday",pss_days:"a few days",pss_week:"a week or more",pss_long:"a long time",ps_now:"It started just now.",ps_hours:"It started a few hours ago.",ps_yday:"It started yesterday.",ps_days:"It started a few days ago.",ps_week:"It has lasted a week or more.",ps_long:"It has hurt for a long time.",pps_const:"all the time",pps_come:"comes and goes",pps_move:"when moving",pp_const:"It hurts all the time.",pp_come:"It comes and goes.",pp_move:"It hurts when I move."});
S.uk.tr.pain=["Торкніться місця на фігурі, де болить. «Спереду / Ззаду» — перевернути фігуру.", "Виберіть, наскільки сильно болить: від 0 до 10.", "Який біль і відколи — натисніть потрібне.", "Тут готовий текст. «👁 Показати лікарю» — великими літерами, «🔊 Сказати» — вголос."];
S.ru.tr.pain=["Коснитесь места на фигуре, где болит. «Спереди / Сзади» — перевернуть фигуру.", "Выберите, насколько сильно болит: от 0 до 10.", "Какая боль и с какого времени — нажмите нужное.", "Здесь готовый текст. «👁 Показать врачу» — крупными буквами, «🔊 Сказать» — вслух."];
S.en.tr.pain=["Touch the place on the figure where it hurts. “Front / Back” turns the figure.", "Choose how strong the pain is: from 0 to 10.", "What kind of pain and since when — tap what fits.", "Here is the ready text. “👁 Show the doctor” — in large letters, “🔊 Say” — aloud."];

/* ======================= 🩺 Що болить (v11) =======================
   Схема тела спереду/ззаду (зоны — сами части фигуры), «ще турбує», сила 0–10, яка біль, відколи, як часто →
   готовый текст: «👁 Показати лікарю» (карточка #scard с ответами Так/Ні/Напишіть), «🔊 Сказати».
   Стороны — со стороны человека: спереди его правая рука слева на экране, сзади — справа. Хранится ss.pain. */
const PZ_F=[['e','head',100,36,26,30],['r','neck',90,64,20,16,5],['e','sh_r',62,92,16,12],['e','sh_l',138,92,16,12],['r','chest',70,80,60,56,14],
  ['r','belly_u',72,138,56,36,10],['r','belly_l',72,176,56,40,12],['r','arm_r',40,104,20,92,10],['r','arm_l',140,104,20,92,10],['e','hand_r',50,210,11,14],['e','hand_l',150,210,11,14],
  ['r','leg_r',74,218,24,88,12],['r','leg_l',102,218,24,88,12],['e','knee_r',86,316,13,12],['e','knee_l',114,316,13,12],['r','shin_r',76,330,20,58,10],['r','shin_l',104,330,20,58,10],['e','foot_r',84,400,15,9],['e','foot_l',116,400,15,9]];
const PZ_BACK={head:'nape',chest:'back_u',belly_u:'back_l',belly_l:'butt'};
const PZ_SW=id=>id.endsWith('_r')?id.slice(0,-2)+'_l':id.endsWith('_l')?id.slice(0,-2)+'_r':id;
const PN_O=['eyes','ears','teeth','throat','nausea','dizzy','fever','breath','weak'],PN_K=['stab','burn','ache','press','shoot','pulse','itch','numb'],PN_S=['now','hours','yday','days','week','long'],PN_P=['const','come','move'];
const PN_FACE=['😀','','🙂','','😐','','😟','','😣','','😭'];
let PN=null;
function pnLoad(){const d=ld('ss.pain',{})||{},a=(x,L)=>Array.isArray(x)?x.filter((v,i)=>L.includes(v)&&x.indexOf(v)===i):[],ZS=PZ_F.map(z=>z[1]).concat(Object.values(PZ_BACK));
  PN={z:a(d.z,ZS),o:a(d.o,PN_O),n:Number.isInteger(d.n)&&d.n>=0&&d.n<=10?d.n:null,k:a(d.k,PN_K),s:PN_S.includes(d.s)?d.s:null,p:PN_P.includes(d.p)?d.p:null,v:d.v==='b'?'b':'f'}}
const pnSave=()=>sv('ss.pain',PN);
const pnTog=(L,v)=>{const i=L.indexOf(v);i<0?L.push(v):L.splice(i,1)};
function pnText(){   // готовый текст на языке фраз
  const T=S[lang]||S.uk,j=(L,p)=>L.map(x=>T[p+x]).join(', '),out=[];
  if(PN.z.length)out.push(T.pn_where.replace('{x}',j(PN.z,'pz_')));
  if(PN.o.length)out.push(T.pn_also.replace('{x}',j(PN.o,'po_')));
  if(PN.n!==null)out.push(T.pn_lvl.replace('{n}',PN.n));
  if(PN.k.length)out.push(T.pn_kind.replace('{x}',j(PN.k,'pk_')));
  if(PN.s)out.push(T['ps_'+PN.s]);if(PN.p)out.push(T['pp_'+PN.p]);
  return out.join(' ');
}
function drawPain(m){
  if(!PN)pnLoad();const re=()=>{pnSave();render()};
  const tg=h('div','row pnv');[['f',uh('pn_front')],['b',uh('pn_back')]].forEach(([v,l])=>{const b=h('button','pnvb'+(PN.v===v?' on':''),l,()=>{PN.v=v;re()});b.setAttribute('aria-pressed',PN.v===v);tg.append(b)});
  const NS='http://www.w3.org/2000/svg',sv_=document.createElementNS(NS,'svg');sv_.setAttribute('viewBox','0 0 200 420');sv_.setAttribute('class','pnbody');sv_.setAttribute('role','group');
  PZ_F.forEach(([t,id0,x,y,a,b,r])=>{
    const id=PN.v==='b'?(PZ_BACK[id0]||PZ_SW(id0)):id0;   // сзади: свои зоны, стороны меняются местами
    const e=document.createElementNS(NS,t==='e'?'ellipse':'rect');
    if(t==='e'){e.setAttribute('cx',x);e.setAttribute('cy',y);e.setAttribute('rx',a);e.setAttribute('ry',b)}else{e.setAttribute('x',x);e.setAttribute('y',y);e.setAttribute('width',a);e.setAttribute('height',b);e.setAttribute('rx',r)}
    e.setAttribute('class','pzn'+(PN.z.includes(id)?' on':''));e.dataset.z=id;e.setAttribute('tabindex','0');e.setAttribute('role','button');e.setAttribute('aria-label',uh('pz_'+id));
    const act=()=>{pnTog(PN.z,id);if(settings.voiceHint)speak(uh('pz_'+id),0,1);re()};e.addEventListener('click',act);e.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();act()}});
    sv_.append(e);
  });
  const bw=h('div','pnwrap');bw.append(sv_);
  const sel=h('div','pnsel');if(PN.z.length)PN.z.forEach(z=>sel.append(h('button','pnc on',uh('pz_'+z)+' ✕',()=>{pnTog(PN.z,z);re()})));else sel.append(h('p','note',uh('pn_tap')));
  const SIMPLE=settings.profile==='simple'&&!PN.more;   // v23: простой вид — фигура, сила и «Показати лікарю»; остальное под «Ще…»
  m.append(tg,bw);if(!SIMPLE)m.append(sel);
  const sec=(cls,title,list,pre,cur,multi)=>{const d=h('div','pnsec '+cls);d.append(h('h3',null,title));const r=h('div','pnchips');
    list.forEach(v=>{const on=multi?cur.includes(v):cur===v;const b=h('button','pnc'+(on?' on':''),uh(pre+v),()=>{if(multi)pnTog(cur,v);else PN[cls.slice(2)]=on?null:v;re()});b.setAttribute('aria-pressed',on);r.append(b)});d.append(r);m.append(d)};
  if(!SIMPLE)sec('pno',uh('pn_also_t'),PN_O,'po_',PN.o,true);
  const lv=h('div','pnsec pnlvl');if(!SIMPLE)lv.append(h('h3',null,uh('pn_lvl_t')));const lr=h('div','pnnum');
  for(let n=0;n<=10;n++){const b=h('button','pnn'+(PN.n===n?' on':''),null,()=>{PN.n=PN.n===n?null:n;re()});b.style.setProperty('--pc','hsl('+(120-n*12)+',70%,45%)');b.append(h('b',null,String(n)));if(PN_FACE[n])b.append(h('span',null,PN_FACE[n]));lr.append(b)}
  lv.append(lr);m.append(lv);
  if(SIMPLE){const mb=h('button','pnmore',uh('pn_more'),()=>{PN.more=true;render()});m.append(mb)}
  else{sec('pnk',uh('pn_kind_t'),PN_K,'pk_',PN.k,true);
  sec('pns',uh('pn_since_t'),PN_S,'pss_',PN.s,false);
  sec('pnp',uh('pn_pat_t'),PN_P,'pps_',PN.p,false)}
  const t=pnText(),res=h('div','pnres');res.append(h('p',null,t||uh('pn_empty')));m.append(res);
  const a=h('div','row pnact');
  const sh=h('button','ok pnshow',uh('pn_show'),()=>{if(t)scardOpen(t)}),sp=h('button','pnsay','🔊',()=>{if(t)speak(t)});sp.setAttribute('aria-label',uh('pn_say'));sh.disabled=sp.disabled=!t;
  const cl=h('button','pnclr','🗑',()=>{if(!t||confirm(uh('pn_clrq'))){const v=PN.v;PN={z:[],o:[],n:null,k:[],s:null,p:null,v};re()}});cl.setAttribute('aria-label',uh('pn_clr'));a.append(sh,sp,cl);m.append(a);
}

/* ======================= 📣 Покликати (v12) =======================
   Позвать близкого без голоса: оверлей #callov (рамка пульсирует жёлтым/красным — без белой вспышки), каждые 5 с
   звон (три тона) и фраза вслух на языке фраз; фразу можно сменить; «✔ Іду!» или «✕» — стоп; через 3 минуты — сам. */
const CALL={on:false,ph:0,tm:null,t0:0,ac:null,wl:null},CALL_P=['cl_p0','cl_p1','cl_p2','cl_p3','cl_p4'];
function callChime(){try{const AC=window.AudioContext||window.webkitAudioContext;if(!CALL.ac)CALL.ac=new AC();const c=CALL.ac;c.resume().catch(()=>{});const t=c.currentTime+0.05;
  [988,784,988].forEach((f,i)=>{const o=c.createOscillator(),g=c.createGain();o.type='triangle';o.frequency.value=f;g.gain.setValueAtTime(0,t+i*0.35);g.gain.linearRampToValueAtTime(0.7,t+i*0.35+0.02);g.gain.exponentialRampToValueAtTime(0.001,t+i*0.35+0.33);o.connect(g);g.connect(c.destination);o.start(t+i*0.35);o.stop(t+i*0.35+0.34)})}catch(_){}}
function callLoop(){
  if(!CALL.on)return;if(Date.now()-CALL.t0>180000){callClose();return}
  callChime();if(navigator.vibrate)try{navigator.vibrate([300,150,300])}catch(_){}
  CALL.tm=setTimeout(()=>{if(!CALL.on)return;speak(u(CALL_P[CALL.ph]),0,1);CALL.tm=setTimeout(callLoop,4000)},1200);
}
function callOpen(){
  closeEl('#callov');clearTimeout(CALL.tm);CALL.on=true;CALL.t0=Date.now();
  const d=h('div','ov callov');d.id='callov';d.setAttribute('role','alertdialog');
  d.append(h('div','cle','📣'),h('div','clt',u(CALL_P[CALL.ph])));
  const ch=h('div','clch');CALL_P.forEach((k,i)=>{const b=h('button','clc'+(i===CALL.ph?' on':''),u(k),()=>{CALL.ph=i;sv('ss.callPh',i);d.querySelector('.clt').textContent=u(k);ch.querySelectorAll('.clc').forEach((x,j)=>x.classList.toggle('on',j===i));speak(u(k),0,1)});ch.append(b)});
  d.append(ch,h('button','ok clgo',uh('cl_go'),callClose),h('button','x clx',uh('cl_stop'),callClose));
  document.body.append(d);
  if(navigator.wakeLock)navigator.wakeLock.request('screen').then(w=>{CALL.wl=w}).catch(()=>{});
  callLoop();
}
function callClose(){CALL.on=false;clearTimeout(CALL.tm);closeEl('#callov');try{speechSynthesis.cancel()}catch(_){}if(CALL.wl){try{CALL.wl.release()}catch(_){}CALL.wl=null}if(CALL.ac){try{CALL.ac.close()}catch(_){}CALL.ac=null}}

/* ======================= 📺 Субтитри (v12) =======================
   Только субтитры, крупно, на весь экран — телевизор, лекция, собрание. Тот же движок, что в «Розмові» (CV, srWire,
   автоперезапуск); при входе слушает сразу; экран не гаснет, пока слушает; размер — settings.subsSize (0–4). */
let SUBS_WL=null;
// v19: «сторож тишины». Отзыв: речь телевизора то распознаётся почти идеально, то совсем нет. Похоже, при старте приёма
// Android подстраивается под фон и, если в этот момент громко говорит ТВ, принимает его за шум до следующего перезапуска.
// Поэтому: если CV_IDLE мс нет ни одного слова (и ничего не распознаётся прямо сейчас) — тихо перезапускаем приём.
// v25: в APK сторож свой (HANG в native.js) — отсюда перезапуск шёл бы как новый старт, со звуковым сигналом каждые 9 с.
const CV_IDLE=9000;CV.wd=0;
setInterval(()=>{if(window.NATIVE||!CV.on||!CV.rec||CV.paused||CV.hold||CV.interim||!isCv(scr)||document.hidden)return;
  if(Date.now()-(CV.heard||0)>CV_IDLE){CV.wd++;cvStopRec();setTimeout(()=>{if(CV.on&&!CV.paused&&!CV.hold&&!CV.rec&&isCv(scr))cvRun()},250)}},1000);
function subsWake(on){if(on&&!SUBS_WL&&navigator.wakeLock)navigator.wakeLock.request('screen').then(w=>{SUBS_WL=w}).catch(()=>{});if(!on&&SUBS_WL){try{SUBS_WL.release()}catch(_){}SUBS_WL=null}}
function subsEnter(){if(!CV.on)subsStart()}
function subsStart(){cvStart();if(CV.on)subsWake(true)}
function drawSubs(m){
  const s=h('div','subsb');s.id='cvSub';m.append(s);
  const tv=window.NATIVE&&NATIVE.tv&&settings.subsTv;   // v26: полоска уровня звука — только в режиме для телевизора (APK)
  if(tv){s.classList.add('tv');const l=h('div','sblv'),i=h('i');l.id='sbLv';l.setAttribute('aria-hidden','true');l.append(i);m.append(l);NATIVE.onLevel=v=>{i.style.transform='scaleX('+v/100+')'}}
  const r=h('div','row subsc');
  const b=h('button',CV.on?'snoff':'ok',CV.on?uh('sb_stop'):uh('sb_go'),()=>{if(CV.on)cvStopAll();else subsStart();render()});b.id='subsBtn';
  const sz=d=>{settings.subsSize=Math.max(0,Math.min(4,settings.subsSize+d));saveSettings();cvSubDraw();szb()};
  const am=h('button','sba sbm','A−',()=>sz(-1)),ap=h('button','sba sbp','A+',()=>sz(1)),szb=()=>{am.disabled=settings.subsSize<=0;ap.disabled=settings.subsSize>=4};szb();
  am.setAttribute('aria-label',uh('sb_smaller'));ap.setAttribute('aria-label',uh('sb_bigger'));
  const cl=h('button','sbx','🗑',()=>{if(CV.lines.length&&confirm(uh('sb_clrq'))){CV.lines=CV.lines.filter(l=>l.w==='me');CV.interim='';cvSubDraw()}});cl.setAttribute('aria-label',uh('sb_clr'));
  const sh=h('button','sbs','📤',cvShare);sh.setAttribute('aria-label',uh('sb_share'));
  r.append(b,am,ap,cl,sh);m.append(r,h('p','note sbtv',uh(tv?'sb_lv':'sb_tv')));cvSubDraw();
}

/* строки «Покликати» и «Субтитри» */
Object.assign(S.uk,{s_subtv:"📺 «Субтитри»: режим для телевізора",s_subtvn:"Мікрофон слухає без перерв і без звукових сигналів. Якість розпізнавання може бути трохи кращою, але результат залежить від телефона, передачі й кімнати — спробуйте й порівняйте. Батарея витрачається швидше.",sb_lv:"Смужка — рівень звуку. Майже порожня — покладіть телефон ближче до динаміка (30–50 см).",t_call:"Покликати",d_call:"Покликати близьких звуком і голосом",t_subs:"Субтитри",d_subs:"Телевізор, лекція, збори — текстом на весь екран",cl_p0:"Підійдіть, будь ласка!",cl_p1:"Мені погано!",cl_p2:"Допоможіть встати",cl_p3:"Хочу пити",cl_p4:"Потрібно в туалет",cl_go:"✔ Іду!",cl_stop:"✕ Зупинити",sb_go:"▶ Слухати",sb_stop:"⏸ Пауза",sb_smaller:"Дрібніше",sb_bigger:"Крупніше",sb_clr:"Очистити",sb_clrq:"Стерти субтитри з екрана?",sb_share:"Поділитися текстом",sb_tv:"📺 Телевізор чути гірше, ніж голос поруч: покладіть телефон ближче до динаміка (30–50 см)."});
Object.assign(S.ru,{s_subtv:"📺 «Субтитры»: режим для телевизора",s_subtvn:"Микрофон слушает без перерывов и без звуковых сигналов. Качество распознавания может быть немного лучше, но результат зависит от телефона, передачи и комнаты — попробуйте и сравните. Батарея расходуется быстрее.",sb_lv:"Полоска — уровень звука. Почти пустая — положите телефон ближе к динамику (30–50 см).",t_call:"Позвать",d_call:"Позвать близких звуком и голосом",t_subs:"Субтитры",d_subs:"Телевизор, лекция, собрание — текстом на весь экран",cl_p0:"Подойдите, пожалуйста!",cl_p1:"Мне плохо!",cl_p2:"Помогите встать",cl_p3:"Хочу пить",cl_p4:"Нужно в туалет",cl_go:"✔ Иду!",cl_stop:"✕ Остановить",sb_go:"▶ Слушать",sb_stop:"⏸ Пауза",sb_smaller:"Мельче",sb_bigger:"Крупнее",sb_clr:"Очистить",sb_clrq:"Стереть субтитры с экрана?",sb_share:"Поделиться текстом",sb_tv:"📺 Телевизор слышно хуже, чем голос рядом: положите телефон ближе к динамику (30–50 см)."});
Object.assign(S.en,{s_subtv:"📺 “Captions”: TV mode",s_subtvn:"The microphone listens without breaks and without beeps. Recognition may be slightly better, but the result depends on the phone, the programme and the room — try it and compare. It uses more battery.",sb_lv:"The bar shows the sound level. Almost empty — put the phone closer to the speaker (30–50 cm).",t_call:"Call someone",d_call:"Call your family with sound and voice",t_subs:"Captions",d_subs:"TV, a lecture, a meeting — as text on the whole screen",cl_p0:"Please come here!",cl_p1:"I feel bad!",cl_p2:"Help me get up",cl_p3:"I want a drink",cl_p4:"I need the toilet",cl_go:"✔ Coming!",cl_stop:"✕ Stop",sb_go:"▶ Listen",sb_stop:"⏸ Pause",sb_smaller:"Smaller",sb_bigger:"Larger",sb_clr:"Clear",sb_clrq:"Erase the captions from the screen?",sb_share:"Share the text",sb_tv:"📺 TV is heard worse than a voice nearby: put the phone closer to the TV speaker (30–50 cm)."});
S.uk.tr.subs=["Тут крупно з’являється те, що говорять поруч: телевізор, лектор, співрозмовник.", "«▶ Слухати» / «⏸ Пауза». Поки слухає, екран не гасне.", "A− / A+ — розмір літер.", "📤 — поділитися текстом, 🗑 — очистити екран."];
S.ru.tr.subs=["Здесь крупно появляется то, что говорят рядом: телевизор, лектор, собеседник.", "«▶ Слушать» / «⏸ Пауза». Пока слушает, экран не гаснет.", "A− / A+ — размер букв.", "📤 — поделиться текстом, 🗑 — очистить экран."];
S.en.tr.subs=["What is said nearby appears here in large letters: TV, a lecturer, a person.", "“▶ Listen” / “⏸ Pause”. While listening the screen stays on.", "A− / A+ — letter size.", "📤 — share the text, 🗑 — clear the screen."];
CALL.ph=(x=>Number.isInteger(x)&&x>=0&&x<5?x:0)(ld('ss.callPh',0));

/* ======================= 👂 Перевірка слуху → «мій тембр» підсилювача (v13) =======================
   Не медицина: телефон и наушники не откалиброваны, поэтому важна только разница между частотами.
   6 частот × 2 уха; тон (3 коротких сигнала) в одно ухо (StereoPanner), «✔ Чую» / «✖ Не чую»: не слышно — громче на 10 дБ
   (от −75 до −15 дБFS). Порог по частоте = среднее ушей; поправка тембра = ½ разницы с лучшей частотой (0…18 дБ, «правило половины»).
   «🎧 Застосувати в підсилювачі» → settings.ampEq (6 чисел) и ampEqOn. Результат — ss.hear {t, L:[…], R:[…]}. */
const HR_F=[250,500,1000,2000,4000,8000],HR_MIN=-75,HR_MAX=-15,HR={on:false,i:0,lv:HR_MIN,res:null,ac:null,tm:null};
function hrLast(){const d=ld('ss.hear',null),ok=a=>Array.isArray(a)&&a.length===6&&a.every(x=>typeof x==='number'&&isFinite(x));return d&&ok(d.L)&&ok(d.R)&&typeof d.t==='number'?d:null}
const hrStep=()=>({ear:HR.i<6?'L':'R',f:HR_F[HR.i%6]});
function hrTone(){
  try{const AC=window.AudioContext||window.webkitAudioContext;if(!HR.ac)HR.ac=new AC();const c=HR.ac;c.resume().catch(()=>{});
    const {ear,f}=hrStep(),t=c.currentTime+0.05,a=Math.pow(10,HR.lv/20),pn=c.createStereoPanner?c.createStereoPanner():null;
    if(pn){pn.pan.value=ear==='L'?-1:1;pn.connect(c.destination)}
    for(let k=0;k<3;k++){const o=c.createOscillator(),g=c.createGain();o.frequency.value=f;g.gain.setValueAtTime(0,t+k*0.5);g.gain.linearRampToValueAtTime(a,t+k*0.5+0.03);g.gain.setValueAtTime(a,t+k*0.5+0.3);g.gain.linearRampToValueAtTime(0,t+k*0.5+0.33);o.connect(g);g.connect(pn||c.destination);o.start(t+k*0.5);o.stop(t+k*0.5+0.35)}
  }catch(_){}
}
function hrStart(){if(AMP.on)ampStop();HR.on=true;HR.i=0;HR.lv=HR_MIN;HR.res={L:[],R:[]};render();hrTone()}
function hrStop(){HR.on=false;if(HR.ac){try{HR.ac.close()}catch(_){}HR.ac=null}}
function hrAns(heard){
  const {ear}=hrStep();
  if(!heard&&HR.lv<HR_MAX){HR.lv+=10;render();hrTone();return}
  HR.res[ear].push(heard?HR.lv:HR_MAX+10);HR.i++;HR.lv=HR_MIN;   // не слышно и на максимуме — записываем «ещё громче»
  if(HR.i>=12){sv('ss.hear',{t:Date.now(),L:HR.res.L,R:HR.res.R});hrStop();render();return}
  render();hrTone();
}
function hrEq(d){const m=HR_F.map((_,i)=>(d.L[i]+d.R[i])/2),b=Math.min(...m);return m.map(x=>Math.round(Math.max(0,Math.min(18,(x-b)/2))))}
function drawHear(m){
  if(HR.on){
    const {ear,f}=hrStep(),p=h('div','hrtest');
    p.append(h('div','hrprog',uh('hr_prog').replace('{i}',HR.i+1)),h('div','hrear',ear==='L'?uh('hr_l'):uh('hr_r')),h('div','hrf',f+' '+uh('hr_hz')),h('p','note',uh('hr_q')));
    const lv=h('div','hrlv');for(let x=HR_MIN;x<=HR_MAX;x+=10)lv.append(h('span',x<=HR.lv?'on':null));p.append(lv);
    const r=h('div','row hrans');r.append(h('button','ok hryes',uh('hr_yes'),()=>hrAns(true)),h('button','hrno',uh('hr_no'),()=>hrAns(false)));
    p.append(r,h('div','row hrsub'));p.lastChild.append(h('button','hrrep',uh('hr_rep'),hrTone),h('button','x hrx',uh('hr_stop'),()=>{hrStop();render()}));
    m.append(p);return;
  }
  m.append(h('div','hrintro',uh('hr_intro')));
  const s=h('button','ok hrgo',uh('hr_go'),hrStart);s.id='hrStart';m.append(s);
  const d=hrLast();if(!d)return;
  const rs=h('div','hrres');rs.append(h('h3',null,uh('hr_res').replace('{d}',new Date(d.t).toLocaleDateString(LOC[uiL()]))));
  const all=d.L.concat(d.R),lo=Math.min(...all),hi=Math.max(lo+10,...all);
  HR_F.forEach((f,i)=>{const row=h('div','hrrow');row.append(h('span','hrk',f>=1000?f/1000+' k':String(f)));
    ['L','R'].forEach(e=>{const b=h('span','hrb hr'+e);b.style.width=Math.max(4,Math.round((d[e][i]-lo)/(hi-lo)*100))+'%';const w=h('span','hrw');w.append(b);row.append(w)});rs.append(row)});
  rs.append(h('p','note',uh('hr_leg')));
  const eq=hrEq(d);rs.append(h('p','hreq',uh('hr_eq')+' '+HR_F.map((f,i)=>(f>=1000?f/1000+'k':f)+': +'+eq[i]).join(' · ')));
  const ap=h('button','ok hrapp',uh('hr_app'),()=>{settings.ampEq=eq;settings.ampEqOn=true;saveSettings();if(AMP.on)ampSet();toast(uh('hr_applied'));render()});
  const cur=Array.isArray(settings.ampEq)&&settings.ampEqOn&&settings.ampEq.join()===eq.join();if(cur)ap.textContent=uh('hr_appd');
  rs.append(ap);m.append(rs);
}

/* строки «Перевірка слуху» */
Object.assign(S.uk,{t_hear:"Перевірка слуху",d_hear:"Тони в навушники → свій тембр підсилювача",hr_intro:"Надягніть навушники, сядьте в тиху кімнату, гучність телефона — приблизно посередині й не змінюйте її під час перевірки. Почуєте три короткі сигнали — натисніть «✔ Чую», не чуєте — «✖ Не чую» (стане гучніше). 12 кроків, близько 3 хвилин. Це не медична перевірка — лише щоб підсилювач підсилював саме ті звуки, які ви чуєте гірше.",hr_go:"▶ Почати перевірку",hr_prog:"Крок {i} з 12",hr_l:"👈 Ліве вухо",hr_r:"Праве вухо 👉",hr_hz:"Гц",hr_q:"Чуєте три короткі сигнали?",hr_yes:"✔ Чую",hr_no:"✖ Не чую",hr_rep:"🔁 Ще раз",hr_stop:"✕ Перервати",hr_res:"Результат від {d}",hr_leg:"Довша смужка — цей звук ви чуєте гірше. Синя — ліве вухо, червона — праве.",hr_eq:"Мій тембр (дБ):",hr_app:"🎧 Застосувати в підсилювачі",hr_appd:"✔ Застосовано в підсилювачі",hr_applied:"Тембр збережено — увімкніть 🎧 Підсилювач",am_eq:"👂 Мій тембр (з перевірки слуху)"});
Object.assign(S.ru,{t_hear:"Проверка слуха",d_hear:"Тоны в наушники → свой тембр усилителя",hr_intro:"Наденьте наушники, сядьте в тихой комнате, громкость телефона — примерно посередине и не меняйте её во время проверки. Услышите три коротких сигнала — нажмите «✔ Слышу», не слышите — «✖ Не слышу» (станет громче). 12 шагов, около 3 минут. Это не медицинская проверка — только чтобы усилитель усиливал именно те звуки, которые вы слышите хуже.",hr_go:"▶ Начать проверку",hr_prog:"Шаг {i} из 12",hr_l:"👈 Левое ухо",hr_r:"Правое ухо 👉",hr_hz:"Гц",hr_q:"Слышите три коротких сигнала?",hr_yes:"✔ Слышу",hr_no:"✖ Не слышу",hr_rep:"🔁 Ещё раз",hr_stop:"✕ Прервать",hr_res:"Результат от {d}",hr_leg:"Длиннее полоска — этот звук вы слышите хуже. Синяя — левое ухо, красная — правое.",hr_eq:"Мой тембр (дБ):",hr_app:"🎧 Применить в усилителе",hr_appd:"✔ Применено в усилителе",hr_applied:"Тембр сохранён — включите 🎧 Усилитель",am_eq:"👂 Мой тембр (из проверки слуха)"});
Object.assign(S.en,{t_hear:"Hearing check",d_hear:"Tones in headphones → your own amplifier tone",hr_intro:"Put on headphones, sit in a quiet room, set the phone volume about halfway and do not change it during the check. When you hear three short beeps, tap “✔ I hear”; if not — “✖ I don’t hear” (it gets louder). 12 steps, about 3 minutes. This is not a medical test — only so that the amplifier boosts exactly the sounds you hear worse.",hr_go:"▶ Start the check",hr_prog:"Step {i} of 12",hr_l:"👈 Left ear",hr_r:"Right ear 👉",hr_hz:"Hz",hr_q:"Do you hear three short beeps?",hr_yes:"✔ I hear",hr_no:"✖ I don’t hear",hr_rep:"🔁 Again",hr_stop:"✕ Stop",hr_res:"Result of {d}",hr_leg:"A longer bar — you hear this sound worse. Blue — left ear, red — right.",hr_eq:"My tone (dB):",hr_app:"🎧 Apply in the amplifier",hr_appd:"✔ Applied in the amplifier",hr_applied:"Tone saved — turn on 🎧 Amplifier",am_eq:"👂 My tone (from the hearing check)"});
S.uk.tr.hear=["Як проходити перевірку — прочитайте тут.", "Почати: тони по черзі в ліве і праве вухо.", "Результат: які звуки ви чуєте гірше; «🎧 Застосувати» — свій тембр у підсилювачі."];
S.ru.tr.hear=["Как проходить проверку — прочитайте здесь.", "Начать: тоны по очереди в левое и правое ухо.", "Результат: какие звуки вы слышите хуже; «🎧 Применить» — свой тембр в усилителе."];
S.en.tr.hear=["How to do the check — read here.", "Start: tones in the left and right ear in turn.", "Result: which sounds you hear worse; “🎧 Apply” — your own tone in the amplifier."];

/* ======================= 🔍 Лупа (v14) =======================
   Задняя камера: увеличение 1–8× (zoom камеры, если есть, иначе цифровое — масштаб видео), контраст: обычный /
   чёткий (ч/б) / белое на чёрном, фонарик (если камера умеет), стоп-кадр. Камера выключается при уходе с экрана. */
const MAG={busy:false,st:null,z:0,fr:false,torch:false,err:'',snap:null,zf:1};   // v15: snap — снимок кадра при остановке (холст), zf — увеличение в нём
const magTrack=()=>MAG.st&&MAG.st.getVideoTracks()[0];
const magCap=()=>{try{return magTrack().getCapabilities()||{}}catch(_){return {}}};
async function magOn(){
  if(MAG.st||MAG.busy||document.hidden)return;MAG.busy=true;MAG.err='';MAG.fr=false;MAG.torch=false;MAG.snap=null;
  try{MAG.st=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:1920}},audio:false})}catch(e){MAG.err=e&&e.name==='NotAllowedError'?'mg_deny':'mg_nocam'}
  MAG.busy=false;
  if(scr!=='mag'||document.hidden){magOff();return}
  // v18: камеру отобрала система (другое приложение, звонок) — открыть заново, увеличение и фонарик вернутся сами
  const t=magTrack();if(t)t.addEventListener('ended',()=>{if(MAG.st&&MAG.st.getVideoTracks()[0]===t){MAG.st=null;if(scr==='mag'&&!MAG.fr)magOn()}});
  if(MAG.st&&settings.magTorch&&magCap().torch){MAG.torch=true;magTrack().applyConstraints({advanced:[{torch:true}]}).catch(()=>{})}
  render();
}
// v18: ушли в другое приложение — камеру отпускаем (Android всё равно её останавливает, а при возврате сбрасывает zoom
// или оставляет «замёрзший» кадр); вернулись — открываем заново с сохранённым увеличением и фонариком. Стоп-кадр сохраняется.
document.addEventListener('visibilitychange',()=>{if(scr!=='mag')return;
  if(document.hidden){if(MAG.st){MAG.st.getTracks().forEach(t=>{try{t.stop()}catch(_){}});MAG.st=null}MAG.torch=false}
  else if(!MAG.fr){render()}});
function magOff(){if(MAG.st){MAG.st.getTracks().forEach(t=>{try{t.stop()}catch(_){}});MAG.st=null}MAG.fr=false;MAG.torch=false;MAG.snap=null}
function magZoom(){
  const c=magCap().zoom,v=$('#magV');if(!v)return;
  if(MAG.fr){v.style.transform='scale('+Math.max(1,MAG.z/MAG.zf)+')';return}   // стоп-кадр: увеличиваем снимок
  if(c&&c.max>c.min){const z=Math.min(c.max,c.min+(MAG.z-1)*(c.max-c.min)/7);magTrack().applyConstraints({advanced:[{zoom:z}]}).catch(()=>{});v.style.transform=''}
  else v.style.transform='scale('+MAG.z+')';
}
// v15: сохранить остановленный кадр — как на экране (увеличение и контраст), JPEG в «Завантаження»
function magSave(){
  const v=MAG.snap;if(!v)return;const z=Math.max(1,MAG.z/MAG.zf),W=v.width,H=v.height,w=W/z,hh=H/z;
  const c=document.createElement('canvas');c.width=Math.round(w);c.height=Math.round(hh);const x=c.getContext('2d');
  x.filter=['none','grayscale(1) contrast(1.9)','grayscale(1) invert(1) contrast(1.7)'][settings.magC];x.drawImage(v,(W-w)/2,(H-hh)/2,w,hh,0,0,c.width,c.height);
  c.toBlob(b=>{if(!b)return;const a=document.createElement('a'),d=new Date(),p=n=>String(n).padStart(2,'0');a.href=URL.createObjectURL(b);a.download='SeeSay-lupa-'+dayYmd(d)+'-'+p(d.getHours())+p(d.getMinutes())+p(d.getSeconds())+'.jpg';document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},2000);toast(uh('mg_saved'))},'image/jpeg',0.92);
}
// v16: полноэкранный режим — картинка на весь экран приложения, кнопки внизу поверх.
// v17: без Fullscreen API — Chrome при нём всегда показывает подсказку «как выйти» (убрать её нельзя); строка состояния Android остаётся
function magFs(on){settings.magFs=on;saveSettings();render()}
function drawMag(m){
  if(!MAG.z)MAG.z=settings.magZ;   // v15: увеличение и фонарик запоминаются (settings.magZ, magTorch)
  const w=h('div','magw');
  if(MAG.err)w.append(h('p','note bad',uh(MAG.err)));
  else if(MAG.fr&&MAG.snap){const v=MAG.snap;v.id='magV';v.className='magv mc'+settings.magC;w.append(v)}
  else{const v=document.createElement('video');v.id='magV';v.className='magv mc'+settings.magC;v.muted=true;v.playsInline=true;v.setAttribute('playsinline','');v.autoplay=true;
    if(MAG.st){v.srcObject=MAG.st;v.addEventListener('playing',()=>setTimeout(magZoom,150),{once:true});v.play().catch(()=>{})}w.append(v);if(!MAG.st)magOn()}
  const box=h('div','magbox'+(settings.magFs?' fs':''));box.append(w);m.append(box);if(MAG.st)setTimeout(magZoom,0);   // v16: .fs — на весь экран (запоминается)
  const r=h('div','row magc'),zl=h('div','magz');
  const zb=(t,d,c)=>{const b=h('button',c,t,()=>{MAG.z=Math.max(1,Math.min(8,MAG.z+d));settings.magZ=MAG.z;saveSettings();zt.textContent=MAG.z+'×';magZoom();zm.disabled=MAG.z<=1;zp.disabled=MAG.z>=8});return b};
  const zm=zb('−',-1,'mgm'),zp=zb('+',1,'mgp'),zt=h('span','mgzt',MAG.z+'×');zm.disabled=MAG.z<=1;zp.disabled=MAG.z>=8;zm.setAttribute('aria-label',uh('mg_out'));zp.setAttribute('aria-label',uh('mg_in'));zl.append(zm,zt,zp);
  const ct=h('button','mgc',['◐','◑','●'][settings.magC]+' '+uh('mg_c'+settings.magC),()=>{settings.magC=(settings.magC+1)%3;saveSettings();render()});
  const fz=h('button','mgf'+(MAG.fr?' on':''),MAG.fr?uh('mg_go'):uh('mg_fr'),()=>{const v=$('#magV');if(!MAG.fr&&v&&v.videoWidth){const c=document.createElement('canvas');c.width=v.videoWidth;c.height=v.videoHeight;c.getContext('2d').drawImage(v,0,0);MAG.snap=c;const hz=magCap().zoom;MAG.zf=hz&&hz.max>hz.min?MAG.z:1;MAG.fr=true}else{MAG.fr=false;MAG.snap=null}render()});   /* без камеры (после возврата) drawMag откроет её сама */fz.disabled=!MAG.st&&!MAG.fr;
  // v15: кнопки в сетке с постоянными местами (не прыгают от длины подписи); нет фонарика — пустое место
  const tb=h('button','mgt'+(MAG.torch?' on':''),'🔦',()=>{MAG.torch=!MAG.torch;settings.magTorch=MAG.torch;saveSettings();magTrack().applyConstraints({advanced:[{torch:MAG.torch}]}).catch(()=>{});render()});tb.setAttribute('aria-label',uh('mg_torch'));
  if(!(MAG.st&&magCap().torch)){tb.disabled=true;tb.style.visibility='hidden'}
  const sb=h('button','mgs','💾',magSave);sb.setAttribute('aria-label',uh('mg_save'));sb.disabled=!(MAG.fr&&MAG.snap);
  zl.append(tb,sb);const r2=h('div','magr');
  const fs=h('button','mgx'+(settings.magFs?' on':''),settings.magFs?'⤡':'⛶',()=>magFs(!settings.magFs));fs.setAttribute('aria-label',uh(settings.magFs?'mg_fs0':'mg_fs1'));
  r2.append(ct,fz,fs);r.append(zl,r2);box.append(r);
}
Object.assign(S.uk,{t_mag:"Лупа",d_mag:"Збільшити дрібний текст камерою",mg_c0:"Звичайно",mg_c1:"Чітко",mg_c2:"Біле на чорному",mg_fr:"⏸ Стоп-кадр",mg_go:"▶ Далі",mg_in:"Більше",mg_out:"Менше",mg_torch:"Ліхтарик",mg_save:"Зберегти кадр",mg_fs1:"На весь екран",mg_fs0:"Вийти з повного екрана",mg_saved:"Кадр збережено в «Завантаження»",mg_nocam:"Камери не знайдено або вона зайнята.",mg_deny:"Немає дозволу на камеру — дозвольте в налаштуваннях браузера."});
Object.assign(S.ru,{t_mag:"Лупа",d_mag:"Увеличить мелкий текст камерой",mg_c0:"Обычно",mg_c1:"Чётко",mg_c2:"Белое на чёрном",mg_fr:"⏸ Стоп-кадр",mg_go:"▶ Дальше",mg_in:"Больше",mg_out:"Меньше",mg_torch:"Фонарик",mg_save:"Сохранить кадр",mg_fs1:"На весь экран",mg_fs0:"Выйти из полного экрана",mg_saved:"Кадр сохранён в «Загрузки»",mg_nocam:"Камера не найдена или занята.",mg_deny:"Нет разрешения на камеру — разрешите в настройках браузера."});
Object.assign(S.en,{t_mag:"Magnifier",d_mag:"Enlarge small text with the camera",mg_c0:"Normal",mg_c1:"Sharp",mg_c2:"White on black",mg_fr:"⏸ Freeze",mg_go:"▶ Live",mg_in:"Larger",mg_out:"Smaller",mg_torch:"Torch",mg_save:"Save the frame",mg_fs1:"Full screen",mg_fs0:"Leave full screen",mg_saved:"Frame saved to Downloads",mg_nocam:"No camera found or it is busy.",mg_deny:"No camera permission — allow it in the browser settings."});
S.uk.tr.mag=["Наведіть камеру на текст — тут він видно збільшеним.", "− / + — менше або більше.", "Контраст: звичайно, чітко (чорно-білий) або біле на чорному.", "Зупинити кадр — зручно роздивитися; ▶ — далі."];
S.ru.tr.mag=["Наведите камеру на текст — здесь он виден увеличенным.", "− / + — меньше или больше.", "Контраст: обычно, чётко (чёрно-белый) или белое на чёрном.", "Остановить кадр — удобно рассмотреть; ▶ — дальше."];
S.en.tr.mag=["Point the camera at text — here it is enlarged.", "− / + — smaller or larger.", "Contrast: normal, sharp (black and white) or white on black.", "Freeze the frame to look closely; ▶ — live again."];
