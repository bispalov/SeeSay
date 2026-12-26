/* «Бачу і кажу» — 🔍 Лупа (v29): та же, что в «Вижу цвет» (SeeColor). Правило автора: изменили Лупу в одном приложении — внести и в другое.
   Код взят из index.html SeeColor почти дословно (те же имена функций), поэтому его удобно сравнивать; отличия:
   нет 🎯 «Какой здесь цвет?» (это инструмент SeeColor); фонарик запоминается; камера открывается заново после возврата в приложение;
   голос и скорость чтения — из настроек SeeSay; «Назад» обрабатывает appBack() через magBack().
   Всё внутри одной функции: имена (t, LS, SC…) не пересекаются с остальным приложением. Наружу — список в конце файла. */
(()=>{'use strict';
const VOICE=LOC,LNAME=LANG_NAME,LS={get:(k,d)=>ld('ss.'+k,d),set:(k,v)=>sv('ss.'+k,v)};
/* ======================= Вид ======================= */
document.head.append(h('style',null,`
/* 🔍 Лупа (mag.js): экран на всю высоту, картинка растягивается, кнопки снизу не двигаются (v29 — как в SeeColor) */
main.magm{overflow:hidden;display:flex;flex-direction:column}.magbox{flex:1 1 auto;min-height:0;display:flex;flex-direction:column;gap:8px}
.magw{position:relative;flex:1 1 0;min-height:84px;overflow:hidden;border-radius:14px;background:#000}.magv{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform-origin:center}.magv.fit{object-fit:contain}.mc1{filter:grayscale(1) contrast(1.9)}.mc2{filter:grayscale(1) invert(1) contrast(1.7)}
.magw.pan{cursor:grab}.nozoom .magw.pan,.nozoom .magw.pan *,.nozoom .selov,.nozoom .selov *{touch-action:none!important}/* сдвиг кадра и рамка — пальцем: иначе браузер забирает жест себе */
.cwerr{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;padding:16px;text-align:center;color:#FFB4AB}
.fring{position:absolute;width:76px;height:76px;margin:-38px 0 0 -38px;border:3px solid #F2B705;border-radius:50%;pointer-events:none;animation:fring 1.2s ease-out forwards;z-index:3}.fring.no{border-color:#888}.fring.hold{animation:fringh .5s ease-in-out infinite alternate}@keyframes fringh{0%{transform:scale(1.15)}100%{transform:scale(.9)}}@keyframes fring{0%{transform:scale(1.5);opacity:1}40%{transform:scale(1)}100%{transform:scale(1);opacity:0}}@media (prefers-reduced-motion:reduce){.fring,.fring.hold{animation:none}}
.magc{flex:0 1 auto;min-height:0;overflow-y:auto;margin:-5px;padding:5px;display:flex;flex-direction:column;gap:6px}.magc>*{flex-shrink:0}/* мало места по высоте — панель прокручивается, кнопки не пропадают */
.magz{display:grid;grid-template-columns:minmax(0,56px) minmax(30px,1fr) repeat(5,minmax(0,56px));gap:clamp(3px,1.5vw,6px);align-items:center;max-width:100%}.magz>*{min-width:0;overflow:hidden}.magz button{height:52px;min-height:0;font-size:clamp(17px,6vw,24px);padding:0}.mgzt{text-align:center;font-size:clamp(16px,5.5vw,22px);font-weight:700;white-space:nowrap}.magc button.on{border-color:var(--hi);color:var(--hit)}
.magr{display:flex;flex-wrap:wrap;gap:6px}.magr button{flex:1 1 calc(50% - 3px);min-width:0;min-height:max(48px,calc(2.2em + 14px));padding:4px;line-height:1.1;overflow-wrap:break-word;hyphens:auto;font-size:min(calc(clamp(14px,3.9vw,17px)*var(--ts,1)),5.9vw)}.magr .magocr{flex-basis:100%}
.magf{display:flex;align-items:center;gap:8px}.magf input{flex:1;min-width:0;height:40px}.magf button{flex:none;min-height:0;height:44px;padding:0 min(12px,2.5vw);font-size:min(18px,6vw)}.magf .fn{font-size:min(calc(15px*var(--ts,1)),5.5vw)}
.magbox.fs{position:fixed;inset:0;z-index:80;background:#000;padding:6px 6px max(6px,env(safe-area-inset-bottom))}.magbox.fs .fn,.magbox.fs .olk{color:#EEF2F5}
@media (max-height:500px){.magbox{gap:5px}.magc{gap:4px}.magz button{height:44px}.selside .olk{flex:1 1 100%}.selside .olang{gap:4px}.selside .olang button,.selrow button{min-height:42px}.magr button{min-height:max(42px,calc(2.2em + 10px));padding:2px 4px}}
@media (orientation:landscape) and (max-height:520px){.magbox{flex-direction:row}.magw,.magc{flex:1 1 50%}}
.go1{border-color:var(--hi);color:var(--hit)}.warn{color:var(--hit)}
.selov{position:absolute;inset:0;z-index:4;cursor:crosshair}.selbox{position:absolute;border:4px solid #F2B705;border-radius:6px;box-shadow:0 0 0 9999px rgba(0,0,0,.55);cursor:move}.selh{position:absolute;width:30px;height:30px;border-radius:50%;background:#F2B705;border:3px solid #000}.selh.nw{left:-9px;top:-9px}.selh.ne{right:-9px;top:-9px}.selh.sw{left:-9px;bottom:-9px}.selh.se{right:-9px;bottom:-9px}
.selhint{position:absolute;left:8px;right:8px;top:8px;z-index:5;pointer-events:none;background:rgba(0,0,0,.75);color:#fff;border-radius:10px;padding:6px 10px;font-size:min(calc(15px*var(--ts,1)),5.2vw);font-weight:600;line-height:1.3}
.selside{gap:4px}.selside>:first-child{margin-top:auto}/* не justify-content:flex-end — при нехватке места верх стал бы недоступен */.selrow button{flex:1 1 0;min-width:0;min-height:52px;font-size:min(calc(17px*var(--ts,1)),5.9vw);padding:4px;line-height:1.1;overflow-wrap:break-word;hyphens:auto}
.olang{display:flex;gap:6px;align-items:center;flex-wrap:wrap}.olang .olk{font-size:min(calc(16px*var(--ts,1)),6vw);font-weight:600;flex:none}#ocrM .olang .olk{flex:1 1 100%}.olang button{flex:1 1 0;min-height:48px;font-size:min(calc(17px*var(--ts,1)),6vw);padding:2px 4px}.olang button.on{border-color:var(--hi);color:var(--hit)}#ocrM .olang{margin:6px 0 10px}
.ocrask,.ocrnone{font-size:calc(19px*var(--ts,1));line-height:1.45}.ocrst{margin:16px 0}.ocrsl{font-size:calc(19px*var(--ts,1));font-weight:700;margin-bottom:8px}.pbar{height:14px;border-radius:7px;background:var(--line);overflow:hidden}.pbar i{display:block;height:100%;width:0;background:var(--hi);transition:width .2s}
.ocrbar{position:sticky;top:58px;background:var(--bg);padding:6px 0;z-index:1}.ocrbar button{min-height:52px;flex:1 1 auto}.ocrstat{overflow-wrap:anywhere}
.ocrtx{white-space:pre-wrap;line-height:1.4;font-weight:600;padding:12px;border:2px solid var(--line);border-radius:14px;background:var(--card);user-select:text;-webkit-user-select:text;overflow-wrap:anywhere}
`));

/* ======================= Строки ======================= */
const M={
uk:{close:"✕ Закрити",fr:"Стоп-кадр",live:"Камера",torch:"Ліхтарик",cancel:"Скасувати",nocam:"Камери не знайдено або вона зайнята.",deny:"Немає дозволу на камеру — дозвольте в налаштуваннях браузера.",mgc:["Звичайно", "Чітко", "Біле на чорному"],ocrBtn:"📖 Прочитати текст",selHint:"Виділіть текст рамкою: тягніть кути, пересувайте рамку або проведіть пальцем, щоб намалювати нову.",selRead:"📖 Прочитати виділене",olText:"Мова тексту:",olSay:"Читати вголос як:",olAuto:"Авто",olAutoL:"Авто — українська, російська, англійська",selAll:"▣ Увесь кадр",s_ocrPrep:"Підсилювати контраст тексту перед читанням",s_ocrPrepN:"Допомагає з текстом на кольоровому фоні та при нерівному світлі. Фільтри «Чітко» й «Біле на чорному» змінюють лише вигляд на екрані — читання від них не залежить. Якщо текст у кадрі чіткий — вимкніть: читання буде швидшим.",s_ocrAuto:"Одразу читати вголос розпізнаний текст",s_magTap:"Дотик до зображення: фокус і стоп-кадр",s_magTapN:"Як у «Камері»: після дотику камера наводить фокус, і близько секунди знімаються кадри — стоп-кадром стає найчіткіший у місці дотику. Потім перевірте чіткість і вирішіть, чи читати текст. Вимкнено — дотик лише наводить фокус.",s_magCam:"Камера для Лупи",camAuto:"Основна (автоматично)",camN:"Задня камера",s_magCamN:"Якщо в телефоні кілька задніх камер, одна з них може краще фокусуватися зблизька (макро) — спробуйте по черзі. Список з’являється після дозволу на камеру.",s_magMF:"Ручне фокусування (повзунок у Лупі)",s_magMFN:"Під зображенням з’явиться повзунок «ближче ↔ далі». Торкнутися зображення — фокус у цьому місці — можна завжди.",mfNear:"ближче",mfFar:"далі",mfAuto:"Авто",mfLbl:"Фокус",mfNo:"Ця камера не дозволяє ручний фокус",mfNoTap:"Ця камера не дозволяє вибирати фокус",s_ocrAutoN:"Якщо вимкнено — текст лише з’являється на екрані, а вголос — кнопкою «🔊 Прочитати».",s_ocrSel:"Перед читанням тексту виділяти область рамкою",s_ocrSelN:"Вимкнено — читається весь видимий кадр одразу.",s_ocrSelOn:"виділяти область",s_ocrSelOff:"весь кадр",ocrT:"Текст",ocrAskT:"Потрібні дані для читання тексту",ocrAsk:"Щоб читати текст, застосунок один раз завантажить дані: ≈{mb} МБ (мови: {langs}). Потім читання працює без інтернету, а зображення нікуди не надсилаються — усе розпізнається на телефоні.",ocrWifi:"Краще завантажувати через Wi-Fi.",ocrGo:"⬇️ Завантажити ({mb} МБ)",ocrOff:"Немає інтернету. Для першого читання тексту потрібне підключення — лише один раз.",ocrLoad:"Завантаження даних…",ocrInit:"Підготовка…",ocrRec:"Читаю текст…",ocrNone:"Текст не знайдено. Підійдіть ближче, увімкніть 🔦, тримайте телефон рівно над текстом і зробіть новий стоп-кадр.",ocrAgain:"↻ Новий кадр",ocrErr:"Не вдалося прочитати текст. Спробуйте ще раз.",ocrSec:"с",ocrPasses:"проходів",ocrCold:"холодний старт",ocrHang:"Розпізнавання зупинилося й скасоване. Спробуйте ще раз; якщо повториться — напишіть авторові.",ocrSay:"🔊 Прочитати",ocrStop:"⏹ Стоп",ocrCopy:"📋 Копіювати",ocrCopied:"Скопійовано",ocrSel:"Текст виділено — натисніть «Копіювати» в меню",ocrSmaller:"Менший шрифт",ocrBigger:"Більший шрифт",ocrNote:"Розпізнавання може помилятися — особливо на рукописному тексті, при поганому світлі й під кутом.",ocrNoCam:"Камера ще не готова",ocrData:"📖 Читання тексту",ocrHave:"завантажено ({langs}), ≈{mb} МБ",ocrNo:"дані не завантажені",ocrDel:"🗑 Видалити дані читання тексту",ocrDelQ:"Видалити дані для читання тексту? Наступного разу їх доведеться завантажити знову.",ocrDelOk:"Дані читання тексту видалено",mgFs:"На весь екран",mgSavedG:"Кадр збережено в «Галерею» (альбом SeeSay)",mgOpen:"Відкрити знімок із галереї",mgOpenErr:"⚠️ Не вдалося відкрити цей файл",mgSave:"Зберегти стоп-кадр",mgSaved:"Кадр збережено в «Завантаження»",mgSaveErr:"Не вдалося зберегти кадр",mgIn:"Більше",mgOut:"Менше",mgFs0:"Вийти з повного екрана"},
ru:{close:"✕ Закрыть",fr:"Стоп-кадр",live:"Камера",torch:"Фонарик",cancel:"Отмена",nocam:"Камера не найдена или занята.",deny:"Нет разрешения на камеру — разрешите в настройках браузера.",mgc:["Обычно", "Чётко", "Белое на чёрном"],ocrBtn:"📖 Прочитать текст",selHint:"Выделите текст рамкой: тяните углы, передвигайте рамку или проведите пальцем, чтобы нарисовать новую.",selRead:"📖 Прочитать выделенное",olText:"Язык текста:",olSay:"Читать вслух как:",olAuto:"Авто",olAutoL:"Авто — украинский, русский, английский",selAll:"▣ Весь кадр",s_ocrPrep:"Усиливать контраст текста перед чтением",s_ocrPrepN:"Помогает с текстом на цветном фоне и при неровном свете. Фильтры «Чётко» и «Белое на чёрном» меняют только вид на экране — чтение от них не зависит. Если текст в кадре чёткий — выключите: чтение будет быстрее.",s_ocrAuto:"Сразу читать вслух распознанный текст",s_magTap:"Касание изображения: фокус и стоп-кадр",s_magTapN:"Как в «Камере»: после касания камера наводит фокус, и около секунды снимаются кадры — стоп-кадром становится самый чёткий в месте касания. Затем проверьте чёткость и решите, читать ли текст. Выключено — касание только наводит фокус.",s_magCam:"Камера для Лупы",camAuto:"Основная (автоматически)",camN:"Задняя камера",s_magCamN:"Если в телефоне несколько задних камер, одна из них может лучше фокусироваться вблизи (макро) — попробуйте по очереди. Список появляется после разрешения на камеру.",s_magMF:"Ручная фокусировка (ползунок в Лупе)",s_magMFN:"Под изображением появится ползунок «ближе ↔ дальше». Коснуться изображения — фокус в этом месте — можно всегда.",mfNear:"ближе",mfFar:"дальше",mfAuto:"Авто",mfLbl:"Фокус",mfNo:"Эта камера не позволяет ручной фокус",mfNoTap:"Эта камера не позволяет выбирать фокус",s_ocrAutoN:"Если выключено — текст только появляется на экране, а вслух — кнопкой «🔊 Прочитать».",s_ocrSel:"Перед чтением текста выделять область рамкой",s_ocrSelN:"Выключено — читается весь видимый кадр сразу.",s_ocrSelOn:"выделять область",s_ocrSelOff:"весь кадр",ocrT:"Текст",ocrAskT:"Нужны данные для чтения текста",ocrAsk:"Чтобы читать текст, приложение один раз загрузит данные: ≈{mb} МБ (языки: {langs}). Потом чтение работает без интернета, а изображения никуда не отправляются — всё распознаётся на телефоне.",ocrWifi:"Лучше загружать через Wi-Fi.",ocrGo:"⬇️ Загрузить ({mb} МБ)",ocrOff:"Нет интернета. Для первого чтения текста нужно подключение — только один раз.",ocrLoad:"Загрузка данных…",ocrInit:"Подготовка…",ocrRec:"Читаю текст…",ocrNone:"Текст не найден. Подойдите ближе, включите 🔦, держите телефон ровно над текстом и сделайте новый стоп-кадр.",ocrAgain:"↻ Новый кадр",ocrErr:"Не удалось прочитать текст. Попробуйте ещё раз.",ocrSec:"с",ocrPasses:"проходов",ocrCold:"холодный старт",ocrHang:"Распознавание остановилось и отменено. Попробуйте ещё раз; если повторится — напишите автору.",ocrSay:"🔊 Прочитать",ocrStop:"⏹ Стоп",ocrCopy:"📋 Копировать",ocrCopied:"Скопировано",ocrSel:"Текст выделен — нажмите «Копировать» в меню",ocrSmaller:"Шрифт меньше",ocrBigger:"Шрифт больше",ocrNote:"Распознавание может ошибаться — особенно на рукописном тексте, при плохом свете и под углом.",ocrNoCam:"Камера ещё не готова",ocrData:"📖 Чтение текста",ocrHave:"загружено ({langs}), ≈{mb} МБ",ocrNo:"данные не загружены",ocrDel:"🗑 Удалить данные чтения текста",ocrDelQ:"Удалить данные для чтения текста? В следующий раз их придётся загрузить снова.",ocrDelOk:"Данные чтения текста удалены",mgFs:"На весь экран",mgSavedG:"Кадр сохранён в «Галерею» (альбом SeeSay)",mgOpen:"Открыть снимок из галереи",mgOpenErr:"⚠️ Не удалось открыть этот файл",mgSave:"Сохранить стоп-кадр",mgSaved:"Кадр сохранён в «Загрузки»",mgSaveErr:"Не удалось сохранить кадр",mgIn:"Больше",mgOut:"Меньше",mgFs0:"Выйти из полного экрана"},
en:{close:"✕ Close",fr:"Freeze",live:"Camera",torch:"Torch",cancel:"Cancel",nocam:"No camera found or it is busy.",deny:"No camera permission — allow it in the browser settings.",mgc:["Normal", "Sharp", "White on black"],ocrBtn:"📖 Read text",selHint:"Mark the text with the frame: drag the corners, move the frame, or swipe to draw a new one.",selRead:"📖 Read the marked area",olText:"Text language:",olSay:"Read aloud as:",olAuto:"Auto",olAutoL:"Auto — Ukrainian, Russian, English",selAll:"▣ Whole frame",s_ocrPrep:"Boost text contrast before reading",s_ocrPrepN:"Helps with text on a coloured background and in uneven light. The “Sharp” and “White on black” filters only change how the screen looks — reading does not depend on them. If the text in the frame is sharp, turn this off: reading will be faster.",s_ocrAuto:"Read recognised text aloud right away",s_magTap:"Tapping the picture: focus and freeze",s_magTapN:"Like the Camera app: after a tap the camera focuses and frames are taken for about a second — the sharpest one at the tapped spot becomes the freeze frame. Then check the sharpness and decide whether to read the text. Off — a tap only focuses.",s_magCam:"Magnifier camera",camAuto:"Main (automatic)",camN:"Back camera",s_magCamN:"If the phone has several back cameras, one of them may focus better up close (macro) — try them in turn. The list appears once the camera is allowed.",s_magMF:"Manual focus (slider in the Magnifier)",s_magMFN:"A “nearer ↔ farther” slider appears under the picture. Tapping the picture to focus there always works.",mfNear:"nearer",mfFar:"farther",mfAuto:"Auto",mfLbl:"Focus",mfNo:"This camera does not allow manual focus",mfNoTap:"This camera does not let you choose the focus point",s_ocrAutoN:"When off, the text only appears on screen; tap “🔊 Read aloud” to hear it.",s_ocrSel:"Mark an area with a frame before reading text",s_ocrSelN:"Off — the whole visible frame is read at once.",s_ocrSelOn:"mark an area",s_ocrSelOff:"whole frame",ocrT:"Text",ocrAskT:"Data needed to read text",ocrAsk:"To read text, the app will download data once: ≈{mb} MB (languages: {langs}). After that reading works offline, and pictures are never sent anywhere — everything is recognised on the phone.",ocrWifi:"Wi-Fi is better for the download.",ocrGo:"⬇️ Download ({mb} MB)",ocrOff:"No internet. The first text reading needs a connection — only once.",ocrLoad:"Downloading data…",ocrInit:"Preparing…",ocrRec:"Reading the text…",ocrNone:"No text found. Come closer, turn on 🔦, hold the phone level over the text and take a new freeze frame.",ocrAgain:"↻ New frame",ocrErr:"Could not read the text. Please try again.",ocrSec:"s",ocrPasses:"passes",ocrCold:"cold start",ocrHang:"Recognition stalled and was cancelled. Please try again; if it happens again, tell the author.",ocrSay:"🔊 Read aloud",ocrStop:"⏹ Stop",ocrCopy:"📋 Copy",ocrCopied:"Copied",ocrSel:"Text selected — choose “Copy” in the menu",ocrSmaller:"Smaller font",ocrBigger:"Larger font",ocrNote:"Recognition can make mistakes — especially with handwriting, poor light and at an angle.",ocrNoCam:"The camera is not ready yet",ocrData:"📖 Text reading",ocrHave:"downloaded ({langs}), ≈{mb} MB",ocrNo:"data not downloaded",ocrDel:"🗑 Delete text reading data",ocrDelQ:"Delete the data for reading text? Next time it will have to be downloaded again.",ocrDelOk:"Text reading data deleted",mgFs:"Full screen",mgSavedG:"Frame saved to the Gallery (SeeSay album)",mgOpen:"Open a picture from the gallery",mgOpenErr:"⚠️ Could not open this file",mgSave:"Save the freeze frame",mgSaved:"Frame saved to Downloads",mgSaveErr:"Could not save the frame",mgIn:"Larger",mgOut:"Smaller",mgFs0:"Leave full screen"}};
const t=k=>M[uiL()][k]!==undefined?M[uiL()][k]:M.uk[k];

/* ======================= Камера ======================= */
const CAM={st:null,busy:false,err:'',torch:false};
const CAM_SCR=['mag'];
const camTrack=()=>CAM.st&&CAM.st.getVideoTracks()[0];
const camCap=()=>{try{return camTrack().getCapabilities()||{}}catch(_){return{}}};
async function camOn(){
  if(CAM.st||CAM.busy||document.hidden)return;CAM.busy=true;CAM.err='';
  // 1920×1080: мелкий текст на этикетках читается заметно лучше, чем при 1280×720.
  // В Лупе — выбранная в настройках задняя камера (например, макро), если она есть; иначе основная.
  const want=camWant(),base={width:{ideal:1920},height:{ideal:1080}},gum=v=>navigator.mediaDevices.getUserMedia({video:v,audio:false});
  try{if(!navigator.mediaDevices)throw 0;
    try{CAM.st=await gum(want?{...base,deviceId:{exact:want}}:{...base,facingMode:{ideal:'environment'}})}
    catch(e){if(!want||e&&e.name==='NotAllowedError')throw e;CAM.st=await gum({...base,facingMode:{ideal:'environment'}})}
    CAM.dev=want}
  catch(e){CAM.err=e&&e.name==='NotAllowedError'?'deny':'nocam'}
  CAM.busy=false;
  if(!CAM_SCR.includes(scr)||document.hidden){camOff();return}
  const tr=camTrack();if(tr)tr.addEventListener('ended',()=>{if(CAM.st&&camTrack()===tr){CAM.st=null;if(CAM_SCR.includes(scr))render()}});
  if(CAM.st&&CAM.torch)setTorch(true);
  if(CAM.st)camFocusAuto();
  render();
}
const camWant=()=>scr==='mag'&&settings.magCam||'';
/* Фокусировка (Chrome и встроенный браузер Android): непрерывный автофокус; касание — сфокусироваться в этой точке
   (и удерживать фокус, пока не коснутся снова); ручной фокус «ближче ↔ далі» — если камера позволяет */
function camFocusAuto(){const tr=camTrack(),fm=camCap().focusMode||[];CAM.mf=null;if(tr&&fm.includes('continuous'))tr.applyConstraints({advanced:[{focusMode:'continuous'}]}).catch(()=>{})}
function camFocusAt(nx,ny){
  const tr=camTrack();if(!tr)return false;const fm=camCap().focusMode||[],sup=navigator.mediaDevices.getSupportedConstraints?navigator.mediaDevices.getSupportedConstraints():{};
  const one=fm.includes('single-shot')?'single-shot':fm.includes('continuous')?'continuous':'';if(!one&&!sup.pointsOfInterest)return false;CAM.mf=null;
  const ap=a=>tr.applyConstraints({advanced:[a]}).catch(()=>{});
  if(sup.pointsOfInterest){const a={pointsOfInterest:[{x:Math.max(0,Math.min(1,nx)),y:Math.max(0,Math.min(1,ny))}]};if(one)a.focusMode=one;ap(a)}
  // без выбора точки: смена режима заставляет камеру заново навести фокус (по центру)
  else if(one==='single-shot'&&fm.includes('continuous'))ap({focusMode:'continuous'}).then(()=>ap({focusMode:'single-shot'}));else ap({focusMode:one});
  return true}
function camFocusSet(d){const tr=camTrack();if(!tr)return;CAM.mf=d;tr.applyConstraints({advanced:[{focusMode:'manual',focusDistance:d}]}).catch(()=>{})}
function camOff(){if(CAM.st){CAM.st.getTracks().forEach(x=>{try{x.stop()}catch(_){}});CAM.st=null}}
// v15: фонарик запоминается (settings.magTorch) и после возврата включается сам
function setTorch(on){CAM.torch=on;if(settings.magTorch!==on){settings.magTorch=on;saveSettings()}const tr=camTrack();if(tr&&camCap().torch)tr.applyConstraints({advanced:[{torch:on}]}).catch(()=>{})}
// Прозрачная заставка: иначе встроенный браузер Android (APK) до первого кадра рисует серый значок «▶»
const POSTER0='data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7';
function camVideo(cls,id){if(CAM.st&&(CAM.dev||'')!==camWant())camOff();const v=document.createElement('video');v.className=cls;v.id=id;v.muted=true;v.playsInline=true;v.poster=POSTER0;v.setAttribute('playsinline','');v.autoplay=true;if(CAM.st){v.srcObject=CAM.st;v.play().catch(()=>{})}else if(!CAM.err)camOn();return v}   // отказано или нет камеры — не спрашивать снова по кругу; повтор — при новом входе (magEnter) и возврате в приложение
function camErr(w){if(CAM.err){w.append(h('div','cwerr',t(CAM.err)));return true}return false}
function snapVideo(v){if(!v||!v.videoWidth)return null;const c=document.createElement('canvas');c.width=v.videoWidth;c.height=v.videoHeight;c.getContext('2d').drawImage(v,0,0);return c}
function fitMap(el,sw,sh){const r=el.getBoundingClientRect(),contain=getComputedStyle(el).objectFit==='contain',s=contain?Math.min(r.width/sw,r.height/sh):Math.max(r.width/sw,r.height/sh);return{r,s,ox:(r.width-sw*s)/2,oy:(r.height-sh*s)/2}}
const srcSize=el=>el.tagName==='VIDEO'?[el.videoWidth,el.videoHeight]:[el.width,el.height];
// Задние камеры телефона (названия видны только после разрешения камеры)
async function camList(){try{const L=(await navigator.mediaDevices.enumerateDevices()).filter(d=>d.kind==='videoinput'&&d.deviceId&&!/front|user|перед|фронт/i.test(d.label));return L.length>1?L:[]}catch(_){return[]}}

/* ======================= 🔍 Лупа ======================= */
const MAG={fr:false,snap:null,zf:1,selOn:false,sel:null};
// Цифровое увеличение стоп-кадра: кадр камеры — во сколько раз больше, чем при остановке; снимок из галереи — от «весь снимок» (1×)
function magK(){return MAG.fit?Math.max(1,settings.magZ-(MAG.zf||1)+1):Math.max(1,settings.magZ/(MAG.zf||1))}
function magZoom(){
  const c=camCap().zoom,v=$('#magV');if(!v)return;const z=settings.magZ;
  if(MAG.fr){magPanClamp();const k=magK();v.style.transform=k>1?'translate('+MAG.px+'px,'+MAG.py+'px) scale('+k+')':'';return}
  if(c&&c.max>c.min){camTrack().applyConstraints({advanced:[{zoom:Math.min(c.max,c.min+(z-1)*(c.max-c.min)/7)}]}).catch(()=>{});v.style.transform=''}
  else v.style.transform='scale('+z+')';
}
/* Сдвиг увеличенного стоп-кадра одним пальцем (как в галерее): кадр едет за пальцем, края не уходят внутрь окна.
   Два пальца ничего не делают — масштаб страницы по-прежнему выключен; увеличение — кнопками − ＋.
   MAG.px/py — сдвиг в пикселях экрана; его учитывают чтение текста и сохранение кадра. */
function magPanClamp(){const v=$('#magV');if(!v||!v.parentNode){MAG.px=MAG.py=0;return}const k=magK(),W=v.parentNode.clientWidth,H=v.parentNode.clientHeight;
  // «вписанный» снимок: двигать можно, пока он шире/выше окна
  let mx=(k-1)*W/2,my=(k-1)*H/2;if(MAG.fit&&MAG.snap){const s0=Math.min(W/MAG.snap.width,H/MAG.snap.height);mx=Math.max(0,(k*MAG.snap.width*s0-W)/2);my=Math.max(0,(k*MAG.snap.height*s0-H)/2)}MAG.px=Math.max(-mx,Math.min(mx,MAG.px||0));MAG.py=Math.max(-my,Math.min(my,MAG.py||0))}
function magPan(w){
  w.style.touchAction='none';w.classList.add('pan');const P=new Map();let g=null;
  w.addEventListener('pointerdown',e=>{if(!MAG.fr||MAG.selOn)return;try{w.setPointerCapture(e.pointerId)}catch(_){}P.set(e.pointerId,1);g=P.size===1?{x:e.clientX,y:e.clientY,px:MAG.px||0,py:MAG.py||0}:null});
  w.addEventListener('pointermove',e=>{if(!g||!P.has(e.pointerId)||P.size!==1)return;MAG.px=g.px+e.clientX-g.x;MAG.py=g.py+e.clientY-g.y;magZoom()});
  const end=e=>{P.delete(e.pointerId);g=null};w.addEventListener('pointerup',end);w.addEventListener('pointercancel',end);
}
// Касание живого изображения — фокус в этой точке (кольцо показывает где)
function magTapFocus(w,v){let st=null;
  w.addEventListener('pointerdown',e=>{st={x:e.clientX,y:e.clientY,t:Date.now()}});
  w.addEventListener('pointerup',e=>{if(!st||Math.hypot(e.clientX-st.x,e.clientY-st.y)>12||Date.now()-st.t>600){st=null;return}st=null;
    if(!v.videoWidth)return;const m=fitMap(v,v.videoWidth,v.videoHeight),nx=(e.clientX-m.r.left-m.ox)/(v.videoWidth*m.s),ny=(e.clientY-m.r.top-m.oy)/(v.videoHeight*m.s);
    if(MAG.burst)return;
    const ok=camFocusAt(nx,ny),wr=w.getBoundingClientRect(),ring=h('div','fring'+(ok?'':' no')+(settings.magTapFr?' hold':''));ring.style.left=(e.clientX-wr.left)+'px';ring.style.top=(e.clientY-wr.top)+'px';w.append(ring);
    if(!settings.magTapFr){setTimeout(()=>ring.remove(),1200);if(!ok&&!MAG.fnote){MAG.fnote=1;toast(t('mfNoTap'))}return}
    magBurst(v,nx,ny).finally(()=>ring.remove())})}
/* Касание → фокус → стоп-кадр (как в системной «Камере»). Около секунды берутся кадры подряд, и стоп-кадром
   становится самый резкий в месте касания: так не мешают ни наводка фокуса, ни дрожание руки. */
function magSharp(c,nx,ny){
  const m=Math.min(c.width,c.height),sw=Math.round(m*.28),S=Math.min(sw,220),sx=Math.round(Math.max(0,Math.min(c.width-sw,nx*c.width-sw/2))),sy=Math.round(Math.max(0,Math.min(c.height-sw,ny*c.height-sw/2)));
  const o=magSharp.c||(magSharp.c=document.createElement('canvas'));o.width=o.height=S;const g=o.getContext('2d',{willReadFrequently:true});g.drawImage(c,sx,sy,sw,sw,0,0,S,S);
  const d=g.getImageData(0,0,S,S).data,L=new Float32Array(S*S);for(let i=0;i<S*S;i++)L[i]=d[i*4]*.3+d[i*4+1]*.59+d[i*4+2]*.11;
  let a=0,q=0,n=0;for(let y=1;y<S-1;y++)for(let x=1;x<S-1;x++){const i=y*S+x,v=4*L[i]-L[i-1]-L[i+1]-L[i-S]-L[i+S];a+=v;q+=v*v;n++}a/=n;return q/n-a*a}
async function magBurst(v,nx,ny){
  MAG.burst=true;let best=null,bs=-1,k=0;const t0=Date.now(),live=()=>scr==='mag'&&!MAG.fr&&v.isConnected;
  try{await new Promise(r=>setTimeout(r,250));
    while(live()&&Date.now()-t0<1500){const c=snapVideo(v);if(c){const q=magSharp(c,nx,ny);k++;if(q>bs){bs=q;best=c}}await new Promise(r=>setTimeout(r,70))}
    MAG.bn=k;if(best&&live()&&magFreeze(best))render()}
  finally{MAG.burst=false}}
function drawMag(m){
  m.classList.add('magm');
  const box=h('div','magbox'+(settings.magFs?' fs':'')),w=h('div','magw'),side=h('div','magc');let v;
  if(MAG.fr&&MAG.snap){v=MAG.snap;v.id='magV';v.className='magv mc'+settings.magC+(MAG.fit?' fit':'')}
  else{MAG.fr=false;MAG.fit=false;v=camVideo('magv mc'+settings.magC,'magV');v.addEventListener('playing',()=>setTimeout(magZoom,150),{once:true})}
  w.append(v);if(v.tagName==='VIDEO'){if(!camErr(w))magTapFocus(w,v)}else magPan(w);
  if(MAG.selOn&&MAG.fr){selDraw(w,side);box.append(w,side);m.append(box);setTimeout(magZoom,0);return}
  // у снимка из галереи увеличение считается от «весь снимок» (1×)
  const z0=()=>MAG.fr&&MAG.fit?MAG.zf:1,zs=()=>Math.round((settings.magZ-z0()+1)*10)/10+'×',zd=()=>{zm.disabled=settings.magZ<=z0();zp.disabled=settings.magZ-z0()+1>=8};
  const zl=h('div','magz'),zt=h('span','mgzt',zs());
  const zb=(s,d)=>h('button',d<0?'mgm':'mgp',s,()=>{settings.magZ=Math.max(z0(),Math.min(z0()+7,settings.magZ+d));saveSettings();zt.textContent=zs();magZoom();zd()});
  const zm=zb('−',-1),zp=zb('+',1);zd();zm.setAttribute('aria-label',t('mgOut'));zp.setAttribute('aria-label',t('mgIn'));
  const tb=h('button','mgt'+(CAM.torch?' on':''),'🔦',()=>{setTorch(!CAM.torch);tb.classList.toggle('on',CAM.torch)});tb.setAttribute('aria-label',t('torch'));if(!(CAM.st&&camCap().torch))tb.disabled=true;
  const fs=h('button','mgx'+(settings.magFs?' on':''),settings.magFs?'⤡':'⛶',()=>magFs(!settings.magFs));fs.setAttribute('aria-label',t(settings.magFs?'mgFs0':'mgFs'));
  // 💾 Сохранить стоп-кадр — как на экране (видимая часть, увеличение и контраст), JPEG в «Загрузки»
  const sv=h('button','mgs','💾',magSave);sv.id='magSave';sv.setAttribute('aria-label',t('mgSave'));sv.title=t('mgSave');sv.disabled=!(MAG.fr&&MAG.snap);
  // 🖼 Открыть сохранённый снимок (из «Галереи»/файлов) как стоп-кадр: увеличение, контраст, чтение текста
  const op=h('button','','🖼',()=>{const fi=h('input');fi.type='file';fi.accept='image/*';fi.hidden=true;fi.onchange=()=>{if(fi.files[0])magOpen(fi.files[0]);fi.remove()};document.body.append(fi);fi.click()});
  op.id='magOpen';op.setAttribute('aria-label',t('mgOpen'));op.title=t('mgOpen');
  zl.append(zm,zt,zp,tb,sv,op,fs);
  const sg=h('div','magr');
  sg.append(h('button','mgc',['◐','◑','●'][settings.magC]+' '+t('mgc')[settings.magC],()=>{settings.magC=(settings.magC+1)%3;saveSettings();render()}));
  const fz=h('button','mgf'+(MAG.fr?' on':''),MAG.fr?'▶ '+t('live'):'⏸ '+t('fr'),()=>{if(MAG.fr){MAG.fr=false;MAG.snap=null}else if(!magFreeze())return;render()});fz.disabled=!CAM.st&&!MAG.fr;sg.append(fz);
  const oc=h('button','go1 magocr',t('ocrBtn'),ocrStart);oc.id='magOcr';oc.disabled=!CAM.st&&!MAG.fr;sg.append(oc);
  side.append(zl);
  // ручной фокус: «ближче ↔ далі» (если включён в настройках и камера это умеет)
  if(!MAG.fr&&settings.magMF&&CAM.st){const fd=camCap().focusDistance,fr=h('div','magf');fr.id='magFocus';
    if(fd&&fd.max>fd.min&&(camCap().focusMode||[]).includes('manual')){const rg=h('input');rg.type='range';rg.min=fd.min;rg.max=fd.max;rg.step=fd.step||(fd.max-fd.min)/100;
      let cur=CAM.mf;if(cur==null){try{cur=camTrack().getSettings().focusDistance}catch(_){}}rg.value=cur!=null?cur:fd.min;rg.setAttribute('aria-label',t('mfLbl'));
      rg.addEventListener('input',()=>{camFocusSet(+rg.value);au.classList.remove('on')});
      const au=h('button',CAM.mf==null?'on':'',t('mfAuto'),()=>{camFocusAuto();au.classList.add('on')});
      fr.append(h('span','fn',t('mfNear')),rg,h('span','fn',t('mfFar')),au)}
    else fr.append(h('span','fn',t('mfNo')));
    side.append(fr)}
  side.append(sg);box.append(w,side);m.append(box);if(CAM.st||MAG.fr)setTimeout(magZoom,0);
  requestAnimationFrame(()=>{if(side.isConnected)MAG.sideH=side.offsetHeight});
}
/* ======================= 📖 Прочитать текст (Лупа) =======================
   Движок Tesseract.js (открытый, Apache 2.0) работает на самом телефоне; снимки никуда не отправляются.
   Файлы лежат рядом с приложением (папка ocr/). При первом использовании — вопрос с размером загрузки;
   sw.js кладёт эти файлы в отдельный постоянный кэш, дальше распознавание работает без интернета. */
const OCR_L={uk:'ukr',ru:'rus',en:'eng'},OCR_MB={base:4.0,uk:2.1,ru:2.7,en:3.0},OCR_CACHE='seesayocr:';
const OCR={w:null,key:'',busy:false,text:'',speaking:false};
const ocrBase=()=>new URL('ocr/',location.href).href;
// Настройки движка. В APK файлы языков лежат распакованными (*.traineddata): сборка Android сама снимает «.gz»
// с файлов, и по адресу *.traineddata.gz движок получал 404 и ждал бесконечно (зависание на 88 %).
// Какой вариант движка выберет Tesseract (та же проверка, что внутри него): relaxed SIMD → SIMD → обычный (самый медленный)
const ocrCore=()=>{const v=b=>{try{return WebAssembly.validate(new Uint8Array(b))}catch(_){return false}};
  return v([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123,3,2,1,0,10,15,1,13,0,65,1,253,15,65,2,253,15,253,128,2,11])?'relaxed-simd':v([0,97,115,109,1,0,0,0,1,5,1,96,0,1,123,3,2,1,0,10,10,1,8,0,65,0,253,15,253,98,11])?'simd':'no-simd'};
const ocrOpts=logger=>{const B=ocrBase();return{workerPath:B+'worker.min.js',corePath:B+'core',langPath:B+'lang',workerBlobURL:false,cacheMethod:'none',gzip:!window.NATIVE,logger:logger||(()=>{})}};
// Языки распознавания: основной — выбранный язык текста (при «Авто» — язык меню), за ним остальные.
// Проверено: один язык читает хуже (украинская модель не узнала «МОЛОКО» заглавными), а порядок важен — первым должен быть язык текста.
function ocrLangs(){const p=settings.ocrLang!=='auto'&&OCR_L[settings.ocrLang]?settings.ocrLang:uiL();return[p].concat(LANGS.filter(x=>x!==p))}
const OCR_SHORT={auto:0,uk:'Укр',ru:'Рус',en:'Eng'};
// Ряд «Мова тексту: Авто · Укр · Рус · Eng» (или «Читати як» для голосу)
function langSeg(label,cur,set,id){const w=h('div','olang');w.id=id;w.append(h('span','olk',label));
  ['auto','uk','ru','en'].forEach(k=>{const b=h('button',cur===k?'on':'',k==='auto'?t('olAuto'):OCR_SHORT[k],()=>{set(k);w.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b))});b.dataset.l=k;if(k!=='auto')b.setAttribute('aria-label',LNAME[k]);w.append(b)});return w}
// В APK данные уже внутри. На сайте — отметка о загруженном; в копию данных (💾) она не входит
const ocrHave=()=>window.NATIVE?{core:true,l:LANGS.slice()}:LS.get('ocr',{core:false,l:[]});
function ocrNeed(){const H=ocrHave(),need=ocrLangs().filter(l=>!H.l.includes(l));return{need,core:!H.core,mb:(H.core?0:OCR_MB.base)+need.reduce((s,l)=>s+OCR_MB[l],0)}}
const mbTxt=x=>(Math.round(x*10)/10).toLocaleString(VOICE[uiL()]);
function ocrScript(){return new Promise((ok,no)=>{if(window.Tesseract)return ok();const s=document.createElement('script');s.src='ocr/tesseract.min.js';s.onload=ok;s.onerror=()=>no(new Error('script'));document.head.append(s)})}
// Видимая часть стоп-кадра Лупы (с учётом «обрезки» по экрану и цифрового увеличения), крупнее для распознавания
// Какая часть кадра видна в окне сейчас (окно обрезает кадр «по заполнению» + цифровое увеличение) — в пикселях кадра.
// Запоминается в момент выбора (OCR.vis): после выхода из режима рамки окно другого размера, и пересчёт по нему сдвигал область.
function ocrVis(){
  // Снимок из галереи (MAG.fit) показывается целиком («вписан», по краям — пустые поля), кадр камеры — «по заполнению»
  const src=MAG.snap,el=$('#magV');const W=src.width,H=src.height;let cw=W,ch=H,s0=1;
  if(el&&el.parentNode){const c=el.parentNode.getBoundingClientRect();if(c.width&&c.height){cw=c.width;ch=c.height;s0=(MAG.fit?Math.min:Math.max)(cw/W,ch/H)}}
  const k=magK(),s=k*s0;
  // окно целиком в пикселях кадра (с полями) — для рамки выделения; сдвиг пальцем (MAG.px/py, пиксели экрана) → в пиксели кадра
  const win={w:cw/s,h:ch/s};win.x=W/2-(MAG.px||0)/s-win.w/2;win.y=H/2-(MAG.py||0)/s-win.h/2;
  const w=Math.min(W,win.w),hh=Math.min(H,win.h);
  let x=W/2-(MAG.px||0)/s-w/2,y=H/2-(MAG.py||0)/s-hh/2;x=Math.max(0,Math.min(W-w,x));y=Math.max(0,Math.min(H-hh,y));return{x,y,w,h:hh,win};
}
function ocrCrop(){
  const src=MAG.snap,V=OCR.vis||ocrVis();let{x,y,w}=V,hh=V.h;
  // рамка задана в долях окна; окно может быть шире снимка (поля у «вписанного» снимка) — обрезаем по снимку
  const q=OCR.rect;if(q){const B=V.win||V;let x0=B.x+q.x*B.w,y0=B.y+q.y*B.h,x1=x0+q.w*B.w,y1=y0+q.h*B.h;
    x0=Math.max(0,x0);y0=Math.max(0,y0);x1=Math.min(src.width,x1);y1=Math.min(src.height,y1);x=x0;y=y0;w=Math.max(8,x1-x0);hh=Math.max(8,y1-y0)}
  const up=Math.min(3,Math.max(1,1400/Math.max(w,hh))),cw=Math.round(w*up),ch=Math.round(hh*up);
  // Поля вокруг цвета фона (медиана краёв): движок плохо читает строку, к которой рамка прижата вплотную
  const tmp=document.createElement('canvas');tmp.width=cw;tmp.height=ch;const tg=tmp.getContext('2d');tg.imageSmoothingQuality='high';tg.drawImage(src,x,y,w,hh,0,0,cw,ch);
  const e=tg.getImageData(0,0,cw,ch).data,px=[];const add=(X,Y)=>{const i=(Y*cw+X)*4;px.push([e[i],e[i+1],e[i+2]])};
  for(let X=0;X<cw;X+=3){add(X,0);add(X,ch-1)}for(let Y=0;Y<ch;Y+=3){add(0,Y);add(cw-1,Y)}
  if(!q)return tmp;   // весь кадр — поля и так есть
  const med=[0,1,2].map(k=>px.map(p=>p[k]).sort((a,b)=>a-b)[px.length>>1]),pad=Math.round(Math.max(24,Math.min(cw,ch)*.3));
  const cv=document.createElement('canvas');cv.width=cw+2*pad;cv.height=ch+2*pad;const g=cv.getContext('2d');g.fillStyle='rgb('+med.join(',')+')';g.fillRect(0,0,cv.width,cv.height);g.drawImage(tmp,pad,pad);return cv;
}
async function magOpen(file){
  try{const img=await createImageBitmap(file,{imageOrientation:'from-image'});const k=Math.min(1,2400/Math.max(img.width,img.height)),c=document.createElement('canvas');
    c.width=Math.round(img.width*k);c.height=Math.round(img.height*k);c.getContext('2d').drawImage(img,0,0,c.width,c.height);
    // снимок целиком на экране при любом текущем увеличении: zf = текущее увеличение → «+» увеличивает уже от него
    MAG.snap=c;MAG.fr=true;MAG.fit=true;MAG.zf=settings.magZ;MAG.px=MAG.py=0;MAG.selOn=false;OCR.rect=null;camOff();render();setTimeout(ocrWarm,400)}catch(_){toast(t('mgOpenErr'))}
}
function magSave(){
  if(!MAG.snap)return;const V=ocrVis(),c=document.createElement('canvas');c.width=Math.round(V.w);c.height=Math.round(V.h);const x=c.getContext('2d');
  x.filter=['none','grayscale(1) contrast(1.9)','grayscale(1) invert(1) contrast(1.7)'][settings.magC]||'none';x.drawImage(MAG.snap,V.x,V.y,V.w,V.h,0,0,c.width,c.height);
  c.toBlob(b=>{if(!b){toast(t('mgSaveErr'));return}const a=document.createElement('a'),d=new Date(),p=n=>String(n).padStart(2,'0');
    a.href=URL.createObjectURL(b);a.download='SeeSay-lupa-'+d.getFullYear()+p(d.getMonth()+1)+p(d.getDate())+'-'+p(d.getHours())+p(d.getMinutes())+p(d.getSeconds())+'.jpg';
    document.body.append(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},2000);toast(t(window.NATIVE?'mgSavedG':'mgSaved'),3500)},'image/jpeg',0.92);
}
function magFreeze(c0){const c=c0||snapVideo($('#magV'));if(!c)return false;MAG.px=MAG.py=0;MAG.fit=false;MAG.snap=c;const hz=camCap().zoom;MAG.zf=hz&&hz.max>hz.min?settings.magZ:1;MAG.fr=true;camOff();setTimeout(ocrWarm,400);return true}
function ocrStart(){
  if(OCR.busy)return;
  if(!MAG.fr){if(!magFreeze()){toast(t('ocrNoCam'));return}}
  OCR.vis=ocrVis();
  if(settings.ocrSel){MAG.selOn=true;render();return}
  render();ocrProceed(null);
}
function ocrProceed(rect){OCR.rect=rect;const n=ocrNeed();if(n.core||n.need.length)ocrAsk(n);else ocrRun()}
/* Выделение области на стоп-кадре: рамку можно двигать, тянуть за углы или нарисовать заново пальцем.
   Координаты — доли видимой области кадра; запоминаются до конца сеанса. */
function selDraw(w,side){
  if(!MAG.sel)MAG.sel={x:.06,y:.3,w:.88,h:.4};
  const ov=h('div','selov'),bx=h('div','selbox');bx.id='selBox';ov.id='selOv';
  ['nw','ne','sw','se'].forEach(c=>bx.append(h('i','selh '+c)));ov.append(bx);w.append(ov);
  const put=()=>{const q=MAG.sel;Object.assign(bx.style,{left:q.x*100+'%',top:q.y*100+'%',width:q.w*100+'%',height:q.h*100+'%'})};put();
  let g=null;const MIN=.08,cl=v=>Math.max(0,Math.min(1,v));
  const pt=e=>{const b=ov.getBoundingClientRect();return[cl((e.clientX-b.left)/b.width),cl((e.clientY-b.top)/b.height),b]};
  ov.onpointerdown=e=>{try{ov.setPointerCapture(e.pointerId)}catch(_){}const[x,y,b]=pt(e),q=MAG.sel,R=34/Math.min(b.width,b.height);
    const cs=[[q.x,q.y],[q.x+q.w,q.y],[q.x,q.y+q.h],[q.x+q.w,q.y+q.h]],d=cs.map(([cx,cy])=>Math.hypot((cx-x)*b.width,(cy-y)*b.height)),i=d.indexOf(Math.min(...d));
    if(d[i]<40)g={m:'c',ax:cs[3-i][0],ay:cs[3-i][1]};
    else if(x>q.x&&x<q.x+q.w&&y>q.y&&y<q.y+q.h)g={m:'mv',x0:x,y0:y,q0:{...q}};
    else g={m:'c',ax:x,ay:y}};
  ov.onpointermove=e=>{if(!g)return;const[x,y]=pt(e);
    if(g.m==='mv'){const q0=g.q0;MAG.sel={...q0,x:Math.max(0,Math.min(1-q0.w,q0.x+x-g.x0)),y:Math.max(0,Math.min(1-q0.h,q0.y+y-g.y0))}}
    else MAG.sel={x:Math.min(x,g.ax),y:Math.min(y,g.ay),w:Math.abs(x-g.ax),h:Math.abs(y-g.ay)};put()};
  const up=()=>{if(!g)return;g=null;const q=MAG.sel;if(q.w<MIN||q.h<MIN){q.w=Math.max(q.w,MIN);q.h=Math.max(q.h,MIN);q.x=Math.min(q.x,1-q.w);q.y=Math.min(q.y,1-q.h);put()}};
  ov.onpointerup=up;ov.onpointercancel=up;
  const leave=f=>{OCR.vis=ocrVis();MAG.selOn=false;render();if(f)setTimeout(f,0)};
  const rd=h('button','go1',t('selRead'),()=>leave(()=>ocrProceed({...MAG.sel})));rd.id='selRead';
  const all=h('button','',t('selAll'),()=>leave(()=>ocrProceed(null)));all.id='selAll';
  const cn=h('button','',t('cancel'),()=>leave(null));cn.id='selCancel';
  const r1=h('div','row selrow');r1.append(rd);const r2=h('div','row selrow');r2.append(all,cn);
  // Подсказка — поверх кадра (исчезает при первом касании), чтобы окно с кадром не уменьшалось
  const hint=h('div','selhint',t('selHint'));w.append(hint);ov.addEventListener('pointerdown',()=>hint.remove(),{once:true});
  side.classList.add('selside');if(MAG.sideH)side.style.minHeight=MAG.sideH+'px';
  side.append(langSeg(t('olText'),settings.ocrLang,k=>{settings.ocrLang=k;saveSettings()},'olSel'),r1,r2);
}
/* Подготовка кадра перед распознаванием (⚙️ → Лупа → «Підсилювати контраст тексту», включено).
   Движок сам переводит кадр в чёрно-белый одним порогом — на цветном фоне (красное на зелёном, жёлтое на оранжевом)
   и при неровном свете буквы пропадают. Здесь: из каждого цветового канала вычитается местный фон (выравнивает свет),
   берётся главная цветовая ось остатка (то, чем буквы отличаются от фона, даже при одинаковой яркости),
   буквы делаются тёмными на белом. Если в кадре есть и светлые, и тёмные надписи — вторая версия с обратной
   полярностью, строки собираются из обеих по положению. Проверка на 11 сценах: 57 % → 100 % верных символов. */
function ocrBoxMean(A,W,H,r){const I=new Float64Array((W+1)*(H+1));for(let y=0;y<H;y++){let s=0;for(let x=0;x<W;x++){s+=A[y*W+x];I[(y+1)*(W+1)+x+1]=I[y*(W+1)+x+1]+s}}
  const M=new Float32Array(W*H);for(let y=0;y<H;y++){const y0=Math.max(0,y-r),y1=Math.min(H,y+r+1);for(let x=0;x<W;x++){const x0=Math.max(0,x-r),x1=Math.min(W,x+r+1);M[y*W+x]=(I[y1*(W+1)+x1]-I[y0*(W+1)+x1]-I[y1*(W+1)+x0]+I[y0*(W+1)+x0])/((x1-x0)*(y1-y0))}}return M}
function ocrPrep(cv,flip){
  const W=cv.width,H=cv.height,d=cv.getContext('2d').getImageData(0,0,W,H).data,r=Math.round(Math.max(W,H)/16),N=W*H;
  const ch=[0,1,2].map(c=>{const A=new Float32Array(N);for(let i=0;i<N;i++)A[i]=d[i*4+c];const M=ocrBoxMean(A,W,H,r);for(let i=0;i<N;i++)A[i]-=M[i];return A});
  const C=[[0,0,0],[0,0,0],[0,0,0]];for(let i=0;i<N;i+=3)for(let a=0;a<3;a++)for(let b=0;b<3;b++)C[a][b]+=ch[a][i]*ch[b][i];
  let e=[.577,.577,.577];for(let k=0;k<40;k++){const n=[0,1,2].map(a=>C[a][0]*e[0]+C[a][1]*e[1]+C[a][2]*e[2]);const l=Math.hypot(...n)||1;e=n.map(x=>x/l)}
  const P=new Float32Array(N);let m3=0;for(let i=0;i<N;i++){const v=ch[0][i]*e[0]+ch[1][i]*e[1]+ch[2][i]*e[2];P[i]=v;m3+=v*v*v}
  let sg=m3>0?-1:1;if(flip)sg=-sg;   // длинный «хвост» — буквы (их меньше, чем фона): делаем их тёмными
  const t=[];for(let i=0;i<N;i+=5)t.push(Math.max(0,-sg*P[i]));t.sort((a,b)=>a-b);const hi=t[Math.floor(t.length*.995)]||1;
  const out=document.createElement('canvas');out.width=W;out.height=H;const g=out.getContext('2d'),o=g.createImageData(W,H);let a=0,b=0;
  for(let i=0;i<N;i++){const v=255-Math.min(1,Math.max(0,-sg*P[i])/hi*1.15)*255;o.data[i*4]=o.data[i*4+1]=o.data[i*4+2]=v;o.data[i*4+3]=255;const q=sg*P[i]/hi;if(q<-.45)a++;else if(q>.45)b++}
  g.putImageData(o,0,0);return{cv:out,opp:b/Math.max(1,a)};
}
/* Выбор лучшего: сначала исходный кадр (если движок уверен — готово, это быстро); иначе ещё два подготовленных
   варианта (обе полярности) и для каждой строки берётся самый уверенный из трёх прочтений.
   Проверено на реальном кадре (белое и бирюзовое на фиолетовом): одна подготовка без выбора портила текст. */
const ocrClean=s=>{s=s.trim().replace(/^[^\p{L}\p{N}(«"„'+-]+|[^\p{L}\p{N}).,!?%»"'°]+$/gu,'').trim();
  // одинокая кавычка/тире в начале без пары — обычно точка узора, а не знак
  if(/^[«"„'-]\s/.test(s)&&!/[»"“']/.test(s.slice(1)))s=s.slice(1).trim();return s};
const ocrAlnum=s=>s.replace(/[^\p{L}\p{N}]/gu,'').length;
// Кириллица, прочитанная «латинскими двойниками» (МОЛОКО → MOJIOKO): строка без кириллицы, хотя ждём кириллицу
const ocrLatOnly=s=>/[A-Za-z]/.test(s)&&!/[\u0400-\u04FF]/.test(s);
const OCR_LK={A:'А',B:'В',C:'С',E:'Е',H:'Н',K:'К',M:'М',O:'О',P:'Р',T:'Т',X:'Х',Y:'У',3:'З'};
function ocrFixLat(s){return s.replace(/\b[A-Z3]{3,}\b/g,w=>{const u=w.replace(/JI/g,'Л');return/^[ЛABCEHKMOPTXY3]+$/.test(u)&&/[A-Z]/.test(w)?[...u].map(c=>OCR_LK[c]||c).join(''):w})}
const OCR_LH=90;
/* Картинка для движка — сразу пикселями (формат PPM: заголовок + RGB), без упаковки в PNG.
   Иначе Tesseract.js сам вызывает canvas.toBlob (PNG), а во встроенном браузере Android (APK) это могло
   занимать 10–15 с: полоса стояла на 0 %, а сам проход потом шёл меньше секунды. */
function ocrImg(c){const W=c.width,H=c.height,d=c.getContext('2d',{willReadFrequently:true}).getImageData(0,0,W,H).data,hd=new TextEncoder().encode('P6\n'+W+' '+H+'\n255\n'),o=new Uint8Array(hd.length+W*H*3);o.set(hd);
  for(let i=0,j=hd.length,n=W*H*4;i<n;i+=4){o[j++]=d[i];o[j++]=d[i+1];o[j++]=d[i+2]}return o}
async function ocrRecog(pic){
  const lines=x=>(x.data.blocks||[]).flatMap(b=>b.paragraphs.flatMap(p=>p.lines)).map(l=>({text:ocrClean(l.text),confidence:l.confidence,bbox:l.bbox})).filter(l=>ocrAlnum(l.text)>0),
    join=L=>({text:L.map(l=>l.text).join('\n'),conf:L.length?L.reduce((s,l)=>s+l.confidence,0)/L.length:0}),
    rec=async(c,psm)=>{const t0=performance.now();OCR.stat&&OCR.stat.n++;await OCR.w.setParameters({tessedit_pageseg_mode:psm||'3'});const x=await OCR.w.recognize(ocrImg(c),{},{text:true,blocks:true});
    OCR.stat&&OCR.stat.p.push(c.width+'×'+c.height+(psm?' '+psm:'')+': '+((performance.now()-t0)/1000).toFixed(1).replace('.',','));OCR.tick=Date.now();OCR.pi=Math.min((OCR.pi||0)+1,(OCR.pt||1)-1);return lines(x)};
  OCR.pi=0;OCR.pt=1;
  const cyr=ocrLangs()[0]!=='en',fix=R=>cyr?{...R,text:ocrFixLat(R.text)}:R;
  const scale=(c,f)=>{const o=document.createElement('canvas');o.width=Math.round(c.width*f);o.height=Math.round(c.height*f);const g=o.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(c,0,0,o.width,o.height);return o};
  // строки другого масштаба — в координаты исходного кадра, чтобы их можно было сравнивать
  const at=(L,f)=>f===1?L:L.map(l=>({...l,bbox:{x0:l.bbox.x0/f,x1:l.bbox.x1/f,y0:l.bbox.y0/f,y1:l.bbox.y1/f}}));
  const L0=await rec(pic),R0=join(L0);
  // Готово сразу, только если каждая строка уверенная и не обрывок (иначе часть надписи могла потеряться)
  if(!settings.ocrPrep||(L0.length&&L0.every(l=>l.confidence>=80&&ocrAlnum(l.text)>=3)&&!(cyr&&L0.some(l=>ocrFixLat(l.text)!==l.text||/^[A-Z0-9 ]{4,}$/.test(l.text)&&ocrLatOnly(l.text)))))return fix(R0);
  // «Чистая» строка: почти одни буквы/цифры и слова не из одних обрывков — так отсеивается мусор с узоров и рисунков
  const clean=l=>{const t=l.text.replace(/\s/g,''),w=l.text.split(/\s+/).filter(Boolean);return ocrAlnum(t)/Math.max(1,t.length)>=.8&&ocrAlnum(l.text)/Math.max(1,w.length)>=2.5};
  // сравнение строк: одно место на кадре (same, по bbox — у строк это поле bbox, у good/agree тоже) и похожий текст (sim)
  const same=(a,b)=>{const iy=Math.min(a.y1,b.y1)-Math.max(a.y0,b.y0),ix=Math.min(a.x1,b.x1)-Math.max(a.x0,b.x0);return iy>.5*Math.min(a.y1-a.y0,b.y1-b.y0)&&ix>.3*Math.min(a.x1-a.x0,b.x1-b.x0)};
  const nrm=t=>t.toLowerCase().replace(/[^\p{L}\p{N}]/gu,''),sim=(a,b)=>{a=nrm(a);b=nrm(b);if(!a||!b)return 0;const d=Array.from({length:b.length+1},(_,j)=>j);
    for(let i=1;i<=a.length;i++){let pv=d[0];d[0]=i;for(let j=1;j<=b.length;j++){const t=d[j];d[j]=Math.min(d[j]+1,d[j-1]+1,pv+(a[i-1]===b[j-1]?0:1));pv=t}}return 1-d[b.length]/Math.max(a.length,b.length)};
  // Масштаб: движок лучше читает строки определённой высоты. По высоте строк первого прочтения
  // добавляется второй масштаб (крупная надпись на весь экран читалась хуже, чем уменьшенная)
  const hs=L0.filter(l=>ocrAlnum(l.text)>=3).map(l=>l.bbox.y1-l.bbox.y0).sort((a,b)=>a-b);
  // увеличивать больше чем до 2000 px по длинной стороне незачем — только дольше (на телефоне — заметно)
  const fs=[1];if(hs.length){const f=Math.min(2,2000/Math.max(pic.width,pic.height),Math.max(.35,OCR_LH/hs[hs.length>>1]));if(Math.abs(Math.log(f))>.25)fs.push(f)}
  // Весь кадр (без рамки) — подготовленные варианты только в подобранном масштабе: вдвое быстрее, точность почти та же.
  // Выделенная область обычно маленькая — там проходим оба масштаба.
  const fp=!OCR.rect&&fs.length>1?fs.slice(1):fs;
  // Подготовленные варианты (обе полярности) — в режиме «разрозненный текст» (11): надписи среди рисунков и узоров находятся лучше
  // каждое прочтение помечается номером (pass), чтобы строки разных прочтений могли «голосовать» друг за друга
  OCR.pi=1;OCR.pt=1+(fs.length-1)+fp.length*2;   // сколько ещё проходов — для полосы прогресса
  let P=[],Rs=[],n=1;const tag=L=>{const k=n++;return L.map(l=>({...l,pass:k}))};
  // Весь кадр: если два обычных прочтения (исходное и в другом масштабе) уверенно сошлись — медленные
  // проходы «разрозненного текста» не нужны (на телефоне каждый — несколько секунд)
  const good=L=>L.filter(l=>l.confidence>=70&&clean(l)&&ocrAlnum(l.text)>=3),
    agree=(A,B)=>A.length>0&&A.every(a=>B.some(b=>same(a.bbox,b.bbox)&&sim(a.text,b.text)>=.8))&&B.every(b=>A.some(a=>same(a.bbox,b.bbox)&&sim(a.text,b.text)>=.8));
  for(const f of fs){const c=f===1?pic:scale(pic,f);
    if(f!==1){const Lf=at(await rec(c),f);Rs=Rs.concat(tag(Lf));if(!OCR.rect&&agree(good(L0),good(Lf))){OCR.stat&&(OCR.stat.agree=1);break}}
    if(fp.includes(f)){P=P.concat(tag(at(await rec(ocrPrep(c).cv,'11'),f)));P=P.concat(tag(at(await rec(ocrPrep(c,1).cv,'11'),f)))}}
  const raw=tag([]).concat(L0.map(l=>({...l,pass:0})),Rs);
  let all=raw.filter(l=>(l.confidence>=70||clean(l)&&l.confidence>=35)&&(ocrAlnum(l.text)>2||l.confidence>=75)).concat(P.filter(l=>l.confidence>=15&&clean(l)));
  // Голосование: строка, которую на том же месте похоже прочли и другие прочтения, надёжнее (даже если каждое было неуверенным)
  for(const l of all){l.sup=0;for(const m of all)if(m.pass!==l.pass&&same(l.bbox,m.bbox)){const q=sim(l.text,m.text);if(q>=.5)l.sup+=q}}
  all=all.filter(l=>l.confidence>=60||l.sup>=1);
  // Строки на одном месте — соперники; побеждает самая уверенная и подтверждённая (при равенстве — длиннее)
  const sc=l=>l.confidence+2.5*Math.min(12,ocrAlnum(l.text))+20*Math.min(3,l.sup)-(cyr&&ocrLatOnly(l.text)&&/^[A-Z0-9 .,%-]+$/.test(l.text)?25:0);
  const out=[];for(let l of all.sort((a,b)=>sc(b)-sc(a)))if(!out.some(k=>same(k.bbox,l.bbox))){
    // почти то же самое прочли и по исходному кадру — берём его: в нём точнее знаки (% , « »), которые подготовка может исказить
    const o=all.find(m=>m.pass===0&&m!==l&&same(m.bbox,l.bbox)&&sim(m.text,l.text)>=.75&&m.confidence>=l.confidence-15);if(o)l=o;out.push(l)}
  // одиночная буква/обрывок рядом с настоящими строками — пятно узора
  if(out.some(l=>ocrAlnum(l.text)>=4))for(let i=out.length;i--;)if(ocrAlnum(out[i].text)<2)out.splice(i,1);
  out.sort((a,b)=>(a.bbox.y0+a.bbox.y1)/2-(b.bbox.y0+b.bbox.y1)/2||a.bbox.x0-b.bbox.x0);
  const R=join(out);return fix(ocrAlnum(R.text)>=ocrAlnum(R0.text)*.6||R.conf>R0.conf?R:R0);
}
function ocrHead(d,title){d.append(mhead(title,modalBack))}
function ocrAsk(n){
  const d=modalOpen('ocrM');d.textContent='';ocrHead(d,'📖 '+t('ocrAskT'));
  const ls=(n.need.length?n.need:ocrLangs()).map(l=>LNAME[l]).join(', ');
  d.append(h('p','ocrask',t('ocrAsk').replace('{mb}',mbTxt(n.mb)).replace('{langs}',ls)),h('p','note',t('ocrWifi')));
  if(navigator.onLine===false)d.append(h('p','note warn',t('ocrOff')));
  const r=h('div','row');const go=h('button','go1',t('ocrGo').replace('{mb}',mbTxt(n.mb)),ocrRun);go.id='ocrGo';r.append(go,h('button','',t('cancel'),modalBack));d.append(r);
}
// Общий прогресс (только растёт): движок 0–35 %, языки 35–80 %, подготовка 80–88 %, чтение 88–100 %
function ocrLog(m){OCR.tick=Date.now();const d=$('#ocrM');if(!d||!m||typeof m.progress!=='number')return;const st=m.status||'';
  const ph=/recogn/.test(st)?[.88+.12*(OCR.pi||0)/(OCR.pt||1),.88+.12*((OCR.pi||0)+1)/(OCR.pt||1),'ocrRec']:/traineddata/.test(st)?[.35,.8,OCR.dl?'ocrLoad':'ocrInit']:/core/.test(st)?[0,.35,OCR.dl?'ocrLoad':'ocrInit']:[.8,.88,'ocrInit'];
  OCR.pmax=Math.max(OCR.pmax||0,ph[0]+(ph[1]-ph[0])*m.progress);ocrProg(d,t(ph[2]),OCR.pmax)}
function ocrProg(d,txt,p){let s=d.querySelector('.ocrst');if(!s){s=h('div','ocrst');s.append(h('div','ocrsl'),h('div','pbar'));s.lastChild.append(h('i'));d.append(s)}s.firstChild.textContent=txt+(p!=null?' '+Math.round(p*100)+'%':'');s.querySelector('.pbar i').style.width=Math.round((p||0)*100)+'%'}
/* Зависание движка (например, во встроенном браузере Android) не должно блокировать кнопку:
   закрыли окно — распознавание отменяется; нет движения дольше 90 с — отмена и сообщение. */
function ocrAbort(why){OCR.run=(OCR.run||0)+1;clearInterval(OCR.wd);const w=OCR.w;OCR.w=null;OCR.key='';OCR.busy=false;if(w)try{w.terminate()}catch(_){}
  if(why){const d=$('#ocrM');if(d){d.querySelector('.ocrst')?.remove();d.append(h('p','note warn',t('ocrHang')))}}}
// Движок: создать (или взять готовый) для нужных языков
async function ocrWorker(langs,logger){
  const key=langs.join('+');await ocrScript();
  if(!OCR.w||OCR.key!==key){
    if(OCR.w){try{await OCR.w.terminate()}catch(_){}OCR.w=null}
    OCR.warm=false;OCR.w=await Tesseract.createWorker(langs.map(l=>OCR_L[l]),1,ocrOpts(logger));
    OCR.key=key;LS.set('ocr',{core:true,l:Array.from(new Set(ocrHave().l.concat(langs)))});
  }
  return OCR.w;
}
/* Прогрев. Первое распознавание после запуска на телефоне бывает в разы медленнее следующих
   (в APK замерили: первый проход 14 с, следующий, вдвое больший, — 0,9 с). Поэтому, как только кадр
   остановлен, движок в фоне создаётся и «разминается» на маленькой картинке — пока человек выделяет текст.
   Только если файлы распознавания уже есть (качать в фоне без спроса не будем). */
function ocrWarm(){
  if(OCR.busy||OCR.wp||(OCR.warm&&OCR.key===ocrLangs().join('+')))return;
  const n=ocrNeed();if(n.core||n.need.length)return;
  const my=OCR.run||0;
  OCR.wp=(async()=>{
    const w=await ocrWorker(ocrLangs());if((OCR.run||0)!==my&&!OCR.busy)return;
    const c=document.createElement('canvas');c.width=900;c.height=360;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,900,360);
    g.fillStyle='#222';g.font='bold 56px sans-serif';g.fillText('Їжак і гудзик 2,5%',40,90);g.fillText('Съешь мягких булок',40,190);g.font='44px serif';g.fillText('Milk, quick brown fox',40,300);
    await w.setParameters({tessedit_pageseg_mode:'3'});await w.recognize(ocrImg(c));
    if(OCR.w===w)OCR.warm=true;
  })().catch(()=>{}).finally(()=>{OCR.wp=null});
}
async function ocrRun(){
  if(OCR.busy||!MAG.snap)return;OCR.busy=true;const my=OCR.run=(OCR.run||0)+1;OCR.tick=Date.now();
  clearInterval(OCR.wd);OCR.wd=setInterval(()=>{if(OCR.run!==my){clearInterval(OCR.wd);return}if(Date.now()-OCR.tick>90000)ocrAbort(true)},5000);
  const d=modalOpen('ocrM');d.textContent='';ocrHead(d,'📖 '+t('ocrT'));
  const pic=ocrCrop(),n=ocrNeed(),langs=ocrLangs(),key=langs.join('+');OCR.pmax=0;OCR.dl=n.core||n.need.length>0;ocrProg(d,OCR.dl?t('ocrLoad'):t('ocrInit'),0);
  try{
    let cold=!OCR.warm||OCR.key!==key;
    if(OCR.wp){try{await OCR.wp}catch(_){}if(OCR.run!==my)return;cold=!OCR.warm||OCR.key!==key}   // прогрев ещё идёт — дождаться
    await ocrWorker(langs,ocrLog);if(OCR.run!==my)return;
    const t0=performance.now();OCR.stat={n:0,w:pic.width,h:pic.height,ms:0,p:[],cold};
    const res=await ocrRecog(pic);if(OCR.run!==my)return;OCR.stat.ms=performance.now()-t0;
    OCR.text=res.text.split('\n').map(x=>x.replace(/\s+/g,' ').trim()).join('\n').replace(/\n{3,}/g,'\n\n').trim();
    // Мусор вместо текста (отдельные значки) — считаем, что текста нет
    if(OCR.text.replace(/[^\p{L}\p{N}]/gu,'').length<2||res.conf<25)OCR.text='';
    ocrShow();
  }catch(e){if(OCR.run!==my)return;const dd=$('#ocrM');if(dd){dd.querySelector('.ocrst')?.remove();dd.append(h('p','note warn',navigator.onLine===false&&(ocrNeed().core||ocrNeed().need.length)?t('ocrOff'):t('ocrErr')))}OCR.w=null;OCR.key=''}
  finally{if(OCR.run===my){OCR.busy=false;clearInterval(OCR.wd)}}
}
function ocrShow(){
  const d=$('#ocrM');if(!d)return;d.textContent='';ocrHead(d,'📖 '+t('ocrT'));
  if(!OCR.text){d.append(h('p','ocrnone',t('ocrNone')));const r=h('div','row');r.append(h('button','go1',t('ocrAgain'),()=>{modalBack();setTimeout(()=>{MAG.fr=false;MAG.snap=null;render()},150)}),h('button','',t('close'),modalBack));d.append(r);return}
  const bar=h('div','row ocrbar');
  const sy=h('button','go1',t('ocrSay'),()=>{if(OCR.speaking){speechSynthesis.cancel();OCR.speaking=false;sy.textContent=t('ocrSay')}else{ocrSpeak(OCR.text,()=>{sy.textContent=t('ocrSay')});sy.textContent=t('ocrStop')}});sy.id='ocrSay';
  const fz=k=>{settings.ocrFs=Math.max(16,Math.min(60,settings.ocrFs+k));saveSettings();tx.style.fontSize=settings.ocrFs+'px'};
  const am=h('button','','A−',()=>fz(-4)),ap=h('button','','A+',()=>fz(4));am.setAttribute('aria-label',t('ocrSmaller'));ap.setAttribute('aria-label',t('ocrBigger'));
  const cp=h('button','',t('ocrCopy'),async()=>{if(await copyText(OCR.text))toast(t('ocrCopied'));else{const s=getSelection(),rg=document.createRange();rg.selectNodeContents(tx);s.removeAllRanges();s.addRange(rg);toast(t('ocrSel'))}});
  bar.append(sy,am,ap,cp);d.append(bar);
  OCR.say=settings.ocrLang!=='auto'?settings.ocrLang:'auto';
  d.append(langSeg(t('olSay'),OCR.say,k=>{OCR.say=k;tx.lang=ocrTextLang(OCR.text);if(OCR.speaking){ocrSpeak(OCR.text,()=>{const b=$('#ocrSay');if(b)b.textContent=t('ocrSay')})}},'olSay'));
  const tx=h('div','ocrtx',OCR.text);tx.id='ocrTx';tx.style.fontSize=settings.ocrFs+'px';tx.lang=ocrTextLang(OCR.text);d.append(tx);
  d.append(h('p','note',t('ocrNote')));
  // Подробности (для сравнения скорости, например сайт ↔ APK): версия, время, сколько проходов, размер картинки
  if(OCR.stat){const S=OCR.stat;const q=h('p','fn ocrstat','v'+APP_VERSION+(window.NATIVE?' APK':' web')+' · ⏱ '+(S.ms/1000).toFixed(1).replace('.',',')+' '+t('ocrSec')+' · '+t('ocrPasses')+': '+S.n+' · '+S.w+'×'+S.h+' · '+ocrCore()+' · '+(navigator.hardwareConcurrency||'?')+' CPU · '+((navigator.userAgent.match(/Chrome\/(\d+)/)||[])[1]||'')+(S.cold?' · '+t('ocrCold'):'')+(S.p.length?' · '+S.p.join(' | '):''));q.id='ocrStat';d.append(q)}
  if(OCR.speaking)ocrHush();
  if(settings.ocrAuto)ocrSpeak(OCR.text,()=>{const b=$('#ocrSay');if(b)b.textContent=t('ocrSay')}),sy.textContent=t('ocrStop');
}
function ocrTextLang(s){if(OCR.say&&OCR.say!=='auto')return OCR.say;const lat=(s.match(/[A-Za-z]/g)||[]).length,cyr=(s.match(/[\u0400-\u04FF]/g)||[]).length,uk=(s.match(/[іїєґІЇЄҐ]/g)||[]).length,ru=(s.match(/[ыэъёЫЭЪЁ]/g)||[]).length;
  if(lat>cyr)return 'en';if(uk>ru)return 'uk';if(ru>uk)return 'ru';return uiL()==='en'?'uk':uiL()}
// Длинный текст — по предложениям (на Android длинная фраза иногда обрывается)
function ocrSpeak(s,done){
  try{const S=speechSynthesis;S.cancel();const L=ocrTextLang(s),parts=s.replace(/\n+/g,'. ').match(/[^.!?;]+[.!?;]*/g)||[s];OCR.speaking=true;
    const vs=getVoices(),ch=(settings.voices||{})[L],v=(ch&&vs.find(x=>x.voiceURI===ch&&voiceOk(x,L)))||vs.find(x=>voiceOk(x,L));   // голос и скорость — из ⚙️ → «Сказать и голос»
    parts.forEach((p,i)=>{const u=new SpeechSynthesisUtterance(p.trim());u.lang=VOICE[L];try{if(v)u.voice=v}catch(_){}u.rate=RATES[settings.rate];if(i===parts.length-1)u.onend=()=>{OCR.speaking=false;done&&done()};S.speak(u)})}catch(_){OCR.speaking=false}
}
async function ocrDelete(){
  try{if(OCR.w){await OCR.w.terminate();OCR.w=null;OCR.key=''}}catch(_){}
  try{const ks=await caches.keys();await Promise.all(ks.filter(k=>k.startsWith(OCR_CACHE)).map(k=>caches.delete(k)))}catch(_){}
  LS.set('ocr',{core:false,l:[]});
}

/* ======================= Связь с приложением ======================= */
const modalOpen=id=>{closeEl('#'+id);const d=h('div','modal');d.id=id;d.setAttribute('role','dialog');document.body.append(d);return d};
// Закрыть окно «📖 Текст»; во время распознавания — отменить его
function modalBack(){if(OCR.busy)ocrAbort();closeEl('#ocrM')}
const ocrHush=()=>{if(OCR.speaking)try{speechSynthesis.cancel()}catch(_){}OCR.speaking=false};
function magFs(on){settings.magFs=on;saveSettings();render()}   // v17: без Fullscreen API — Chrome при нём показывает подсказку «как выйти»
// «Назад»: окно с текстом → рамка выделения → полный экран
function magBack(){
  if($('#ocrM')){modalBack();return true}
  if(scr!=='mag'||$('.modal'))return false;
  if(MAG.selOn){MAG.selOn=false;render();return true}
  if(settings.magFs){magFs(false);return true}
  return false}
function magEnter(){CAM.err='';CAM.torch=settings.magTorch}
// Ушли с экрана: камера, снимок, окно и голос — всё выключается (иначе «Разговор» услышит чтение вслух)
function magOff(){camOff();MAG.fr=MAG.fit=MAG.selOn=false;MAG.snap=null;MAG.px=MAG.py=0;modalBack();ocrHush()}
// v18: в другом приложении камеру отпускаем, при возврате открываем заново с тем же увеличением и фонариком; стоп-кадр остаётся
document.addEventListener('visibilitychange',()=>{if(scr!=='mag')return;if(document.hidden)camOff();else if(!MAG.fr){CAM.err='';render()}});
// ⚙️ → «Лупа»
function magSett(b){
  const TT=M[uiL()];
  F.sel(b,'setOcrLang',TT.olText,['auto','uk','ru','en'].map(k=>[k,k==='auto'?TT.olAutoL:LNAME[k]]),()=>settings.ocrLang,v=>{settings.ocrLang=v;changed()});
  F.chk(b,'setOcrPrep',TT.s_ocrPrep,()=>settings.ocrPrep,v=>{settings.ocrPrep=v;changed()});b.append(h('span','fn',TT.s_ocrPrepN));
  F.chk(b,'setOcrAuto',TT.s_ocrAuto,()=>settings.ocrAuto,v=>{settings.ocrAuto=v;changed()});b.append(h('span','fn',TT.s_ocrAutoN));
  F.sel(b,'setMagCam',TT.s_magCam,[['',TT.camAuto]],()=>settings.magCam,v=>{settings.magCam=v;changed();camOff()});b.append(h('span','fn',TT.s_magCamN));
  camList().then(L=>{const se=$('#setMagCam');if(!se)return;L.forEach((d,i)=>{const o=h('option',null,TT.camN+' '+(i+1)+(d.label?' — '+d.label:''));o.value=d.deviceId;se.append(o)});se.value=settings.magCam;if(se.value!==settings.magCam)se.value=''});
  F.chk(b,'setMagTap',TT.s_magTap,()=>settings.magTapFr,v=>{settings.magTapFr=v;changed()});b.append(h('span','fn',TT.s_magTapN));
  F.chk(b,'setMagMF',TT.s_magMF,()=>settings.magMF,v=>{settings.magMF=v;changed()});b.append(h('span','fn',TT.s_magMFN));
  F.chk(b,'setOcrSel',TT.s_ocrSel,()=>settings.ocrSel,v=>{settings.ocrSel=v;changed()});b.append(h('span','fn',TT.s_ocrSelN));
}
const magSum=()=>'📖 '+(settings.ocrLang==='auto'?t('olAuto'):LNAME[settings.ocrLang])+' · '+t(settings.ocrSel?'s_ocrSelOn':'s_ocrSelOff');
// ⚙️ → «Данные»: что загружено для чтения текста, удалить
function ocrSett(b){
  const TT=M[uiL()],oh=ocrHave();b.append(h('span','fn',TT.ocrData+': '+(oh.core?TT.ocrHave.replace('{langs}',oh.l.map(l=>LNAME[l]).join(', ')).replace('{mb}',mbTxt(OCR_MB.base+oh.l.reduce((s,l)=>s+OCR_MB[l],0))):TT.ocrNo)));
  if(oh.core&&!window.NATIVE)F.btn(b,'ocrDel',TT.ocrDel,()=>{if(confirm(TT.ocrDelQ))ocrDelete().then(()=>{changed(true);toast(TT.ocrDelOk)})});
}
magEnter();
Object.assign(window,{MAG,CAM,OCR,drawMag,magEnter,magOff,magFs,magBack,magSett,magSum,ocrSett,magK,magZoom,magFreeze,magOpen,magSharp,camOff,camTrack,ocrVis,ocrCrop});
})();

/* Строки экрана и обучения */
Object.assign(S.uk,{t_mag:"Лупа",d_mag:"Збільшити дрібний текст і прочитати вголос",g_mag:"🔍 Лупа"});S.uk.tr.mag=["Наведіть камеру на текст. Торкніться зображення — камера наведе фокус і зробить стоп-кадр.", "− / + — менше або більше, 🔦 ліхтарик, 💾 зберегти, 🖼 відкрити знімок, ⛶ на весь екран.", "Контраст і стоп-кадр. Збільшений стоп-кадр можна рухати пальцем.", "📖 Прочитати текст: виділіть рамкою потрібне місце — застосунок покаже текст великими літерами й прочитає вголос. Уперше запитає дозвіл завантажити дані."];
Object.assign(S.ru,{t_mag:"Лупа",d_mag:"Увеличить мелкий текст и прочитать вслух",g_mag:"🔍 Лупа"});S.ru.tr.mag=["Наведите камеру на текст. Коснитесь изображения — камера наведёт фокус и сделает стоп-кадр.", "− / + — меньше или больше, 🔦 фонарик, 💾 сохранить, 🖼 открыть снимок, ⛶ на весь экран.", "Контраст и стоп-кадр. Увеличенный стоп-кадр можно двигать пальцем.", "📖 Прочитать текст: выделите рамкой нужное место — приложение покажет текст крупно и прочитает вслух. В первый раз спросит разрешение загрузить данные."];
Object.assign(S.en,{t_mag:"Magnifier",d_mag:"Enlarge small text and read it aloud",g_mag:"🔍 Magnifier"});S.en.tr.mag=["Point the camera at text. Tap the picture — the camera focuses and takes a freeze frame.", "− / + — smaller or larger, 🔦 torch, 💾 save, 🖼 open a picture, ⛶ full screen.", "Contrast and freeze. An enlarged freeze frame can be moved with a finger.", "📖 Read text: mark the area you need with the frame — the app shows the text in large type and reads it aloud. The first time it asks before downloading data."];
