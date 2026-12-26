// node render-keyframes.js  -> ../ingredients/K01.png ... (1080x1920)
const {chromium}=require('playwright'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:720,height:1280},deviceScaleFactor:1.5});
await p.goto('file://'+path.join(__dirname,'keyframes.html'));await p.evaluate(()=>document.fonts.load('500 20px Inter'));
for(const k of await p.evaluate(()=>KEYS)){if(k=='K12'||k=='K14')continue; // empty backgrounds, not used
await p.evaluate(k=>show(k),k);await p.waitForTimeout(80);await p.screenshot({path:path.join(__dirname,'../ingredients',k+'.png')})}
await b.close()})();
