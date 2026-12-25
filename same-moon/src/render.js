// node src/render.js <outdir> [f1,f2,...]   renders all frames (4 pages in parallel) or just the listed ones
const { chromium } = require((()=>{try{require.resolve('playwright');return 'playwright'}catch{return 'playwright-core'}})()), fs=require('fs'), path=require('path');
(async()=>{ const out=process.argv[2], list=process.argv[3]?process.argv[3].split(',').map(Number):Array.from({length:936},(_,i)=>i), N=4; fs.mkdirSync(out,{recursive:true});
  const b=await chromium.launch(), t0=Date.now(); let next=0;
  await Promise.all(Array.from({length:Math.min(N,list.length)},async()=>{ const p=await b.newPage(); p.on('pageerror',e=>{console.error(e.message);process.exit(1)}); await p.goto('file://'+path.resolve(__dirname,'../index.html')+'#r');
    while(next<list.length){ const f=list[next++]; const d=await p.evaluate(f=>{render(f);return document.getElementById('c').toDataURL('image/jpeg',.96)},f); fs.writeFileSync(path.join(out,String(f).padStart(5,'0')+'.jpg'),Buffer.from(d.split(',')[1],'base64')); } }));
  await b.close(); console.log(list.length,'frames',((Date.now()-t0)/1000).toFixed(1)+'s'); })();
