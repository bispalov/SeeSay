# v18 = замечание пользователя: «Лупа» после переключения в другое приложение и обратно иногда показывала не то
# увеличение (написано 2×/3×, а камера на 1×) и пару раз «замерзала», как стоп-кадр.
# Теперь: в фоне камера отпускается, при возврате открывается заново, увеличение и фонарик применяются снова
# (и ещё раз, когда пошли кадры); стоп-кадр в фоне сохраняется; камеру отобрала система — открыть заново.
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
CAM = """()=>{const g=navigator.mediaDevices.getUserMedia;window.__cam=0;window.__camC=[];window.__tracks=[];navigator.mediaDevices.getUserMedia=async c=>{if(!c.video)return g(c);window.__cam++;
 const cv=document.createElement('canvas');cv.width=640;cv.height=480;const x=cv.getContext('2d');x.fillStyle='#f4efe4';x.fillRect(0,0,640,480);
 const st=cv.captureStream(10),t=st.getVideoTracks()[0];__tracks.push(t);t.getCapabilities=()=>({zoom:{min:1,max:5},torch:true});t.applyConstraints=async c=>{__camC.push(c.advanced[0])};return st}}"""
HIDE = "()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>%s});Object.defineProperty(document,'visibilityState',{configurable:true,get:()=>%s});document.dispatchEvent(new Event('visibilitychange'))}"
check = Res(); errors = []
def wait(pg, ms=300): pg.wait_for_timeout(ms)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = mk(b, settings={'magZ': 1}, errors=errors); pg.evaluate(CAM); pg.evaluate("go('mag')"); wait(pg, 500)
    pg.click('.mgp'); pg.click('.mgp'); pg.click('.mgt'); wait(pg)
    check('before: 3×, camera zoom 1+8/7, torch on', pg.inner_text('.mgzt') == '3×' and abs(pg.evaluate("__camC.filter(c=>'zoom' in c).slice(-1)[0].zoom") - (1 + 8 / 7)) < 1e-6)
    pg.evaluate(HIDE % ('true', "'hidden'")); wait(pg)
    check('another app opened → camera released', pg.evaluate("__tracks[0].readyState") == 'ended' and pg.evaluate("CAM.st===null"))
    pg.evaluate("window.__camC=[]"); pg.evaluate(HIDE % ('false', "'visible'")); wait(pg, 700)
    check('back → camera opened again, live video playing', pg.evaluate("__cam") == 2 and pg.evaluate("!!CAM.st") and pg.evaluate("(()=>{const v=document.querySelector('#magV');return v.tagName==='VIDEO'&&!v.paused&&v.srcObject===CAM.st})()"))
    zs = pg.evaluate("__camC.filter(c=>'zoom' in c).map(c=>c.zoom)")
    check('… 3× applied to the camera again (also after frames start)', pg.inner_text('.mgzt') == '3×' and len(zs) >= 2 and all(abs(z - (1 + 8 / 7)) < 1e-6 for z in zs))
    check('… torch back on', pg.evaluate("__camC.some(c=>c.torch===true)") and 'on' in pg.get_attribute('.mgt', 'class'))
    pg.click('.mgf'); wait(pg)
    pg.evaluate(HIDE % ('true', "'hidden'")); wait(pg); pg.evaluate(HIDE % ('false', "'visible'")); wait(pg, 500)
    check('still frame survives switching apps (camera not reopened yet), «▶ Live» active', pg.evaluate("MAG.fr&&!!MAG.snap&&document.querySelector('#magV')===MAG.snap") and pg.evaluate("__cam") == 2 and not pg.is_disabled('.mgf') and not pg.is_disabled('.mgs'))
    pg.click('.mgf'); wait(pg, 600)
    check('«▶ Live» → camera opened, live, zoom applied', pg.evaluate("__cam") == 3 and pg.evaluate("(()=>{const v=document.querySelector('#magV');return v.tagName==='VIDEO'&&!v.paused})()") and abs(pg.evaluate("__camC.filter(c=>'zoom' in c).slice(-1)[0].zoom") - (1 + 8 / 7)) < 1e-6)
    pg.evaluate("__tracks[__tracks.length-1].stop();__tracks[__tracks.length-1].dispatchEvent(new Event('ended'))"); wait(pg, 600)
    check('camera taken by the system → opened again by itself', pg.evaluate("__cam") == 4 and pg.evaluate("!!CAM.st&&CAM.st.getVideoTracks()[0].readyState==='live'"))
    pg.evaluate("go('home')"); wait(pg)
    pg.evaluate(HIDE % ('true', "'hidden'")); pg.evaluate(HIDE % ('false', "'visible'")); wait(pg, 400)
    check('switching apps while on another screen does not open the camera', pg.evaluate("__cam") == 4 and pg.evaluate("CAM.st===null"))
    pg.evaluate("go('mag')"); wait(pg, 200); pg.evaluate(HIDE % ('true', "'hidden'")); wait(pg, 500)
    check('left the app while the camera was still opening → released, not kept', pg.evaluate("CAM.st===null"))
    check('version 18', pg.evaluate("APP_VERSION") >= 18)
    check('no page errors', not errors)
    if errors: print('\n'.join(errors[:10]))
    b.close()
sys.exit(0 if check.done() else 1)
